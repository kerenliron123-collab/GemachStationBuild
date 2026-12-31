#!/usr/bin/env python3
"""Fail-closed validation for Tanach.us prompt/completion Train/Validation-only candidates.

This is a preflight for two public splits only, not a trainer. It never reads test/blind content.
"""
from __future__ import annotations
import argparse,gzip,hashlib,json,xml.etree.ElementTree as ET
from collections import Counter,defaultdict
from pathlib import Path
from typing import Any

ARCHIVE_SHA="423469bdcc4bfe36cee5e0a6e6c0d5c47d6cbbcc6c0"  # replaced below by exact value
ARCHIVE_SHA="423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e"
ATTRIBUTION="Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), Tanach.us Inc., West Redding, CT, USA, Oct 2026."
EN_PREFIX="Return the exact original XML verse fragment for reference: "
HE_PREFIX="החזר את מקטע ה-XML המקורי והמדויק של הפסוק עבור מראה המקום: "

def digest(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def digest_text(s:str)->str:return digest(s.encode("utf-8"))
def read_rows(path:Path)->list[dict[str,Any]]:
    rows=[]
    with path.open(encoding="utf-8") as f:
        for n,line in enumerate(f,1):
            if not line.strip():continue
            try:r=json.loads(line)
            except json.JSONDecodeError as e:raise ValueError(f"{path.name}:{n}: invalid JSON") from e
            if not isinstance(r,dict):raise ValueError(f"{path.name}:{n}: row must be object")
            rows.append(r)
    if not rows:raise ValueError(f"{path.name}: empty")
    return rows

def validate_bundle(root:Path)->dict[str,Any]:
    root=root.resolve()
    required=[root/"train.jsonl",root/"validation.jsonl",root/"manifest.json",root/"ATTRIBUTION.txt",root/"provenance"/"train_validation_provenance.jsonl.gz"]
    missing=[str(p.relative_to(root)) for p in required if not p.is_file()]
    if missing:raise ValueError("Missing required candidate files: "+", ".join(missing))
    forbidden=("test.jsonl","blind.jsonl","answer_key.json","answers.json")
    if any((root/x).exists() for x in forbidden):raise ValueError("Candidate directory contains forbidden test/blind/answer content")
    m=json.loads((root/"manifest.json").read_text(encoding="utf-8"))
    expected={"schema_version":"tanach-us-uxlc-sft-train-validation-candidate-v1",
      "model_target":"dicta-il/DictaLM-3.0-1.7B-Instruct","dataset_mode":"tanakh_only_publisher_authorized",
      "source_archive_sha256":ARCHIVE_SHA,"source_book_xml_files":39,
      "publisher_training_permission_verified":True,"publisher_sft_permission":True,
      "dataset_preparation_authorized_by_user":True,"test_split_reserved_for_final_blind_evaluation":True,
      "test_split_emitted":False,"test_split_present":False,"blind_test_text_opened":False,
      "project_training_run_authorized":False,"blind_quality_gate_passed":False,
      "training_started":False,"model_weights_changed":False,"trainer_preflight_compatible":False}
    for k,v in expected.items():
        if m.get(k)!=v:raise ValueError(f"Manifest gate mismatch: {k}")
    if m.get("required_attribution")!=ATTRIBUTION:raise ValueError("Manifest attribution mismatch")
    if ATTRIBUTION not in (root/"ATTRIBUTION.txt").read_text(encoding="utf-8"):raise ValueError("ATTRIBUTION.txt missing required text")
    counts=m.get("split_examples") or {}; source_groups=m.get("source_groups_by_split") or {}
    if set(counts)!={"train","validation"} or set(source_groups)!={"train","validation"}:raise ValueError("Manifest must describe exactly Train and Validation")
    group_sets={}
    for split in ("train","validation"):
        entries=source_groups[split]
        if not isinstance(entries,list) or not entries:raise ValueError(f"Missing {split} source groups")
        hashes=[]
        for e in entries:
            h=e.get("source_group_sha256") if isinstance(e,dict) else None
            if not isinstance(h,str) or len(h)!=64 or e.get("domain")!="tanakh":raise ValueError(f"Invalid {split} source-group entry")
            hashes.append(h)
        if len(hashes)!=len(set(hashes)) or len(hashes)!=m.get("split_source_groups",{}).get(split):raise ValueError(f"Invalid {split} group count")
        group_sets[split]=set(hashes)
    if group_sets["train"] & group_sets["validation"]:raise ValueError("Train/Validation group leakage")
    data={}; row_index=Counter(); row_counts={}
    for split in ("train","validation"):
        p=root/f"{split}.jsonl"
        if digest(p.read_bytes())!=(m.get("dataset_file_sha256") or {}).get(f"{split}.jsonl"):raise ValueError(f"{split} file SHA-256 mismatch")
        rows=read_rows(p)
        if len(rows)!=counts.get(split):raise ValueError(f"{split} record count mismatch")
        fp=digest(json.dumps(rows,ensure_ascii=False,sort_keys=True).encode())
        if fp!=(m.get("dataset_fingerprints") or {}).get(split):raise ValueError(f"{split} fingerprint mismatch")
        for n,row in enumerate(rows,1):
            prompt=row.get("prompt");completion=row.get("completion")
            if not isinstance(prompt,list) or [x.get("role") for x in prompt]!=["system","user"]:raise ValueError(f"{split}:{n}: invalid prompt role sequence")
            if not isinstance(completion,list) or len(completion)!=1 or completion[0].get("role")!="assistant":raise ValueError(f"{split}:{n}: invalid completion role")
            if any(not isinstance(x.get("content"),str) or not x["content"].strip() for x in [*prompt,*completion]):raise ValueError(f"{split}:{n}: empty message content")
            user=prompt[1]["content"]
            if user.startswith(EN_PREFIX):lang="en";ref=user[len(EN_PREFIX):-1]
            elif user.startswith(HE_PREFIX):lang="he";ref=user[len(HE_PREFIX):-1]
            else:raise ValueError(f"{split}:{n}: unapproved prompt template")
            if not ref or not user.endswith("."):raise ValueError(f"{split}:{n}: malformed reference prompt")
            target=completion[0]["content"]
            try:ET.fromstring(target)
            except ET.ParseError as e:raise ValueError(f"{split}:{n}: invalid XML target") from e
            row_index[(lang,ref,digest_text(target),split)]+=1
        row_counts[split]=len(rows);data[split]=rows
    prov_path=root/"provenance"/"train_validation_provenance.jsonl.gz"
    declared=(m.get("dataset_file_sha256") or {}).get("provenance/train_validation_provenance.jsonl.gz")
    if not declared or digest(prov_path.read_bytes())!=declared:raise ValueError("Provenance gzip SHA-256 mismatch")
    prov=Counter();source_pairs=defaultdict(dict);prov_count=0
    with gzip.open(prov_path,"rt",encoding="utf-8") as f:
        for n,line in enumerate(f,1):
            if not line.strip():continue
            r=json.loads(line);prov_count+=1
            if r.get("source_archive_sha256")!=ARCHIVE_SHA or r.get("publisher_training_permission") is not True or r.get("user_dataset_preparation_authorized") is not True or r.get("training_execution_authorized") is not False:
                raise ValueError(f"Provenance line {n}: permission/source mismatch")
            if r.get("source_attribution")!=ATTRIBUTION:raise ValueError(f"Provenance line {n}: attribution mismatch")
            lang=r.get("language");split=r.get("split");source_id=r.get("source_id")
            ref=r.get("reference_en") if lang=="en" else r.get("reference_he") if lang=="he" else None
            target=r.get("verse_xml_sha256")
            if lang not in ("en","he") or split not in ("train","validation") or not isinstance(source_id,str) or not isinstance(target,str):
                raise ValueError(f"Provenance line {n}: invalid source record")
            prov[(lang,ref,target,split)]+=1;source_pairs[source_id][lang]=target
    if prov!=row_index:raise ValueError(f"Prompt/provenance mismatch: candidate={sum(row_index.values())}, provenance={sum(prov.values())}")
    pair_fail=[sid for sid,v in source_pairs.items() if set(v)!={"en","he"} or len(set(v.values()))!=1]
    if pair_fail:raise ValueError(f"Bilingual source pair failures: {len(pair_fail)}")
    if sum(row_counts.values())!=m.get("total_examples"):raise ValueError("Total example count mismatch")
    return {"status":"PASS_TRAIN_VALIDATION_PREFLIGHT_ONLY","train_examples":row_counts["train"],
      "validation_examples":row_counts["validation"],"total_examples":sum(row_counts.values()),
      "provenance_records_verified":prov_count,"unique_source_verses":len(source_pairs),
      "bilingual_pair_failures":0,"train_validation_group_overlap":0,
      "blind_test_text_opened":False,"test_split_read":False,"full_trainer_compatible":False,
      "training_authorized":False,"training_started":False,"model_weights_changed":False,
      "blocker":"Private evaluation/test data and a positive 20-source blind quality gate are still required before full trainer preflight."}

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--dataset-dir",type=Path,required=True);ap.add_argument("--report",type=Path,default=None);a=ap.parse_args()
    try:r=validate_bundle(a.dataset_dir)
    except Exception as e:r={"status":"FAIL","error":f"{type(e).__name__}: {e}","blind_test_text_opened":False,"training_started":False,"model_weights_changed":False}
    if a.report:a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(r,ensure_ascii=False,indent=2))
    if r["status"]!="PASS_TRAIN_VALIDATION_PREFLIGHT_ONLY":raise SystemExit(1)
if __name__=="__main__":main()
