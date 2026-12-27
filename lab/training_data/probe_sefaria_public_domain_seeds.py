#!/usr/bin/env python3
"""Probe exact Sefaria source versions and preserve PD text as pending review only."""
from __future__ import annotations
import argparse, hashlib, json, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path
from typing import Any, Callable

BASE = "https://www.sefaria.org"

def fetch_json(url: str, timeout: int = 30, opener: Callable[..., Any] = urllib.request.urlopen) -> dict[str, Any]:
    req=urllib.request.Request(url,headers={"Accept":"application/json","User-Agent":"GemachStation-PDSourceProbe/1.0"})
    with opener(req,timeout=timeout) as response:
        if getattr(response,"status",200)!=200:
            raise RuntimeError(f"HTTP {getattr(response,'status',None)} for {url}")
        obj=json.loads(response.read().decode("utf-8"))
    if not isinstance(obj,dict):
        raise ValueError("Sefaria API returned non-object JSON")
    return obj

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
        if not isinstance(cid,str) or not cid or cid in seen: raise ValueError(f"invalid/duplicate candidate_id at line {n}")
        seen.add(cid)
        if row.get("training_authorized") is not False or row.get("dataset_imported") is not False:
            raise ValueError(f"candidate must not be training-authorized at line {n}")
        rows.append(row)
    if not rows: raise ValueError("empty Sefaria probe manifest")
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
        "status":"pending_api_probe","reference_verified":False,
        "exact_version_found":False,"license_matches":False,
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
        result["license_returned"]=version.get("license")
        result["source_language_returned"]=version.get("language", version.get("languageFamilyName"))
        result["license_matches"]=str(version.get("license","")).casefold()==str(row["expected_license"]).casefold()
        source_url=str(version.get("versionSource",version.get("heversionSource","")) or "").strip()
        result["source_url_returned"]=source_url or None
        result["source_language_expected"]=row.get("expected_language","he")
        leaves=text_leaves(version.get("text"))
        result["text_segment_count"]=len(leaves)
        if leaves:
            joined="\n".join(leaves)
            digest=hashlib.sha256(joined.encode("utf-8")).hexdigest()
            result["source_text_sha256"]=digest
            result["source_text"]=joined
            result["source_text_characters"]=len(joined)
        if not result["license_matches"]:
            result["status"]="license_not_as_expected"
        elif not source_url:
            result["status"]="missing_version_source"
        elif not leaves:
            result["status"]="no_text_returned"
        elif row["expected_route"]=="public_domain":
            result["status"]="public_domain_text_candidate_pending_human_review"
            result["text_candidate_created"]=True
        else:
            result["status"]="open_license_alternative_not_public_domain"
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
    if not selected: raise ValueError(f"No seed probes declared for {domain}")
    results=[]
    for i,row in enumerate(selected):
        results.append(probe_one(row))
        if i+1<len(selected): sleeper(0.2)
    pd=[r for r in results if r.get("status")=="public_domain_text_candidate_pending_human_review"]
    alternatives=[r for r in results if r.get("status")=="open_license_alternative_not_public_domain"]
    return {
      "status":"sefaria_public_domain_probe_completed","domain":domain,
      "probe_count":len(results),"public_domain_pending_text_candidates":len(pd),
      "open_license_alternatives_not_public_domain":len(alternatives),
      "failed_or_unresolved":len(results)-len(pd)-len(alternatives),
      "results":results,"pending_public_domain_text_candidates":pd,
      "training_authorized_count":0,"dataset_created":False,
      "model_weights_changed":False,
      "note":"The API result confirms only the exact reference, version title, declared license string, version-source URL and fetched text. Candidates remain pending human/source audit. This is not a training permission and does not create a dataset."
    }

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--domain",required=True,choices=["tanakh","gemara_bavli","gemara_yerushalmi","shulchan_aruch","rambam"])
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    report=run(load_rows(a.input),a.domain)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:report[k] for k in ["domain","probe_count","public_domain_pending_text_candidates","open_license_alternatives_not_public_domain","failed_or_unresolved","training_authorized_count","dataset_created"]},ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
