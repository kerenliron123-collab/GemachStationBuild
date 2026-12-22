import json
import sys
import time
from pathlib import Path

from datasets import Audio, load_dataset

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
DATASETS = [
    "portal-daf-yomi/portal-daf-yomi-evaluation",
    "portal-daf-yomi/portal-daf-yomi-evaluation-il",
    "portal-daf-yomi/portal-daf-yomi-whisper-training",
    "portal-daf-yomi/portal-daf-yomi-whisper-dataset",
    "portal-daf-yomi/daf-yomi-talmud-whisper-training",
]
MAX_ROWS = 3
TEXT_KEYS = ("transcript", "text", "transcription", "sentence")


def safe_metadata(value):
    if not isinstance(value, dict):
        return {"metadata_type": type(value).__name__}
    # Keep only evaluation-control fields; do not publish speaker names or transcript contents.
    return {key: value[key] for key in ("id", "daf", "source", "entry_id", "quality_score", "duration",
                                        "number_of_segments", "golden_segments", "bad_segments") if key in value}


def get_audio_bytes(audio):
    if not isinstance(audio, dict):
        raise TypeError(f"audio column must be a dict, got {type(audio).__name__}")
    raw = audio.get("bytes")
    if isinstance(raw, str):
        raw = raw.encode("latin1")
    if raw is not None:
        return raw
    path = audio.get("path")
    if path and Path(path).is_file():
        return Path(path).read_bytes()
    raise RuntimeError("Audio row has no decoded bytes or readable cache path")


def main():
    started = time.time()
    report = {
        "candidate_datasets": DATASETS,
        "authenticated": False,
        "max_rows_per_dataset": MAX_ROWS,
        "attempts": [],
        "status": "failed",
        "limitations": [
            "This probe tests access and paired audio/reference availability only.",
            "It does not run ASR or claim WER/CER accuracy.",
        ],
    }
    for name in DATASETS:
        attempt = {"dataset": name, "status": "failed", "samples": []}
        report["attempts"].append(attempt)
        try:
            print(f"PROBING {name}", flush=True)
            ds = load_dataset(name, split="train", streaming=True)
            features = ds.features
            attempt["feature_keys"] = list(features.keys()) if features else []
            if "audio" not in attempt["feature_keys"]:
                raise RuntimeError(f"No audio field; feature keys: {attempt['feature_keys']}")
            ds = ds.cast_column("audio", Audio(decode=False))
            for index, row in enumerate(ds):
                if len(attempt["samples"]) >= MAX_ROWS:
                    break
                text_key = next((k for k in TEXT_KEYS if isinstance(row.get(k), str)), None)
                transcript = row.get(text_key) if text_key else None
                if not transcript or not transcript.strip():
                    continue
                raw = get_audio_bytes(row.get("audio"))
                if not raw:
                    continue
                rec = {
                    "row_index": index,
                    "text_field": text_key,
                    "transcript_chars": len(transcript),
                    "transcript_words": len(transcript.split()),
                    "audio_bytes": len(raw),
                    "metadata": safe_metadata(row.get("metadata")),
                }
                attempt["samples"].append(rec)
                print(json.dumps({"dataset": name, **rec}, ensure_ascii=False), flush=True)
            attempt["status"] = "pass" if attempt["samples"] else "no_paired_rows"
        except Exception as exc:
            attempt["error_type"] = type(exc).__name__
            attempt["error"] = str(exc)[:1500]
            print(f"ACCESS_ERROR {name}: {attempt['error_type']}: {attempt['error']}", flush=True)
        if attempt["samples"]:
            report["selected_dataset"] = name
            report["status"] = "pass"
            break

    report["elapsed_seconds"] = round(time.time() - started, 3)
    Path("public-gemara-audio-probe.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("PUBLIC_GEMARA_AUDIO_PROBE:", json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    if report["status"] != "pass":
        raise SystemExit("No candidate dataset exposed paired audio and transcript without credentials.")


if __name__ == "__main__":
    main()
