#!/usr/bin/env python3
"""Blind, paired quality scorecard for baseline-vs-approved-memory experiments."""
from __future__ import annotations

import argparse
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

RATING_FIELDS = ("faithfulness", "clarity", "terminology")
REQUIRED_FIELDS = (
    "experiment_id", "source_id", "blind_id", "arm", "reviewer_id",
    "generator_model", "prompt_version", "faithfulness", "clarity",
    "terminology", "approved", "edits_required",
)


def validate_record(record: dict[str, Any], line_number: int) -> None:
    missing = [field for field in REQUIRED_FIELDS if field not in record]
    if missing:
        raise ValueError(f"Line {line_number}: missing fields: {', '.join(missing)}")
    for field in ("experiment_id", "source_id", "blind_id", "reviewer_id",
                  "generator_model", "prompt_version"):
        if not isinstance(record[field], str) or not record[field].strip():
            raise ValueError(f"Line {line_number}: {field} must be a non-empty string.")
    if record["arm"] not in ("baseline", "memory"):
        raise ValueError(f"Line {line_number}: arm must be 'baseline' or 'memory'.")
    for field in RATING_FIELDS:
        value = record[field]
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 5:
            raise ValueError(f"Line {line_number}: {field} must be an integer from 1 to 5.")
    if not isinstance(record["approved"], bool):
        raise ValueError(f"Line {line_number}: approved must be a JSON boolean.")
    edits = record["edits_required"]
    if isinstance(edits, bool) or not isinstance(edits, int) or edits < 0:
        raise ValueError(f"Line {line_number}: edits_required must be a non-negative integer.")


def validate_complete_blind_packet(records: list[dict[str, Any]]) -> None:
    """Fail closed unless all reviewers score the same complete paired packet.

    The reviewer packet used by this study contains exactly one candidate per
    source/arm. A blind ID must map to one source/arm globally, and each reviewer
    must rate every blind ID exactly once before the arm key can be applied or
    a scorecard can be calculated.
    """
    if not records:
        raise ValueError("The blind rating packet is empty.")

    blind_identity: dict[str, tuple[str, str]] = {}
    source_arm_blind_ids: dict[str, dict[str, set[str]]] = defaultdict(
        lambda: {"baseline": set(), "memory": set()}
    )
    reviewer_blind_ids: dict[str, set[str]] = defaultdict(set)
    seen_reviewer_blind: set[tuple[str, str]] = set()

    for line_number, row in enumerate(records, 1):
        source_id = row["source_id"]
        blind_id = row["blind_id"]
        arm = row["arm"]
        reviewer_id = row["reviewer_id"]
        identity = (source_id, arm)

        previous_identity = blind_identity.setdefault(blind_id, identity)
        if previous_identity != identity:
            raise ValueError(
                f"Line {line_number}: blind_id {blind_id!r} maps to multiple "
                "sources or arms."
            )

        reviewer_key = (reviewer_id, blind_id)
        if reviewer_key in seen_reviewer_blind:
            raise ValueError(
                f"Line {line_number}: reviewer {reviewer_id!r} rated "
                f"blind_id {blind_id!r} more than once."
            )
        seen_reviewer_blind.add(reviewer_key)
        reviewer_blind_ids[reviewer_id].add(blind_id)
        source_arm_blind_ids[source_id][arm].add(blind_id)

    # This fixed packet contains one candidate in each arm for every source.
    for source_id, arms in source_arm_blind_ids.items():
        if not arms["baseline"] or not arms["memory"]:
            raise ValueError(
                f"Source {source_id!r} is missing a baseline or memory partner."
            )
        for arm in ("baseline", "memory"):
            if len(arms[arm]) != 1:
                raise ValueError(
                    f"Source {source_id!r} has {len(arms[arm])} distinct "
                    f"blind candidates in the {arm} arm; expected exactly one."
                )

    if len(reviewer_blind_ids) < 2:
        raise ValueError(
            f"At least two distinct reviewers are required; found {len(reviewer_blind_ids)}."
        )

    expected_blind_ids = set(blind_identity)
    for reviewer_id, rated_ids in reviewer_blind_ids.items():
        missing = sorted(expected_blind_ids - rated_ids)
        unexpected = sorted(rated_ids - expected_blind_ids)
        if missing or unexpected:
            raise ValueError(
                f"Reviewer {reviewer_id!r} did not complete the same full blind "
                f"packet: {len(missing)} missing and {len(unexpected)} unexpected IDs."
            )


def load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, raw in enumerate(handle, 1):
            if not raw.strip():
                continue
            try:
                value = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Line {line_number}: invalid JSON: {exc}") from exc
            if not isinstance(value, dict):
                raise ValueError(f"Line {line_number}: each JSONL row must be an object.")
            validate_record(value, line_number)
            records.append(value)
    if not records:
        raise ValueError("The ratings file is empty.")
    experiments = {row["experiment_id"] for row in records}
    if len(experiments) != 1:
        raise ValueError("One scorecard file must contain exactly one experiment_id.")
    # Model and prompt must be held constant across the paired arms.
    for field in ("generator_model", "prompt_version"):
        if len({row[field] for row in records}) != 1:
            raise ValueError(f"{field} changed within the experiment; comparison is confounded.")
    return records


def percentile(sorted_values: list[float], fraction: float) -> float:
    if not sorted_values:
        raise ValueError("Cannot calculate a percentile from an empty sample.")
    position = (len(sorted_values) - 1) * fraction
    lower = int(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    weight = position - lower
    return sorted_values[lower] * (1.0 - weight) + sorted_values[upper] * weight


def bootstrap_mean_ci(
    values: list[float], samples: int = 4000, seed: int = 42
) -> dict[str, float] | None:
    if len(values) < 2:
        return None
    if samples < 100:
        raise ValueError("At least 100 bootstrap samples are required.")
    rng = random.Random(seed)
    means = []
    n = len(values)
    for _ in range(samples):
        draw = [values[rng.randrange(n)] for _ in range(n)]
        means.append(statistics.fmean(draw))
    means.sort()
    return {
        "lower_95": round(percentile(means, 0.025), 4),
        "upper_95": round(percentile(means, 0.975), 4),
    }


def _mean_rows(rows: list[dict[str, Any]]) -> dict[str, float]:
    result = {
        field: round(statistics.fmean(row[field] for row in rows), 4)
        for field in RATING_FIELDS
    }
    result["quality_score"] = round(
        statistics.fmean(result[field] for field in RATING_FIELDS), 4
    )
    result["approval_rate"] = round(
        statistics.fmean(1.0 if row["approved"] else 0.0 for row in rows), 4
    )
    result["mean_edits_required"] = round(
        statistics.fmean(row["edits_required"] for row in rows), 4
    )
    result["ratings_count"] = len(rows)
    return result


def build_report(
    records: list[dict[str, Any]],
    min_paired_sources: int = 20,
    bootstrap_samples: int = 4000,
    seed: int = 42,
) -> dict[str, Any]:
    if min_paired_sources < 2:
        raise ValueError("min_paired_sources must be at least 2.")
    if bootstrap_samples < 100:
        raise ValueError("bootstrap_samples must be at least 100.")
    for index, record in enumerate(records, 1):
        validate_record(record, index)
    if len({row["experiment_id"] for row in records}) != 1:
        raise ValueError("One scorecard report must contain exactly one experiment_id.")
    for field in ("generator_model", "prompt_version"):
        if len({row[field] for row in records}) != 1:
            raise ValueError(
                f"{field} changed within the experiment; comparison is confounded."
            )

    # The scorecard independently enforces the same complete-packet contract
    # as the private unblinding step; callers cannot bypass it via direct CLI use.
    validate_complete_blind_packet(records)

    source_arm: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(
        lambda: {"baseline": [], "memory": []}
    )
    all_rows: dict[str, list[dict[str, Any]]] = {"baseline": [], "memory": []}
    for row in records:
        source_arm[row["source_id"]][row["arm"]].append(row)
        all_rows[row["arm"]].append(row)

    if not all_rows["baseline"] or not all_rows["memory"]:
        raise ValueError("Both baseline and memory arms must have human ratings.")

    paired_ids = sorted(
        source_id for source_id, arms in source_arm.items()
        if arms["baseline"] and arms["memory"]
    )
    paired_arm_means: dict[str, dict[str, dict[str, float]]] = {
        metric: {"baseline": {}, "memory": {}} for metric in (
            *RATING_FIELDS, "quality_score", "approval_rate", "mean_edits_required"
        )
    }
    for source_id in paired_ids:
        for arm in ("baseline", "memory"):
            means = _mean_rows(source_arm[source_id][arm])
            for metric in paired_arm_means:
                paired_arm_means[metric][arm][source_id] = float(means[metric])

    metrics = (*RATING_FIELDS, "quality_score", "approval_rate", "mean_edits_required")
    comparisons: dict[str, Any] = {}
    for metric in metrics:
        differences = [
            paired_arm_means[metric]["memory"][source_id]
            - paired_arm_means[metric]["baseline"][source_id]
            for source_id in paired_ids
        ]
        mean_difference = (
            round(statistics.fmean(differences), 4) if differences else None
        )
        ci = bootstrap_mean_ci(differences, bootstrap_samples, seed)
        comparisons[metric] = {
            "memory_minus_baseline": mean_difference,
            "paired_source_count": len(differences),
            "bootstrap_95_ci": ci,
        }

    quality_ci = comparisons["quality_score"]["bootstrap_95_ci"]
    if len(paired_ids) < min_paired_sources:
        evidence_status = "insufficient_paired_sources"
    elif quality_ci and quality_ci["lower_95"] > 0:
        evidence_status = "positive_quality_signal"
    else:
        evidence_status = "no_demonstrated_quality_improvement"

    return {
        "experiment_id": records[0]["experiment_id"],
        "generator_model": records[0]["generator_model"],
        "prompt_version": records[0]["prompt_version"],
        "blind_rating_requirement": (
            "Ratings must be collected before the evaluator is shown the arm mapping."
        ),
        "source_count": len(source_arm),
        "paired_source_count": len(paired_ids),
        "min_paired_sources_for_positive_claim": min_paired_sources,
        "arm_summary_all_ratings": {
            arm: _mean_rows(rows) if rows else None
            for arm, rows in all_rows.items()
        },
        "paired_comparison": comparisons,
        "evidence_status": evidence_status,
        "interpretation": (
            "Positive signal requires the minimum number of paired source texts and "
            "a 95% bootstrap interval above zero for the human-rated quality score. "
            "This measures output quality; it does not prove model-weight training."
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Blind human ratings in JSONL.")
    parser.add_argument("--output", type=Path, required=True, help="Path for the JSON report.")
    parser.add_argument("--min-paired-sources", type=int, default=20)
    parser.add_argument("--bootstrap-samples", type=int, default=4000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)
    try:
        report = build_report(
            load_jsonl(args.input), args.min_paired_sources,
            args.bootstrap_samples, args.seed,
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    except Exception as exc:
        print(json.dumps({"status": "error", "error": str(exc)},
                         ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
