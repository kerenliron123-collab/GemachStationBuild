#!/usr/bin/env python3
"""Fail-closed overlap audit between old Stage-C splits/import and a new Portal manifest.

Exact identity/audio matches are excluded as overlap. A non-match alone never proves
independence; unmatched groups stay pending until an authoritative crosswalk exists.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


def norm(value: Any) -> str:
    if value is None:
        return ""
    return " ".join(str(value).strip().casefold().split())


def digest20(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()[:20]


def read_rows(path: Path) -> list[dict[str, Any]]:
    if path.suffix.lower() == ".tsv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
    else:
        rows = []
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid_json:{path}:{line_no}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"row_not_object:{path}:{line_no}")
            rows.append(row)
    if not rows:
        raise ValueError(f"manifest_empty:{path}")
    return rows


def _metadata(row: dict[str, Any]) -> dict[str, Any]:
    value = row.get("metadata")
    return value if isinstance(value, dict) else {}


def audio_sha(row: dict[str, Any]) -> str:
    declared = row.get("audio_sha256") or row.get("audio_chunk_sha256")
    if isinstance(declared, str) and len(declared.strip()) == 64:
        return declared.strip().lower()
    audio = row.get("audio") if isinstance(row.get("audio"), dict) else {}
    raw = audio.get("bytes")
    if isinstance(raw, (bytes, bytearray)) and raw:
        return hashlib.sha256(raw).hexdigest()
    path_value = row.get("audio_path") or row.get("path") or audio.get("path")
    if isinstance(path_value, str) and Path(path_value).is_file():
        return hashlib.sha256(Path(path_value).read_bytes()).hexdigest()
    return ""


def source_audio_sha(row: dict[str, Any]) -> str:
    meta = _metadata(row)
    value = row.get("source_audio_sha256") or meta.get("source_audio_sha256")
    if isinstance(value, str) and len(value.strip()) == 64:
        return value.strip().lower()
    return ""


def collect_old(
    paths: dict[str, Path],
    import_path: Path | None = None,
) -> dict[str, Any]:
    if set(paths) != {"train", "validation", "test"}:
        raise ValueError("old_train_validation_test_manifests_required")

    old_sources: set[str] = set()
    old_recording_hashes: set[str] = set()
    old_recording_ids: set[str] = set()
    old_entry_ids: set[str] = set()
    old_audio_hashes: set[str] = set()
    old_source_audio_hashes: set[str] = set()
    counts: dict[str, int] = {}

    def add_row(row: dict[str, Any]) -> None:
        meta = _metadata(row)
        source = norm(row.get("source") or meta.get("source"))
        dataset = norm(row.get("dataset") or row.get("source_dataset") or meta.get("dataset"))
        stored_recording_hash = norm(row.get("recording_hash"))
        if source:
            old_sources.add(source)
        if stored_recording_hash:
            old_recording_hashes.add(stored_recording_hash)

        recording_id = norm(row.get("recording_id") or meta.get("recording_id"))
        if not recording_id and dataset and source:
            # This matches Stage-C prepare(): digest20("recording:" + dataset + "::" + source).
            recording_id = f"{dataset}::{source}"
        if recording_id:
            old_recording_ids.add(recording_id)
            old_recording_hashes.add(digest20("recording:" + recording_id))

        entry_id = norm(
            row.get("source_entry_id") or row.get("entry_id")
            or meta.get("source_entry_id") or meta.get("entry_id")
        )
        if entry_id:
            old_entry_ids.add(entry_id)

        fingerprint = audio_sha(row)
        if fingerprint:
            old_audio_hashes.add(fingerprint)
        source_fingerprint = source_audio_sha(row)
        if source_fingerprint:
            old_source_audio_hashes.add(source_fingerprint)

    for split, path in paths.items():
        rows = read_rows(path)
        counts[split] = len(rows)
        for row in rows:
            add_row(row)

    import_counts: dict[str, int] = {
        "rows": 0,
        "unique_sources": 0,
        "unique_recording_ids": 0,
        "unique_source_entry_ids": 0,
        "unique_source_audio_sha256": 0,
    }
    if import_path is not None:
        import_rows = read_rows(import_path)
        import_counts = {
            "rows": len(import_rows),
            "unique_sources": len({
                norm(row.get("source") or _metadata(row).get("source"))
                for row in import_rows
                if norm(row.get("source") or _metadata(row).get("source"))
            }),
            "unique_recording_ids": len({
                norm(row.get("recording_id") or _metadata(row).get("recording_id"))
                for row in import_rows
                if norm(row.get("recording_id") or _metadata(row).get("recording_id"))
            }),
            "unique_source_entry_ids": len({
                norm(row.get("source_entry_id") or row.get("entry_id")
                     or _metadata(row).get("source_entry_id") or _metadata(row).get("entry_id"))
                for row in import_rows
                if norm(row.get("source_entry_id") or row.get("entry_id")
                         or _metadata(row).get("source_entry_id") or _metadata(row).get("entry_id"))
            }),
            "unique_source_audio_sha256": len({
                source_audio_sha(row) for row in import_rows if source_audio_sha(row)
            }),
        }
        # Import manifest retains original entry IDs and source-file hashes that
        # are omitted by the reduced split TSV/JSONL files.
        for row in import_rows:
            add_row(row)

    return {
        "counts": counts,
        "import_counts": import_counts,
        "sources": old_sources,
        "recording_hashes": old_recording_hashes,
        "recording_ids": old_recording_ids,
        "entry_ids": old_entry_ids,
        "audio_hashes": old_audio_hashes,
        "source_audio_hashes": old_source_audio_hashes,
    }


def inspect_new_row(row: dict[str, Any], old: dict[str, Any]) -> dict[str, Any]:
    meta = _metadata(row)
    source = norm(row.get("source") or meta.get("source"))
    source_id = norm(row.get("source_id") or meta.get("source_id"))
    entry_id = norm(row.get("source_entry_id") or row.get("entry_id")
                    or meta.get("source_entry_id") or meta.get("entry_id"))
    recording_id = norm(row.get("recording_id") or meta.get("recording_id"))
    lesson_id = norm(meta.get("id") or row.get("lesson_id"))
    new_id = norm(row.get("id") or entry_id or meta.get("entry_id"))
    fingerprint = audio_sha(row)
    original_fingerprint = source_audio_sha(row)

    matches: list[str] = []
    if source and source in old["sources"]:
        matches.append("source_exact_match")
    if source_id and (
        source_id in old["recording_ids"]
        or source_id in old["sources"]
        or source_id in old["entry_ids"]
    ):
        matches.append("source_id_exact_match")
    if recording_id and recording_id in old["recording_ids"]:
        matches.append("recording_id_exact_match")
    if entry_id and entry_id in old["entry_ids"]:
        matches.append("source_entry_id_exact_match")
    if fingerprint and fingerprint in old["audio_hashes"]:
        matches.append("audio_chunk_sha256_exact_match")
    if original_fingerprint and original_fingerprint in old["source_audio_hashes"]:
        matches.append("source_audio_sha256_exact_match")

    # Reconstruct Stage-C recording hashes if the new source is the same original
    # source filename. A hit is decisive; a miss is not proof of independence.
    source_keys = {value for value in (source, source_id, recording_id) if value}
    old_datasets = {
        record_id.split("::", 1)[0]
        for record_id in old["recording_ids"]
        if "::" in record_id
    }
    for source_key in source_keys:
        for old_dataset in old_datasets:
            candidate = f"{old_dataset}::{source_key}"
            if digest20("recording:" + candidate) in old["recording_hashes"]:
                matches.append("reconstructed_recording_hash_match")
                break

    group = source_id or recording_id or lesson_id or source
    stable_identity = bool(source_id or recording_id or source or lesson_id)
    if matches:
        overlap_status = "overlap_detected"
    elif not stable_identity:
        overlap_status = "pending_missing_identity"
    else:
        overlap_status = "pending_crosswalk_required"

    return {
        "id": new_id,
        "group_key": group,
        "source": source,
        "source_id": source_id,
        "recording_id": recording_id,
        "entry_id": entry_id,
        "lesson_id": lesson_id,
        "audio_chunk_sha256": fingerprint,
        "source_audio_sha256": original_fingerprint,
        "overlap_status": overlap_status,
        "match_reasons": sorted(set(matches)),
        "eligible_for_review_queue": False,
    }


def audit_overlap(
    old_train: Path,
    old_validation: Path,
    old_test: Path,
    new_manifest: Path,
    old_import: Path | None = None,
) -> dict[str, Any]:
    old = collect_old(
        {"train": old_train, "validation": old_validation, "test": old_test},
        import_path=old_import,
    )
    new_rows = read_rows(new_manifest)
    examined = [inspect_new_row(row, old) for row in new_rows]

    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in examined:
        key = row["group_key"] or f"unidentified:{row['id']}"
        groups[key].append(row)

    group_reports = []
    for key, rows in sorted(groups.items()):
        states = {row["overlap_status"] for row in rows}
        if "overlap_detected" in states:
            group_state = "overlap_detected"
        elif "pending_missing_identity" in states:
            group_state = "pending_missing_identity"
        else:
            group_state = "pending_crosswalk_required"
        group_reports.append({
            "group_key": key,
            "rows": len(rows),
            "status": group_state,
            "matched_rows": sum(row["overlap_status"] == "overlap_detected" for row in rows),
            "reasons": sorted({reason for row in rows for reason in row["match_reasons"]}),
        })

    counts = Counter(row["overlap_status"] for row in examined)
    return {
        "status": "overlap_audit_completed_with_fail_closed_pending",
        "old_split_counts": old["counts"],
        "old_import_counts": old["import_counts"],
        "old_unique_sources": len(old["sources"]),
        "old_unique_recording_ids": len(old["recording_ids"]),
        "old_unique_recording_hashes": len(old["recording_hashes"]),
        "old_unique_entry_ids": len(old["entry_ids"]),
        "old_audio_chunk_hashes_available": len(old["audio_hashes"]),
        "old_source_audio_hashes_available": len(old["source_audio_hashes"]),
        "new_rows_examined": len(examined),
        "new_source_groups": len(groups),
        "new_row_status_counts": dict(sorted(counts.items())),
        "source_group_status_counts": dict(sorted(Counter(x["status"] for x in group_reports).items())),
        "groups": group_reports,
        "rows": examined,
        "no_overlap_claimed": False,
        "ready_for_human_review": False,
        "note": (
            "Exact source/recording/entry/audio matches are excluded as overlap. "
            "Non-matching groups remain pending until an authoritative crosswalk proves "
            "that Portal source/source_id values map to independent recordings. "
            "This report alone cannot approve a test set or rights."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--old-train", type=Path, required=True)
    parser.add_argument("--old-validation", type=Path, required=True)
    parser.add_argument("--old-test", type=Path, required=True)
    parser.add_argument("--old-import", type=Path,
                        help="Optional complete original Stage-C portal_gemara.jsonl, retaining source_entry_id and source_audio_sha256.")
    parser.add_argument("--new-manifest", type=Path, required=True,
                        help="JSONL from the newly authorized Portal dataset; retain source/source_id/entry_id metadata.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = audit_overlap(
        args.old_train, args.old_validation, args.old_test, args.new_manifest,
        old_import=args.old_import,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k not in {"rows", "groups"}}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
