#!/usr/bin/env python3
"""Download and integrity-check one Commons Public Domain Torah scan candidate."""
from __future__ import annotations
import argparse,hashlib,json,urllib.request,re,time
from urllib.error import HTTPError,URLError
from io import BytesIO
from pathlib import Path
from typing import Any,Callable
from pypdf import PdfReader
from audit_commons_leiden_pd_scans import classify_extmetadata,fetch_json

UA="GemachStation-PD-Scan-Integrity/1.0 (research source audit)"

def load_candidate(path:Path,candidate_id:str)->dict[str,Any]:
    matches=[]
    for line_no,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip():continue
        row=json.loads(line)
        if row.get("candidate_id")==candidate_id:matches.append(row)
    if len(matches)!=1:raise ValueError(f"Expected exactly one candidate {candidate_id}, found {len(matches)}")
    row=matches[0]
    for flag in ("training_authorized","dataset_imported","model_weights_changed"):
        if row.get(flag) is not False:raise ValueError(f"Candidate must remain blocked: {flag}")
    if row.get("rights_verified_from_file_page") is not True:raise ValueError("File-level PD evidence not present")
    if not str(row.get("commons_file_title","")).startswith("File:"):raise ValueError("Missing exact Commons file title")
    if not isinstance(row.get("page_count"),int) or row["page_count"]<1:raise ValueError("Missing expected PDF page count")
    return row

def get_file_info(
    title:str,
    fetcher:Callable[...,dict[str,Any]]=fetch_json,
    *,
    manifest_rights_verified:bool=False,
    manifest_rights_status:str=""
)->dict[str,Any]:
    data=fetcher({"action":"query","format":"json","formatversion":2,"prop":"imageinfo",
                  "titles":title,"iiprop":"url|size|mime|extmetadata"})
    pages=(data.get("query") or {}).get("pages") or []
    if len(pages)!=1 or pages[0].get("title")!=title:raise ValueError("Commons did not return exact file page")
    info=(pages[0].get("imageinfo") or [])[:1]
    if len(info)!=1:raise ValueError("Commons file page has no unique imageinfo")
    info=info[0]
    rights=classify_extmetadata(info.get("extmetadata") or {})
    # On these three exact Commons pages the HTML file page shows PDM 1.0,
    # while the API returns a Public-domain short name/UsageTerms but an empty
    # LicenseUrl. Accept only the conjunction of both recorded proofs.
    manifest_mark=str(manifest_rights_status or "").casefold()
    manifest_pdm_verified=(
        manifest_rights_verified is True
        and "public domain" in manifest_mark
        and "public domain mark 1.0" in manifest_mark
        and "non-commercial" not in manifest_mark
        and "by-nc" not in manifest_mark
    )
    api_public_domain_label=(
        "public domain" in str(rights.get("license_short_name","")).casefold()
        and "public domain" in str(rights.get("usage_terms","")).casefold()
    )
    if (
        rights.get("status")=="public_domain_label_needs_license_detail_review"
        and manifest_pdm_verified
        and api_public_domain_label
    ):
        rights=dict(rights)
        rights["status"]="verified_public_domain_scan"
        rights["verification_basis"]="Commons file-page PDM 1.0 attestation + Commons API Public domain short name and UsageTerms"
    if rights.get("status")!="verified_public_domain_scan":
        raise ValueError(
            "File-level PD/PDM metadata not verified: "
            f"status={rights.get('status')}; short={rights.get('license_short_name')!r}; "
            f"url={rights.get('license_url')!r}; terms={rights.get('usage_terms')!r}; "
            f"manifest_pdm_verified={manifest_pdm_verified}"
        )
    if info.get("mime")!="application/pdf":raise ValueError(f"Expected PDF, received {info.get('mime')!r}")
    if not info.get("url") or not isinstance(info.get("size"),int):raise ValueError("Missing original URL or byte size")
    return {"imageinfo":info,"rights":rights}

def fetch_pdf(url:str,timeout:int=180,retries:int=7)->bytes:
    last=None
    for attempt in range(retries):
        request=urllib.request.Request(url,headers={
            "User-Agent":UA,"Accept":"application/pdf","Accept-Encoding":"identity"
        })
        try:
            with urllib.request.urlopen(request,timeout=timeout) as response:
                if getattr(response,"status",200)!=200:
                    raise RuntimeError("Original file download did not return HTTP 200")
                mime=response.headers.get("Content-Type","").split(";")[0].strip().casefold()
                if mime not in {"application/pdf","application/octet-stream"}:
                    raise ValueError(f"Unexpected MIME {mime!r}")
                content=response.read()
            if not content.startswith(b"%PDF-"):
                raise ValueError("Downloaded bytes are not a PDF")
            return content
        except HTTPError as exc:
            last=exc
            if attempt+1>=retries:break
            retry_after=exc.headers.get("Retry-After") if exc.headers else None
            try:
                delay=max(float(retry_after),3.0) if retry_after else min(90.0,3.0*(2**attempt))
            except (TypeError,ValueError):
                delay=min(90.0,3.0*(2**attempt))
            time.sleep(delay)
        except (URLError,TimeoutError) as exc:
            last=exc
            if attempt+1>=retries:break
            time.sleep(min(60.0,3.0*(2**attempt)))
    raise RuntimeError(
        f"Original PDF download failed after {retries} attempts: "
        f"{type(last).__name__}: {last}"
    )

def validated_source_mirror_url(row:dict[str,Any])->str:
    mirror=str(row.get("source_mirror_url","")).strip()
    if not mirror:
        raise ValueError("No declared source mirror URL")
    parsed=urllib.parse.urlsplit(mirror)
    query=urllib.parse.parse_qs(parsed.query)
    expected=str(row.get("source_item_id","")).strip()
    if (
        parsed.scheme!="https"
        or parsed.hostname!="download.hebrewbooks.org"
        or parsed.path!="/downloadhandler.ashx"
        or not expected
        or query.get("req")!=[expected]
        or parsed.username or parsed.password or parsed.fragment
    ):
        raise ValueError("HebrewBooks mirror must be the exact HTTPS downloadhandler URL for the declared source item")
    return mirror


def fetch_candidate_pdf(row:dict[str,Any], imageinfo:dict[str,Any])->tuple[bytes,str,str]:
    commons_url=str(imageinfo["url"])
    try:
        return fetch_pdf(commons_url,retries=2), commons_url, "Wikimedia Commons original file"
    except RuntimeError as exc:
        if "HTTP Error 429" not in str(exc):
            raise
        # This fallback is allowed only for an exact HebrewBooks source item
        # named on the Commons file page and explicitly recorded in the manifest.
        if not str(row.get("source_collection","")).startswith(f"HebrewBooks item {row.get('source_item_id','')}"):
            raise
        mirror=validated_source_mirror_url(row)
        data=fetch_pdf(mirror)
        return data, mirror, "HebrewBooks source-item downloadhandler after Commons HTTP 429"


def verify_pdf(data:bytes,expected_pages:int,expected_bytes:int|None)->dict[str,Any]:
    if expected_bytes is not None and len(data)!=expected_bytes:
        raise ValueError(f"Downloaded bytes {len(data)} differ from Commons size {expected_bytes}")
    reader=PdfReader(BytesIO(data),strict=True)
    pages=len(reader.pages)
    if pages!=expected_pages:raise ValueError(f"PDF contains {pages} pages, expected {expected_pages}")
    return {"mime_type":"application/pdf","bytes":len(data),"pages":pages,
            "size_matches_commons":None if expected_bytes is None else len(data)==expected_bytes,
            "sha256":hashlib.sha256(data).hexdigest(),"pdf_header":data[:8].decode("ascii","replace")}

def download_candidate(row:dict[str,Any],output_dir:Path)->dict[str,Any]:
    checked=get_file_info(
        row["commons_file_title"],
        manifest_rights_verified=row.get("rights_verified_from_file_page") is True,
        manifest_rights_status=str(row.get("rights_status",""))
    )
    info=checked["imageinfo"]
    data,download_url,download_method=fetch_candidate_pdf(row,info)
    expected_bytes=int(info["size"]) if download_method=="Wikimedia Commons original file" else None
    integrity=verify_pdf(data,int(row["page_count"]),expected_bytes)
    output_dir.mkdir(parents=True,exist_ok=True)
    slug=re.sub(r"[^A-Za-z0-9._-]+","-",row["candidate_id"]).strip("-")
    target=output_dir/(slug+".pdf")
    target.write_bytes(data)
    return {
      "status":"public_domain_scan_downloaded_and_integrity_verified",
      "candidate_id":row["candidate_id"],"domain":row["domain"],"title":row["title"],
      "commons_file_title":row["commons_file_title"],"original_file_url":info["url"],
      "downloaded_from_url":download_url,"download_method":download_method,
      "source_collection":row.get("source_collection") or row.get("manuscript_shelfmark"),
      "source_scope":row.get("source_scope"),"rights":checked["rights"],"integrity":integrity,
      "saved_path":str(target),"scan_bytes_downloaded":True,"transcription_created":False,
      "training_authorized":False,"dataset_imported":False,"model_weights_changed":False
    }

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--candidate-id",required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    p.add_argument("--summary",type=Path,required=True)
    a=p.parse_args()
    result=download_candidate(load_candidate(a.manifest,a.candidate_id),a.output_dir)
    a.summary.parent.mkdir(parents=True,exist_ok=True)
    a.summary.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("status","candidate_id","commons_file_title","integrity","training_authorized")},ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":raise SystemExit(main())
