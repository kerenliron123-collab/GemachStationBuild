#!/usr/bin/env python3
"""Run paired baseline-vs-approved-memory experiments for all explicit approvals.

Every approved source is tested in isolated baseline and memory databases.
This runner never creates approvals and never claims semantic-quality improvement.
The DictaLM smoke workflow runs this paired test against every approved record currently
in human_approvals.jsonl; pending items and model-generated candidates are excluded.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Callable

from sentence_lab import DEFAULT_ENDPOINT, DEFAULT_MODEL, OpenAICompatibleClient, PROMPT_VERSION, source_fingerprint
from run_approved_memory_experiment import (
    load_approval_from_object,
    load_approval_records,
    run_experiment,
)


def _safe_key(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", value).strip("-_").lower()[:48]
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:10]
    return f"{slug or 'approval'}-{digest}"


def select_approved_records(
    rows: list[dict[str, Any]],
    approval_ids: list[str] | None = None,
    max_sources: int | None = None,
) -> list[dict[str, Any]]:
    seen_ids: set[str] = set()
    seen_sources: set[str] = set()
    approved: list[dict[str, Any]] = []
    by_id = {
        str(row.get("approval_id", "")): row
        for row in rows
        if isinstance(row, dict) and str(row.get("approval_id", "")).strip()
    }

    if approval_ids:
        missing = [value for value in approval_ids if value not in by_id]
        if missing:
            raise ValueError("Requested approval IDs were not found: " + ", ".join(missing))
        candidates = [by_id[value] for value in approval_ids]
    else:
        candidates = [
            row for row in rows
            if row.get("status") == "approved"
            and row.get("approval_type") == "exact_source_preservation"
        ]

    for row in candidates:
        approval_id = str(row.get("approval_id", "")).strip()
        if not approval_id:
            raise ValueError("An approval record is missing approval_id.")
        if approval_id in seen_ids:
            raise ValueError(f"Duplicate approval_id in selected records: {approval_id}")
        seen_ids.add(approval_id)
        validated = load_approval_from_object(row)
        source_key = source_fingerprint(
            str(validated["source_text"]),
            str(validated["domain"]),
            f'{validated["work"]} — {validated["reference"]}',
            # Same fixed experiment context is included by run_experiment.
            "Controlled cumulative-memory experiment. Treat the cited source as the sole "
            "authority. Do not add explanation, commentary, interpretation, or facts. "
            "Preserve every source term. If a faithful wording change is not safe, return "
            "no candidates. The approved memory example is guidance for source preservation, "
            "not permission to alter the source.",
        )
        if source_key in seen_sources:
            raise ValueError(
                "Two selected approval records identify the same source text/context; "
                "deduplicate them before running."
            )
        seen_sources.add(source_key)
        approved.append(validated)

    if not approved:
        raise ValueError("No explicitly approved exact-source-preservation records were selected.")
    if max_sources is not None:
        if max_sources < 1:
            raise ValueError("max_sources must be positive.")
        approved = approved[:max_sources]
    return approved


def run_multi_source_experiment(
    approvals: list[dict[str, Any]],
    db_root: Path,
    endpoint: str = DEFAULT_ENDPOINT,
    model: str = DEFAULT_MODEL,
    client_factory: Callable[..., Any] = OpenAICompatibleClient,
) -> dict[str, Any]:
    if not approvals:
        raise ValueError("At least one explicitly approved source is required.")
    db_root.mkdir(parents=True, exist_ok=True)
    reports: list[dict[str, Any]] = []
    seen_source_keys: set[str] = set()

    for approval in approvals:
        key = _safe_key(str(approval["approval_id"]))
        source_key = source_fingerprint(
            str(approval["source_text"]),
            str(approval["domain"]),
            f'{approval["work"]} — {approval["reference"]}',
            (
                "Controlled cumulative-memory experiment. Treat the cited source as the sole "
                "authority. Do not add explanation, commentary, interpretation, or facts. "
                "Preserve every source term. If a faithful wording change is not safe, return "
                "no candidates. The approved memory example is guidance for source preservation, "
                "not permission to alter the source."
            ),
        )
        if source_key in seen_source_keys:
            raise ValueError("Duplicate source identity in multi-source experiment.")
        seen_source_keys.add(source_key)

        report = run_experiment(
            approval=approval,
            baseline_db=db_root / f"{key}-baseline.sqlite3",
            memory_db=db_root / f"{key}-memory.sqlite3",
            endpoint=endpoint,
            model=model,
            client_factory=client_factory,
        )
        if report.get("status") != "approved_memory_comparison_completed":
            raise RuntimeError(
                f"Approval {approval['approval_id']} did not complete its paired experiment."
            )
        reports.append(report)

    model_versions = {
        (
            item["baseline"]["generator_model"],
            item["baseline"]["prompt_version"],
            item["baseline"]["generation_temperature"],
        )
        for item in reports
    }
    if len(model_versions) != 1:
        raise RuntimeError("Generator model, prompt version, or temperature differed between sources.")

    all_new_candidates_pending = all(
        arm["all_generated_candidates_pending"]
        for report in reports
        for arm in (report["baseline"], report["memory"])
    )
    return {
        "status": "multi_source_memory_comparison_completed",
        "study_id": "torah-multi-source-approved-memory-v1",
        "source_count": len(reports),
        "generator_model": reports[0]["baseline"]["generator_model"],
        "prompt_version": reports[0]["baseline"]["prompt_version"],
        "generation_temperature": reports[0]["baseline"]["generation_temperature"],
        "controls": {
            "same_model_prompt_and_temperature_across_sources": True,
            "each_source_has_separate_baseline_and_memory_databases": True,
            "memory_is_scoped_to_exact_source_only": True,
            "only_explicitly_approved_records_included": True,
        },
        "all_new_candidates_pending": all_new_candidates_pending,
        "human_blind_ratings_collected": False,
        "independent_semantic_review": False,
        "model_weights_changed": False,
        "quality_claim": (
            "Not evaluated. This bundle provides paired outputs for blinded human review. "
            "A positive general quality claim requires at least 20 complete paired sources "
            "and the blind scorecard's predefined confidence rule."
        ),
        "reports": reports,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--approvals", type=Path,
        default=Path("lab/sentence_learning/human_approvals.jsonl"),
    )
    parser.add_argument("--approval-id", action="append", default=None,
                        help="Select an exact approval ID. Repeat to select multiple records. "
                             "Without this option, all explicit exact-source approvals are used.")
    parser.add_argument("--max-sources", type=int, default=None)
    parser.add_argument("--db-root", type=Path, default=Path("smoke/multi-source-memory"))
    parser.add_argument("--output", type=Path, default=Path("multi-source-memory-experiment.json"))
    parser.add_argument("--endpoint", default=DEFAULT_ENDPOINT)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    args = parser.parse_args()
    try:
        records = load_approval_records(args.approvals)
        approvals = select_approved_records(records, args.approval_id, args.max_sources)
        report = run_multi_source_experiment(approvals, args.db_root, args.endpoint, args.model)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({
            "status": report["status"],
            "source_count": report["source_count"],
            "generator_model": report["generator_model"],
            "prompt_version": report["prompt_version"],
            "quality_claim": report["quality_claim"],
            "output": str(args.output),
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        failure = {
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "quality_claim": "No multi-source learning or quality claim may be made from a failed run.",
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(failure, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(failure, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
