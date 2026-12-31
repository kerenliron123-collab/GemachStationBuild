#!/usr/bin/env python3
"""Fail-closed validation for the approved-but-gated 13-source Rambam scope decisions."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
EXPECTED_REFERENCES = {
    "Mishneh Torah, Torah Study 1:1",
    "Mishneh Torah, Torah Study 1:3",
    "Mishneh Torah, Torah Study 1:4",
    "Mishneh Torah, Torah Study 1:6",
    "Mishneh Torah, Slaves 1:1",
    "Mishneh Torah, Slaves 1:2",
    "Mishneh Torah, Slaves 1:4",
    "Mishneh Torah, Slaves 1:5",
    "Mishneh Torah, Slaves 1:6",
    "Mishneh Torah, Prayer and the Priestly Blessing 1:1",
    "Mishneh Torah, Prayer and the Priestly Blessing 1:2",
    "Mishneh Torah, Prayer and the Priestly Blessing 1:3",
    "Mishneh Torah, Prayer and the Priestly Blessing 1:5",
}
ACTIVE_SCOPES = {"exact_source_preservation_only", "read_only_exact_source_retrieval"}
BLOCKED_SCOPES = {"inference_for_new_blind_study_only", "private_blind_evaluation_only"}


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def parse_js_array(text: str) -> list[dict[str, Any]]:
    marker = "Object.freeze("
    marker_at = text.find(marker)
    start = text.find("[", marker_at + len(marker)) if marker_at >= 0 else -1
    if start < 0:
        raise ValueError("Missing Object.freeze records array.")
    depth = 0
    in_string = escaped = False
    end = -1
    for index in range(start, len(text)):
        ch = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            continue
        if ch == '"':
            in_string = True
        elif ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                end = index + 1
                break
    if end < 0:
        raise ValueError("Unterminated JS records array.")
    rows = json.loads(text[start:end])
    if not isinstance(rows, list):
        raise ValueError("JS registry is not an array.")
    return rows


SLAVES_PAGE_MAP = {
    "Mishneh Torah, Slaves 1:1": ([61], [341]),
    "Mishneh Torah, Slaves 1:2": ([61], [341]),
    "Mishneh Torah, Slaves 1:4": ([61], [341]),
    "Mishneh Torah, Slaves 1:5": ([61], [341]),
    "Mishneh Torah, Slaves 1:6": ([61, 62], [341, 342]),
}

def validate_packet(root: Path = ROOT) -> dict[str, Any]:
    candidate_doc = json.loads((root / "blind_evaluation_split_clean_candidates.json").read_text(encoding="utf-8"))
    candidates = [
        row for row in candidate_doc["clean_candidates"]
        if row.get("domain") == "rambam" and row.get("reference") in EXPECTED_REFERENCES
    ]
    by_reference = {row["reference"]: row for row in candidates}
    if set(by_reference) != EXPECTED_REFERENCES:
        raise ValueError("Candidate manifest must contain exactly the 13 requested Rambam references.")

    approvals = read_jsonl(root / "human_approvals.jsonl")
    approval_by_source = {
        row.get("source_id"): row for row in approvals
        if row.get("domain") == "rambam" and row.get("reference") in EXPECTED_REFERENCES
    }
    preservation = parse_js_array((root / "approved_exact_source_preservation_data.js").read_text(encoding="utf-8"))
    preservation_by_source = {
        row.get("source_id"): row for row in preservation
        if row.get("domain") == "rambam" and row.get("reference") in EXPECTED_REFERENCES
    }
    runtime = parse_js_array((root / "approved_runtime_source_memory_data.js").read_text(encoding="utf-8"))
    runtime_by_source = {
        row.get("source_id"): row for row in runtime
        if row.get("domain") == "rambam" and row.get("reference") in EXPECTED_REFERENCES
    }
    runtime_permissions = read_jsonl(root / "runtime_memory_permissions.jsonl")
    runtime_permission_by_source = {
        row.get("source_id"): row for row in runtime_permissions
        if row.get("source_id") in {candidate["source_id"] for candidate in candidates}
    }
    blind_requests = read_jsonl(root / "blind_evaluation_split_clean_candidate_requests.jsonl")
    blind_request_by_source = {
        row.get("source_id"): row for row in blind_requests
        if row.get("domain") == "rambam" and row.get("reference") in EXPECTED_REFERENCES
    }
    pending_reviews = read_jsonl(root / "pending_source_preservation_reviews.jsonl")
    pending_source_ids = {row.get("source_id") for row in pending_reviews}
    active_blind_doc = json.loads((root / "blind_evaluation_source_permissions.json").read_text(encoding="utf-8"))
    active_blind_ids = {row.get("source_id") for row in active_blind_doc.get("permissions", [])}
    matrix = json.loads((root / "rambam_13_source_permission_request_matrix_2026-12-31.json").read_text(encoding="utf-8"))

    decisions = matrix.get("scope_decisions", [])
    if len(decisions) != 52:
        raise ValueError("The approval matrix must include all 52 source-specific scope decisions.")

    checked = []
    for reference, candidate in by_reference.items():
        source_id = candidate["source_id"]
        approval = approval_by_source.get(source_id)
        preserved = preservation_by_source.get(source_id)
        runtime_record = runtime_by_source.get(source_id)
        runtime_permission = runtime_permission_by_source.get(source_id)
        blind_request = blind_request_by_source.get(source_id)
        if any(value is None for value in (approval, preserved, runtime_record, runtime_permission, blind_request)):
            raise ValueError(f"{reference} is missing an approved record or permission.")

        exact_text = approval.get("source_text")
        if not isinstance(exact_text, str) or not exact_text:
            raise ValueError(f"{reference} has no approved source text.")
        digest = hashlib.sha256(exact_text.encode("utf-8")).hexdigest()
        for row in (candidate, preserved, runtime_record, runtime_permission, blind_request):
            if row.get("source_text_sha256") != digest:
                raise ValueError(f"{reference} source SHA-256 mismatch across approved records.")
        if approval.get("approved_text") != exact_text or preserved.get("source_text") != exact_text or runtime_record.get("source_text") != exact_text:
            raise ValueError(f"{reference} is not preserved byte-for-byte across source registries.")
        if approval.get("status") != "approved" or approval.get("approval_scope") != "exact_source_preservation_only":
            raise ValueError(f"{reference} exact-source preservation approval is not active.")
        consent = approval.get("user_consent", {})
        if consent.get("received") is not True or consent.get("scope") != "exact_source_preservation_only" or consent.get("source_text_sha256") != digest:
            raise ValueError(f"{reference} lacks a matching explicit source-preservation consent record.")
        if runtime_permission.get("permission_status") != "approved" or runtime_permission.get("runtime_retrieval_allowed") is not True or runtime_permission.get("usage_scope") != "read_only_exact_source_retrieval":
            raise ValueError(f"{reference} read-only retrieval permission is not active.")
        if runtime_record.get("runtime_retrieval_allowed") is not True or runtime_record.get("usage_scope") != "read_only_exact_source_retrieval":
            raise ValueError(f"{reference} runtime source registry has incorrect retrieval flags.")
        for field in ("sft_eligible", "lora_eligible", "model_rewrite_approved", "model_weights_update_allowed"):
            if runtime_record.get(field) is not False:
                raise ValueError(f"{reference} must keep {field}=false.")
        if source_id in pending_source_ids:
            raise ValueError(f"{reference} is still present in the pending source-preservation queue.")
        if source_id in active_blind_ids:
            raise ValueError(f"{reference} entered the active blind-permission registry before source-authority clearance.")
        if candidate.get("source_authority_review_status") != "pending_unreviewed_source_page":
            raise ValueError(f"{reference} source-authority status must remain honestly pending.")
        if reference in SLAVES_PAGE_MAP:
            expected_pages, expected_leaves = SLAVES_PAGE_MAP[reference]
            scan = candidate.get("primary_print_scan_evidence", {})
            if scan.get("page_mapping_status") != "verified":
                raise ValueError(f"{reference} must have a verified print-page location.")
            if scan.get("verified_print_page_numbers") != expected_pages or scan.get("scan_page_indices") != expected_leaves:
                raise ValueError(f"{reference} print-page mapping is incorrect.")
            if scan.get("image_visually_compared") is not True:
                raise ValueError(f"{reference} lacks direct visual scan-image review.")
            if scan.get("status") != "verified_page_location_only":
                raise ValueError(f"{reference} must be marked as location-verified only.")
            if scan.get("source_page_review_status") != "unreviewed":
                raise ValueError(f"{reference} must not claim the electronic page transcription is proofread.")
            if scan.get("visual_review", {}).get("transcription_proofread") is not False:
                raise ValueError(f"{reference} must explicitly retain the unproofread transcription caveat.")
            if scan.get("visual_review", {}).get("character_for_character_identity_claimed") is not False:
                raise ValueError(f"{reference} must not claim character-for-character print/digital identity.")
            if candidate.get("print_scan_verification_status") != "verified_page_location_only":
                raise ValueError(f"{reference} print-scan status must be location-only.")
            if candidate.get("print_scan_verified") is not False:
                raise ValueError(f"{reference} must not claim full print-source authority clearance.")
        if blind_request.get("request_status") != "approved_by_user_pending_source_authority":
            raise ValueError(f"{reference} does not record the user's blind-scope decision.")
        if blind_request.get("requires_separate_explicit_user_approval") is not False or blind_request.get("private_blind_holdout_eligible") is not False:
            raise ValueError(f"{reference} blind scope must remain approved-but-not-active.")

        per_source = [row for row in decisions if row.get("source_id") == source_id]
        if len(per_source) != 4 or {row.get("scope") for row in per_source} != ACTIVE_SCOPES | BLOCKED_SCOPES:
            raise ValueError(f"{reference} does not have exactly four separately scoped decisions.")
        for row in per_source:
            if row.get("decision") != "approved_by_user":
                raise ValueError(f"{reference} is missing an explicit user approval decision.")
            must_activate = row["scope"] in ACTIVE_SCOPES
            if row.get("activated") is not must_activate:
                raise ValueError(f"{reference} has incorrect activation state for {row['scope']}.")
            if row.get("training_authorized") is not False or row.get("sft_eligible") is not False or row.get("lora_eligible") is not False or row.get("model_weights_update_allowed") is not False:
                raise ValueError(f"{reference} scope decision improperly authorizes training.")
        scan = candidate.get("primary_print_scan_evidence", {})
        checked.append({
            "reference": reference, "source_id": source_id,
            "source_text_sha256": digest,
            "scan_status": candidate.get("print_scan_verification_status"),
            "print_page_numbers": scan.get("verified_print_page_numbers"),
            "scan_leaf_numbers": scan.get("scan_page_indices"),
            "transcription_proofread": scan.get("visual_review", {}).get("transcription_proofread", False),
            "character_for_character_identity_claimed": scan.get("visual_review", {}).get("character_for_character_identity_claimed", False),
            "source_authority_review_status": candidate.get("source_authority_review_status"),
        })

    if matrix.get("status") != "user_approved_with_activation_gates":
        raise ValueError("Approval matrix status is inconsistent.")
    if matrix.get("user_approved_scope_count") != 52 or matrix.get("activated_scope_count") != 26 or matrix.get("activation_blocked_scope_count") != 26:
        raise ValueError("Approval matrix counts are inconsistent.")
    if matrix.get("permissions_granted") != 26 or matrix.get("active_new_blind_evaluation_permissions") != 0 or matrix.get("active_new_study_inference_permissions") != 0:
        raise ValueError("Only source preservation and read-only retrieval may be active.")
    if matrix.get("training_authorized") is not False or matrix.get("model_weights_update_allowed") is not False:
        raise ValueError("Training and model-weight updates must remain unauthorized.")

    return {
        "status": "validated_user_approved_with_activation_gates",
        "sources": 13,
        "user_approved_scope_decisions": 52,
        "activated_scopes": 26,
        "exact_source_preservation_approvals_active": 13,
        "read_only_retrieval_permissions_active": 13,
        "inference_permissions_approved_but_blocked": 13,
        "blind_permissions_approved_but_blocked": 13,
        "new_active_private_blind_permissions": 0,
        "training_authorized_sources": 0,
        "model_weights_changed": False,
        "source_rows": checked,
    }


if __name__ == "__main__":
    print(json.dumps(validate_packet(), ensure_ascii=False, indent=2))
