#!/usr/bin/env python3
"""Authenticated, bounded access probe for the larger Portal Daf Yomi Gemara corpora."""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

CANDIDATES = (
    "portal-daf-yomi/portal-daf-yomi-whisper-dataset",
    "portal-daf-yomi/portal-daf-yomi-whisper-training",
)
MAX_ROWS = 3


def inspect_dataset(name: str, token: str) -> dict:
    from datasets import Audio, load_dataset

    result = {
        "dataset": name,
        "status": "not_accessible",
        "rows_checked": 0,
        "paired_audio_transcript_rows": 0,
        "sample_metadata": [],
    }
    dataset = load_dataset(name, split="train", streaming=True, token=token)
    features = dataset.features
    result["feature_names"] = list(features.keys()) if features else []
    if not features or "audio" not in features:
        raise RuntimeError("Dataset has no audio field.")
    if "transcript" not in features and "text" not in features and "transcription" not in features:
        raise RuntimeError("Dataset has no recognized transcript field.")
    dataset = dataset.cast_column("audio", Audio(decode=False))

    for row in dataset:
        if result["rows_checked"] >= MAX_ROWS:
            break
        result["rows_checked"] += 1
        transcript = row.get("transcript") or row.get("text") or row.get("transcription")
        audio = row.get("audio")
        has_audio = isinstance(audio, dict) and (
            isinstance(audio.get("bytes"), (bytes, bytearray)) and len(audio["bytes"]) > 0
        )
        if isinstance(audio, dict) and not has_audio:
            audio_path = audio.get("path")
            has_audio = bool(audio_path and Path(str(audio_path)).is_file()
                             and Path(str(audio_path)).stat().st_size > 0)
        if isinstance(transcript, str) and transcript.strip() and has_audio:
            result["paired_audio_transcript_rows"] += 1
        meta = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}
        result["sample_metadata"].append({
            "source": meta.get("source"),
            "entry_id": meta.get("entry_id"),
            "seek": meta.get("seek"),
            "quality_score": meta.get("quality_score"),
            "golden_segments": meta.get("golden_segments"),
            "bad_segments": meta.get("bad_segments"),
            "has_timestamps": row.get("has_timestamps"),
            "transcript_chars": len(transcript) if isinstance(transcript, str) else 0,
            "audio_bytes": len(audio.get("bytes") or b"") if isinstance(audio, dict) else 0,
        })
    result["status"] = (
        "authenticated_streaming_audio_available"
        if result["paired_audio_transcript_rows"] > 0
        else "no_paired_audio_in_probe"
    )
    return result


def main() -> int:
    token = os.environ.get("HF_TOKEN", "").strip()
    report = {
        "status": "probe_not_run",
        "credential_mode": "existing_HF_TOKEN_secret_only",
        "authenticated_probe": True,
        "max_rows_per_dataset": MAX_ROWS,
        "results": [],
        "audio_files_saved": False,
        "note": (
            "Only three streamed rows per candidate are inspected in memory. "
            "No audio or transcripts are written to disk."
        ),
    }
    if not token:
        raise SystemExit("HF_TOKEN missing; refusing unauthenticated gated access attempt.")

    for name in CANDIDATES:
        try:
            item = inspect_dataset(name, token)
        except Exception as exc:
            item = {
                "dataset": name,
                "status": "access_or_schema_error",
                "error_type": type(exc).__name__,
                "error": str(exc)[:500],
                "rows_checked": 0,
                "paired_audio_transcript_rows": 0,
            }
        report["results"].append(item)
        print("PORTAL_LARGE_DATASET_PROBE", json.dumps(item, ensure_ascii=False), flush=True)

    available = [x for x in report["results"]
                 if x.get("status") == "authenticated_streaming_audio_available"]
    report["status"] = "at_least_one_large_corpus_accessible" if available else "no_large_corpus_access_confirmed"
    report["finished_unix"] = int(time.time())
    Path("portal-large-gemara-probe.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("PORTAL_LARGE_GEMARA_REPORT", json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
