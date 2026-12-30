#!/usr/bin/env python3
"""Collect only exact Hebrew Public Domain Sefaria API results into a pending review queue."""
from __future__ import annotations
import argparse, hashlib, json, re
from pathlib import Path
from typing import Any

DOMAINS={"tanakh","gemara_bavli","gemara_yerushalmi","shulchan_aruch","rambam"}

def read_reports(paths:list[Path])->tuple[list[dict[str,Any]],dict[str,Any]]:
    candidates:dict[str,dict[str,Any]]={}
    summary={"report_count":len(paths),"reports":[],"license_conflicts":[],"excluded_noncommercial":[],"open_license_alternatives":[],"unresolved":[]}
    for path in paths:
        report=json.loads(path.read_text(encoding="utf-8"))
        domain=report.get("domain")
        if report.get("status")!="sefaria_public_domain_probe_completed" or domain not in DOMAINS:
            raise ValueError(f"Invalid or incomplete group report: {path}")
        group={"domain":domain,"probe_count":report.get("probe_count",0),"pd_candidates":0,"open_license":0,"noncommercial":0,"license_conflicts":0,"unresolved":0}
        for row in report.get("results",[]):
            status=row.get("status")
            if status=="public_domain_text_candidate_pending_human_review":
                cid=row.get("candidate_id")
                text=row.get("source_text")
                digest=hashlib.sha256(str(text or "").encode("utf-8")).hexdigest()
                if not cid or not isinstance(text,str) or not text.strip():
                    raise ValueError(f"PD candidate lacks identity or text in {path}")
                if row.get("domain") not in DOMAINS or row.get("domain")!=domain:
                    raise ValueError(f"Domain mismatch for {cid}")
                if row.get("reference_verified") is not True or row.get("exact_version_found") is not True:
                    raise ValueError(f"Reference/version not confirmed for {cid}")
                if row.get("license_matches") is not True or str(row.get("license_returned","")).casefold()!="public domain":
                    raise ValueError(f"Non-PD or mismatched license for {cid}")
                if row.get("language_matches") is not True or row.get("source_language_returned")!="he":
                    raise ValueError(f"Source is not confirmed Hebrew for {cid}")
                if not row.get("source_url_returned"):
                    raise ValueError(f"Missing version source for {cid}")
                if not row.get("source_text_sha256") or row["source_text_sha256"]!=digest:
                    raise ValueError(f"Source SHA-256 mismatch for {cid}")
                item={
                    "candidate_id":cid,
                    "domain":domain,
                    "work":row.get("work") or domain,
                    "reference":row.get("normalized_reference") or row.get("reference_candidate"),
                    "edition":row.get("version_title_requested"),
                    "license":"Public Domain",
                    "license_evidence":"Sefaria exact-version Texts API returned Public Domain",
                    "source_url":row.get("source_url_returned"),
                    "version_source_url":row.get("source_url_returned"),
                    "source_text":text,
                    "source_text_structure":row.get("source_text_structure"),
                    "reference_structure":{
                        "node_type":row.get("node_type"),
                        "depth":row.get("reference_depth"),
                        "section_names":row.get("reference_section_names") or [],
                        "address_types":row.get("reference_address_types") or []
                    },
                    "source_text_sha256":digest,
                    "source_language":"he",
                    "source_segment_count":row.get("text_segment_count"),
                    "source_character_count":row.get("source_text_characters"),
                    "api_reference_verified":True,
                    "api_exact_version_found":True,
                    "api_license_matches":True,
                    "api_language_matches":True,
                    "source_text_returned_from_exact_api_version":True,
                    "human_review_status":"pending_source_and_rights_review",
                    "training_rights_verified":False,
                    "training_authorized":False,
                    "dataset_imported":False,
                    "model_weights_changed":False,
                    "source_group_id":row.get("source_group_id"),
                    "note_he":"ה-API אישר מראה מקום, מהדורה מדויקת, Public Domain, עברית ומקור גרסה. עדיין נדרשת בדיקת מקור/מהדורה מול צילום וביקורת אנושית לפני כל אישור."
                }
                previous=candidates.get(cid)
                if previous and previous["source_text_sha256"]!=digest:
                    raise ValueError(f"Conflicting text for duplicate candidate {cid}")
                candidates[cid]=item
                group["pd_candidates"]+=1
            elif status=="open_license_alternative_not_public_domain":
                group["open_license"]+=1
                summary["open_license_alternatives"].append({"candidate_id":row.get("candidate_id"),"domain":domain,"license":row.get("license_returned")})
            elif status=="excluded_noncommercial_not_for_training":
                group["noncommercial"]+=1
                summary["excluded_noncommercial"].append({"candidate_id":row.get("candidate_id"),"domain":domain,"license":row.get("license_returned")})
            elif status=="license_metadata_conflict_pending_manual_review":
                group["license_conflicts"]+=1
                summary["license_conflicts"].append({"candidate_id":row.get("candidate_id"),"domain":domain,"license_returned":row.get("license_returned"),"license_conflict":row.get("license_conflict")})
            else:
                group["unresolved"]+=1
                summary["unresolved"].append({"candidate_id":row.get("candidate_id"),"domain":domain,"status":status,"failure":row.get("failure")})
        summary["reports"].append(group)
    ordered_raw=sorted(candidates.values(),key=lambda r:(r["domain"],r["reference"],r["candidate_id"]))
    full_text_roots={
        (row["domain"],row["edition"],row["reference"]):row
        for row in ordered_raw
        if row["domain"] in {"tanakh","shulchan_aruch"}
        and isinstance(row.get("source_text_structure"),list)
        and int(row.get("source_segment_count") or 0)>1
        and ":" not in str(row.get("reference",""))
    }
    ordered=[]
    overlaps=[]
    for row in ordered_raw:
        duplicate_cover=None
        if row["domain"] in {"tanakh","shulchan_aruch"}:
            match=re.fullmatch(r"(.+?)\s+(\d+):(\d+)",str(row.get("reference","")))
            if match:
                base_reference,chapter_text,verse_text=match.groups()
                parent=full_text_roots.get((row["domain"],row["edition"],base_reference))
                if parent is not None:
                    chapter_index=int(chapter_text)-1
                    verse_index=int(verse_text)-1
                    structure=parent.get("source_text_structure")
                    try:
                        covered_text=structure[chapter_index][verse_index]
                    except (IndexError,TypeError):
                        covered_text=None
                    if isinstance(covered_text,str) and covered_text==row["source_text"]:
                        duplicate_cover=parent
        if duplicate_cover:
            overlaps.append({
                "removed_candidate_id":row["candidate_id"],
                "domain":row["domain"],
                "reference":row["reference"],
                "covered_by_candidate_id":duplicate_cover["candidate_id"],
                "reason":"The exact Hebrew segment at this chapter/verse or siman/seif locator is already present in the same-edition full-text root."
            })
        else:
            ordered.append(row)
    summary.update({
        "status":"sefaria_public_domain_text_candidate_collection_completed",
        "candidate_count_before_full_book_overlap_dedup":len(ordered_raw),
        "overlapping_segment_candidates_removed":overlaps,
        "overlapping_segment_candidates_removed_count":len(overlaps),
        "unique_pd_text_candidates":len(ordered),
        "open_license_alternative_count":len(summary["open_license_alternatives"]),
        "noncommercial_excluded_count":len(summary["excluded_noncommercial"]),
        "license_conflict_count":len(summary["license_conflicts"]),
        "unresolved_count":len(summary["unresolved"]),
        "training_authorized_count":0,
        "dataset_created":False,
        "model_weights_changed":False,
        "full_text_root_count":len(full_text_roots),
        "tanakh_full_book_count":sum(1 for (domain,_,_) in full_text_roots if domain=="tanakh"),
        "shulchan_aruch_full_section_count":sum(1 for (domain,_,_) in full_text_roots if domain=="shulchan_aruch"),
        "full_text_root_segment_count":sum(row.get("source_segment_count",0) for row in full_text_roots.values()),
        "full_text_root_character_count":sum(row.get("source_character_count",0) for row in full_text_roots.values()),
        "overlap_dedup_removed_by_domain":{
            domain:sum(1 for item in overlaps if item["domain"]==domain)
            for domain in sorted({item["domain"] for item in overlaps})
        },
        "note":"Only exact-version, Hebrew, API-returned Public Domain segments are collected. Book-level nested verse/chapter structure is preserved. Exact segment duplicates already covered by the same-edition full book are removed. All remain pending human/source review. CC-licensed, noncommercial, conflicting and unresolved results are excluded from the PD queue."
    })
    return ordered,summary

def main()->int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",action="append",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--summary",type=Path,required=True)
    args=parser.parse_args()
    rows,summary=read_reports(args.input)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.summary.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows),encoding="utf-8")
    args.summary.write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:summary[k] for k in ["unique_pd_text_candidates","open_license_alternative_count","noncommercial_excluded_count","license_conflict_count","unresolved_count","training_authorized_count","dataset_created"]},ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":raise SystemExit(main())
