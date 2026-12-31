#!/usr/bin/env python3
"""Compare the manually reviewed Hebrew About-page label with Sefaria APIs; keep every mismatch blocked."""
from __future__ import annotations
import argparse, concurrent.futures, hashlib, json, time
from pathlib import Path
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

VERSION="Torat Emet 363"
TEXT_API="https://www.sefaria.org/api/v3/texts/"
VERSIONS_API="https://www.sefaria.org/api/texts/versions/"
RETRYABLE={429,500,502,503,504}

def flatten(node:Any)->list[str]:
    if isinstance(node,str): return [node] if node.strip() else []
    if isinstance(node,list):
        out=[]
        for item in node: out.extend(flatten(item))
        return out
    raise ValueError("Unsupported text structure from Sefaria.")

def get_json(url:str, opener:Callable[...,Any]=urlopen)->Any:
    request=Request(url,headers={"Accept":"application/json","User-Agent":"TorahEditorResearch/1.0"})
    for attempt in range(2):
        try:
            with opener(request,timeout=30) as response:
                if getattr(response,"status",200)!=200: raise RuntimeError("Non-200 Sefaria API response.")
                data=json.loads(response.read().decode("utf-8"))
            if not isinstance(data,(dict,list)): raise ValueError("Unexpected Sefaria JSON response.")
            return data
        except HTTPError as exc:
            if exc.code not in RETRYABLE or attempt: raise RuntimeError(f"Sefaria API HTTP {exc.code}") from exc
        except (URLError,TimeoutError,OSError) as exc:
            if attempt: raise RuntimeError(f"Sefaria API request failed: {exc}") from exc
        time.sleep(2)
    raise RuntimeError("Sefaria API request failed.")

def probe_candidate(spec:dict[str,Any], opener:Callable[...,Any]=urlopen)->dict[str,Any]:
    ref=spec["reference"]
    text_url=TEXT_API+quote(ref,safe="")+"?"+urlencode({
        "version":f"hebrew|{VERSION}","return_format":"text_only","fill_in_missing_segments":"0"
    })
    versions_url=VERSIONS_API+quote(spec["index_title"],safe="")
    payload=get_json(text_url,opener)
    returned=payload.get("ref") or payload.get("heRef")
    if returned!=ref: raise ValueError(f"Reference mismatch: {returned!r}")
    versions=payload.get("versions")
    if not isinstance(versions,list): raise ValueError("Texts v3 versions array missing")
    exact=[v for v in versions if isinstance(v,dict) and v.get("versionTitle")==VERSION]
    if len(exact)!=1: raise ValueError(f"Expected exactly one {VERSION!r} Texts v3 version; found {len(exact)}")
    v3=exact[0]
    if str(v3.get("language","")).casefold()!="he": raise ValueError("Version is not Hebrew")
    about_license=str(spec.get("about_page_license") or "").strip()
    about_layer=str(spec.get("about_page_license_layer") or "").strip()
    if not about_license or not about_layer:
        raise ValueError("Manually reviewed Hebrew About-page license and layer are required.")
    list_data=get_json(versions_url,opener)
    if not isinstance(list_data,list): raise ValueError("Versions API response is not a list")
    matches=[v for v in list_data if isinstance(v,dict) and v.get("versionTitle")==VERSION and v.get("language")=="he"]
    if len(matches)!=1: raise ValueError(f"Expected exactly one Hebrew {VERSION!r} Versions API row; found {len(matches)}")
    listed=matches[0]
    v3_license=str(v3.get("license") or "").strip()
    list_license=str(listed.get("license") or "").strip()
    if v3_license.casefold()!=list_license.casefold():
        raise ValueError(f"API license endpoints disagree: Texts v3={v3_license!r}; Versions API={list_license!r}")
    source=str(v3.get("versionSource") or v3.get("source") or "")
    listed_source=str(listed.get("versionSource") or "")
    if "toratemetfreeware.com" not in source.casefold() or "toratemetfreeware.com" not in listed_source.casefold():
        raise ValueError("Unexpected source URL for the selected version")
    text=flatten(v3.get("text"))
    if not text: raise ValueError("No Hebrew text returned")
    joined="\n".join(text)
    conflict=v3_license.casefold()!=about_license.casefold()
    return {
      "candidate_id":spec["candidate_id"],"domain":"rambam","work":spec["work"],
      "reference":ref,"edition":VERSION,"language":"he",
      "about_page_license":about_license,
      "about_page_license_layer":about_layer,
      "about_page_license_evidence_url":spec.get("about_url"),
      "about_page_license_review_method":"manual_review_of_exact_about_page_not_live_scraped",
      "about_page_translation_title":spec.get("about_page_translation_title"),
      "about_page_translation_license":spec.get("about_page_translation_license"),
      "translation_license_is_separate_from_source":spec.get("translation_license_is_separate_from_source") is True,
      "texts_v3_license":v3_license,
      "versions_api_license":list_license,"api_endpoints_agree":True,
      "license_metadata_conflict":conflict,
      "status":"blocked_license_metadata_conflict" if conflict else "pending_independent_rights_review",
      "about_url":spec["about_url"],"texts_v3_url":text_url,"versions_api_url":versions_url,
      "version_source":source,"returned_reference":returned,
      "exact_reference_verified":True,"exact_version_verified":True,
      "hebrew_version_verified":True,"source_verified":True,
      "source_text_sha256":hashlib.sha256(joined.encode("utf-8")).hexdigest(),
      "segment_count":len(text),"character_count":len(joined),
      "source_text_exported":False,"eligible_for_current_commercial_training_scope":False,
      "training_rights_verified":False,"training_authorized":False,
      "dataset_imported":False,"model_weights_changed":False
    }

def run_probe(specs:list[dict[str,Any]],opener:Callable[...,Any]=urlopen)->dict[str,Any]:
    results=[]; errors=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        future_map={pool.submit(probe_candidate,s,opener):s for s in specs}
        for future in concurrent.futures.as_completed(future_map):
            s=future_map[future]
            try: results.append(future.result())
            except Exception as exc: errors.append({"candidate_id":s["candidate_id"],"reference":s["reference"],"error":str(exc)})
    results.sort(key=lambda x:x["candidate_id"]); errors.sort(key=lambda x:x["candidate_id"])
    conflicts=sum(bool(x["license_metadata_conflict"]) for x in results)
    return {
      "schema_version":"rambam-sefaria-license-crosscheck-v2",
      "status":"completed_with_license_conflicts" if conflicts and not errors else "completed" if not errors else "blocked_api_or_metadata_mismatch",
      "target_version":VERSION,"requested_candidate_count":len(specs),
      "verified_candidate_count":len(results),"failed_candidate_count":len(errors),
      "license_metadata_conflict_count":conflicts,"commercial_training_eligible_count":0,
      "candidates":results,"errors":errors,"source_text_exported":False,
      "training_authorized_count":0,"dataset_created":False,"training_started":False,"model_weights_changed":False,
      "note_he":"תווית About היא ראיה שנבדקה ידנית ומוזנת מהקונפיגורציה; הסקריפט אינו סורק את דף ה-HTML. רישיון התרגום נשמר כשכבה נפרדת ואינו משמש כרישיון הטקסט העברי. אי-התאמה בין About לבין שני ה-API-ים נשארת חסם; לא נוצרת הרשאת אימון."
    }

def main()->int:
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--config",type=Path,required=True); p.add_argument("--output",type=Path,required=True)
    a=p.parse_args(); cfg=json.loads(a.config.read_text(encoding="utf-8")); specs=cfg.get("candidates")
    if not isinstance(specs,list) or not specs: raise SystemExit("Missing candidates")
    about_metadata=cfg.get("about_page_metadata") or {}
    if not isinstance(about_metadata,dict): raise SystemExit("about_page_metadata must be an object")
    specs=[{**about_metadata,**item} for item in specs]
    report=run_probe(specs); a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:report[k] for k in ("status","requested_candidate_count","verified_candidate_count","failed_candidate_count","license_metadata_conflict_count","commercial_training_eligible_count","training_authorized_count","dataset_created")},ensure_ascii=False,indent=2))
    return 2 if report["failed_candidate_count"] else 0
if __name__=="__main__": raise SystemExit(main())
