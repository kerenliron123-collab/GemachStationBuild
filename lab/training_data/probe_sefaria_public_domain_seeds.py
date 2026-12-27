#!/usr/bin/env python3
"""Probe exact Sefaria versions; separate PD, open licenses and noncommercial exclusions."""
from __future__ import annotations
import argparse, hashlib, json, time, urllib.parse, urllib.request
from pathlib import Path
from typing import Any, Callable

BASE = "https://www.sefaria.org"
DOMAINS = {"tanakh","gemara_bavli","gemara_yerushalmi","shulchan_aruch","rambam"}
ROUTES = {"public_domain","open_license_alternative","excluded_noncommercial"}
OPEN_LICENSES = {"cc-by","cc-by-sa","cc0"}
NONCOMMERCIAL_LICENSES = {"cc-by-nc","cc-by-nc-sa","cc-by-nc-nd","cc-by-nd"}
PUBLIC_DOMAIN_LICENSES = {"public domain","public_domain"}

def fetch_json(url: str, timeout: int = 30, opener: Callable[..., Any] = urllib.request.urlopen) -> dict[str, Any]:
    req=urllib.request.Request(url,headers={"Accept":"application/json","User-Agent":"GemachStation-PDSourceProbe/1.1"})
    with opener(req,timeout=timeout) as response:
        if getattr(response,"status",200)!=200:
            raise RuntimeError(f"HTTP {getattr(response,'status',None)} for {url}")
        obj=json.loads(response.read().decode("utf-8"))
    if not isinstance(obj,dict):
        raise ValueError("Sefaria API returned non-object JSON")
    return obj

def norm_license(value: Any)->str:
    return str(value or "").strip().casefold().replace("_","-")

def norm_language(value: Any)->str:
    v=str(value or "").strip().casefold()
    if v in {"he","hebrew","עברית"} or v.startswith("hebrew "):
        return "he"
    if v in {"en","english"} or v.startswith("english "):
        return "en"
    return v

def text_leaves(value: Any) -> list[str]:
    out=[]
    def walk(node:Any):
        if isinstance(node,str):
            if node.strip(): out.append(node)
        elif isinstance(node,list):
            for child in node: walk(child)
    walk(value)
    return out

def load_rows(path:Path)->list[dict[str,Any]]:
    rows=[]; seen=set()
    for n,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip(): continue
        row=json.loads(line)
        cid=row.get("candidate_id")
        if not isinstance(cid,str) or not cid or cid in seen:
            raise ValueError(f"invalid/duplicate candidate_id at line {n}")
        seen.add(cid)
        if row.get("domain") not in DOMAINS:
            raise ValueError(f"unsupported domain at line {n}")
        if row.get("expected_route") not in ROUTES:
            raise ValueError(f"unsupported expected_route at line {n}")
        route=row["expected_route"]
        license_name=norm_license(row.get("expected_license"))
        if route=="public_domain" and license_name not in PUBLIC_DOMAIN_LICENSES:
            raise ValueError(f"public_domain route must expect Public Domain at line {n}")
        if route=="open_license_alternative" and license_name not in OPEN_LICENSES:
            raise ValueError(f"open-license route requires CC-BY/CC-BY-SA/CC0 at line {n}")
        if route=="excluded_noncommercial" and license_name not in NONCOMMERCIAL_LICENSES:
            raise ValueError(f"noncommercial route requires a noncommercial license at line {n}")
        if row.get("training_authorized") is not False or row.get("dataset_imported") is not False:
            raise ValueError(f"candidate must not be training-authorized at line {n}")
        if not str(row.get("reference_candidate","")).strip() or not str(row.get("version_title_requested","")).strip():
            raise ValueError(f"missing reference or exact version at line {n}")
        rows.append(row)
    if not rows:
        raise ValueError("empty Sefaria probe manifest")
    return rows

def api_urls(ref:str,version:str)->tuple[str,str]:
    ref_url=f"{BASE}/api/ref/{urllib.parse.quote(ref,safe='')}"
    query=urllib.parse.urlencode({"version":f"hebrew|{version}","return_format":"text_only","fill_in_missing_segments":"0"})
    text_url=f"{BASE}/api/v3/texts/{urllib.parse.quote(ref,safe='')}?{query}"
    return ref_url,text_url

def probe_one(row:dict[str,Any],fetcher:Callable[...,dict[str,Any]]=fetch_json,timeout:int=30)->dict[str,Any]:
    result={
        "candidate_id":row["candidate_id"],"domain":row["domain"],
        "reference_candidate":row["reference_candidate"],
        "version_title_requested":row["version_title_requested"],
        "expected_license":row["expected_license"],"expected_route":row["expected_route"],
        "source_group_id":row.get("source_group_id"),
        "public_listing_license_evidence":row.get("public_listing_license_evidence"),
        "status":"pending_api_probe","reference_verified":False,
        "exact_version_found":False,"license_matches":False,"language_matches":False,
        "source_url_returned":None,"text_segment_count":0,
        "source_text_sha256":None,"source_text":None,
        "training_authorized":False,"dataset_imported":False,
        "notes_he":row.get("note_he","")
    }
    ref_url,text_url=api_urls(row["reference_candidate"],row["version_title_requested"])
    try:
        ref=fetcher(ref_url,timeout=timeout)
        result["reference_verified"]=ref.get("is_ref") is True and bool(ref.get("normalized"))
        result["normalized_reference"]=ref.get("normalized")
        result["node_type"]=ref.get("node_type")
        result["reference_depth"]=ref.get("depth")
        result["reference_section_names"]=ref.get("section_names") or ref.get("sectionNames") or []
        result["reference_address_types"]=ref.get("address_types") or ref.get("addressTypes") or []
        if not result["reference_verified"] or ref.get("node_type")!="JaggedArrayNode":
            result["status"]="reference_failed"
            result["failure"]="Sefaria Ref API did not confirm a text reference"
            return result
        data=fetcher(text_url,timeout=timeout)
        versions=data.get("versions") if isinstance(data.get("versions"),list) else []
        matches=[v for v in versions if isinstance(v,dict) and str(v.get("versionTitle","")).strip()==row["version_title_requested"]]
        if len(matches)!=1:
            result["status"]="exact_version_missing_or_ambiguous"
            result["failure"]=f"Expected one exact version; found {len(matches)}"
            return result
        version=matches[0]
        result["exact_version_found"]=True
        returned_license=str(version.get("license","")).strip()
        result["license_returned"]=returned_license
        expected_license=str(row["expected_license"]).strip()
        result["license_matches"]=norm_license(returned_license)==norm_license(expected_license)
        returned_language=norm_language(version.get("language",version.get("languageFamilyName")))
        expected_language=norm_language(row.get("expected_language","he"))
        result["source_language_returned"]=returned_language or None
        result["source_language_expected"]=expected_language
        result["language_matches"]=bool(returned_language and returned_language==expected_language)
        source_url=str(version.get("versionSource",version.get("heversionSource","")) or "").strip()
        result["source_url_returned"]=source_url or None
        source_text_structure=version.get("text")
        if isinstance(source_text_structure,(str,list)):
            result["source_text_structure"]=source_text_structure
        leaves=text_leaves(source_text_structure)
        result["text_segment_count"]=len(leaves)
        if leaves:
            joined="\n".join(leaves)
            result["source_text_sha256"]=hashlib.sha256(joined.encode("utf-8")).hexdigest()
            result["source_text"]=joined
            result["source_text_characters"]=len(joined)
        page_license=str(row.get("public_listing_license_evidence","") or "").strip()
        page_api_conflict=bool(
            page_license and norm_license(page_license)!=norm_license(returned_license)
        )
        if page_api_conflict:
            result["status"]="license_metadata_conflict_pending_manual_review"
            result["license_conflict"]={
                "version_page_listing":page_license,
                "texts_api_returned":returned_license
            }
        elif not result["license_matches"]:
            result["status"]="license_not_as_expected"
        elif not result["language_matches"]:
            result["status"]="source_language_mismatch"
        elif not source_url:
            result["status"]="missing_version_source"
        elif not leaves:
            result["status"]="no_text_returned"
        elif row["expected_route"]=="public_domain":
            result["status"]="public_domain_text_candidate_pending_human_review"
            result["text_candidate_created"]=True
        elif row["expected_route"]=="open_license_alternative":
            result["status"]="open_license_alternative_not_public_domain"
            result["text_candidate_created"]=False
        else:
            result["status"]="excluded_noncommercial_not_for_training"
            result["text_candidate_created"]=False
        result["source_text_matches_exact_version_api"]=bool(leaves)
        result["training_authorized"]=False
        result["dataset_imported"]=False
    except Exception as exc:
        result["status"]="api_probe_error"
        result["failure"]=f"{type(exc).__name__}: {exc}"
    return result

def run(rows:list[dict[str,Any]],domain:str,sleeper:Callable[[float],None]=time.sleep)->dict[str,Any]:
    selected=[r for r in rows if r.get("domain")==domain]
    if not selected:
        raise ValueError(f"No seed probes declared for {domain}")
    results=[]
    for i,row in enumerate(selected):
        results.append(probe_one(row))
        if i+1<len(selected): sleeper(0.2)
    pd=[r for r in results if r.get("status")=="public_domain_text_candidate_pending_human_review"]
    alternatives=[r for r in results if r.get("status")=="open_license_alternative_not_public_domain"]
    excluded=[r for r in results if r.get("status")=="excluded_noncommercial_not_for_training"]
    conflicts=[r for r in results if r.get("status")=="license_metadata_conflict_pending_manual_review"]
    return {
      "status":"sefaria_public_domain_probe_completed","domain":domain,
      "probe_count":len(results),"public_domain_pending_text_candidates":len(pd),
      "open_license_alternatives_not_public_domain":len(alternatives),
      "excluded_noncommercial":len(excluded),
      "license_metadata_conflicts":len(conflicts),
      "failed_or_unresolved":len(results)-len(pd)-len(alternatives)-len(excluded)-len(conflicts),
      "results":results,"pending_public_domain_text_candidates":pd,
      "license_conflicts_pending_manual_review":conflicts,
      "training_authorized_count":0,"dataset_created":False,
      "model_weights_changed":False,
      "note":"Exact reference, version title, API license, Hebrew language, version source URL and fetched text are checked. Conflicting page/API licenses are quarantined. Candidates remain pending human/source review; no training permission or dataset is created."
    }

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--domain",required=True,choices=sorted(DOMAINS))
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    report=run(load_rows(a.input),a.domain)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:report[k] for k in ["domain","probe_count","public_domain_pending_text_candidates","open_license_alternatives_not_public_domain","excluded_noncommercial","license_metadata_conflicts","failed_or_unresolved","training_authorized_count","dataset_created"]},ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
