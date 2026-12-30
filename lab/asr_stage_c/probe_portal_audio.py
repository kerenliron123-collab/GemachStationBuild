import json, sys, time
from pathlib import Path
from datasets import Audio, load_dataset

CANDIDATES = [
    "portal-daf-yomi/portal-daf-yomi-parakeet-talmud-dataset",
    "portal-daf-yomi/portal-daf-yomi-evaluation",
    "portal-daf-yomi/portal-daf-yomi-evaluation-il",
]
MAX_ROWS = 3

def main():
    report = {
        "authenticated": False,
        "credential_mode": "anonymous_public_access_only",
        "max_rows_per_dataset": MAX_ROWS,
        "results": [],
        "status": "no_public_paired_audio",
        "license_note": "Dataset cards declare CC-BY-4.0; source-level rights and attribution still need validation before research use. The candidate repositories may be manually or automatically gated.",
        "safety": "No credentials, cookies, bypasses, or gated endpoints are used."
    }
    for name in CANDIDATES:
        result = {"dataset": name, "status": "not_accessible", "rows_checked": 0, "paired_audio_transcript_rows": 0}
        report["results"].append(result)
        print("PROBE", name, flush=True)
        try:
            ds = load_dataset(name, split="train", streaming=True)
            features = ds.features
            result["feature_names"] = list(features.keys()) if features else []
            if not features or "audio" not in features:
                raise RuntimeError("No audio feature in dataset schema")
            ds = ds.cast_column("audio", Audio(decode=False))
            for ix, row in enumerate(ds):
                if ix >= MAX_ROWS: break
                result["rows_checked"] += 1
                transcript = row.get("transcript") or row.get("text") or row.get("transcription")
                audio = row.get("audio")
                has_audio = isinstance(audio, dict) and (
                    isinstance(audio.get("bytes"), (bytes, bytearray)) and len(audio["bytes"]) > 0
                )
                if isinstance(audio, dict) and not has_audio:
                    ap = audio.get("path")
                    has_audio = bool(ap and Path(str(ap)).is_file() and Path(str(ap)).stat().st_size > 0)
                if isinstance(transcript, str) and transcript.strip() and has_audio:
                    result["paired_audio_transcript_rows"] += 1
                    if "sample_audio_bytes" not in result:
                        result["sample_audio_bytes"] = len(audio.get("bytes") or b"") if isinstance(audio, dict) else 0
                        result["sample_transcript_chars"] = len(transcript)
            if result["paired_audio_transcript_rows"] > 0:
                result["status"] = "public_paired_data_confirmed"
                report["selected_dataset"] = name
                report["status"] = "public_paired_data_confirmed"
                print("PUBLIC_PAIRED_DATA_CONFIRMED", name, result["paired_audio_transcript_rows"], flush=True)
                break
            result["status"] = "no_paired_rows_in_probe"
        except Exception as exc:
            result["error_type"] = type(exc).__name__
            result["error"] = str(exc)[:500]
            print("ACCESS_OR_SCHEMA_ERROR", name, result["error_type"], result["error"], flush=True)
    report["finished_unix"] = int(time.time())
    Path("portal-public-access-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("PORTAL_PUBLIC_ACCESS_REPORT", json.dumps(report, ensure_ascii=False, indent=2), flush=True)

if __name__ == "__main__":
    main()
