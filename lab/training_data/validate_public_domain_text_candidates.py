#!/usr/bin/env python3
"""Validate exact Public Domain text candidates as a pending review queue only."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from typing import Any

REQUIRED={"candidate_id","domain","work","reference","edition","license","source_url","version_source_url","source_text","source_text_structure","reference_structure","source_text_sha256","source_language","source_segment_count","api_reference_verified","api_exact_version_found","api_license_matches","api_language_matches","source_text_returned_from_exact_api_version","human_review_status","training_rights_verified","training_authorized","dataset_imported","model_weights_changed"}

def read(path:Path)->list[dict[str,Any]]:
    rows=[];seen=set()
    for i,line in enumerate(path.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip():continue
        row=json.loads(line)
        if not isinstance(row,dict):raise ValueError(f"Line {i}: expected object")
        missing=REQUIRED-set(row)
        if missing:raise ValueError(f"Line {i}: missing {sorted(missing)}")
        cid=row["candidate_id"]
        if not isinstance(cid,str) or not cid or cid in seen:raise ValueError(f"Line {i}: missing/duplicate candidate_id")
        seen.add(cid)
        if row["license"]!="Public Domain":raise ValueError(f"Line {i}: only Public Domain rows belong here")
        if row["human_review_status"]!="pending_source_and_rights_review":raise ValueError(f"Line {i}: candidate must remain pending")
        for flag in ("api_reference_verified","api_exact_version_found","api_license_matches","api_language_matches","source_text_returned_from_exact_api_version"):
            if row[flag] is not True:raise ValueError(f"Line {i}: required API check {flag} is false")
        for flag in ("training_rights_verified","training_authorized","dataset_imported","model_weights_changed"):
            if row[flag] is not False:raise ValueError(f"Line {i}: no training/data/weight changes permitted in this stage")
        text=row["source_text"]
        if not isinstance(text,str) or not text.strip():raise ValueError(f"Line {i}: source text is empty")
        def flatten(node:Any)->list[str]:
            if isinstance(node,str):
                return [node] if node.strip() else []
            if isinstance(node,list):
                values=[]
                for child in node: values.extend(flatten(child))
                return values
            raise ValueError(f"Line {i}: unsupported text structure node")
        structure=row["source_text_structure"]
        if not isinstance(structure,(str,list)):raise ValueError(f"Line {i}: missing nested source text structure")
        if "\\n".join(flatten(structure))!=text:raise ValueError(f"Line {i}: nested structure differs from flattened source text")
        ref_structure=row["reference_structure"]
        if not isinstance(ref_structure,dict) or ref_structure.get("node_type")!="JaggedArrayNode":
            raise ValueError(f"Line {i}: missing verified JaggedArrayNode reference structure")
        if not isinstance(ref_structure.get("section_names"),list) or not isinstance(ref_structure.get("address_types"),list):
            raise ValueError(f"Line {i}: reference section/address structure must be arrays")
        digest=hashlib.sha256(text.encode("utf-8")).hexdigest()
        if digest!=row["source_text_sha256"]:raise ValueError(f"Line {i}: SHA-256 mismatch")
        if row["source_language"]!="he":raise ValueError(f"Line {i}: expected Hebrew source")
        if isinstance(row["source_segment_count"],bool) or row["source_segment_count"]<1:raise ValueError(f"Line {i}: invalid segment count")
        row["computed_source_text_sha256"]=digest
        rows.append(row)
    if not rows:raise ValueError("No Public Domain text candidates")
    return rows

def main()->int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    rows=read(a.input)
    report={"status":"public_domain_text_candidates_integrity_verified","candidate_count":len(rows),"candidate_ids":[r["candidate_id"] for r in rows],"all_source_hashes_verified":True,"all_candidates_pending":True,"training_authorized_count":0,"dataset_created":False,"model_weights_changed":False,"note":"Integrity and API metadata only. No legal sign-off, human source approval, dataset construction, or model training is performed."}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":raise SystemExit(main())
