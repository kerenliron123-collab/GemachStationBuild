import json, os, sys, time
from datasets import Audio, load_dataset

DATASET="portal-daf-yomi/daf-yomi-whisper-talmud-reading-1"
MAX_ROWS=3

def main():
    token=os.environ.get("HF_TOKEN")
    report={"dataset":DATASET,"credential_present":bool(token),"credential_value_logged":False,
            "max_rows":MAX_ROWS,"rows_checked":0,"paired_rows":0,"golden_rows":0,
            "bad_segment_rows":0,"status":"blocked_or_unavailable"}
    if not token:
        report["error"]="HF_TOKEN repository secret is missing"
    else:
        try:
            ds=load_dataset(DATASET,split="train",streaming=True,token=token)
            if not ds.features or "audio" not in ds.features:
                raise RuntimeError("Dataset schema has no audio column")
            features=list(ds.features.keys())
            ds=ds.cast_column("audio",Audio(decode=False))
            report["feature_keys"]=features
            for row in ds:
                if report["rows_checked"]>=MAX_ROWS: break
                report["rows_checked"]+=1
                meta=row.get("metadata") if isinstance(row.get("metadata"),dict) else {}
                transcript=row.get("transcript") or row.get("text")
                audio=row.get("audio")
                raw=audio.get("bytes") if isinstance(audio,dict) else None
                audio_ok=bool(raw)
                if not audio_ok and isinstance(audio,dict):
                    path=audio.get("path")
                    audio_ok=bool(path)
                if isinstance(transcript,str) and transcript.strip() and audio_ok:
                    report["paired_rows"]+=1
                if bool(meta.get("golden_segments")): report["golden_rows"]+=1
                if meta.get("bad_segments") is not None and int(meta.get("bad_segments") or 0)>0:
                    report["bad_segment_rows"]+=1
            report["status"]="authenticated_paired_data_confirmed" if report["paired_rows"] else "authenticated_no_paired_rows"
        except Exception as e:
            report["error_type"]=type(e).__name__
            report["error"]=str(e)[:900]
    report["tested_unix"]=int(time.time())
    with open("portal-gemara-auth-probe.json","w",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
    print("PORTAL_GEMARA_AUTH_PROBE",json.dumps(report,ensure_ascii=False),flush=True)
    print("HF_TOKEN value is never printed.",flush=True)
    if report["status"]!="authenticated_paired_data_confirmed":
        return 1
    return 0

if __name__=="__main__":
    raise SystemExit(main())
