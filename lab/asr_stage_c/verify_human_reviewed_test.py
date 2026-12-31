#!/usr/bin/env python3
"""Fail-closed gate for fresh, recording-disjoint, human-reviewed ASR test labels.

The audio-only manifest contains no reference text and is the only manifest that
may be passed to inference. The separate reference file is for post-inference
scoring only. This tool never runs a model or changes model weights.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

DOMAINS = {"gemara_shiur", "gemara_reading", "tosafot_reading", "tanakh_reading", "torah_reading"}
SPLITS = {"train", "validation", "test"}
REVIEW_METHODS = {"listen_and_correct", "listen_verified_verbatim", "double_review_adjudicated"}


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _nonempty(row: dict[str, Any], key: str) -> str:
    value = row.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"missing_or_empty_{key}")
    return value.strip()


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid_json_line_{line_number}: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"line_{line_number}_must_be_an_object")
        row["_line"] = line_number
        rows.append(row)
    if not rows:
        raise ValueError("empty_manifest")
    return rows


def _review_timestamp(value: Any) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("human_review_missing_reviewed_at")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("human_review_invalid_reviewed_at") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("human_review_reviewed_at_must_include_timezone")


def _resolve_audio(row: dict[str, Any], root: Path | None) -> Path:
    raw = Path(_nonempty(row, "path"))
    candidate = raw if raw.is_file() else (root / raw if root else raw)
    if not candidate.is_file():
        raise ValueError(f"missing_audio_file:{row.get('id', '?')}:{row.get('path', '')}")
    return candidate


def verify_manifest(
    manifest: Path,
    *,
    audio_root: Path | None = None,
    min_test_clips: int = 1,
    min_test_recordings: int = 1,
    require_speaker_disjoint: bool = False,
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    if min_test_clips < 1:
        raise ValueError("min_test_clips_must_be_at_least_1")
    if min_test_recordings < 1:
        raise ValueError("min_test_recordings_must_be_at_least_1")

    rows = _read_jsonl(manifest)
    ids: set[str] = set()
    audio_hashes: set[str] = set()
    by_split: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for row in rows:
        identifier = _nonempty(row, "id")
        if identifier in ids:
            raise ValueError(f"duplicate_id:{identifier}")
        ids.add(identifier)

        split = _nonempty(row, "split")
        if split not in SPLITS:
            raise ValueError(f"invalid_split:{identifier}:{split}")

        domain = _nonempty(row, "domain")
        if domain not in DOMAINS:
            raise ValueError(f"invalid_domain:{identifier}:{domain}")

        _nonempty(row, "dataset")
        _nonempty(row, "source")
        _nonempty(row, "license")
        _nonempty(row, "recording_hash")
        if row.get("rights_confirmed") is not True:
            raise ValueError(f"rights_not_explicitly_confirmed:{identifier}")

        duration = row.get("duration_seconds")
        if not isinstance(duration, (int, float)) or isinstance(duration, bool) or not 0.5 <= float(duration) <= 20.0:
            raise ValueError(f"invalid_duration:{identifier}")

        path = _resolve_audio(row, audio_root)
        actual_audio_hash = sha256_bytes(path.read_bytes())
        declared_audio_hash = _nonempty(row, "audio_sha256").lower()
        if len(declared_audio_hash) != 64 or actual_audio_hash != declared_audio_hash:
            raise ValueError(f"audio_sha256_mismatch:{identifier}")
        if actual_audio_hash in audio_hashes:
            raise ValueError(f"duplicate_audio_content:{identifier}")
        audio_hashes.add(actual_audio_hash)

        row["_resolved_audio"] = str(path.resolve())
        row["_actual_audio_sha256"] = actual_audio_hash
        by_split[split].append(row)

        if split == "test":
            reference = row.get("reference")
            if not isinstance(reference, str) or not reference.strip():
                raise ValueError(f"test_reference_missing:{identifier}")
            reference = reference.strip()
            reference_hash = sha256_text(reference)
            declared_reference_hash = _nonempty(row, "reference_sha256").lower()
            if len(declared_reference_hash) != 64 or reference_hash != declared_reference_hash:
                raise ValueError(f"reference_sha256_mismatch:{identifier}")

            review = row.get("human_review")
            if not isinstance(review, dict):
                raise ValueError(f"human_review_record_missing:{identifier}")
            if review.get("status") != "approved":
                raise ValueError(f"human_review_not_approved:{identifier}")
            _nonempty(review, "reviewer_id")
            _review_timestamp(review.get("reviewed_at"))
            if review.get("method") not in REVIEW_METHODS:
                raise ValueError(f"human_review_method_invalid:{identifier}")
            for field in ("listened_to_full_clip", "transcript_checked_against_audio", "asr_suggestion_hidden"):
                if review.get(field) is not True:
                    raise ValueError(f"human_review_{field}_not_confirmed:{identifier}")
            if str(review.get("audio_sha256", "")).lower() != actual_audio_hash:
                raise ValueError(f"human_review_audio_hash_mismatch:{identifier}")
            if str(review.get("reference_sha256", "")).lower() != reference_hash:
                raise ValueError(f"human_review_reference_hash_mismatch:{identifier}")

    if len(by_split["test"]) < min_test_clips:
        raise ValueError(f"insufficient_human_reviewed_test_clips:{len(by_split['test'])}<{min_test_clips}")
    for split in SPLITS:
        if not by_split[split]:
            raise ValueError(f"missing_split:{split}")

    recording_sets = {
        split: {_nonempty(row, "recording_hash") for row in split_rows}
        for split, split_rows in by_split.items()
    }
    if len(recording_sets["test"]) < min_test_recordings:
        raise ValueError(
            f"insufficient_human_reviewed_test_recordings:{len(recording_sets['test'])}<{min_test_recordings}"
        )
    for left, right in (("train", "validation"), ("train", "test"), ("validation", "test")):
        overlap = recording_sets[left] & recording_sets[right]
        if overlap:
            raise ValueError(f"recording_overlap:{left}:{right}:{sorted(overlap)[:3]}")

    if require_speaker_disjoint:
        speaker_sets = {}
        for split, split_rows in by_split.items():
            speaker_sets[split] = {
                _nonempty(row, "speaker_hash") for row in split_rows
            }
        for left, right in (("train", "validation"), ("train", "test"), ("validation", "test")):
            overlap = speaker_sets[left] & speaker_sets[right]
            if overlap:
                raise ValueError(f"speaker_overlap:{left}:{right}:{sorted(overlap)[:3]}")

    test_rows = sorted(by_split["test"], key=lambda row: row["id"])
    audio_only = []
    references = []
    for row in test_rows:
        review = row["human_review"]
        audio_only.append({
            "id": row["id"],
            "path": row["_resolved_audio"],
            "duration_seconds": float(row["duration_seconds"]),
            "domain": row["domain"],
            "recording_hash": row["recording_hash"],
            "audio_sha256": row["_actual_audio_sha256"],
        })
        reference = row["reference"].strip()
        references.append({
            "id": row["id"],
            "reference": reference,
            "reference_sha256": sha256_text(reference),
            "human_review": {
                "reviewer_id": review["reviewer_id"],
                "reviewed_at": review["reviewed_at"],
                "method": review["method"],
                "audio_sha256": review["audio_sha256"],
            },
        })

    domains = Counter(row["domain"] for row in test_rows)
    summary = {
        "status": "human_reviewed_test_gate_passed",
        "manifest": manifest.name,
        "split_counts": {split: len(by_split[split]) for split in sorted(SPLITS)},
        "test_clips": len(test_rows),
        "test_recording_groups": len(recording_sets["test"]),
        "minimum_test_recording_groups": min_test_recordings,
        "test_domains": dict(sorted(domains.items())),
        "recording_disjoint": True,
        "speaker_disjoint": bool(require_speaker_disjoint),
        "all_test_labels_human_reviewed": True,
        "all_test_audio_sha256_verified": True,
        "all_test_reference_sha256_verified": True,
        "audio_only_manifest_excludes_reference_text": True,
        "model_weights_changed": False,
        "note": "Passes manifest/label integrity only. It does not certify ASR improvement or authorize production changes.",
    }
    return summary, audio_only, references


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True, help="JSONL containing train/validation/test rows and human-review evidence for every test row.")
    parser.add_argument("--audio-root", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--min-test-clips", type=int, default=1)
    parser.add_argument("--min-test-recordings", type=int, default=20, help="Require at least this many distinct recording_hash groups in the blind test (default: 20).")
    parser.add_argument("--require-speaker-disjoint", action="store_true")
    args = parser.parse_args()

    summary, audio_only, references = verify_manifest(
        args.manifest,
        audio_root=args.audio_root,
        min_test_clips=args.min_test_clips,
        min_test_recordings=args.min_test_recordings,
        require_speaker_disjoint=args.require_speaker_disjoint,
    )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "test_audio_only.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in audio_only),
        encoding="utf-8",
    )
    (args.output_dir / "test_references_for_scoring_only.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in references),
        encoding="utf-8",
    )
    (args.output_dir / "human_review_gate_report.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
