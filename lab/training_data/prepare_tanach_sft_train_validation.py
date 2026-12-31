#!/usr/bin/env python3
"""Convert the verified Tanach.us Train/Validation corpus into DictaLM prompt/completion SFT.

Emits only Train and Validation. Never materializes blind/test text or invokes a model.
"""
from __future__ import annotations
import argparse, gzip, hashlib, json, shutil
from collections import defaultdict
from pathlib import Path
from typing import Any

ARCHIVE_SHA = "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3"
INDEX_SHA = "572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e"
ATTRIBUTION = "Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), Tanach.us Inc., West Redding, CT, USA, Oct 2026."
SYSTEM = ("Return only the exact XML fragment from Tanach.us UXLC 2.6 (27.7) for the supplied verse reference. "
          "Preserve every XML element, attribute, text value, and element order, including Ketiv/Qere distinctions. "
          "Do not normalize, flatten, omit markup, add commentary, or infer missing text.")
EN_PREFIX = "Return the exact original XML verse fragment for reference: "
HE_PREFIX = "החזר את מקטע ה-XML המקורי והמדויק של הפסוק עבור מראה המקום: "

def sha(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def sha_text(s: str) -> str: return sha(s.encode("utf-8"))

def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows=[]
    with path.open(encoding="utf-8") as f:
        for n,line in enumerate(f,1):
            if not line.strip(): continue
            try: row=json.loads(line)
            except json.JSONDecodeError as e: raise ValueError(f"{path.name}:{n}: invalid JSONL") from e
            if not isinstance(row,dict): raise ValueError(f"{path.name}:{n}: expected object")
            rows.append(row)
    if not rows: raise ValueError(f"{path.name}: empty split")
    return rows

def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> str:
    with path.open("w",encoding="utf-8",newline="\n") as f:
        for row in rows: f.write(json.dumps(row,ensure_ascii=False,separators=(",",":"))+"\n")
    return sha(path.read_bytes())

def convert(corpus_dir: Path, output_dir: Path) -> dict[str, Any]:
    corpus_dir=corpus_dir.resolve(); output_dir=output_dir.resolve()
    if output_dir.exists() and any(output_dir.iterdir()): raise ValueError("Refusing to overwrite non-empty output directory")
    manifest_path=corpus_dir/"manifest.json"
    sm=json.loads(manifest_path.read_text(encoding="utf-8"))
    gates={"source_archive_sha256":ARCHIVE_SHA,"source_index_sha256":INDEX_SHA,
           "publisher_permission_verified":True,"project_training_run_authorized":False,
           "blind_test_text_opened":False,"test_split_emitted":False}
    for k,v in gates.items():
        if sm.get(k)!=v: raise ValueError(f"Source manifest gate mismatch: {k}")
    if (corpus_dir/"test.jsonl").exists(): raise ValueError("Public source artifact must not contain test.jsonl")
    attr=(corpus_dir/"ATTRIBUTION.txt").read_text(encoding="utf-8")
    if ATTRIBUTION not in attr: raise ValueError("Required publisher attribution missing")
    prov_path=corpus_dir/"provenance"/"train_validation_provenance.jsonl.gz"
    provenance=[]
    with gzip.open(prov_path,"rt",encoding="utf-8") as f:
        for line in f:
            if line.strip():
                p=json.loads(line); p["prompt_id"]=p["example_id"]
                p["record_id"]=sha_text("tanach-sft-record-v1|"+p["example_id"])
                p["language"]=""; p["source_attribution"]=ATTRIBUTION
                p["publisher_training_permission"]=True
                p["user_dataset_preparation_authorized"]=True
                p["training_execution_authorized"]=False
                provenance.append(p)
    by_id={p["example_id"]:p for p in provenance}
    if len(by_id)!=len(provenance): raise ValueError("Duplicate provenance example_id")
    output_dir.mkdir(parents=True,exist_ok=True)
    converted={}; group_sets={}; groups_by_split={}; seen=set(); pairs=defaultdict(dict)
    for split in ("train","validation"):
        source_rows=read_jsonl(corpus_dir/f"{split}.jsonl")
        rows=[]; source_groups=set()
        for n,r in enumerate(source_rows,1):
            eid=r.get("example_id"); p=by_id.get(eid)
            if not isinstance(eid,str) or eid in seen: raise ValueError(f"{split}:{n}: missing or duplicate example_id")
            seen.add(eid)
            if p is None or p.get("split")!=split or r.get("split")!=split: raise ValueError(f"{split}:{n}: provenance/split mismatch")
            if r.get("source_id")!=p.get("source_id") or r.get("source",{}).get("verse_xml_sha256")!=p.get("verse_xml_sha256"):
                raise ValueError(f"{split}:{n}: source identity mismatch")
            target=r.get("output","")
            if sha_text(target)!=p.get("verse_xml_sha256"): raise ValueError(f"{split}:{n}: exact XML hash mismatch")
            if r.get("source",{}).get("source_archive_sha256")!=ARCHIVE_SHA: raise ValueError(f"{split}:{n}: archive mismatch")
            ref=r.get("input")
            if ref==p.get("reference_en"): lang,user="en",EN_PREFIX+ref+"."
            elif ref==p.get("reference_he"): lang,user="he",HE_PREFIX+ref+"."
            else: raise ValueError(f"{split}:{n}: input reference/provenance mismatch")
            if p["language"] not in ("",lang): raise ValueError(f"{split}:{n}: language mismatch")
            p["language"]=lang
            group=r.get("group_id")
            if not isinstance(group,str) or not group: raise ValueError(f"{split}:{n}: missing group_id")
            source_groups.add(group); pairs[p["source_id"]][lang]=p["verse_xml_sha256"]
            rows.append({"prompt":[{"role":"system","content":SYSTEM},{"role":"user","content":user}],
                         "completion":[{"role":"assistant","content":target}]})
        converted[split]=rows
        group_hashes={sha_text("tanach-source-group-v1|"+g) for g in source_groups}
        group_sets[split]=group_hashes
        groups_by_split[split]=[{"source_group_sha256":h,"domain":"tanakh"} for h in sorted(group_hashes)]
    if seen!=set(by_id): raise ValueError("Data/provenance cardinality mismatch")
    if group_sets["train"] & group_sets["validation"]: raise ValueError("Train/Validation source-group overlap")
    if len(pairs)!=22537 or any(set(v)!={"en","he"} or len(set(v.values()))!=1 for v in pairs.values()):
        raise ValueError("Expected 22,537 exact bilingual verse pairs")
    file_hashes={}
    for split in ("train","validation"): file_hashes[f"{split}.jsonl"]=write_jsonl(output_dir/f"{split}.jsonl",converted[split])
    po=output_dir/"provenance"/"train_validation_provenance.jsonl.gz"; po.parent.mkdir(parents=True,exist_ok=True)
    with po.open("wb") as raw:
        with gzip.GzipFile(filename="",mode="wb",fileobj=raw,compresslevel=9,mtime=0) as gz:
            for p in sorted(provenance,key=lambda x:(x["split"],x["prompt_id"])):
                gz.write((json.dumps(p,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode())
    file_hashes["provenance/train_validation_provenance.jsonl.gz"]=sha(po.read_bytes())
    shutil.copyfile(corpus_dir/"ATTRIBUTION.txt",output_dir/"ATTRIBUTION.txt")
    file_hashes["ATTRIBUTION.txt"]=sha((output_dir/"ATTRIBUTION.txt").read_bytes())
    src_groups={s:groups_by_split[s] for s in ("train","validation")}
    fingerprints={s:sha(json.dumps(rows,ensure_ascii=False,sort_keys=True).encode()) for s,rows in converted.items()}
    m={
      "schema_version":"tanach-us-uxlc-sft-train-validation-candidate-v1",
      "target_trainer_schema":"torah-sft-preflight-v1",
      "status":"SFT_prompt_completion_candidate_pass_train_validation_only",
      "model_target":"dicta-il/DictaLM-3.0-1.7B-Instruct","dataset_mode":"tanakh_only_publisher_authorized",
      "source_provider":"Tanach.us Inc.","source_version":"UXLC 2.6","source_build":"27.7",
      "source_archive_sha256":ARCHIVE_SHA,"source_index_sha256":INDEX_SHA,
      "source_book_xml_files":39,"source_chapters":929,"source_verses":23213,
      "publisher_training_permission_verified":True,"publisher_sft_permission":True,
      "publisher_lora_permission":True,"publisher_model_weight_updates_permission":True,
      "publisher_commercial_use_permission":True,"publisher_model_weight_distribution_permission":True,
      "dataset_preparation_authorized_by_user":True,"dataset_prepared":True,"dataset_created":True,
      "test_split_reserved_for_final_evaluation":True,"test_split_reserved_for_final_blind_evaluation":True,
      "test_split_loaded_for_training":False,"test_split_read_for_training":False,
      "test_split_emitted":False,"test_split_present":False,
      "test_partition_status":"reserved_by_source_chapter_holdout_not_materialized_in_public_artifact",
      "source_groups_are_disjoint":True,"source_groups_by_split":src_groups,
      "split_source_groups":{s:len(src_groups[s]) for s in src_groups},
      "split_examples":{s:len(converted[s]) for s in converted},
      "total_examples":sum(map(len,converted.values())),
      "dataset_fingerprints":fingerprints,"dataset_file_sha256":file_hashes,
      "required_attribution":ATTRIBUTION,
      "blind_holdout_chapter_groups_reserved":sm["excluded_blind_holdout_chapter_groups"],
      "blind_holdout_xml_targets_reserved":sm["excluded_blind_holdout_xml_targets"],
      "blind_test_text_opened":False,"blind_quality_gate_passed":False,
      "project_training_run_authorized":False,"training_started":False,"model_weights_changed":False,
      "trainer_preflight_compatible":False,
      "trainer_preflight_blocker":"A private held-out test partition and positive 20-source blind quality gate are required before full trainer preflight.",
      "source_corpus_manifest_sha256":sha(manifest_path.read_bytes())
    }
    (output_dir/"manifest.json").write_text(json.dumps(m,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    audit={"schema_version":"tanach-us-uxlc-sft-conversion-audit-v1","status":"PASS_TRAIN_VALIDATION_ONLY",
      "train_examples":len(converted["train"]),"validation_examples":len(converted["validation"]),
      "total_examples":sum(map(len,converted.values())),"unique_source_verses":len(pairs),
      "provenance_records":len(provenance),"bilingual_pair_failures":0,"train_validation_group_overlap":0,
      "test_split_emitted":False,"blind_test_text_opened":False,"training_started":False,"model_weights_changed":False,
      "sha256":file_hashes,"trainer_preflight_compatible":False}
    (output_dir/"conversion_audit.json").write_text(json.dumps(audit,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return audit

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus-dir",type=Path,required=True);ap.add_argument("--output-dir",type=Path,required=True)
    a=ap.parse_args();print(json.dumps(convert(a.corpus_dir,a.output_dir),ensure_ascii=False,indent=2))
if __name__=="__main__": main()
