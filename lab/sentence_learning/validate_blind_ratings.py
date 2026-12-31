#!/usr/bin/env python3
"""Fail-closed validation for complete independent blind-review submissions.

This stage reads only the reviewer-facing packet and raw ratings. It never reads
or requires the private arm-mapping key, and it does not reveal model arms.
Each reviewer must submit one complete file containing every blind_id exactly
once. At least two distinct reviewer IDs are required before the ratings can be
locked and passed to apply_blind_reviews.py.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

PACKET_FIELDS = (
    "blind_id", "pair_code", "candidate_label",
    "source_reference", "source_text", "candidate_text",
)
RATING_FIELDS = (
    "blind_id", "reviewer_id", "faithfulness", "clarity",
    "terminology", "approved", "edits_required",
)
SCORE_FIELDS = ("faithfulness", "clarity", "terminology")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.is_file():
        raise ValueError(f"Input file does not exist: {path}")
    rows: list[dict[str, Any]] = []
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            value = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}, line {line_number}: invalid JSON: {exc}") from exc
        if not isinstance(value, dict):
            raise ValueError(f"{path}, line {line_number}: each JSONL row must be an object.")
        rows.append(value)
    if not rows:
        raise ValueError(f"{path}: no rows were found.")
    return rows


def validate_packet(
    packet_rows: list[dict[str, Any]],
    expected_source_count: int = 20,
) -> set[str]:
    expected_source_count = int(expected_source_count)
    if expected_source_count < 1:
        raise ValueError("expected_source_count must be positive.")
    expected_rows = expected_source_count * 2
    if len(packet_rows) != expected_rows:
        raise ValueError(
            f"Blind packet must contain exactly {expected_rows} rows "
            f"({expected_source_count} complete pairs); found {len(packet_rows)}."
        )

    blind_ids: set[str] = set()
    pairs: dict[str, list[dict[str, Any]]] = {}
    for line_number, row in enumerate(packet_rows, 1):
        missing = [field for field in PACKET_FIELDS if field not in row]
        if missing:
            raise ValueError(f"Packet row {line_number}: missing fields: {', '.join(missing)}.")
        for field in PACKET_FIELDS:
            if not isinstance(row[field], str) or not row[field].strip():
                raise ValueError(f"Packet row {line_number}: {field} must be non-empty text.")
        blind_id = row["blind_id"]
        if blind_id in blind_ids:
            raise ValueError(f"Blind packet contains duplicate blind_id {blind_id!r}.")
        blind_ids.add(blind_id)
        if row["candidate_label"] not in ("A", "B"):
            raise ValueError(f"Packet row {line_number}: candidate_label must be A or B.")
        pairs.setdefault(row["pair_code"], []).append(row)

    if len(pairs) != expected_source_count:
        raise ValueError(
            f"Blind packet must contain {expected_source_count} distinct pair codes; "
            f"found {len(pairs)}."
        )
    for pair_code, pair_rows in pairs.items():
        if len(pair_rows) != 2:
            raise ValueError(f"{pair_code}: expected exactly two candidates.")
        if {row["candidate_label"] for row in pair_rows} != {"A", "B"}:
            raise ValueError(f"{pair_code}: expected one A and one B candidate.")
        for field in ("source_reference", "source_text"):
            if len({row[field] for row in pair_rows}) != 1:
                raise ValueError(f"{pair_code}: the two candidates do not share {field}.")
    return blind_ids


def validate_rating_row(row: dict[str, Any], line_number: int, path: Path) -> None:
    missing = [field for field in RATING_FIELDS if field not in row]
    if missing:
        raise ValueError(
            f"{path}, row {line_number}: missing fields: {', '.join(missing)}."
        )
    for field in ("blind_id", "reviewer_id"):
        if not isinstance(row[field], str) or not row[field].strip():
            raise ValueError(f"{path}, row {line_number}: {field} must be non-empty text.")
    for field in SCORE_FIELDS:
        value = row[field]
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 5:
            raise ValueError(
                f"{path}, row {line_number}: {field} must be an integer from 1 to 5."
            )
    if not isinstance(row["approved"], bool):
        raise ValueError(f"{path}, row {line_number}: approved must be a JSON boolean.")
    edits = row["edits_required"]
    if isinstance(edits, bool) or not isinstance(edits, int) or edits < 0:
        raise ValueError(
            f"{path}, row {line_number}: edits_required must be a non-negative integer."
        )


def validate_submissions(
    packet_path: Path,
    rating_paths: list[Path],
    min_reviewers: int = 2,
    expected_source_count: int = 20,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if min_reviewers < 2:
        raise ValueError("At least two independent reviewers are required; min_reviewers cannot be below 2.")
    if len(rating_paths) < min_reviewers:
        raise ValueError(
            f"At least {min_reviewers} separate reviewer files are required; "
            f"received {len(rating_paths)}."
        )

    packet_rows = read_jsonl(packet_path)
    expected_ids = validate_packet(packet_rows, expected_source_count)
    seen_reviewers: set[str] = set()
    combined: list[dict[str, Any]] = []
    reviewer_summaries: list[dict[str, Any]] = []

    for path in rating_paths:
        rows = read_jsonl(path)
        if len(rows) != len(expected_ids):
            raise ValueError(
                f"{path}: expected exactly {len(expected_ids)} ratings; found {len(rows)}."
            )
        reviewer_ids: set[str] = set()
        rated_ids: set[str] = set()
        for line_number, row in enumerate(rows, 1):
            validate_rating_row(row, line_number, path)
            reviewer_ids.add(row["reviewer_id"])
            blind_id = row["blind_id"]
            if blind_id not in expected_ids:
                raise ValueError(f"{path}, row {line_number}: unknown blind_id {blind_id!r}.")
            if blind_id in rated_ids:
                raise ValueError(f"{path}: duplicate rating for blind_id {blind_id!r}.")
            rated_ids.add(blind_id)
        if len(reviewer_ids) != 1:
            raise ValueError(
                f"{path}: one submission file must contain ratings from exactly one reviewer."
            )
        reviewer_id = next(iter(reviewer_ids))
        if reviewer_id in seen_reviewers:
            raise ValueError(
                f"Reviewer ID {reviewer_id!r} appears in more than one submission file; "
                "reviewer files must represent distinct independent reviewers."
            )
        seen_reviewers.add(reviewer_id)
        missing_ids = sorted(expected_ids - rated_ids)
        if missing_ids:
            raise ValueError(
                f"{path}: reviewer {reviewer_id!r} is missing {len(missing_ids)} blind IDs."
            )
        combined.extend(rows)
        reviewer_summaries.append({
            "reviewer_id": reviewer_id,
            "rating_count": len(rows),
            "complete_coverage": True,
        })

    if len(seen_reviewers) < min_reviewers:
        raise ValueError(
            f"Need at least {min_reviewers} distinct reviewers; found {len(seen_reviewers)}."
        )

    summary = {
        "status": "blind_ratings_validated",
        "source_count": expected_source_count,
        "blind_candidate_count": len(expected_ids),
        "reviewer_count": len(seen_reviewers),
        "rating_count": len(combined),
        "reviewers": reviewer_summaries,
        "arm_mapping_accessed": False,
        "private_key_accessed": False,
        "quality_score_calculated": False,
        "next_step": "Only after the ratings are locked, run apply_blind_reviews.py with the private key and then learning_scorecard.py.",
    }
    return combined, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", type=Path, required=True,
                        help="Reviewer-facing blind packet JSONL.")
    parser.add_argument("--ratings", type=Path, action="append", required=True,
                        help="One complete JSONL submission per reviewer; repeat for each reviewer.")
    parser.add_argument("--output", type=Path, required=True,
                        help="Combined validated raw blind ratings JSONL.")
    parser.add_argument("--report", type=Path, default=None,
                        help="Optional validation report JSON.")
    parser.add_argument("--min-reviewers", type=int, default=2)
    parser.add_argument("--expected-sources", type=int, default=20)
    args = parser.parse_args()
    try:
        combined, summary = validate_submissions(
            args.packet, args.ratings, args.min_reviewers, args.expected_sources
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in combined),
            encoding="utf-8",
        )
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_text(
                json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
        summary["output"] = str(args.output)
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "arm_mapping_accessed": False,
            "private_key_accessed": False,
            "quality_score_calculated": False,
        }, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
