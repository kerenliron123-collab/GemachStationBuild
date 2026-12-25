#!/usr/bin/env python3
"""Relocate Stage-C train/validation TSV audio paths into a downloaded artifact tree."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path


def relocate_manifest(source: Path, audio_root: Path, destination: Path) -> int:
    audio_root = audio_root.resolve()
    with source.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle, delimiter="\t")
        required = {"path", "duration", "transcription_raw", "recording_hash", "domain"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Manifest is missing columns: {sorted(missing)}")
        columns = list(reader.fieldnames or [])
        rows = list(reader)
    # Upstream GigaAM AudioDataset reads its text target from the literal TSV
    # column name "transcription". Stage-C stores the auditable source column
    # as "transcription_raw"; write both to preserve provenance and satisfy GigaAM.
    if "transcription" not in columns:
        columns.append("transcription")

    for index, row in enumerate(rows, 1):
        audio_path = (audio_root / Path(row["path"]).name).resolve()
        if not audio_path.is_relative_to(audio_root):
            raise ValueError(f"Unsafe audio path in row {index}.")
        if not audio_path.is_file():
            raise FileNotFoundError(f"Audio file missing for row {index}: {audio_path}")
        row["path"] = str(audio_path)
        row["transcription"] = row["transcription_raw"]

    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--audio-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    count = relocate_manifest(args.input, args.audio_root, args.output)
    print(f"RELOCATED_MANIFEST: {args.output} | rows={count} | audio_root={args.audio_root.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
