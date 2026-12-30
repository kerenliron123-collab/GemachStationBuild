#!/usr/bin/env python3
"""Verify that the recovered Stage-C import maps one-to-one to three clean splits."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path
from typing import Any


def norm(value: Any) -> str:
    if value is None:
        return ""
    return " ".join(str(value).strip().casefold().split())


def first(*values: Any) -> Any:
    return next((value for value in values if value is not None and str(value).strip()), None)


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


def audio_path(row: dict[str, Any]) -> str:
    audio = row.get("audio") if isinstance(row.get("audio"), dict) else {}
    value = first(row.get("audio_path"), row.get("path"), audio.get("path"))
    return str(value) if value else ""


def row_identity(row: dict[str, Any]) -> dict[str, str]:
    dataset = norm(first(row.get("dataset"), row.get("source_dataset")))
    source = norm(row.get("source"))
    recording_id_raw = first(row.get("recording_id"))
    recording_id = norm(recording_id_raw)
    entry_id = norm(first(row.get("source_entry_id"), row.get("entry_id")))
    source_audio_sha = norm(row.get("source_audio_sha256"))
    recording_hash = norm(row.get("recording_hash"))
    if not recording_hash and recording_id_raw:
        # Stage-C hashes the original case-sensitive recording_id string.
        recording_hash = digest20("recording:" + str(recording_id_raw).strip())
    return {
        "dataset": dataset,
        "source": source,
        "recording_id": recording_id,
        "recording_hash": recording_hash,
        "entry_id": entry_id,
        "source_audio_sha256": source_audio_sha,
    }


def verify_integrity(
    train_path: Path,
    validation_path: Path,
    test_path: Path,
    import_path: Path,
    audio_root: Path | None = None,
) -> dict[str, Any]:
    split_paths = {
        "train": train_path,
        "validation": validation_path,
        "test": test_path,
    }
    import_rows = read_rows(import_path)
    errors: list[str] = []
    split_counts: dict[str, int] = {}
    split_by_name: dict[str, dict[str, Any]] = {}
    split_identity_values: dict[tuple[str, str], set[str]] = defaultdict(set)
    audio_hash_to_splits: dict[str, set[str]] = defaultdict(set)
    audio_hash_to_paths: dict[str, list[tuple[str, str]]] = defaultdict(list)
    speaker_to_splits: dict[str, set[str]] = defaultdict(set)
    audio_files_verified = 0

    # Each chunk filename must appear exactly once across the three split manifests.
    for split, path in split_paths.items():
        rows = read_rows(path)
        split_counts[split] = len(rows)
        for row_no, row in enumerate(rows, 1):
            path_value = audio_path(row)
            if not path_value:
                errors.append(f"{split}:row_{row_no}:missing_audio_path")
                continue
            basename = Path(path_value).name
            if not basename:
                errors.append(f"{split}:row_{row_no}:empty_audio_basename")
                continue
            if basename in split_by_name:
                previous = split_by_name[basename]["split"]
                errors.append(f"duplicate_chunk_path:{basename}:{previous}:{split}")
                continue
            split_by_name[basename] = {"split": split, "row": row}

            identity = row_identity(row)
            for key in ("recording_hash", "recording_id", "entry_id", "source_audio_sha256"):
                value = identity[key]
                if value:
                    split_identity_values[(key, value)].add(split)
            if identity["dataset"] and identity["source"]:
                split_identity_values[("dataset_source", identity["dataset"] + "::" + identity["source"])].add(split)

            speaker = norm(first(row.get("speaker_id"), row.get("speaker_hash"), row.get("teacher_id")))
            if speaker:
                speaker_to_splits[speaker].add(split)

            if audio_root is not None:
                candidate = audio_root / basename
                if not candidate.is_file():
                    errors.append(f"{split}:missing_audio_file:{basename}")
                else:
                    chunk_hash = hashlib.sha256(candidate.read_bytes()).hexdigest()
                    audio_hash_to_splits[chunk_hash].add(split)
                    audio_hash_to_paths[chunk_hash].append((split, basename))
                    audio_files_verified += 1

    # Original import paths map the segment-level split files to original source identity.
    import_by_name: dict[str, dict[str, Any]] = {}
    for row_no, row in enumerate(import_rows, 1):
        path_value = audio_path(row)
        if not path_value:
            errors.append(f"import:row_{row_no}:missing_audio_path")
            continue
        basename = Path(path_value).name
        if basename in import_by_name:
            errors.append(f"duplicate_import_chunk_path:{basename}")
            continue
        import_by_name[basename] = row
        identity = row_identity(row)
        missing = [key for key in ("dataset", "source", "recording_id", "entry_id", "source_audio_sha256") if not identity[key]]
        if missing:
            errors.append(f"import:row_{row_no}:missing_identity:{','.join(missing)}")

    split_names = set(split_by_name)
    import_names = set(import_by_name)
    missing_from_splits = sorted(import_names - split_names)
    extra_in_splits = sorted(split_names - import_names)
    for name in missing_from_splits:
        errors.append(f"import_chunk_absent_from_splits:{name}")
    for name in extra_in_splits:
        errors.append(f"split_chunk_absent_from_import:{name}")

    matched = sorted(import_names & split_names)
    for basename in matched:
        imported = row_identity(import_by_name[basename])
        split_row = split_by_name[basename]["row"]
        split_identity = row_identity(split_row)
        split_name = split_by_name[basename]["split"]

        # The split manifests intentionally omit source-entry/source-audio fields;
        # compare fields they do carry and recompute the expected recording hash.
        for field in ("dataset", "source", "recording_hash"):
            if not split_identity[field] or split_identity[field] != imported[field]:
                errors.append(f"{split_name}:identity_mismatch:{basename}:{field}")
        # Reattach identifiers omitted by the reduced split files through the unique chunk path.
        for field in ("recording_id", "entry_id", "source_audio_sha256"):
            value = imported[field]
            if value:
                split_identity_values[(field, value)].add(split_name)

    cross_split_collisions = []
    for (kind, value), splits in sorted(split_identity_values.items()):
        if len(splits) > 1:
            cross_split_collisions.append({
                "identity_type": kind,
                "value_hash": hashlib.sha256(value.encode("utf-8")).hexdigest()[:16],
                "splits": sorted(splits),
            })
    for chunk_hash, locations in sorted(audio_hash_to_paths.items()):
        if len(locations) > 1:
            cross_split_collisions.append({
                "identity_type": "audio_chunk_sha256",
                "value_hash": chunk_hash[:16],
                "splits": sorted({split for split, _ in locations}),
            })
    for item in cross_split_collisions:
        errors.append(f"cross_split_identity_collision:{item['identity_type']}:{item['value_hash']}")

    speaker_disjoint = None
    if speaker_to_splits:
        speaker_disjoint = all(len(splits) == 1 for splits in speaker_to_splits.values())
        if not speaker_disjoint:
            errors.append("speaker_overlap_across_splits")

    recording_collisions = {"recording_hash", "recording_id", "dataset_source"}
    split_total = sum(split_counts.values())
    report = {
        "status": "passed" if not errors else "failed",
        "import_rows": len(import_rows),
        "split_counts": split_counts,
        "split_total": split_total,
        "unique_import_chunk_paths": len(import_by_name),
        "unique_split_chunk_paths": len(split_by_name),
        "matched_import_split_chunks": len(matched),
        "missing_from_splits": len(missing_from_splits),
        "extra_in_splits": len(extra_in_splits),
        "import_identity_coverage": {
            key: sum(bool(row_identity(row)[key]) for row in import_rows)
            for key in ("dataset", "source", "recording_id", "entry_id", "source_audio_sha256")
        },
        "unique_recordings": len({
            row_identity(row)["recording_id"] for row in import_rows if row_identity(row)["recording_id"]
        }),
        "unique_source_entries": len({
            row_identity(row)["entry_id"] for row in import_rows if row_identity(row)["entry_id"]
        }),
        "unique_source_audio_sha256": len({
            row_identity(row)["source_audio_sha256"] for row in import_rows if row_identity(row)["source_audio_sha256"]
        }),
        "recording_disjoint": not any(
            item["identity_type"] in recording_collisions for item in cross_split_collisions
        ),
        "source_entry_disjoint": not any(item["identity_type"] == "entry_id" for item in cross_split_collisions),
        "source_audio_disjoint": not any(item["identity_type"] == "source_audio_sha256" for item in cross_split_collisions),
        "speaker_disjoint": speaker_disjoint,
        "audio_file_hashing_enabled": audio_root is not None,
        "audio_files_verified": audio_files_verified,
        "unique_audio_chunk_sha256": len(audio_hash_to_splits),
        "input_manifest_sha256": {
            "train": hashlib.sha256(train_path.read_bytes()).hexdigest(),
            "validation": hashlib.sha256(validation_path.read_bytes()).hexdigest(),
            "test": hashlib.sha256(test_path.read_bytes()).hexdigest(),
            "import": hashlib.sha256(import_path.read_bytes()).hexdigest(),
        },
        "cross_split_collisions": cross_split_collisions,
        "errors": errors,
        "note": (
            "Speaker independence is not claimed when speaker IDs are absent. "
            "A pass validates old-manifest reconciliation and split integrity only; "
            "it does not approve new data, labels, rights or an ASR quality claim."
        ),
    }
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", type=Path, required=True)
    parser.add_argument("--validation", type=Path, required=True)
    parser.add_argument("--test", type=Path, required=True)
    parser.add_argument("--import-manifest", type=Path, required=True)
    parser.add_argument("--audio-root", type=Path, help="Optional extracted old Stage-C audio/ directory for exact chunk SHA-256 checks.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = verify_integrity(args.train, args.validation, args.test, args.import_manifest, args.audio_root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "passed" else 2


if __name__ == "__main__":
    raise SystemExit(main())
