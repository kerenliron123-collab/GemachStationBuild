#!/usr/bin/env python3
"""Fail-closed metadata-only source/entry overlap audit between Portal Train and Eval.

This checks all original Train rows against all Eval rows. It never reads audio or
transcript/text content and never treats unmatched filenames as proof of recording
independence. The only decisive recording identity would be a canonical source
asset ID or a full original-audio content hash.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


def norm(value: Any) -> str:
    if value is None:
        return ""
    return " ".join(str(value).strip().casefold().split())


def normalized_stem(value: Any) -> str:
    text = norm(value)
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text).replace("\\", "/").rsplit("/", 1)[-1]
    text = re.sub(r"\.[^.]+$", "", text)
    return re.sub(r"[^a-z0-9א-ת]+", "", text)


def read_manifest(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid_json:{path}:{line_no}") from exc
            if not isinstance(record, dict):
                raise ValueError(f"row_not_object:{path}:{line_no}")
            rows.append(record)
    if not rows:
        raise ValueError(f"manifest_empty:{path}")
    return rows


def identity_values(record: dict[str, Any]) -> tuple[str, str, str]:
    identity = record.get("identity") if isinstance(record.get("identity"), dict) else {}
    metadata = record.get("metadata") if isinstance(record.get("metadata"), dict) else {}
    source = norm(record.get("source") or identity.get("source") or metadata.get("source"))
    entry = norm(record.get("entry_id") or record.get("source_entry_id")
                 or identity.get("entry_id") or identity.get("source_entry_id")
                 or metadata.get("entry_id") or metadata.get("source_entry_id"))
    creator = norm(record.get("creator") or identity.get("creator") or metadata.get("creator"))
    return source, entry, creator


def interval_values(record: dict[str, Any]) -> tuple[float | None, float | None]:
    identity = record.get("identity") if isinstance(record.get("identity"), dict) else {}
    seek = identity.get("seek")
    duration = identity.get("duration")
    try:
        start = float(seek)
        span = float(duration)
    except (TypeError, ValueError):
        return None, None
    if start < 0 or span <= 0:
        return None, None
    return start, span


def merge_intervals(intervals: list[tuple[float, float]]) -> list[tuple[float, float]]:
    merged: list[list[float]] = []
    for start, end in sorted(intervals):
        if not merged or start > merged[-1][1] + 1e-6:
            merged.append([start, end])
        else:
            merged[-1][1] = max(merged[-1][1], end)
    return [(start, end) for start, end in merged]


def interval_intersection_seconds(start: float, end: float,
                                  intervals: list[tuple[float, float]]) -> float:
    return sum(max(0.0, min(end, other_end) - max(start, other_start))
               for other_start, other_end in intervals)


def audit(train_rows: list[dict[str, Any]], eval_rows: list[dict[str, Any]]) -> dict[str, Any]:
    train_sources = set()
    train_entries = set()
    train_stems: dict[str, set[str]] = defaultdict(set)
    train_creator_counts = Counter()
    train_missing_identity = 0
    train_intervals_raw: dict[str, list[tuple[float, float]]] = defaultdict(list)
    train_windows = set()

    for row in train_rows:
        source, entry, creator = identity_values(row)
        if source:
            train_sources.add(source)
            stem = normalized_stem(source)
            if stem:
                train_stems[stem].add(source)
        if entry:
            train_entries.add(entry)
        else:
            train_missing_identity += 1
        if creator:
            train_creator_counts[creator] += 1
        start, duration = interval_values(row)
        if source and start is not None and duration is not None:
            train_intervals_raw[source].append((start, start + duration))
            train_windows.add((source, round(start, 6), round(duration, 6)))

    train_intervals = {
        source: merge_intervals(intervals)
        for source, intervals in train_intervals_raw.items()
    }

    examined = []
    group_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    row_counts = Counter()
    exact_window_rows = 0
    temporal_overlap_rows = 0
    temporally_disjoint_shared_source_rows = 0
    total_eval_duration = 0.0
    total_eval_temporal_overlap = 0.0

    for record in eval_rows:
        source, entry, creator = identity_values(record)
        reasons = []
        if source and source in train_sources:
            reasons.append("source_exact_match_train")
        if entry and entry in train_entries:
            reasons.append("entry_id_exact_match_train")
        stem = normalized_stem(source)
        if stem and stem in train_stems and source not in train_sources:
            reasons.append("source_normalized_stem_match_train")

        start, duration = interval_values(record)
        overlap_seconds = 0.0
        exact_window = False
        if source and start is not None and duration is not None:
            total_eval_duration += duration
            overlap_seconds = min(
                duration,
                interval_intersection_seconds(start, start + duration, train_intervals.get(source, [])),
            )
            total_eval_temporal_overlap += overlap_seconds
            exact_window = (source, round(start, 6), round(duration, 6)) in train_windows
            if exact_window:
                exact_window_rows += 1
            if overlap_seconds > 1e-6:
                temporal_overlap_rows += 1
            elif source in train_sources:
                temporally_disjoint_shared_source_rows += 1

        status = "overlap_detected" if reasons else (
            "pending_missing_source_identity" if not source else "pending_crosswalk_required"
        )
        identity = record.get("identity") if isinstance(record.get("identity"), dict) else {}
        row = {
            "eval_row_index": record.get("row_index"),
            "source": source,
            "entry_id": entry,
            "creator": creator,
            "seek": start,
            "duration": duration,
            "train_temporal_overlap_seconds": round(overlap_seconds, 6),
            "exact_source_seek_duration_window_match": exact_window,
            "overlap_status": status,
            "match_reasons": sorted(set(reasons)),
        }
        group_key = source or (f"entry:{entry}" if entry else f"unidentified:{record.get('row_index')}")
        group_rows[group_key].append(row)
        examined.append(row)
        row_counts[status] += 1

    group_report = []
    for key, rows in sorted(group_rows.items()):
        matched = sum(row["overlap_status"] == "overlap_detected" for row in rows)
        status = "overlap_detected" if matched else (
            "pending_missing_source_identity" if any(
                row["overlap_status"] == "pending_missing_source_identity" for row in rows
            ) else "pending_crosswalk_required"
        )
        group_report.append({
            "source": key,
            "eval_rows": len(rows),
            "status": status,
            "matched_rows": matched,
            "entry_ids": sorted({row["entry_id"] for row in rows if row["entry_id"]}),
            "match_reasons": sorted({reason for row in rows for reason in row["match_reasons"]}),
            "temporal_overlap_rows": sum(row["train_temporal_overlap_seconds"] > 1e-6 for row in rows),
            "temporal_overlap_seconds": round(sum(row["train_temporal_overlap_seconds"] for row in rows), 6),
        })

    group_counts = Counter(row["status"] for row in group_report)
    pending_groups = [row for row in group_report if row["status"] != "overlap_detected"]
    return {
        "status": "complete_train_eval_metadata_overlap_audit_fail_closed",
        "train_rows_examined": len(train_rows),
        "eval_rows_examined": len(eval_rows),
        "train_unique_sources": len(train_sources),
        "train_unique_entry_ids": len(train_entries),
        "eval_unique_source_groups": len(group_rows),
        "train_rows_without_entry_identity": train_missing_identity,
        "train_creator_value_counts": dict(sorted(train_creator_counts.items())),
        "eval_creator_value_counts": dict(sorted(Counter(row["creator"] for row in examined if row["creator"]).items())),
        "eval_row_status_counts": dict(sorted(row_counts.items())),
        "eval_source_group_status_counts": dict(sorted(group_counts.items())),
        "exact_source_overlap_rows": sum("source_exact_match_train" in row["match_reasons"] for row in examined),
        "exact_entry_id_overlap_rows": sum("entry_id_exact_match_train" in row["match_reasons"] for row in examined),
        "exact_source_and_entry_id_overlap_rows": sum(
            "source_exact_match_train" in row["match_reasons"] and
            "entry_id_exact_match_train" in row["match_reasons"] for row in examined
        ),
        "additional_normalized_stem_overlap_rows": sum("source_normalized_stem_match_train" in row["match_reasons"] for row in examined),
        "exact_source_seek_duration_window_overlap_rows": exact_window_rows,
        "eval_temporally_overlapping_rows": temporal_overlap_rows,
        "eval_temporally_disjoint_rows_with_shared_source": temporally_disjoint_shared_source_rows,
        "eval_total_duration_seconds": round(total_eval_duration, 6),
        "eval_duration_overlapping_train_seconds": round(total_eval_temporal_overlap, 6),
        "eval_duration_overlap_fraction": (
            round(total_eval_temporal_overlap / total_eval_duration, 8)
            if total_eval_duration > 0 else None
        ),
        "pending_group_count": len(pending_groups),
        "pending_row_count": sum(row["eval_rows"] for row in pending_groups),
        "groups": group_report,
        "rows": examined,
        "no_recording_independence_claimed": True,
        "ready_for_human_review": False,
        "note": (
            "This compares every official Portal Train row with every Eval row using source filenames, "
            "derived entry IDs, normalized filename stems, and source seek/duration intervals. "
            "A shared source filename and derived entry ID establish shared source-recording lineage. "
            "Temporal interval overlap quantifies reused time ranges; a non-overlapping interval is still "
            "from the same recording and is not an independent recording. Different or unmatched filenames "
            "do not prove independent recordings because audio hashes and an authoritative original-asset "
            "registry are absent. No audio or transcript/text content is read."
        ),
    }


def write_outputs(outdir: Path, report: dict[str, Any]) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "portal_train_eval_overlap.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (outdir / "portal_train_eval_pending_groups.csv").open("w", encoding="utf-8", newline="") as handle:
        fields = ["source", "eval_rows", "status", "matched_rows", "entry_ids", "match_reasons",
                  "temporal_overlap_rows", "temporal_overlap_seconds"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for group in report["groups"]:
            if group["status"] != "overlap_detected":
                writer.writerow({
                    **group,
                    "entry_ids": ";".join(group["entry_ids"]),
                    "match_reasons": ";".join(group["match_reasons"]),
                })


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-manifest", type=Path, required=True)
    parser.add_argument("--eval-manifest", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    train_rows = read_manifest(args.train_manifest)
    eval_rows = read_manifest(args.eval_manifest)
    report = audit(train_rows, eval_rows)
    write_outputs(args.output_dir, report)
    summary = {key: value for key, value in report.items() if key not in {"groups", "rows"}}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
