#!/usr/bin/env python3
"""Bounded authenticated access/schema probe for current Portal Gemara audio datasets.

Reads at most three examples per available dataset split. No audio or transcript
content is written to disk or emitted; only metadata/lengths and access outcomes.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

import requests

CANDIDATES = (
    "portal-daf-yomi/portal-daf-yomi-parakeet-talmud-dataset",
    "portal-daf-yomi/portal-daf-yomi-evaluation",
    "portal-daf-yomi/portal-daf-yomi-evaluation-il",
)
MAX_ROWS_PER_SPLIT = 3
MAX_SPLITS_PER_DATASET = 8


def inspect_dataset(name: str, token: str) -> dict:
    from datasets import Audio, load_dataset

    result = {
        "dataset": name,
        "status": "not_accessible",
        "splits": [],
        "rows_checked": 0,
        "paired_audio_text_rows": 0,
        "audio_files_saved": False,
        "transcript_content_saved": False,
        "sample_metadata": [],
    }
    dataset_obj = load_dataset(name, streaming=True, token=token)
    if hasattr(dataset_obj, "keys"):
        split_names = list(dataset_obj.keys())
        result["split_names"] = split_names
        if not split_names:
            raise RuntimeError("Dataset repository exposes no splits.")
        selected_splits = split_names[:MAX_SPLITS_PER_DATASET]
        split_datasets = [(split_name, dataset_obj[split_name]) for split_name in selected_splits]
    else:
        split_datasets = [("default", dataset_obj)]
        result["split_names"] = ["default"]

    for split_name, dataset in split_datasets:
        features = dataset.features
        feature_names = list(features.keys()) if features else []
        if not features or "audio" not in features:
            result["splits"].append({
                "split": split_name,
                "status": "missing_audio_feature",
                "feature_names": feature_names,
                "rows_checked": 0,
                "paired_audio_text_rows": 0,
            })
            continue
        dataset = dataset.cast_column("audio", Audio(decode=False))
        split_result = {
            "split": split_name,
            "status": "sampled",
            "feature_names": feature_names,
            "rows_checked": 0,
            "paired_audio_text_rows": 0,
            "sample_metadata": [],
        }
        for row in dataset:
            if split_result["rows_checked"] >= MAX_ROWS_PER_SPLIT:
                break
            split_result["rows_checked"] += 1
            result["rows_checked"] += 1
            transcript = row.get("text") or row.get("transcript") or row.get("transcription")
            audio = row.get("audio")
            has_audio = isinstance(audio, dict) and (
                isinstance(audio.get("bytes"), (bytes, bytearray)) and len(audio["bytes"]) > 0
            )
            if isinstance(audio, dict) and not has_audio:
                audio_path = audio.get("path")
                has_audio = bool(audio_path and Path(str(audio_path)).is_file()
                                 and Path(str(audio_path)).stat().st_size > 0)
            if isinstance(transcript, str) and transcript.strip() and has_audio:
                split_result["paired_audio_text_rows"] += 1
                result["paired_audio_text_rows"] += 1
            meta = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}
            split_result["sample_metadata"].append({
                "source": meta.get("source"),
                "source_id": meta.get("source_id"),
                "entry_id": meta.get("entry_id"),
                "lesson_id": meta.get("id"),
                "speaker_or_teacher": meta.get("name"),
                "daf": meta.get("daf"),
                "seek": meta.get("seek"),
                "duration": meta.get("duration"),
                "quality_score": meta.get("quality_score"),
                "is_silence": meta.get("is_silence"),
                "has_timestamps": row.get("has_timestamps"),
                "text_chars": len(transcript) if isinstance(transcript, str) else 0,
                "audio_bytes": len(audio.get("bytes") or b"") if isinstance(audio, dict) else 0,
            })
        result["splits"].append(split_result)

    result["status"] = (
        "authenticated_streaming_audio_available"
        if result["paired_audio_text_rows"] > 0
        else "authorized_but_no_paired_rows_in_sample"
    )
    return result


def main() -> int:
    token = os.environ.get("HF_TOKEN", "").strip()
    report = {
        "status": "probe_not_run",
        "credential_identity": {"checked": False, "authenticated": False, "username": None, "account_type": None},
        "credential_mode": "existing_HF_TOKEN_secret_only",
        "authenticated_probe": True,
        "max_rows_per_split": MAX_ROWS_PER_SPLIT,
        "max_splits_per_dataset": MAX_SPLITS_PER_DATASET,
        "results": [],
        "audio_files_saved": False,
        "transcript_content_saved": False,
        "note": (
            "At most three streamed rows per split are inspected in memory. "
            "No audio bytes or transcript text are written to disk or printed. "
            "This is an access/schema probe, not a corpus import or a rights approval."
        ),
    }
    if not token:
        raise SystemExit("HF_TOKEN missing; refusing unauthenticated gated access attempt.")

    try:
        identity = requests.get(
            "https://huggingface.co/api/whoami-v2",
            headers={"Authorization": "Bearer " + token},
            timeout=(10, 20),
        )
        report["credential_identity"]["checked"] = True
        report["credential_identity"]["authenticated"] = identity.status_code == 200
        if identity.status_code == 200:
            account = identity.json()
            report["credential_identity"]["username"] = account.get("name")
            report["credential_identity"]["account_type"] = account.get("type")
        else:
            report["credential_identity"]["http_status"] = identity.status_code
    except Exception as exc:
        report["credential_identity"]["checked"] = True
        report["credential_identity"]["error_type"] = type(exc).__name__

    for name in CANDIDATES:
        try:
            item = inspect_dataset(name, token)
        except Exception as exc:
            item = {
                "dataset": name,
                "status": "access_or_schema_error",
                "error_type": type(exc).__name__,
                "error": str(exc)[:700],
                "splits": [],
                "rows_checked": 0,
                "paired_audio_text_rows": 0,
                "audio_files_saved": False,
                "transcript_content_saved": False,
            }
        report["results"].append(item)
        print("PORTAL_LARGE_DATASET_PROBE", json.dumps(item, ensure_ascii=False), flush=True)

    available = [
        item for item in report["results"]
        if item.get("status") == "authenticated_streaming_audio_available"
    ]
    report["status"] = "at_least_one_current_portal_corpus_accessible" if available else "no_current_portal_corpus_access_confirmed"
    report["finished_unix"] = int(time.time())
    Path("portal-large-gemara-probe.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("PORTAL_LARGE_GEMARA_REPORT", json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
