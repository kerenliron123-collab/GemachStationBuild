#!/usr/bin/env python3
"""Create a deterministic balanced audio-rights recheck shortlist from verified locators."""
from __future__ import annotations
import argparse, json
from collections import Counter
from pathlib import Path

TRACTATES=("Shabbat","Eruvin","Pesachim","Berakhot")

def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

def page_order(ref):
    tail=str(ref).rsplit(".",1)[-1]
    side=tail[-1:] if tail[-1:] in ("a","b") else ""
    try: number=int(tail[:-1])
    except (TypeError,ValueError): return (10**9,side)
    return number,side

def select_sample(mapping_rows, commons_rows, per_tractate=5, min_duration=60, max_duration=180):
    commons_by_sha={}
    source_counts=Counter()
    for row in commons_rows:
        sha=str(row.get("sha1") or "").lower()
        if not sha: continue
        commons_by_sha[sha]=row
        label=str(row.get("source_as_listed") or "")
        if label: source_counts[label]+=1

    candidates={t:[] for t in TRACTATES}
    for mapped in mapping_rows:
        if mapped.get("exact_segment_status")!="exact_segment_and_rights_verified":
            continue
        sha=str(mapped.get("commons_sha1") or "").lower()
        source=commons_by_sha.get(sha)
        if not source: continue
        try: duration=float(source.get("duration"))
        except (TypeError,ValueError): continue
        if not min_duration <= duration <= max_duration: continue
        if source.get("license_short_name_raw")!="CC0": continue
        if source.get("author_as_listed")!="מאירושולי": continue
        if source.get("credit_as_listed")!="Own work": continue
        label=str(source.get("source_as_listed") or "")
        if not label or source_counts[label] != 1: continue
        tractate=mapped.get("tractate")
        if tractate not in candidates: continue
        candidates[tractate].append((mapped,source,duration,label))

    result=[]
    for tractate in TRACTATES:
        pool=sorted(candidates[tractate],key=lambda item:(
            page_order(item[0].get("daf_ref","")),
            item[0].get("commons_sha1","")
        ))
        if len(pool)<per_tractate:
            raise ValueError(f"{tractate}: only {len(pool)} eligible candidates; need {per_tractate}")
        if per_tractate==1:
            indexes=[(len(pool)-1)//2]
        else:
            indexes=[round(i*(len(pool)-1)/(per_tractate-1)) for i in range(per_tractate)]
        chosen=[pool[i] for i in indexes]
        for mapped,source,duration,label in chosen:
            result.append({
                "candidate_file_title":mapped.get("candidate_file_title"),
                "commons_file_page_url":source.get("commons_file_page_url"),
                "commons_sha1":str(mapped.get("commons_sha1")).lower(),
                "expected_size_bytes":int(source.get("size_bytes") or source.get("size") or 0),
                "expected_author":"מאירושולי",
                "expected_credit":"Own work",
                "expected_license_short_name":"CC0",
                "expected_license_url_contains":"creativecommons.org/publicdomain/zero/1.0",
                "tractate":tractate,
                "daf_ref":mapped.get("daf_ref"),
                "canonical_ref":mapped.get("canonical_ref"),
                "segment_hebrew_sha256":mapped.get("segment_hebrew_sha256"),
                "wikisource_pageid":mapped.get("wikisource_pageid"),
                "wikisource_revision_id":mapped.get("wikisource_revision_id"),
                "duration_seconds":duration,
                "source_as_listed":label,
                "source_label_group_size":source_counts[label],
                "audio_downloaded":False,
                "audio_listened_to":False,
                "human_alignment_reviewed":False,
                "training_approval":"not_approved"
            })
    if len({r["commons_sha1"] for r in result}) != len(result):
        raise ValueError("shortlist contains repeated Commons SHA-1")
    if len({r["daf_ref"] for r in result}) != len(result):
        raise ValueError("shortlist contains repeated daf/side page")
    if len({r["canonical_ref"] for r in result}) != len(result):
        raise ValueError("shortlist contains repeated canonical segment")
    if len({r["source_as_listed"] for r in result}) != len(result):
        raise ValueError("shortlist contains repeated source label")
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--mapping",type=Path,nargs="+",required=True)
    p.add_argument("--commons",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--per-tractate",type=int,default=5)
    p.add_argument("--min-duration",type=float,default=60)
    p.add_argument("--max-duration",type=float,default=180)
    a=p.parse_args()
    if a.per_tractate<1 or a.min_duration<0 or a.max_duration<a.min_duration:
        p.error("invalid sample size or duration limits")
    mappings=[row for path in a.mapping for row in read_jsonl(path)]
    commons=read_jsonl(a.commons)
    selected=select_sample(mappings,commons,a.per_tractate,a.min_duration,a.max_duration)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in selected),encoding="utf-8")
    summary={
        "selected_rows":len(selected),
        "per_tractate":{t:sum(r["tractate"]==t for r in selected) for t in TRACTATES},
        "unique_commons_sha1":len({r["commons_sha1"] for r in selected}),
        "unique_daf_pages":len({r["daf_ref"] for r in selected}),
        "unique_canonical_refs":len({r["canonical_ref"] for r in selected}),
        "duration_bounds_seconds":[a.min_duration,a.max_duration],
        "audio_downloaded":0,
        "audio_listened_to":0,
        "human_alignment_reviews":0,
        "training_approvals":0
    }
    a.output.with_name("shortlist_summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=="__main__": main()
