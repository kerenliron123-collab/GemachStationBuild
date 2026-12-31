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
    text = re.sub(r"\\.[^.]+$", "", text)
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


def audit(train_rows: list[dict[str, Any]], eval_rows: list[dict[str, Any]]) -> dict[str, Any]:
    train_sources = set()
    train_entries = set()
    train_stems: dict[str, set[str]] = defaultdict(set)
    train_rows_by_source: dict[str, int] = Counter()
    train_rows_by_entry: dict[str, int] = Counter()
    train_creator_counts = Counter()
    train_missing_identity = 0

    for row in train_rows:
        source, entry, creator = identity_values(row)
        if source:
            train_sources.add(source)
            train_rows_by_source[source] += 1
            stem = normalized_stem(source)
            if stem:
                train_stems[stem].add(source)
        if entry:
            train_entries.add(entry)
            train_rows_by_entry[entry] += 1
        else:
            train_missing_identity += 1
        if creator:
            train_creator_counts[creator] += 1

    examined = []
    group_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    row_counts = Counter()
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
        status = "overlap_detected" if reasons else (
            "pending_missing_source_identity" if not source else "pending_crosswalk_required"
        )
        row = {
            "eval_row_index": record.get("row_index"),
            "source": source,
            "entry_id": entry,
            "creator": creator,
            "seek": (record.get("identity") or {}).get("seek") if isinstance(record.get("identity"), dict) else None,
            "duration": (record.get("identity") or {}).get("duration") if isinstance(record.get("identity"), dict) else None,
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
        "additional_normalized_stem_overlap_rows": sum("source_normalized_stem_match_train" in row["match_reasons"] for row in examined),
        "pending_group_count": len(pending_groups),
        "pending_row_count": sum(row["eval_rows"] for row in pending_groups),
        "groups": group_report,
        "rows": examined,
        "no_recording_independence_claimed": True,
        "ready_for_human_review": False,
        "note": (
            "This compares every official Portal Train row with every Eval row using source filenames, "
            "derived entry IDs and a normalized filename-stem check. Exact matches prove shared source "
            "lineage at the dataset-record level. Non-matches do not prove independent audio recordings: "
            "aliases, reused audio under different names, and missing original-audio hashes remain unresolved. "
            "No audio or transcript/text content is read."
        ),
    }


def write_outputs(outdir: Path, report: dict[str, Any]) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "portal_train_eval_overlap.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (outdir / "portal_train_eval_pending_groups.csv").open("w", encoding="utf-8", newline="") as handle:
        fields = ["source", "eval_rows", "status", "matched_rows", "entry_ids", "match_reasons"]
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
