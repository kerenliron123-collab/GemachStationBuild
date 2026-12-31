#!/usr/bin/env python3
"""Bounded metadata-only mapping from Meirushuli filenames to Sefaria Tosafot refs."""
from __future__ import annotations
import argparse, hashlib, json, re, time, unicodedata
from collections import defaultdict
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

BASE = "https://www.sefaria.org/api/texts"
AGENT = "TorahEditorSefariaTosafotCrosswalk/1.0 (GemachStationBuild; metadata only)"
TRACTATES = {"שבת":"Shabbat", "עירובין":"Eruvin", "פסחים":"Pesachim", "ברכות":"Berakhot"}
GEM = dict(zip("אבגדהוזחטיכלמנסעפצקרשת", [1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400]))
FINAL = {"ך":"כ","ם":"מ","ן":"נ","ף":"פ","ץ":"צ"}
EXT = re.compile(r"\.(?:ogg|oga|wav|mp3|flac|opus|m4a|aac|wma)$", re.I)

def hebrew_number(value):
    value = unicodedata.normalize("NFKC", value or "")
    value = re.sub(r"[׳״'\".`,-]", "", value)
    value = "".join(FINAL.get(c,c) for c in value)
    if not value or any(c not in GEM for c in value): return None
    return sum(GEM[c] for c in value)

def norm(value):
    value = unicodedata.normalize("NFKC", value or "")
    return "".join(FINAL.get(c,c) for c in value if "א" <= c <= "ת")

def parse_title(title):
    title = re.sub(r"^(?:File:|קובץ:)\s*", "", title or "").strip().lstrip(".")
    parts = EXT.sub("", title).split("_")
    if len(parts) < 5 or parts[0] not in ("תוס","תוספות") or parts[1] not in TRACTATES: return None
    i = 2
    if len(parts) > i+2 and parts[i+2] in ("א","ב"):
        daf_token, side, incipit = parts[i+1], parts[i+2], parts[i+3:]
    elif len(parts) > i+1 and parts[i+1] in ("א","ב"):
        daf_token, side, incipit = parts[i], parts[i+1], parts[i+2:]
    else:
        return None
    daf = hebrew_number(daf_token)
    incipit = " ".join(x for x in incipit if x).strip()
    if not daf or not incipit or len(norm(incipit)) < 5: return None
    tractate = TRACTATES[parts[1]]
    letter = "a" if side == "א" else "b"
    return {"tractate":tractate, "daf_ref":f"Tosafot_on_{tractate}.{daf}{letter}",
            "incipit":incipit, "incipit_key":norm(incipit)}

def flatten(value):
    if isinstance(value, str): return [value]
    if isinstance(value, list): return [s for x in value for s in flatten(x)]
    if isinstance(value, dict):
        return [s for k in ("text","he","content") if k in value for s in flatten(value[k])]
    return []

def segments(payload):
    raw = payload.get("he") if isinstance(payload,dict) else None
    if isinstance(raw,str): return [raw]
    if isinstance(raw,list): return [" ".join(flatten(x)) for x in raw]
    return []

def metadata(payload):
    if not isinstance(payload,dict): return {}
    keys = ("ref","heVersionTitle","heVersionSource","heLicense","sections","toSections","sectionRef")
    return {k:payload[k] for k in keys if k in payload}

def get_json(ref):
    url = f"{BASE}/{quote(ref,safe='._:')}?{urlencode({'context':'0','pad':'0','commentary':'0'})}"
    req = Request(url, headers={"User-Agent":AGENT,"Accept":"application/json"})
    for attempt in range(5):
        try:
            with urlopen(req,timeout=45) as response: return response.status,json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            if exc.code in (429,500,502,503,504) and attempt < 4:
                time.sleep(float(exc.headers.get("Retry-After",0) or 2**(attempt+1))); continue
            return exc.code,{"error":f"http_{exc.code}"}
        except (URLError,TimeoutError,json.JSONDecodeError) as exc:
            if attempt < 4: time.sleep(2**attempt); continue
            return 0,{"error":type(exc).__name__}
    return 0,{"error":"retries_exhausted"}

def choose(rows, per_tractate, excluded_daf_refs=None):
    excluded_daf_refs = set(excluded_daf_refs or ())
    grouped = defaultdict(list)
    for row in rows:
        if not row.get("filename_stem_match") or not row.get("transcript_marker_near_filename"): continue
        parsed = parse_title(row.get("candidate_file_title",""))
        if parsed: grouped[parsed["tractate"]].append({**row,**parsed})
    chosen = []
    for tractate in ("Shabbat","Eruvin","Pesachim","Berakhot"):
        ordered = sorted(grouped[tractate],key=lambda r:(r.get("commons_sha1") or "",r.get("candidate_file_title") or ""))
        seen = set()
        for row in ordered:
            if row["daf_ref"] in seen or row["daf_ref"] in excluded_daf_refs: continue
            seen.add(row["daf_ref"]); chosen.append(row)
            if len(seen) == per_tractate: break
    return chosen

def run(source, output, per_tractate, pause, exclude_existing=None):
    rows = [json.loads(x) for x in source.read_text(encoding="utf-8").splitlines() if x.strip()]
    excluded_refs = set()
    if exclude_existing:
        excluded_rows = [
            json.loads(x) for x in exclude_existing.read_text(encoding="utf-8").splitlines()
            if x.strip()
        ]
        excluded_refs = {r.get("daf_ref") for r in excluded_rows if r.get("daf_ref")}
    chosen = choose(rows, per_tractate, excluded_refs)
    parseable_by_tractate = defaultdict(set)
    parseable_candidate_rows = 0
    marker_candidate_rows = 0
    for row in rows:
        if not row.get("filename_stem_match") or not row.get("transcript_marker_near_filename"):
            continue
        marker_candidate_rows += 1
        parsed = parse_title(row.get("candidate_file_title", ""))
        if parsed:
            parseable_candidate_rows += 1
            parseable_by_tractate[parsed["tractate"]].add(parsed["daf_ref"])
    page_refs = sorted({x["daf_ref"] for x in chosen})
    cache = {}
    for i,ref in enumerate(page_refs):
        cache[ref] = get_json(ref)
        if pause and i+1 < len(page_refs): time.sleep(pause)
    output_rows = []
    counts = defaultdict(int)
    for row in chosen:
        status,payload = cache[row["daf_ref"]]
        page_segments, page_meta = segments(payload), metadata(payload)
        matches = [i for i,s in enumerate(page_segments,1) if row["incipit_key"] in norm(s)]
        record = {
            "candidate_file_title":row.get("candidate_file_title"),
            "commons_file_page_url":row.get("commons_file_page_url"),
            "commons_sha1":row.get("commons_sha1"),
            "wikisource_pageid":row.get("wikisource_pageid"),
            "wikisource_revision_id":row.get("wikisource_revision_id"),
            "tractate":row["tractate"], "daf_ref":row["daf_ref"],
            "page_http_status":status, "page_metadata":page_meta,
            "page_segment_count":len(page_segments), "matching_segment_numbers":matches,
            "page_rights_verified":page_meta.get("heVersionTitle")=="Vilna Edition" and
                page_meta.get("heLicense")=="Public Domain" and "nli.org.il" in str(page_meta.get("heVersionSource","")),
            "audio_downloaded":False, "audio_listened_to":False,
            "human_alignment_reviewed":False, "training_approval":"not_approved"
        }
        if len(matches)==1:
            seg_ref=f"{row['daf_ref']}:{matches[0]}"
            seg_status,seg_payload=get_json(seg_ref)
            seg_meta=metadata(seg_payload)
            seg_text=" ".join(segments(seg_payload))
            exact=bool(seg_text and row["incipit_key"] in norm(seg_text))
            rights=seg_meta.get("heVersionTitle")=="Vilna Edition" and seg_meta.get("heLicense")=="Public Domain" and "nli.org.il" in str(seg_meta.get("heVersionSource",""))
            record.update({
                "segment_http_status":seg_status, "canonical_ref":seg_meta.get("ref"),
                "segment_metadata":seg_meta, "incipit_found_in_canonical_segment":exact,
                "segment_hebrew_sha256":hashlib.sha256(seg_text.encode("utf-8")).hexdigest() if seg_text else None,
                "vilna_nli_public_domain_confirmed":rights,
                "exact_segment_status":"exact_segment_and_rights_verified" if exact and rights else
                    "incipit_found_but_rights_not_verified" if exact else "segment_probe_not_confirmed"
            })
            if pause: time.sleep(pause)
        elif len(matches)>1: record["exact_segment_status"]="multiple_daf_segments_match_pending"
        else: record["exact_segment_status"]="no_exact_incipit_match_pending"
        counts[record["exact_segment_status"]]+=1
        output_rows.append(record)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in output_rows),encoding="utf-8")
    summary={
        "input_rows":len(rows),
        "marker_candidate_rows":marker_candidate_rows,
        "parseable_candidate_rows":parseable_candidate_rows,
        "parseable_unique_daf_pages_per_tractate":{t:len(parseable_by_tractate[t]) for t in ("Shabbat","Eruvin","Pesachim","Berakhot")},
        "parseable_unique_daf_pages_total":sum(len(v) for v in parseable_by_tractate.values()),
        "excluded_existing_daf_pages":len(excluded_refs),
        "selected_rows":len(chosen),
        "selected_per_tractate":{t:sum(r["tractate"]==t for r in chosen) for t in ("Shabbat","Eruvin","Pesachim","Berakhot")},
        "unique_daf_pages_queried":len(page_refs),
        "canonical_segment_requests":sum("segment_http_status" in r for r in output_rows),
        "exact_segment_and_rights_verified":counts["exact_segment_and_rights_verified"],
        "status_counts":dict(counts),"audio_downloaded":0,"audio_listened_to":0,
        "human_alignment_reviews":0,"training_approvals":0,"transcript_text_persisted":False,
        "model_inference_run":False,"model_training_run":False,"weights_changed":False
    }
    output.with_name("summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    return summary

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=Path,required=True); p.add_argument("--output",type=Path,required=True)
    p.add_argument("--per-tractate",type=int,default=25); p.add_argument("--sleep-seconds",type=float,default=.5)
    p.add_argument("--exclude-existing",type=Path,default=None)
    a=p.parse_args()
    if a.per_tractate<1 or a.sleep_seconds<0: p.error("limits must be non-negative and per-tractate >= 1")
    run(a.input,a.output,a.per_tractate,a.sleep_seconds,a.exclude_existing)
if __name__=="__main__": main()
