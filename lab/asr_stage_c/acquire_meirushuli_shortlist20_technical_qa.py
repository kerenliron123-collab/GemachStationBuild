#!/usr/bin/env python3
"""Recheck and technically probe a balanced 20-file CC0 sample, without retaining audio."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, shutil, subprocess, time
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import Request, urlopen

TRACTATES=("Shabbat","Eruvin","Pesachim","Berakhot")
VERIFY_PATH=Path(__file__).with_name("verify_meirushuli_commons_file_rights.py")
_spec=importlib.util.spec_from_file_location("commons_rights",VERIFY_PATH)
commons_rights=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(commons_rights)

def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

def validate_shortlist(rows):
    if len(rows)!=20: raise ValueError(f"expected_20_candidates_found:{len(rows)}")
    counts={t:sum(r.get("tractate")==t for r in rows) for t in TRACTATES}
    if counts != {t:5 for t in TRACTATES}:
        raise ValueError(f"sample_not_balanced:{counts}")
    for field in ("commons_sha1","daf_ref","canonical_ref","source_as_listed"):
        if len({str(r.get(field) or "") for r in rows}) != 20:
            raise ValueError(f"shortlist_repeats_{field}")
    for row in rows:
        if row.get("training_approval")!="not_approved":
            raise ValueError("shortlist_must_not_authorize_training")
        if row.get("audio_downloaded") is not False or row.get("audio_listened_to") is not False:
            raise ValueError("shortlist_initial_audio_state_invalid")
    return counts

def rights_passes(rows, responses):
    if len(rows)!=len(responses): return False
    return all(result.get("rights_recheck_status")=="individual_commons_page_metadata_match"
               for result in responses)

def extract_download_url(payload):
    pages=(payload.get("query") or {}).get("pages") or []
    if not pages: raise RuntimeError("commons_page_response_missing")
    info_list=pages[0].get("imageinfo") or []
    if not info_list: raise RuntimeError("commons_imageinfo_missing")
    url=str(info_list[0].get("url") or "")
    parsed=urlparse(url)
    if parsed.scheme!="https" or parsed.hostname!="upload.wikimedia.org":
        raise RuntimeError("unexpected_commons_download_host_or_scheme")
    return url

def verify_payload(expected,payload):
    size=int(expected.get("expected_size_bytes") or 0)
    expected_sha=str(expected.get("commons_sha1") or "").lower()
    actual_sha=hashlib.sha1(payload).hexdigest()
    if size<=0 or len(payload)!=size:
        raise RuntimeError(f"download_size_mismatch:{len(payload)}!={size}")
    if not expected_sha or actual_sha!=expected_sha:
        raise RuntimeError(f"download_sha1_mismatch:{actual_sha}!={expected_sha}")
    return {"size_bytes":len(payload),"commons_sha1":actual_sha,
            "local_sha256":hashlib.sha256(payload).hexdigest()}

def ffprobe(path,expected_duration):
    result=subprocess.run(
        ["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)],
        check=True,capture_output=True,text=True,timeout=45
    )
    data=json.loads(result.stdout)
    streams=[s for s in data.get("streams",[]) if s.get("codec_type")=="audio"]
    if len(streams)!=1: raise RuntimeError(f"expected_one_audio_stream_found:{len(streams)}")
    stream=streams[0];fmt=data.get("format",{})
    duration=float(fmt.get("duration") or stream.get("duration") or 0)
    if duration<=0: raise RuntimeError("duration_unavailable")
    if abs(duration-float(expected_duration))>1.0:
        raise RuntimeError(f"duration_mismatch:{duration}!={expected_duration}")
    return {
        "format_name":fmt.get("format_name"),
        "duration_seconds":duration,
        "codec_name":stream.get("codec_name"),
        "sample_rate_hz":int(stream["sample_rate"]) if stream.get("sample_rate") else None,
        "channels":stream.get("channels"),
        "bit_rate":int(stream["bit_rate"]) if stream.get("bit_rate") else None
    }

def download_bytes(url):
    request=Request(url,headers={"User-Agent":"TorahEditorBatchAudioTechnicalQA/1.0 (metadata and hashes only)"})
    last=None
    for attempt in range(4):
        try:
            with urlopen(request,timeout=120) as response:
                return response.read()
        except Exception as exc:
            last=exc
            if attempt<3: time.sleep(2**attempt)
    raise RuntimeError(f"audio_download_failed:{type(last).__name__}") from last

def run(shortlist_path,output_dir,pause):
    rows=read_jsonl(shortlist_path)
    selection=validate_shortlist(rows)

    # Re-open all 20 source pages first. No media bytes are fetched unless all 20 pass.
    preflight=[]
    resolved=[]
    for i,row in enumerate(rows):
        status,payload=commons_rights.fetch_one(row["candidate_file_title"])
        evidence=commons_rights.verify_record(row,payload,status)
        preflight.append(evidence)
        if evidence.get("rights_recheck_status")!="individual_commons_page_metadata_match":
            raise RuntimeError(f"commons_rights_gate_failed:{row['candidate_file_title']}:{evidence.get('rights_recheck_status')}")
        resolved.append(extract_download_url(payload))
        print(f"Rechecked Commons page {i+1}/20: {row['tractate']} {row['daf_ref']} -> PASS",flush=True)
        if pause and i+1<len(rows): time.sleep(pause)
    if not rights_passes(rows,preflight):
        raise RuntimeError("not_all_individual_commons_pages_passed")

    output_dir.mkdir(parents=True,exist_ok=True)
    temp_dir=output_dir/".temporary_audio"
    temp_dir.mkdir(parents=True,exist_ok=True)
    qa_rows=[]
    total_bytes=0
    try:
        for i,(row,url) in enumerate(zip(rows,resolved),start=1):
            payload=download_bytes(url)
            hashes=verify_payload(row,payload)
            temp_path=temp_dir/f"candidate_{i:02d}.ogg"
            temp_path.write_bytes(payload)
            probe=ffprobe(temp_path,row["duration_seconds"])
            total_bytes+=len(payload)
            qa_rows.append({
                "candidate_file_title":row["candidate_file_title"],
                "tractate":row["tractate"],
                "daf_ref":row["daf_ref"],
                "canonical_ref":row["canonical_ref"],
                "commons_file_page_url":row["commons_file_page_url"],
                "commons_sha1":hashes["commons_sha1"],
                "local_sha256":hashes["local_sha256"],
                "size_bytes":hashes["size_bytes"],
                "duration_catalog_seconds":row["duration_seconds"],
                "audio_probe":probe,
                "commons_page_recheck":"individual_commons_page_metadata_match",
                "sha1_verified":True,
                "size_verified":True,
                "audio_downloaded":True,
                "audio_listened_to":False,
                "human_alignment_reviewed":False,
                "asr_inference_run":False,
                "model_training_run":False,
                "split_admission":False,
                "training_approval":"not_approved"
            })
            temp_path.unlink(missing_ok=True)
            print(f"Technical QA {i}/20: {row['tractate']} {row['daf_ref']} -> SHA-1/SHA-256/ffprobe PASS",flush=True)
    finally:
        shutil.rmtree(temp_dir,ignore_errors=True)

    report={
        "status":"20_file_technical_qa_passed_metadata_only",
        "shortlist_count":len(rows),
        "selected_per_tractate":selection,
        "individual_commons_pages_rechecked":len(preflight),
        "individual_commons_page_matches":sum(x.get("rights_recheck_status")=="individual_commons_page_metadata_match" for x in preflight),
        "audio_payloads_temporarily_downloaded":len(qa_rows),
        "audio_payloads_retained_or_uploaded":0,
        "total_temporary_bytes_processed":total_bytes,
        "sha1_verified":sum(bool(x["sha1_verified"]) for x in qa_rows),
        "local_sha256_computed":sum(bool(x["local_sha256"]) for x in qa_rows),
        "ffprobe_passed":len(qa_rows),
        "audio_listened_to":0,
        "human_alignment_reviews":0,
        "asr_inference_run":False,
        "model_training_run":False,
        "split_admissions":0,
        "training_approvals":0,
        "records":qa_rows,
        "temporary_audio_deleted":not temp_dir.exists()
    }
    (output_dir/"technical_qa_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    (output_dir/"technical_qa_records.jsonl").write_text(
        "".join(json.dumps(x,ensure_ascii=False)+"\n" for x in qa_rows),encoding="utf-8"
    )
    print(json.dumps({k:v for k,v in report.items() if k!="records"},ensure_ascii=False,indent=2))
    return report

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--shortlist",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    p.add_argument("--sleep-seconds",type=float,default=.5)
    a=p.parse_args()
    if a.sleep_seconds<0:p.error("sleep-seconds must be >=0")
    run(a.shortlist,a.output_dir,a.sleep_seconds)

if __name__=="__main__":main()
