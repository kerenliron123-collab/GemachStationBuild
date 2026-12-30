#!/usr/bin/env python3
"""Audit Wikimedia Commons licensing metadata for the Leiden Yerushalmi manuscript scan collection."""
from __future__ import annotations
import argparse, json, re, time, urllib.parse, urllib.request
from urllib.error import HTTPError, URLError
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

API="https://commons.wikimedia.org/w/api.php"
CATEGORY="Category:Leiden Jerusalem Talmud (Leiden University Libraries, Or. 4720)"
EXPECTED_MINIMUM_FILES=1341
USER_AGENT="GemachStation-LeidenYerushalmiPDScanAudit/1.0 (research source audit)"

class TextOnly(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.parts=[]; self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag.casefold()=="a":
            href=dict(attrs).get("href")
            if href:self.links.append(str(href))
    def handle_data(self,data):
        if data.strip(): self.parts.append(data.strip())

def plain(value: Any) -> str:
    if isinstance(value,dict): value=value.get("value","")
    parser=TextOnly()
    parser.feed(str(value or ""))
    return re.sub(r"\s+"," "," ".join(parser.parts+parser.links)).strip()

def fetch_json(params: dict[str,Any], timeout: int=60, retries: int=7) -> dict[str,Any]:
    url=API+"?"+urllib.parse.urlencode(params, doseq=True)
    last=None
    for attempt in range(retries):
        try:
            req=urllib.request.Request(url,headers={
                "User-Agent":USER_AGENT,
                "Accept":"application/json",
                "Api-User-Agent":USER_AGENT,
            })
            with urllib.request.urlopen(req,timeout=timeout) as response:
                data=json.loads(response.read().decode("utf-8"))
            if not isinstance(data,dict): raise ValueError("Commons API did not return an object")
            if data.get("error"): raise RuntimeError(f"Commons API error: {data['error']}")
            return data
        except HTTPError as exc:
            last=exc
            if attempt+1>=retries:
                break
            retry_after=exc.headers.get("Retry-After") if exc.headers else None
            try:
                delay=max(float(retry_after),2.0) if retry_after else min(60.0, 2.0**(attempt+1))
            except (TypeError,ValueError):
                delay=min(60.0, 2.0**(attempt+1))
            time.sleep(delay)
        except (URLError, TimeoutError, json.JSONDecodeError, RuntimeError) as exc:
            last=exc
            if attempt+1>=retries:
                break
            time.sleep(min(30.0, 1.5*(attempt+1)))
    raise RuntimeError(f"Commons API request failed after {retries} attempts: {type(last).__name__}: {last}")

def list_category_files(sleeper=time.sleep) -> list[dict[str,str]]:
    files=[]; continuation=None
    while True:
        params={"action":"query","format":"json","formatversion":2,"list":"categorymembers",
                "cmtitle":CATEGORY,"cmtype":"file","cmlimit":500}
        if continuation: params["cmcontinue"]=continuation
        data=fetch_json(params)
        for row in (data.get("query") or {}).get("categorymembers",[]):
            title=row.get("title")
            if isinstance(title,str) and title.startswith("File:"):
                files.append({"title":title,"pageid":str(row.get("pageid",""))})
        continuation=(data.get("continue") or {}).get("cmcontinue")
        if not continuation: break
        sleeper(0.15)
    unique={row["title"]:row for row in files}
    return [unique[key] for key in sorted(unique)]

def load_explicit_scan_file_rows(path: Path) -> list[dict[str,str]]:
    rows=[]
    seen=set()
    for line_no,raw in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
        if not raw.strip():
            continue
        source=json.loads(raw)
        source_id=str(source.get("candidate_id") or f"source-line-{line_no}")
        titles=[]
        if isinstance(source.get("commons_file_title"),str):
            titles.append(source["commons_file_title"])
        for sample in source.get("sample_file_checks",[]):
            title=sample.get("file_title") if isinstance(sample,dict) else None
            if isinstance(title,str):
                titles.append(title)
        for title in titles:
            if not title.startswith("File:"):
                raise ValueError(f"{source_id}: explicit Commons title must start with File:")
            if title not in seen:
                seen.add(title)
                rows.append({"title":title,"pageid":"","source_candidate_id":source_id})
    if not rows:
        raise ValueError("External scan manifest contains no explicit Commons file titles")
    return rows

def classify_extmetadata(meta: dict[str,Any]) -> dict[str,str]:
    short=plain(meta.get("LicenseShortName",""))
    license_url=plain(meta.get("LicenseUrl",""))
    terms=plain(meta.get("UsageTerms",""))
    description=plain(meta.get("ImageDescription",""))
    credit=plain(meta.get("Credit",""))
    copyright=plain(meta.get("Copyrighted",""))
    joined=" ".join((short,license_url,terms,description)).casefold()
    has_pd_label=("public domain" in short.casefold() or "public domain" in terms.casefold())
    has_pdm=("creativecommons.org/publicdomain/mark/1.0" in license_url.casefold()
             or "public domain mark 1.0" in joined)
    has_pd_scan=("pd-scan" in joined or "pd scan" in joined)
    is_noncommercial=("by-nc" in joined or "non-commercial" in joined or "noncommercial" in joined)
    copyright_false=(copyright.casefold() in {"false","no","0"})
    if is_noncommercial:
        status="excluded_noncommercial"
    elif has_pdm:
        # The exact CC Public Domain Mark 1.0 URI is an explicit rights statement.
        status="verified_public_domain_scan"
    elif has_pd_label and (has_pd_scan or copyright_false):
        # Commons may omit LicenseUrl; Public domain + Copyrighted=False is
        # an explicit corroborating metadata pair. NonCommercial was excluded above.
        status="verified_public_domain_scan"
    elif has_pd_label:
        status="public_domain_label_needs_license_detail_review"
    elif short or license_url or terms:
        status="not_verified_public_domain"
    else:
        status="rights_metadata_missing"
    return {
        "status":status,"license_short_name":short,"license_url":license_url,
        "usage_terms":terms,"copyrighted":copyright,"credit":credit,
    }

def get_image_metadata(file_rows: list[dict[str,str]], batch_size: int=50, sleeper=time.sleep) -> list[dict[str,Any]]:
    results=[]
    for start in range(0,len(file_rows),batch_size):
        batch=file_rows[start:start+batch_size]
        titles="|".join(x["title"] for x in batch)
        data=fetch_json({"action":"query","format":"json","formatversion":2,"prop":"imageinfo",
                         "titles":titles,"iiprop":"url|size|extmetadata"})
        pages=data.get("query",{}).get("pages",[])
        by_title={x.get("title"):x for x in pages if isinstance(x,dict)}
        for source in batch:
            page=by_title.get(source["title"])
            imageinfo=(page or {}).get("imageinfo") or []
            item=imageinfo[0] if imageinfo else {}
            ext=item.get("extmetadata") or {}
            classification=classify_extmetadata(ext)
            page_url="https://commons.wikimedia.org/wiki/"+urllib.parse.quote(source["title"].replace(" ","_"),safe=":_()")
            record={
                "file_title":source["title"],"page_url":page_url,
                "original_file_url":item.get("url"),
                "width":item.get("width"),"height":item.get("height"),
                "size_bytes":item.get("size"),
                "pageid":source.get("pageid"),
                "source_candidate_id":source.get("source_candidate_id"),
                "image_description":plain(ext.get("ImageDescription","")),
                "artist":plain(ext.get("Artist","")),
                "date_time_original":plain(ext.get("DateTimeOriginal","")),
                **classification,
            }
            if not imageinfo: record["status"]="missing_imageinfo"
            results.append(record)
        if start+batch_size<len(file_rows): sleeper(1.25)
    return results

def run_audit(external_manifest_path: Path, sleeper=time.sleep) -> dict[str,Any]:
    files=list_category_files(sleeper=sleeper)
    if len(files)<EXPECTED_MINIMUM_FILES:
        raise ValueError(f"Expected at least {EXPECTED_MINIMUM_FILES} Commons files, found {len(files)}")
    pages=get_image_metadata(files,sleeper=sleeper)
    counts=Counter(row["status"] for row in pages)
    # Inventory completion is independent of the number of files whose API metadata is conclusive.
    # Unknown or incomplete rights metadata remains explicitly pending in the report.
    explicit_files=load_explicit_scan_file_rows(external_manifest_path)
    explicit_pages=get_image_metadata(explicit_files,sleeper=sleeper)
    explicit_counts=Counter(row["status"] for row in explicit_pages)
    return {
        "status":"leiden_yerushalmi_commons_scan_inventory_completed",
        "category":CATEGORY,
        "category_url":"https://commons.wikimedia.org/wiki/Category:Leiden_Jerusalem_Talmud_(Leiden_University_Libraries,_Or._4720)",
        "internet_archive_item":"https://archive.org/details/Yerushalmi_Leiden_ms",
        "manuscript":"Leiden University Libraries Or. 4720 (Scaliger 3)",
        "scribe_date":"Copied in Rome in 1289",
        "commons_category_file_count":len(pages),
        "expected_minimum_file_count":EXPECTED_MINIMUM_FILES,
        "rights_status_counts":dict(sorted(counts.items())),
        "verified_public_domain_scan_count":counts["verified_public_domain_scan"],
        "public_domain_label_needs_review_count":counts["public_domain_label_needs_license_detail_review"],
        "excluded_noncommercial_count":counts["excluded_noncommercial"],
        "other_or_unresolved_count":sum(v for k,v in counts.items() if k not in {
            "verified_public_domain_scan","public_domain_label_needs_license_detail_review","excluded_noncommercial"
        }),
        "sample_verified_files":[x for x in pages if x["status"]=="verified_public_domain_scan"][:10],
        "files":pages,
        "explicit_external_scan_file_count":len(explicit_pages),
        "explicit_external_scan_rights_status_counts":dict(sorted(explicit_counts.items())),
        "explicit_external_verified_public_domain_scan_count":explicit_counts["verified_public_domain_scan"],
        "explicit_external_files":explicit_pages,
        "scan_bytes_downloaded":0,
        "transcriptions_created":0,
        "training_authorized_count":0,
        "dataset_created":False,
        "model_weights_changed":False,
        "note":(
            "This run inventories Commons file pages and validates the file-level PD-scan/Public Domain Mark metadata. "
            "It does not download scan bytes, transcribe the manuscript, verify every folio's text/coverage, or authorize "
            "training. Only files classified verified_public_domain_scan are Public Domain scan candidates; other "
            "files remain excluded or pending review."
        )
    }

def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--summary",type=Path,required=True)
    parser.add_argument("--external-manifest",type=Path,required=True)
    args=parser.parse_args()
    report=run_audit(args.external_manifest)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.summary.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    summary={k:v for k,v in report.items() if k not in {"files","explicit_external_files"}}
    args.summary.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:report[k] for k in (
        "status","commons_category_file_count","verified_public_domain_scan_count",
        "public_domain_label_needs_review_count","excluded_noncommercial_count",
        "other_or_unresolved_count","explicit_external_scan_file_count",
        "explicit_external_scan_rights_status_counts","explicit_external_verified_public_domain_scan_count",
        "scan_bytes_downloaded","transcriptions_created",
        "training_authorized_count","dataset_created","model_weights_changed"
    )},ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
