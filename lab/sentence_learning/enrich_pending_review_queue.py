#!/usr/bin/env python3
"""Create a derived pending-review queue enriched with Sefaria API validation status.

The original source queue is read-only. This script does not approve content,
change source text, or add records to approved memory.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        item = json.loads(raw)
        if not isinstance(item, dict):
            raise ValueError(f"{path}, line {line_number}: expected a JSON object.")
        rows.append(item)
    if not rows:
        raise ValueError(f"{path}: empty queue.")
    return rows


def enrich_queue(
    queue_rows: list[dict[str, Any]],
    validation_report: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if validation_report.get("status") != "source_reference_validation_completed":
        raise ValueError("Validation report is not a completed Sefaria verification run.")
    results = validation_report.get("results")
    if not isinstance(results, list):
        raise ValueError("Validation report has no results array.")

    by_id: dict[str, dict[str, Any]] = {}
    for result in results:
        if not isinstance(result, dict):
            raise ValueError("Validation results must be JSON objects.")
        review_id = str(result.get("review_id", "")).strip()
        if not review_id or review_id in by_id:
            raise ValueError("Validation report has empty or duplicate review IDs.")
        by_id[review_id] = result

    queue_id_list = [str(row.get("review_id", "")).strip() for row in queue_rows]
    if any(not review_id for review_id in queue_id_list):
        raise ValueError("Source queue has an empty review ID.")
    if len(set(queue_id_list)) != len(queue_id_list):
        raise ValueError("Source queue has duplicate review IDs.")
    queue_ids = set(queue_id_list)
    extra_ids = sorted(set(by_id) - queue_ids)
    missing_ids = sorted(queue_ids - set(by_id))
    if extra_ids:
        raise ValueError(
            "Validation report contains review IDs absent from the source queue: "
            + ", ".join(extra_ids)
        )
    if missing_ids:
        raise ValueError(
            "Validation result missing for source queue review IDs: "
            + ", ".join(missing_ids)
        )

    output: list[dict[str, Any]] = []
    seen_queue_ids: set[str] = set()
    counts_by_domain: dict[str, Counter[str]] = defaultdict(Counter)
    verified_count = 0
    unresolved_count = 0

    for row in queue_rows:
        review_id = str(row.get("review_id", "")).strip()
        if not review_id or review_id in seen_queue_ids:
            raise ValueError("Source queue has empty or duplicate review IDs.")
        seen_queue_ids.add(review_id)
        if review_id not in by_id:
            raise ValueError(f"Validation result missing for review ID {review_id}.")
        if row.get("status") != "pending_human_review":
            raise ValueError(f"Queue row {review_id} is not pending human review.")
        if row.get("human_decision") is not None:
            raise ValueError(f"Queue row {review_id} already has a human decision.")

        result = by_id.pop(review_id)
        verified = result.get("verified_against_ref_and_exact_version") is True
        enriched = dict(row)
        enriched.update({
            "reference_verified_in_source_api": bool(verified),
            "reference_status": (
                "api_verified_exact_reference_edition_license_and_text"
                if verified else "api_check_requires_human_review"
            ),
            "reference_validation_status": str(result.get("api_status", "unknown")),
            "normalized_reference": result.get("normalized_reference"),
            "verified_version_title": result.get("version_title_returned"),
            "verified_license": result.get("license_returned"),
            "reference_structure_matches": result.get("structure_matches") is True,
            "reference_license_matches": result.get("license_matches") is True,
            "reference_segment_text_matches": result.get("source_text_matches_exactly") is True,
            "reference_attribution_matches": result.get("version_source_matches") is True,
            "canonical_attribution_url": result.get("version_source_resolved"),
            "reference_validation_reasons": list(result.get("failure_reasons") or []),
            "api_validation_note": (
                "Sefaria API verified the reference, source structure, exact requested "
                "edition, license family, and segment text. This is technical metadata "
                "only: human review is still required and the source is not approved memory."
                if verified else
                "Sefaria API did not fully verify the reference, edition, license, and "
                "segment text. Human/source review is required; the source is not approved memory."
            ),
            "approval_note": (
                "Pending human review. Sefaria API verification passed for reference, "
                "structure, exact edition, license, attribution, and text; no human approval is implied "
                "and the record is not approved memory."
                if verified else
                "Pending human review. Sefaria API verification is incomplete; review the "
                "reference, edition, license, and text before any decision. This record is "
                "not approved memory."
            ),
            # Explicitly preserve the pending decision state.
            "status": "pending_human_review",
            "human_decision": None,
        })
        output.append(enriched)
        domain = str(row.get("domain", "unknown"))
        counts_by_domain[domain]["api_verified" if verified else "requires_human_review"] += 1
        if verified:
            verified_count += 1
        else:
            unresolved_count += 1

    if by_id:
        raise ValueError(
            "Validation report contains review IDs absent from the source queue: "
            + ", ".join(sorted(by_id))
        )
    if len(output) != len(results):
        raise ValueError("Queue and validation report record counts differ.")

    summary = {
        "status": "validated_pending_source_review_queue_created",
        "record_count": len(output),
        "api_verified_reference_and_exact_version_count": verified_count,
        "requires_human_reference_review_count": unresolved_count,
        "counts_by_domain": {
            domain: dict(counts) for domain, counts in sorted(counts_by_domain.items())
        },
        "all_records_pending_human_review": all(
            row["status"] == "pending_human_review" for row in output
        ),
        "all_human_decisions_unset": all(row["human_decision"] is None for row in output),
        "approved_memory_records_created": 0,
        "source_texts_modified": False,
        "original_queue_modified": False,
        "note": (
            "The API validation status is metadata only. Even records that pass reference, "
            "edition, license and exact-text checks remain pending human review and are not "
            "eligible for approved memory until a person explicitly approves them."
        ),
    }
    return output, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--validation-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()
    try:
        queue = read_jsonl(args.queue)
        report = json.loads(args.validation_report.read_text(encoding="utf-8"))
        enriched, summary = enrich_queue(queue, report)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in enriched),
            encoding="utf-8",
        )
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        args.summary.write_text(
            json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        failure = {
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "approved_memory_records_created": 0,
        }
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        args.summary.write_text(
            json.dumps(failure, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps(failure, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
