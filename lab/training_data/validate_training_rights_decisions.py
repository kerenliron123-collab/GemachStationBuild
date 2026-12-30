#!/usr/bin/env python3
"""Validate human-submitted training-rights review packets without granting training rights."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

TARGET_DECISION = "approved_for_independent_review"
TRAINING_SCOPE = "sft_lora_model_weight_training_for_exact_source_retrieval_verbatim_reconstruction_and_fidelity_evaluation"
HEX_256 = re.compile(r"^[0-9a-f]{64}$", re.IGNORECASE)


def read_jsonl(path: Path, *, missing_ok: bool = False) -> list[dict[str, Any]]:
    if not path.exists() and missing_ok:
        return []
    rows: list[dict[str, Any]] = []
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            value = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path.name}:{line_no}: invalid JSON: {exc}") from exc
        if not isinstance(value, dict):
            raise ValueError(f"{path.name}:{line_no}: expected a JSON object")
        rows.append(value)
    return rows


def _nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_https_url(value: Any) -> bool:
    if not _nonempty(value):
        return False
    parsed = urlparse(value.strip())
    return parsed.scheme == "https" and bool(parsed.netloc)


def _is_iso_datetime(value: Any) -> bool:
    if not _nonempty(value):
        return False
    try:
        datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def _license_family(license_name: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", "", license_name.casefold())
    if "publicdomain" in normalized or normalized in {"cc0", "cc01"}:
        return "public_domain"
    if "by" in normalized and "nc" in normalized and "sa" in normalized:
        return "cc_by_nc_sa"
    if "by" in normalized and "nc" in normalized:
        return "cc_by_nc"
    if "by" in normalized and "sa" in normalized:
        return "cc_by_sa"
    if "by" in normalized:
        return "cc_by"
    return "other"


def _matches_queue(decision: dict[str, Any], source: dict[str, Any]) -> list[str]:
    reasons = []
    for key in ("approval_id", "source_text_sha256", "domain", "reference", "license"):
        if decision.get(key) != source.get(key):
            reasons.append(f"{key}_does_not_match_review_queue")
    source_text = source.get("source_text")
    if isinstance(source_text, str):
        actual_hash = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
        if source.get("source_text_sha256") != actual_hash:
            reasons.append("review_queue_source_text_hash_mismatch")
    return reasons


def _validate_submission(decision: dict[str, Any], source: dict[str, Any]) -> list[str]:
    reasons = _matches_queue(decision, source)
    if decision.get("decision") != TARGET_DECISION:
        reasons.append("decision_not_submitted_for_independent_review")
        return reasons

    if source.get("eligible_for_independent_pd_basis_review") is not True:
        reasons.append("source_not_eligible_for_independent_pd_basis_review")

    if decision.get("requested_scope") != TRAINING_SCOPE:
        reasons.append("training_scope_missing_or_too_broad")

    if decision.get("rights_basis") not in {
        "public_domain_verified", "cc_license_terms_checked", "direct_permission"
    }:
        reasons.append("rights_basis_missing_or_invalid")

    family = _license_family(str(source.get("license") or ""))
    basis = decision.get("rights_basis")
    if family == "public_domain":
        if basis != "public_domain_verified":
            reasons.append("public_domain_requires_public_domain_basis")
        if not _nonempty(decision.get("jurisdiction")):
            reasons.append("public_domain_jurisdiction_missing")
    elif family in {"cc_by", "cc_by_sa"}:
        if basis != "cc_license_terms_checked":
            reasons.append("cc_license_requires_license_terms_review")
        if not _nonempty(decision.get("license_version")):
            reasons.append("cc_license_version_missing")
    elif family in {"cc_by_nc", "cc_by_nc_sa"}:
        if basis != "direct_permission":
            reasons.append("noncommercial_license_requires_separate_direct_permission")
    elif basis != "direct_permission":
        reasons.append("unresolved_license_requires_direct_permission")

    if not _is_https_url(decision.get("evidence_reference")):
        reasons.append("evidence_reference_must_be_https_url")
    if not HEX_256.fullmatch(str(decision.get("evidence_sha256") or "")):
        reasons.append("evidence_sha256_missing_or_invalid")
    if not _nonempty(decision.get("rights_holder_or_basis")):
        reasons.append("rights_holder_or_basis_missing")
    if family == "public_domain":
        # Public-domain use is assessed through an evidenced legal basis and
        # jurisdiction, not a fictitious rights-holder permission checkbox.
        # These attestations are still only a packet for independent review.
        if decision.get("public_domain_training_scope_assessed") is not True:
            reasons.append("public_domain_sft_lora_scope_not_assessed")
        if decision.get("public_domain_weight_update_scope_assessed") is not True:
            reasons.append("public_domain_weight_update_scope_not_assessed")
    else:
        if decision.get("ai_training_permission_confirmed") is not True:
            reasons.append("sft_lora_training_permission_not_explicitly_confirmed")
        if decision.get("weight_updates_permission_confirmed") is not True:
            reasons.append("model_weight_updates_permission_not_explicitly_confirmed")

    distribution_plan = decision.get("distribution_plan")
    commercial_status = decision.get("commercial_use_status")
    allowed_distribution_plans = {"internal_only", "open_weights", "commercial_release", "other"}
    if distribution_plan not in allowed_distribution_plans:
        reasons.append("model_distribution_plan_missing")
    elif distribution_plan in {"open_weights", "commercial_release"} and commercial_status != "allowed":
        reasons.append("commercial_use_not_confirmed_allowed_for_distribution")
    elif distribution_plan == "internal_only" and commercial_status not in {"allowed", "prohibited", "not_in_scope"}:
        reasons.append("commercial_scope_must_be_explicit_for_internal_only")
    elif distribution_plan == "other":
        if not _nonempty(decision.get("distribution_plan_details")):
            reasons.append("other_distribution_plan_details_missing")
        if commercial_status not in {"allowed", "prohibited", "not_in_scope"}:
            reasons.append("commercial_scope_must_be_explicit_for_other_distribution")
    if decision.get("attribution_plan_confirmed") is not True:
        reasons.append("attribution_plan_not_confirmed")
    if family in {"cc_by_sa", "cc_by_nc_sa"} and decision.get("share_alike_plan_confirmed") is not True:
        reasons.append("share_alike_plan_not_confirmed")
    if not _nonempty(decision.get("reviewer_name")):
        reasons.append("reviewer_name_missing")
    if not _nonempty(decision.get("reviewer_role")):
        reasons.append("reviewer_role_missing")
    if decision.get("authorized_to_submit_for_review") is not True:
        reasons.append("reviewer_authority_attestation_missing")
    if decision.get("user_scope_acknowledged") is not True:
        reasons.append("requested_scope_not_acknowledged")
    if not _is_iso_datetime(decision.get("decided_at")):
        reasons.append("decision_timestamp_missing_or_invalid")
    return reasons


def validate_decisions(
    queue_rows: list[dict[str, Any]], decision_rows: list[dict[str, Any]]
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    queue_by_id: dict[str, dict[str, Any]] = {}
    for row in queue_rows:
        approval_id = row.get("approval_id")
        if not _nonempty(approval_id):
            raise ValueError("Review queue contains a row without approval_id.")
        if approval_id in queue_by_id:
            raise ValueError(f"Review queue contains duplicate approval_id: {approval_id}")
        queue_by_id[approval_id] = row

    seen: set[str] = set()
    output: list[dict[str, Any]] = []
    ready = excluded = pending = invalid = 0

    for row in decision_rows:
        approval_id = row.get("approval_id")
        reasons: list[str] = []
        source = queue_by_id.get(approval_id) if isinstance(approval_id, str) else None
        if not source:
            reasons.append("approval_id_not_found_in_review_queue")
        if approval_id in seen:
            reasons.append("duplicate_decision_for_approval_id")
        if isinstance(approval_id, str):
            seen.add(approval_id)

        decision = row.get("decision")
        if decision not in {"pending", "excluded", TARGET_DECISION}:
            reasons.append("unsupported_decision_value")
        if source and decision == TARGET_DECISION:
            reasons.extend(_validate_submission(row, source))
        elif source:
            reasons.extend(_matches_queue(row, source))

        if reasons:
            invalid += 1
            status = "invalid"
        elif decision == "excluded":
            excluded += 1
            status = "excluded"
        elif decision == TARGET_DECISION:
            ready += 1
            status = "ready_for_independent_rights_review"
        else:
            pending += 1
            status = "pending"

        output.append({
            "approval_id": approval_id,
            "status": status,
            "training_authorized": False,
            "reasons": sorted(set(reasons)),
            "source_text_sha256": row.get("source_text_sha256"),
        })

    report = {
        "status": "rights_review_submissions_validated" if invalid == 0 else "invalid_rights_review_submissions",
        "queue_records": len(queue_rows),
        "decision_records": len(decision_rows),
        "ready_for_independent_rights_review": ready,
        "excluded": excluded,
        "pending": pending,
        "invalid": invalid,
        "training_authorized_records": 0,
        "training_started": False,
        "model_weights_changed": False,
        "independent_rights_review_required": True,
        "note": (
            "A complete submission is only a review packet. This validator does not verify "
            "the truth or legal sufficiency of external evidence, does not grant training "
            "permission, and never authorizes SFT or changes model weights."
        ),
    }
    return report, output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--decisions", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    queue_rows = read_jsonl(args.queue)
    decision_rows = read_jsonl(args.decisions, missing_ok=True)
    report, rows = validate_decisions(queue_rows, decision_rows)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "rights_review_submission_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (args.output_dir / "rights_review_submission_status.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 2 if report["invalid"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
