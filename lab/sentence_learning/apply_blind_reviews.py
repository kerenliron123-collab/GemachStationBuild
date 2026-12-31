#!/usr/bin/env python3
"""Apply a private blind-ID key to human ratings for learning_scorecard.py."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from learning_scorecard import validate_record


RATING_FIELDS = (
    "reviewer_id", "faithfulness", "clarity", "terminology",
    "approved", "edits_required",
)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            value = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}, line {line_number}: invalid JSON: {exc}") from exc
        if not isinstance(value, dict):
            raise ValueError(f"{path}, line {line_number}: each row must be a JSON object.")
        rows.append(value)
    if not rows:
        raise ValueError(f"{path}: no ratings were found.")
    return rows


def apply_blind_key(
    ratings: list[dict[str, Any]],
    key: dict[str, Any],
) -> list[dict[str, Any]]:
    study_id = str(key.get("study_id", "")).strip()
    if not study_id:
        raise ValueError("The private key is missing study_id.")
    mapping_rows = key.get("blind_mapping")
    if not isinstance(mapping_rows, list) or not mapping_rows:
        raise ValueError("The private key contains no blind mapping.")
    mapping: dict[str, dict[str, Any]] = {}
    pair_members: dict[tuple[str, str], dict[str, str]] = {}
    for index, item in enumerate(mapping_rows, 1):
        if not isinstance(item, dict):
            raise ValueError(f"Private key mapping row {index} is not an object.")
        blind_id = str(item.get("blind_id", "")).strip()
        source_id = str(item.get("source_id", "")).strip()
        pair_code = str(item.get("pair_code", "")).strip()
        label = str(item.get("candidate_label", "")).strip()
        arm = str(item.get("arm", "")).strip()
        if not all((blind_id, source_id, pair_code)):
            raise ValueError(f"Private key mapping row {index} is missing blind_id, source_id or pair_code.")
        if not blind_id or blind_id in mapping:
            raise ValueError("The private key contains empty or duplicate blind IDs.")
        if label not in {"A", "B"} or arm not in {"baseline", "memory"}:
            raise ValueError(f"Private key mapping row {index} has an invalid label or arm.")
        pair_key = (source_id, pair_code)
        members = pair_members.setdefault(pair_key, {})
        if label in members.values() or arm in members:
            raise ValueError(f"Private key pair {pair_code} does not map one A and one B to baseline/memory.")
        members[arm] = label
        mapping[blind_id] = item

    if not pair_members:
        raise ValueError("The private key contains no source pairs.")
    for (source_id, pair_code), members in pair_members.items():
        if set(members) != {"baseline", "memory"} or set(members.values()) != {"A", "B"}:
            raise ValueError(f"Private key pair {pair_code} for {source_id} is incomplete or inconsistent.")

    output: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()
    reviewer_coverage: dict[str, set[str]] = {}
    for line_number, rating in enumerate(ratings, 1):
        missing = [field for field in ("blind_id", *RATING_FIELDS) if field not in rating]
        if missing:
            raise ValueError(
                f"Rating line {line_number}: missing fields: {', '.join(missing)}"
            )
        blind_id = str(rating["blind_id"]).strip()
        if blind_id not in mapping:
            raise ValueError(f"Rating line {line_number}: unknown blind_id {blind_id!r}.")
        reviewer = str(rating["reviewer_id"]).strip()
        identity = (blind_id, reviewer)
        if identity in seen:
            raise ValueError(
                f"Rating line {line_number}: reviewer {reviewer!r} rated {blind_id!r} twice."
            )
        seen.add(identity)
        reviewer_coverage.setdefault(reviewer, set()).add(blind_id)
        meta = mapping[blind_id]
        row = {
            "experiment_id": study_id,
            "source_id": str(meta["source_id"]),
            "blind_id": blind_id,
            "arm": str(meta["arm"]),
            "reviewer_id": reviewer,
            "generator_model": str(meta["generator_model"]),
            "prompt_version": str(meta["prompt_version"]),
            "faithfulness": rating["faithfulness"],
            "clarity": rating["clarity"],
            "terminology": rating["terminology"],
            "approved": rating["approved"],
            "edits_required": rating["edits_required"],
        }
        validate_record(row, line_number)
        output.append(row)

    if not output:
        raise ValueError("No mapped ratings remain.")

    expected_blind_ids = set(mapping)
    for reviewer, rated_ids in reviewer_coverage.items():
        missing_ids = sorted(expected_blind_ids - rated_ids)
        unexpected_ids = sorted(rated_ids - expected_blind_ids)
        if missing_ids or unexpected_ids:
            raise ValueError(
                f"Reviewer {reviewer!r} has an incomplete blind packet: "
                f"{len(missing_ids)} missing ratings and {len(unexpected_ids)} unexpected IDs."
            )
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ratings", type=Path, required=True,
                        help="Blind human ratings JSONL (no arm labels).")
    parser.add_argument("--key", type=Path, required=True,
                        help="Private mapping JSON generated by prepare_blind_review.py.")
    parser.add_argument("--output", type=Path, required=True,
                        help="Mapped JSONL ready for learning_scorecard.py.")
    args = parser.parse_args()
    try:
        key = json.loads(args.key.read_text(encoding="utf-8"))
        if not isinstance(key, dict):
            raise ValueError("The blind key must be a JSON object.")
        mapped = apply_blind_key(read_jsonl(args.ratings), key)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in mapped),
            encoding="utf-8",
        )
        print(json.dumps({
            "status": "blind_ratings_mapped",
            "study_id": key["study_id"],
            "rating_count": len(mapped),
            "distinct_sources": len({row["source_id"] for row in mapped}),
            "output": str(args.output),
            "note": "The hidden arm mapping has been applied; now run learning_scorecard.py.",
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "failed", "error": f"{type(exc).__name__}: {exc}"},
                         ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
