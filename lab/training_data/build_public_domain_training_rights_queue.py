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
    source_audit: list[dict[str, Any]] | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    preflight, candidate_results = validate_candidates(candidates)
    source_audit = source_audit or []
    candidate_by_id = {row["candidate_id"]: row for row in candidates}
    audit_by_id: dict[str, dict[str, Any]] = {}
    allowed_audit_statuses = {
        "blocked_exact_source_rights_conflict",
        "pending_exact_edition_and_base_layer_review",
    }
    for audit_row in source_audit:
        candidate_id = audit_row.get("candidate_id")
        if not isinstance(candidate_id, str) or candidate_id not in candidate_by_id:
            raise ValueError(f"Source audit references unknown candidate: {candidate_id!r}")
        if candidate_id in audit_by_id:
            raise ValueError(f"Duplicate source audit record for candidate: {candidate_id}")
        if audit_row.get("external_review_status") not in allowed_audit_statuses:
            raise ValueError(f"Unsupported source audit status for {candidate_id}")
        candidate = candidate_by_id[candidate_id]
        if audit_row.get("source_text_sha256") != candidate.get("source_text_sha256"):
            raise ValueError(f"Source audit text hash mismatch for {candidate_id}")
        if audit_row.get("edition") != candidate.get("edition"):
            raise ValueError(f"Source audit edition mismatch for {candidate_id}")
        if audit_row.get("sefaria_vs_nli_rights_conflict") is True and audit_row.get("external_review_status") != "blocked_exact_source_rights_conflict":
            raise ValueError(f"Rights conflict must remain blocked for {candidate_id}")
        if audit_row.get("nli_record_rights_status") == "copyright_restricted_no_license" and audit_row.get("external_review_status") != "blocked_exact_source_rights_conflict":
            raise ValueError(f"Copyright-restricted NLI record must remain blocked for {candidate_id}")
        audit_by_id[candidate_id] = audit_row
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
        audit = audit_by_id.get(candidate_id)
        audit_status = (
            audit.get("external_review_status") if audit
            else "not_yet_audited_exact_catalogue_record"
        )
        audit_blocked = audit_status == "blocked_exact_source_rights_conflict"
        audit_review_open = bool(audit) and not audit_blocked
        audit_snapshot_sha256 = canonical_sha256(audit) if audit else None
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
            "external_source_audit_status": audit_status,
            "external_source_audit_snapshot_sha256": audit_snapshot_sha256,
            "external_source_record_id": audit.get("nli_canonical_record_id") if audit else None,
            "external_source_record_rights_status": audit.get("nli_record_rights_status") if audit else None,
            "external_source_audit_evidence_urls": audit.get("evidence_urls", []) if audit else [],
            "external_source_audit_blockers": audit.get("blockers", []) if audit else ["Exact catalogue record, edition and content layer have not yet been independently audited."],
            "external_bibliographic_evidence": audit.get("bibliographic_evidence", audit.get("bibliographic", [])) if audit else [],
            "source_text_coverage_audit": audit.get("text_coverage", {}) if audit else {},
            "scan_access_review": audit.get("scan_access_review", {}) if audit else {},
            "external_scan_title_page_evidence": audit.get("external_scan_title_page_evidence", []) if audit else [],
            "digital_locator_findings": audit.get("digital_locator_findings", {}) if audit else {},
            "alternative_scan_review": audit.get("alternative_scan_review", {}) if audit else {},
            "alternative_pd_scan_candidates": audit.get("alternative_pd_scan_candidates", []) if audit else [],
            "excluded_alternative_records": audit.get("excluded_alternative_records", []) if audit else [],
            "eligible_for_independent_pd_basis_review": audit_review_open,
            "training_rights_route": "public_domain_basis_and_jurisdiction_review_required",
            "requested_training_scope": TRAINING_SCOPE,
            "rights_basis": None,
            "jurisdiction": None,
            "external_evidence_reference": None,
            "external_evidence_sha256": None,
            "attribution_required": row.get("attribution_required"),
            "attribution_text": row.get("attribution_text"),
            "training_authorized": False,
            "training_decision": (
                "blocked_source_rights_conflict" if audit_blocked
                else "pending_public_domain_basis_review"
            ),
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
        "source_audit_record_count": len(source_audit),
        "source_audit_records_by_status": dict(sorted(Counter(
            row.get("external_review_status", "unknown") for row in source_audit
        ).items())),
        "source_rights_conflict_count": sum(
            1 for row in queue if row["training_decision"] == "blocked_source_rights_conflict"
        ),
        "pending_exact_edition_and_layer_review_count": sum(
            1 for row in queue if row["external_source_audit_status"] == "pending_exact_edition_and_base_layer_review"
        ),
        "not_yet_audited_exact_catalogue_record_count": sum(
            1 for row in queue if row["external_source_audit_status"] == "not_yet_audited_exact_catalogue_record"
        ),
        "eligible_for_independent_pd_basis_review_count": sum(
            1 for row in queue if row["eligible_for_independent_pd_basis_review"]
        ),
        "external_rights_evidence_verified_count": 0,
        "jurisdiction_reviews_complete_count": 0,
        "independent_rights_reviews_complete_count": 0,
        "scan_review_records_with_evidence_count": sum(1 for row in queue if row["scan_access_review"]),
        "scan_pages_inspected_count": sum((row["scan_access_review"].get("pages_inspected", 0) if isinstance(row["scan_access_review"].get("pages_inspected", 0), int) else 0) for row in queue),
        "scan_title_pages_verified_count": sum(1 for row in queue if row["scan_access_review"].get("title_page_verified") is True),
        "external_scan_title_page_previews_visually_inspected_count": sum(
            1 for row in queue for item in row["external_scan_title_page_evidence"]
            if item.get("title_page_visual_inspection") is True
        ),
        "external_scan_title_page_imprints_1893_count": sum(
            1 for row in queue for item in row["external_scan_title_page_evidence"]
            if item.get("printed_edition_year") == 1893
        ),
        "external_scan_pdf_bytes_verified_count": sum(
            1 for row in queue for item in row["external_scan_title_page_evidence"]
            if item.get("pdf_downloaded_and_rehashed") is True
        ),
        "external_candidate_text_to_scan_matches_verified_count": sum(
            1 for row in queue for item in row["external_scan_title_page_evidence"]
            if item.get("text_to_scan_match_verified") is True
        ),
        "combined_digital_locator_findings_count": sum(
            1 for row in queue
            if row["digital_locator_findings"].get("interpretation") == "probable_combined_168_169_digital_locator_not_verified_against_physical_scan"
        ),
        "alternative_scan_interior_thumbnail_only_reviews_count": sum(
            1 for row in queue
            if row["alternative_scan_review"].get("evidence_level") == "interior_page_thumbnails_only"
        ),
        "training_authorized_count": 0,
        "dataset_created": False,
        "training_started": False,
        "model_weights_changed": False,
        "note": (
            "The queue is intentionally separate from the 14-source permission queue. "
            "Public Domain candidates do not require a rights-holder email when the exact "
            "edition is genuinely public domain, but each candidate still needs documented "
            "jurisdiction/source evidence and independent review. Exact-source conflicts are "
            "explicitly blocked and composite scan layers remain pending. This builder performs "
            "no legal determination and never authorizes training."
        ),
    }
    return queue, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--source-audit", type=Path, default=None)
    args = parser.parse_args()

    candidates = read_jsonl(args.input)
    source_audit = read_jsonl(args.source_audit) if args.source_audit else []
    queue, summary = build_public_domain_rights_queue(candidates, source_audit)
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
