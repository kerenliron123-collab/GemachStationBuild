import json
import sys
import time
from pathlib import Path

from datasets import Audio, load_dataset

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
DATASET = "portal-daf-yomi/daf-yomi-talmud-whisper-training"
MAX_ROWS = 8
TEXT_KEYS = ("transcript", "text", "transcription", "sentence")


def plain_metadata(value):
    if isinstance(value, dict):
        out = {}
        for key in ("source", "entry_id", "quality_score", "duration", "number_of_segments",
                    "bad_segments", "golden_segments", "has_prev", "has_timestamps"):
            if key in value:
                out[key] = value[key]
        return out
    return {"metadata_type": type(value).__name__}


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
        "dataset": DATASET,
        "license": "CC-BY-4.0 (as displayed on the public dataset card)",
        "authenticated": False,
        "max_rows_requested": MAX_ROWS,
        "samples": [],
        "status": "failed",
    }
    ds = load_dataset(DATASET, split="train", streaming=True)
    features = ds.features
    report["feature_keys"] = list(features.keys()) if features else []
    ds = ds.cast_column("audio", Audio(decode=False))

    for index, row in enumerate(ds):
        if len(report["samples"]) >= MAX_ROWS:
            break
        transcript_key = next((key for key in TEXT_KEYS if isinstance(row.get(key), str)), None)
        transcript = row.get(transcript_key) if transcript_key else None
        if not transcript or not transcript.strip():
            continue
        raw = get_audio_bytes(row.get("audio"))
        if not raw:
            continue
        meta = row.get("metadata")
        rec = {
            "row_index": index,
            "text_field": transcript_key,
            "transcript_chars": len(transcript),
            "transcript_words": len(transcript.split()),
            "audio_bytes": len(raw),
            "audio_format_path": (row.get("audio") or {}).get("path") if isinstance(row.get("audio"), dict) else None,
            "metadata": plain_metadata(meta),
        }
        report["samples"].append(rec)
        print(json.dumps(rec, ensure_ascii=False), flush=True)

    report["sampled_rows"] = len(report["samples"])
    report["elapsed_seconds"] = round(time.time() - started, 3)
    if not report["samples"]:
        raise RuntimeError("Dataset loaded but yielded no rows with both audio and reference text")
    report["status"] = "pass"
    Path("public-gemara-audio-probe.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("PUBLIC_GEMARA_AUDIO_PROBE:", json.dumps(report, ensure_ascii=False, indent=2), flush=True)


if __name__ == "__main__":
    main()
