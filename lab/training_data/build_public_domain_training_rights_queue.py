#!/usr/bin/env python3
"""Build a separate review queue for Public Domain training-basis candidates.

This queue does not grant rights or authorize training. It only carries forward
the exact pending text candidates and their evidence references into a separate
Public Domain legal-basis review route.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from validate_public_domain_training_candidates import validate_candidates

TRAINING_SCOPE = (
    "sft_lora_model_weight_training_for_exact_source_retrieval_"
    "verbatim_reconstruction_and_fidelity_evaluation"
)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path.name}:{line_no}: invalid JSON: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{path.name}:{line_no}: expected a JSON object")
        rows.append(row)
    if not rows:
        raise ValueError("Public Domain candidate manifest is empty")
    return rows


def canonical_sha256(value: dict[str, Any]) -> str:
    encoded = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def build_public_domain_rights_queue(
    candidates: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    preflight, candidate_results = validate_candidates(candidates)
    if preflight.get("metadata_precheck_failed_count") != 0:
        raise ValueError(
            "Cannot build Public Domain rights queue: "
            f"{preflight.get('metadata_precheck_failed_count')} candidate(s) failed preflight."
        )
    if len(candidate_results) != len(candidates):
        raise ValueError("Candidate preflight result count does not match input.")
    if any(item.get("training_authorized") is not False for item in candidate_results):
        raise ValueError("Candidate preflight unexpectedly authorized training.")

    queue: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row, result in zip(candidates, candidate_results):
        candidate_id = row["candidate_id"]
        if candidate_id in seen:
            raise ValueError(f"Duplicate Public Domain candidate ID: {candidate_id}")
        seen.add(candidate_id)

        evidence_snapshot = {
            "candidate_id": candidate_id,
            "domain": row["domain"],
            "reference": row["reference"],
            "edition": row["edition"],
            "license": row["license"],
            "license_evidence": row["license_evidence"],
            "source_url": row["source_url"],
            "version_source_url": row["version_source_url"],
            "source_text_sha256": row["source_text_sha256"],
            "source_group_id": row["source_group_id"],
        }
        queue.append({
            "approval_id": f"public-domain:{candidate_id}",
            "candidate_id": candidate_id,
            "domain": row["domain"],
            "work": row["work"],
            "reference": row["reference"],
            "edition": row["edition"],
            "license": row["license"],
            "license_evidence": row["license_evidence"],
            "source_url": row["source_url"],
            "version_source_url": row["version_source_url"],
            "source_text": row["source_text"],
            "source_text_sha256": row["source_text_sha256"],
            "source_group_id": row["source_group_id"],
            "source_language": row["source_language"],
            "reference_structure": row["reference_structure"],
            "source_segment_count": row["source_segment_count"],
            "source_character_count": row["source_character_count"],
            "candidate_manifest_evidence_sha256": canonical_sha256(evidence_snapshot),
            "candidate_preflight_status": result["status"],
            "candidate_source_review_status": row["human_review_status"],
            "training_rights_route": "public_domain_basis_and_jurisdiction_review_required",
            "requested_training_scope": TRAINING_SCOPE,
            "rights_basis": None,
            "jurisdiction": None,
            "external_evidence_reference": None,
            "external_evidence_sha256": None,
            "attribution_required": row.get("attribution_required"),
            "attribution_text": row.get("attribution_text"),
            "training_authorized": False,
            "training_decision": "pending_public_domain_basis_review",
            "dataset_imported": False,
            "model_weights_changed": False,
            "note_he": (
                "תור בדיקה נפרד למועמד נחלת הכלל. גיבוב רשומת המועמד מאפשר עקיבות, "
                "אך אינו מחליף אסמכתת זכויות חיצונית. נדרשים אימות תחום שיפוט, "
                "ראיית נחלת הכלל ביחס למהדורה המדויקת וביקורת עצמאית. אין כאן הרשאת אימון."
            ),
        })

    summary = {
        "schema_version": "torah-public-domain-training-rights-queue-v1",
        "status": "public_domain_rights_review_queue_built_pending_independent_review",
        "candidate_count": len(candidates),
        "queue_count": len(queue),
        "queue_counts_by_domain": dict(sorted(Counter(row["domain"] for row in queue).items())),
        "candidate_preflight_passed": True,
        "external_rights_evidence_verified_count": 0,
        "jurisdiction_reviews_complete_count": 0,
        "independent_rights_reviews_complete_count": 0,
        "training_authorized_count": 0,
        "dataset_created": False,
        "training_started": False,
        "model_weights_changed": False,
        "note": (
            "The queue is intentionally separate from the 14-source permission queue. "
            "Public Domain candidates do not require a rights-holder email when the exact "
            "edition is genuinely public domain, but each candidate still needs documented "
            "jurisdiction/source evidence and independent review. This builder performs no "
            "legal determination and never authorizes training."
        ),
    }
    return queue, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args()

    candidates = read_jsonl(args.input)
    queue, summary = build_public_domain_rights_queue(candidates)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in queue),
        encoding="utf-8",
    )
    args.summary.write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
