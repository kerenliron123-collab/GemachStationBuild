#!/usr/bin/env python3
"""Fail-closed preflight for exact-version Public Domain Torah text candidates.

This check verifies the stored source/API assertions and text structure. It does
not make a jurisdiction-specific legal determination, approve a source edition,
grant training authorization, prepare an SFT dataset, or train model weights.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from build_pending_source_segment_index import build_index, load_parents

DOMAINS = {"tanakh", "shulchan_aruch"}
REQUIRED_API_FLAGS = (
    "api_reference_verified",
    "api_exact_version_found",
    "api_license_matches",
    "api_language_matches",
    "source_text_returned_from_exact_api_version",
)
FORBIDDEN_TRUE_FLAGS = (
    "training_rights_verified",
    "training_authorized",
    "dataset_imported",
    "model_weights_changed",
)


def valid_source_url(value: Any) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def validate_pd_metadata(row: dict[str, Any]) -> list[str]:
    """Check Public Domain evidence fields without upgrading them to approval."""
    reasons: list[str] = []
    candidate_id = str(row.get("candidate_id") or "<unknown>")

    if row.get("domain") not in DOMAINS:
        reasons.append("domain_outside_current_pd_text_collection")
    if row.get("license") != "Public Domain":
        reasons.append("license_not_exact_public_domain")
    evidence = row.get("license_evidence")
    if not isinstance(evidence, str) or "public domain" not in evidence.casefold():
        reasons.append("explicit_public_domain_evidence_missing")

    for flag in REQUIRED_API_FLAGS:
        if row.get(flag) is not True:
            reasons.append(f"required_api_evidence_{flag}_missing")

    for key in ("source_url", "version_source_url"):
        if not valid_source_url(row.get(key)):
            reasons.append(f"{key}_missing_or_invalid")

    for key in ("candidate_id", "work", "reference", "edition", "source_group_id"):
        if not isinstance(row.get(key), str) or not row[key].strip():
            reasons.append(f"{key}_missing")

    if row.get("source_language") != "he":
        reasons.append("source_language_not_confirmed_hebrew")

    if row.get("requires_text_layer_separation") is True:
        reasons.append("mixed_content_requires_layer_separation")
    if row.get("content_layer") == "mixed_commentary":
        reasons.append("mixed_commentary_not_eligible_as_base_text")

    if row.get("human_review_status") != "pending_source_and_rights_review":
        reasons.append("candidate_not_in_expected_pending_state")

    for flag in FORBIDDEN_TRUE_FLAGS:
        if row.get(flag) is not False:
            reasons.append(f"forbidden_state_{flag}")

    return sorted(set(reasons))


def validate_candidates(rows: list[dict[str, Any]]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    seen: set[str] = set()
    results: list[dict[str, Any]] = []
    errors = 0
    by_domain: Counter[str] = Counter()
    pending_jurisdiction = 0

    for row in rows:
        candidate_id = row.get("candidate_id")
        reasons = validate_pd_metadata(row)
        if not isinstance(candidate_id, str) or not candidate_id:
            reasons.append("candidate_id_missing")
        elif candidate_id in seen:
            reasons.append("duplicate_candidate_id")
        else:
            seen.add(candidate_id)

        if reasons:
            errors += 1
        else:
            by_domain[str(row["domain"])] += 1
            pending_jurisdiction += 1

        results.append({
            "candidate_id": candidate_id,
            "domain": row.get("domain"),
            "reference": row.get("reference"),
            "edition": row.get("edition"),
            "source_text_sha256": row.get("source_text_sha256"),
            "status": (
                "blocked_invalid_pd_candidate_metadata"
                if reasons
                else "pd_metadata_and_text_integrity_precheck_passed_pending_jurisdiction_and_source_review"
            ),
            "training_authorized": False,
            "dataset_imported": False,
            "model_weights_changed": False,
            "reasons": reasons,
        })

    # The existing source-index builder independently verifies hashes, nested
    # structure, exact locators, depth-2 references, and segment counts.
    if rows and errors == 0:
        segments, index_summary = build_index(rows)
    else:
        segments, index_summary = [], {
            "status": "blocked",
            "parent_candidate_count": len(rows),
            "segment_count": 0,
            "segment_character_count": 0,
            "counts_by_domain": {},
            "parents_by_domain": {},
        }

    report = {
        "schema_version": "torah-public-domain-candidate-preflight-v1",
        "status": (
            "public_domain_candidate_preflight_passed_pending_jurisdiction_and_source_review"
            if rows and errors == 0
            else "blocked_invalid_public_domain_candidates"
        ),
        "candidate_count": len(rows),
        "unique_candidate_count": len(seen),
        "metadata_precheck_passed_count": len(rows) - errors,
        "metadata_precheck_failed_count": errors,
        "pending_jurisdiction_and_source_review_count": pending_jurisdiction,
        "counts_by_domain": dict(sorted(by_domain.items())),
        "segment_count": index_summary["segment_count"],
        "segment_character_count": index_summary["segment_character_count"],
        "segment_counts_by_domain": index_summary["counts_by_domain"],
        "parent_counts_by_domain": index_summary["parents_by_domain"],
        "exact_locators_preserved": index_summary.get("exact_locators_preserved", False),
        "nested_structure_hashes_verified": index_summary.get("nested_structure_hashes_verified", False),
        "unicode_text_preserved_without_normalization": index_summary.get("unicode_text_preserved_without_normalization", False),
        "training_authorized_count": 0,
        "dataset_created": False,
        "model_weights_changed": False,
        "remaining_gates": [
            "Confirm the applicable jurisdiction and distribution scope for the Public Domain basis.",
            "Complete edition/content-layer/source-fidelity review where a scan or edition claim is involved.",
            "Add independently verified Bavli and Yerushalmi text; the current text candidate set contains Tanakh and Shulchan Aruch only.",
            "Keep the existing blind-quality gate separate; this preflight is not a model-quality result.",
        ],
        "note": (
            "A passing result verifies the stored exact-version Public Domain API assertions and "
            "rebuilds the pending text segments with exact locators. It is not a legal opinion or "
            "final rights approval. No separate rights-holder email is inferred from this report; "
            "no SFT dataset is created and no model weights are changed."
        ),
    }
    return report, results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    rows = load_parents(args.input)
    report, results = validate_candidates(rows)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "public_domain_candidate_preflight_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (args.output_dir / "public_domain_candidate_review_queue.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in results),
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 2 if report["metadata_precheck_failed_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
