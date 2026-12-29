#!/usr/bin/env python3
"""Fail-closed validation for separate private blind-evaluation source permissions."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from typing import Any
from validate_runtime_memory_permissions import parse_runtime_js, read_jsonl

ROOT=Path(__file__).resolve().parents[2]
DEFAULT_PERMISSIONS=ROOT/"lab/sentence_learning/blind_evaluation_source_permissions.json"
DEFAULT_APPROVALS=ROOT/"lab/sentence_learning/human_approvals.jsonl"
DEFAULT_SOURCE_REGISTRY=ROOT/"lab/sentence_learning/approved_runtime_source_memory_data.js"
DEFAULT_EXCLUSIONS=ROOT/"lab/sentence_learning/blind_evaluation_source_exclusions.json"
SCOPE="private_blind_evaluation_only"
APPROVER="user_explicit_blind_evaluation_approval"
CHECKS=("reference_checked","edition_checked","source_text_checked","license_checked","attribution_checked")
LOCKED_FALSE=("runtime_retrieval_allowed","sft_eligible","lora_eligible","model_rewrite_allowed","model_weights_update_allowed")
REQUIRED=("evaluation_permission_id","blind_evaluation_approval_id","source_approval_id","source_id","source_text_sha256","domain","work","reference","version_title","license","source_url","attribution_url","rights_status","rights_basis","rights_evidence_urls","source_checks","permission_status","approved_by","approved_at","approval_evidence","usage_scope","blind_evaluation_allowed","private_blind_holdout_eligible","public_test_overlap",*LOCKED_FALSE)
LICENSES={"public domain","cc-by","cc-by-sa"}

def read_permission_document(path: Path)->dict[str,Any]:
    if not path.is_file(): raise ValueError(f"Blind-evaluation permission document is missing: {path}")
    try: value=json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc: raise ValueError("Blind-evaluation permission document is invalid JSON.") from exc
    if not isinstance(value,dict) or value.get("schema_version")!=1: raise ValueError("Permission document must use schema_version=1.")
    rows=value.get("permissions")
    if not isinstance(rows,list) or any(not isinstance(r,dict) for r in rows): raise ValueError("Permissions must be an array of objects.")
    return value

def require_https(value:Any,label:str)->None:
    if not isinstance(value,str) or not value.startswith("https://"): raise ValueError(f"{label} must be an HTTPS URL.")


def read_exclusion_document(path: Path = DEFAULT_EXCLUSIONS) -> dict[str, set[str]]:
    if not path.is_file():
        raise ValueError(f"Blind-evaluation exclusion manifest is missing: {path}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError("Blind-evaluation exclusion manifest is invalid JSON.") from exc
    if not isinstance(value, dict) or value.get("schema_version") != 1:
        raise ValueError("Blind-evaluation exclusion manifest must use schema_version=1.")
    rows = value.get("exclusions")
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("Blind-evaluation exclusions must be an array of objects.")
    source_approval_ids: set[str] = set()
    source_ids: set[str] = set()
    for index, row in enumerate(rows, 1):
        approval_id = str(row.get("source_approval_id", "")).strip()
        source_id = str(row.get("source_id", "")).strip()
        if not approval_id or not source_id or row.get("holdout_eligible") is not False:
            raise ValueError(f"Exclusion {index} is incomplete or not explicitly excluded.")
        source_approval_ids.add(approval_id)
        source_ids.add(source_id)
    return {"source_approval_ids": source_approval_ids, "source_ids": source_ids}

def validate_blind_evaluation_permissions(permissions_path:Path=DEFAULT_PERMISSIONS,approvals_path:Path=DEFAULT_APPROVALS,source_registry_path:Path=DEFAULT_SOURCE_REGISTRY,exclusions_path:Path=DEFAULT_EXCLUSIONS)->dict[str,Any]:
    permissions=read_permission_document(permissions_path)["permissions"]
    exclusions=read_exclusion_document(exclusions_path)
    approvals=read_jsonl(approvals_path,"Human source approvals")
    approval_by_id={str(r.get("approval_id","")):r for r in approvals}
    if len(approval_by_id)!=len(approvals): raise ValueError("Human approvals contain duplicate approval IDs.")
    if not source_registry_path.is_file(): raise ValueError(f"Source registry is missing: {source_registry_path}")
    sources=parse_runtime_js(source_registry_path.read_text(encoding="utf-8"))
    source_by_id={str(r.get("approval_id","")):r for r in sources}
    if len(source_by_id)!=len(sources): raise ValueError("Source registry contains duplicate approval IDs.")
    seen_ids=set(); seen_approval_ids=set(); seen_sources=set()
    for index,row in enumerate(permissions,1):
        missing=[name for name in REQUIRED if name not in row or row[name] in (None,"")]
        if missing: raise ValueError(f"Permission {index} is incomplete: {', '.join(missing)}.")
        pid=str(row["evaluation_permission_id"]); blind_approval=str(row["blind_evaluation_approval_id"]); source_approval=str(row["source_approval_id"])
        if pid in seen_ids or blind_approval in seen_approval_ids or source_approval in seen_sources: raise ValueError("Duplicate blind-evaluation permission or source approval.")
        seen_ids.add(pid);seen_approval_ids.add(blind_approval);seen_sources.add(source_approval)
        if source_approval in exclusions["source_approval_ids"] or str(row["source_id"]) in exclusions["source_ids"]:
            raise ValueError(f"{pid} is excluded because this source was used in a previous blind evaluation.")
        if blind_approval==source_approval: raise ValueError("Blind evaluation requires an independent approval ID.")
        if row["permission_status"]!="approved": raise ValueError(f"{pid} is not approved.")
        if row["approved_by"]!=APPROVER: raise ValueError(f"{pid} lacks explicit user approval for blind evaluation.")
        if row["usage_scope"]!=SCOPE: raise ValueError(f"{pid} has the wrong scope.")
        if row["blind_evaluation_allowed"] is not True or row["private_blind_holdout_eligible"] is not True: raise ValueError(f"{pid} does not authorize private blind evaluation.")
        if row["public_test_overlap"] is not False: raise ValueError(f"{pid} overlaps a public test.")
        if any(row[name] is not False for name in LOCKED_FALSE): raise ValueError(f"{pid} improperly enables retrieval, training, rewriting or weight updates.")
        if str(row["license"]).strip().lower() not in LICENSES: raise ValueError(f"{pid} has an unsupported license.")
        if row["rights_status"]!="verified" or not str(row["rights_basis"]).strip(): raise ValueError(f"{pid} lacks verified rights basis.")
        evidence=row["rights_evidence_urls"]
        if not isinstance(evidence,list) or not evidence: raise ValueError(f"{pid} has no rights evidence.")
        for url in evidence: require_https(url,"Rights evidence URL")
        require_https(row["source_url"],"Source URL");require_https(row["attribution_url"],"Attribution URL")
        if row["source_url"] not in evidence or row["attribution_url"] not in evidence: raise ValueError(f"{pid} must cite source and attribution URLs.")
        if not isinstance(row["source_checks"],dict) or any(row["source_checks"].get(k) is not True for k in CHECKS): raise ValueError(f"{pid} has incomplete source checks.")
        approval=approval_by_id.get(source_approval); source=source_by_id.get(source_approval)
        if approval is None or source is None: raise ValueError(f"{pid} does not match a verified source approval and registry record.")
        exact_text=approval.get("source_text")
        if not isinstance(exact_text,str) or not exact_text: raise ValueError(f"{source_approval} has no exact source text.")
        digest=hashlib.sha256(exact_text.encode("utf-8")).hexdigest()
        if row["source_text_sha256"]!=digest or source.get("source_text_sha256")!=digest: raise ValueError(f"{pid} source SHA-256 mismatch.")
        for field in ("source_id","domain","work","reference","version_title","license","source_url","attribution_url"):
            if row[field]!=source.get(field): raise ValueError(f"{pid} does not match source registry field {field}.")
        if approval.get("source_id")!=row["source_id"]: raise ValueError(f"{pid} source_id mismatch.")
        if approval.get("work") and approval["work"]!=row["work"]: raise ValueError(f"{pid} work mismatch.")
        if approval.get("reference") and approval["reference"]!=row["reference"]: raise ValueError(f"{pid} reference mismatch.")
        if source.get("public_test_overlap") is True: raise ValueError(f"{pid} is based on public-test-overlap source.")
        registry_checks=source.get("source_checks",{})
        if any(registry_checks.get(k) is not True for k in CHECKS) or row["source_checks"]!=registry_checks: raise ValueError(f"{pid} source checks do not match registry.")
        if not str(row["approved_at"]).strip() or not str(row["approval_evidence"]).strip(): raise ValueError(f"{pid} lacks approval evidence.")
    return {"status":"validated","schema_version":1,"approved_blind_evaluation_sources":len(permissions),"packet_generation_authorized_sources":len(permissions),"source_registry_records":len(sources),"excluded_prior_blind_review_sources":len(exclusions["source_ids"]),"pending_requests_are_not_permissions":True,"note":"An empty registry is valid but authorizes no source; packet creation must fail closed."}

def validate_report_source_permission(report:dict[str,Any],source:dict[str,Any],source_text:str,permissions:dict[str,dict[str,Any]]|None,exclusions_path:Path=DEFAULT_EXCLUSIONS)->dict[str,Any]:
    approval_id=str(report.get("approval_id","")).strip()
    if not approval_id: raise ValueError("Blind-evaluation report is missing source approval ID.")
    if not isinstance(permissions,dict): raise ValueError("A separate blind-evaluation permission registry is required.")
    permission=permissions.get(approval_id)
    if not isinstance(permission,dict): raise ValueError(f"No separate private blind-evaluation permission exists for {approval_id}.")
    if permission.get("source_approval_id")!=approval_id: raise ValueError("Permission refers to a different source approval.")
    exclusions=read_exclusion_document(exclusions_path)
    if approval_id in exclusions["source_approval_ids"] or str(permission.get("source_id","")) in exclusions["source_ids"]:
        raise ValueError("Source was used in a previous blind evaluation and is excluded from a new holdout.")
    digest=hashlib.sha256(source_text.encode("utf-8")).hexdigest()
    if permission.get("source_text_sha256")!=digest: raise ValueError("Permission SHA-256 does not match exact report source text.")
    if not permission.get("source_id"): raise ValueError("Permission lacks source_id.")
    if source.get("work")!=permission.get("work") or source.get("reference")!=permission.get("reference"): raise ValueError("Permission source reference does not match experiment report.")
    if permission.get("permission_status")!="approved" or permission.get("approved_by")!=APPROVER or permission.get("usage_scope")!=SCOPE: raise ValueError("Permission lacks separate explicit approval or correct scope.")
    if permission.get("blind_evaluation_allowed") is not True or permission.get("private_blind_holdout_eligible") is not True: raise ValueError("Permission does not authorize private blind review.")
    if permission.get("public_test_overlap") is not False: raise ValueError("Public-test-overlap source cannot enter blind packet.")
    if any(permission.get(k) is not False for k in LOCKED_FALSE): raise ValueError("Evaluation permission cannot authorize retrieval, training, rewriting or weight updates.")
    if permission.get("rights_status")!="verified" or not permission.get("evaluation_permission_id"): raise ValueError("Permission lacks verified rights or independent permission ID.")
    return permission

def main(argv:list[str]|None=None)->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--permissions",type=Path,default=DEFAULT_PERMISSIONS)
    parser.add_argument("--approvals",type=Path,default=DEFAULT_APPROVALS)
    parser.add_argument("--source-registry",type=Path,default=DEFAULT_SOURCE_REGISTRY)
    parser.add_argument("--exclusions",type=Path,default=DEFAULT_EXCLUSIONS)
    args=parser.parse_args(argv)
    try: result=validate_blind_evaluation_permissions(args.permissions,args.approvals,args.source_registry,args.exclusions)
    except Exception as exc:
        print(json.dumps({"status":"failed","error":f"{type(exc).__name__}: {exc}"},ensure_ascii=False,indent=2));return 2
    print(json.dumps(result,ensure_ascii=False,indent=2));return 0
if __name__=="__main__": raise SystemExit(main())
