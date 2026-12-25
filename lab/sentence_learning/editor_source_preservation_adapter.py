#!/usr/bin/env python3
"""Fail-closed adapter contract for a future editor integration.

This module is research-only. It does not call a model, persist text, approve
candidates, or modify an editor. It accepts only a fully audited exact-source
approval record and an exact Unicode copy, then routes that copy to human review.
"""
from __future__ import annotations

import hashlib
from typing import Any, Mapping

from source_preservation_output_gate import evaluate_source_preservation


REQUIRED_CHECKS = (
    "reference_checked",
    "edition_checked",
    "source_text_checked",
    "license_checked",
    "attribution_checked",
)


def _blocked(status: str, reason: str, approval_id: str | None = None) -> dict[str, Any]:
    return {
        "status": status,
        "reason": reason,
        "approval_id": approval_id,
        "auto_approved": False,
        "human_approval_required": True,
        "persisted": False,
        "model_rewrite_allowed": False,
    }


def _validate_approval_record(record: Mapping[str, Any] | None) -> tuple[bool, str]:
    if not isinstance(record, Mapping):
        return False, "missing_approval_record"

    if record.get("status") != "approved":
        return False, "source_not_approved"
    if record.get("approval_type") != "exact_source_preservation":
        return False, "unsupported_approval_type"
    if record.get("approval_scope") != "exact_source_preservation_only":
        return False, "approval_scope_missing_or_too_broad"
    if record.get("model_rewrite_approval") is not False:
        return False, "model_rewrite_not_explicitly_disallowed"
    if record.get("license_conflict_detected") is True:
        return False, "license_conflict_detected"

    source_text = record.get("source_text")
    approved_text = record.get("approved_text")
    if not isinstance(source_text, str) or not source_text:
        return False, "approved_source_text_missing"
    if approved_text != source_text:
        return False, "approved_text_differs_from_source"

    source_sha256 = record.get("source_text_sha256")
    calculated_sha256 = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
    if not isinstance(source_sha256, str) or source_sha256 != calculated_sha256:
        return False, "source_sha256_missing_or_mismatched"

    checks = record.get("source_checks")
    if not isinstance(checks, Mapping) or any(checks.get(name) is not True for name in REQUIRED_CHECKS):
        return False, "source_checks_incomplete"

    consent = record.get("user_consent")
    if not isinstance(consent, Mapping):
        return False, "explicit_user_consent_missing"
    if consent.get("received") is not True:
        return False, "explicit_user_consent_missing"
    if consent.get("scope") != "exact_source_preservation_only":
        return False, "user_consent_scope_invalid"
    if consent.get("source_text_sha256") != source_sha256:
        return False, "user_consent_hash_mismatch"
    if not isinstance(consent.get("evidence"), str) or not consent["evidence"].strip():
        return False, "user_consent_evidence_missing"

    if record.get("approved_by") != "user_explicit_chat_approval":
        return False, "explicit_user_approval_not_recorded"
    if not isinstance(record.get("version_title"), str) or not record["version_title"].strip():
        return False, "source_edition_missing"
    if not isinstance(record.get("license"), str) or not record["license"].strip():
        return False, "source_license_missing"
    attribution = record.get("attribution_url")
    if not isinstance(attribution, str) or not attribution.startswith("https://"):
        return False, "canonical_attribution_missing"

    provenance = record.get("source_verification_provenance")
    if not isinstance(provenance, Mapping):
        return False, "source_audit_provenance_missing"
    if provenance.get("reviewer_type") != "assistant_independent_source_audit":
        return False, "source_audit_provenance_invalid"
    if provenance.get("source_text_sha256") != source_sha256:
        return False, "source_audit_hash_mismatch"
    if provenance.get("canonical_attribution_url") != attribution:
        return False, "source_audit_attribution_mismatch"
    evidence = provenance.get("evidence_by_check")
    if not isinstance(evidence, Mapping):
        return False, "source_audit_evidence_missing"
    for name in REQUIRED_CHECKS:
        urls = evidence.get(name)
        if not isinstance(urls, list) or not urls or any(
            not isinstance(url, str) or not url.startswith(("https://", "http://"))
            for url in urls
        ):
            return False, f"source_audit_evidence_incomplete:{name}"

    return True, ""


def evaluate_editor_candidate(
    approval_record: Mapping[str, Any] | None,
    candidate_text: str,
) -> dict[str, Any]:
    """Evaluate a candidate before an editor may display it as preserved source.

    A valid result is only eligible for a human review screen. This function
    never saves, publishes, exports, or approves the candidate.
    """
    approval_id = (
        str(approval_record.get("approval_id"))
        if isinstance(approval_record, Mapping) and approval_record.get("approval_id")
        else None
    )
    valid, reason = _validate_approval_record(approval_record)
    if not valid:
        return _blocked("blocked_source_approval", reason, approval_id)

    assert isinstance(approval_record, Mapping)
    source_text = approval_record["source_text"]
    try:
        gate = evaluate_source_preservation(source_text, candidate_text)
    except (TypeError, ValueError) as exc:
        return _blocked("blocked_invalid_candidate", f"{type(exc).__name__}:{exc}", approval_id)

    if not gate["passed"]:
        result = _blocked("blocked_candidate_not_exact", "candidate_not_exact_unicode_copy", approval_id)
        result["source_preservation_gate"] = gate
        return result

    return {
        "status": "eligible_for_human_review",
        "reason": "exact_unicode_copy_of_fully_audited_approved_source",
        "approval_id": approval_id,
        "source_sha256": gate["source_sha256"],
        "source_preservation_gate": gate,
        "auto_approved": False,
        "human_approval_required": True,
        "persisted": False,
        "model_rewrite_allowed": False,
    }
