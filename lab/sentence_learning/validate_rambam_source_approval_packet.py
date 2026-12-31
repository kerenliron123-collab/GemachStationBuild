#!/usr/bin/env python3
"""Fail-closed integrity checks for the pending 13-source Rambam approval packet."""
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
LOCKED_FALSE = (
    "runtime_retrieval_allowed", "blind_evaluation_allowed",
    "private_blind_holdout_eligible", "sft_eligible", "lora_eligible",
    "model_weights_update_allowed",
)

def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        if not isinstance(row, dict):
            raise ValueError(f"{path.name} line {number} is not an object.")
        rows.append(row)
    return rows

def validate_packet(root: Path = ROOT) -> dict[str, Any]:
    candidate_doc = json.loads((root / "blind_evaluation_split_clean_candidates.json").read_text(encoding="utf-8"))
    candidates = [
        row for row in candidate_doc["clean_candidates"]
        if row.get("domain") == "rambam" and row.get("reference") in EXPECTED_REFERENCES
    ]
    by_reference = {row["reference"]: row for row in candidates}
    if set(by_reference) != EXPECTED_REFERENCES:
        raise ValueError("Candidate manifest must contain exactly the 13 requested Rambam references.")

    blind_rows = read_jsonl(root / "blind_evaluation_split_clean_candidate_requests.jsonl")
    blind = {
        row["source_id"]: row for row in blind_rows
        if row.get("domain") == "rambam" and row.get("reference") in EXPECTED_REFERENCES
    }
    preservation_rows = read_jsonl(root / "pending_source_preservation_reviews.jsonl")
    preservation = {
        row["source_id"]: row for row in preservation_rows
        if row.get("domain") == "rambam" and row.get("reference") in EXPECTED_REFERENCES
    }
    if len(blind) != 13 or len(preservation) != 13:
        raise ValueError("Each candidate needs one pending Blind request and one preservation review.")

    active_doc = json.loads((root / "blind_evaluation_source_permissions.json").read_text(encoding="utf-8"))
    active_ids = {str(row.get("source_id", "")) for row in active_doc.get("permissions", [])}
    approved_rows = read_jsonl(root / "human_approvals.jsonl")
    approved_ids = {str(row.get("source_id", "")) for row in approved_rows}

    checked = []
    for reference, candidate in by_reference.items():
        source_id = candidate["source_id"]
        blind_row = blind[source_id]
        review = preservation[source_id]
        text = review.get("source_text")
        if not isinstance(text, str) or not text:
            raise ValueError(f"{reference} has no exact source text in the preservation queue.")
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        if not (digest == candidate.get("source_text_sha256") == blind_row.get("source_text_sha256") == review.get("source_text_sha256")):
            raise ValueError(f"{reference} has a mismatched source SHA-256 across pending records.")
        if len(text) != candidate.get("source_text_length"):
            raise ValueError(f"{reference} source length does not match the candidate manifest.")
        if review.get("proposed_text") != text:
            raise ValueError(f"{reference} preservation candidate is not verbatim.")
        if review.get("status") != "pending_human_review" or review.get("human_decision") is not None:
            raise ValueError(f"{reference} preservation review must remain pending.")
        if review.get("scope") != "exact_source_preservation_only" or review.get("model_rewrite_approval") is not False:
            raise ValueError(f"{reference} preservation scope must remain exact-only.")
        if blind_row.get("request_status") != "pending_user_decision" or blind_row.get("requires_separate_explicit_user_approval") is not True:
            raise ValueError(f"{reference} Blind permission must remain pending.")
        if blind_row.get("source_preservation_review_id") != review.get("review_id"):
            raise ValueError(f"{reference} Blind request is not linked to the preservation review.")
        if candidate.get("source_authority_review_status") != "pending_unreviewed_source_page":
            raise ValueError(f"{reference} source authority status was incorrectly upgraded.")
        for field in LOCKED_FALSE:
            if review.get(field) is not False:
                raise ValueError(f"{reference} must keep {field}=false.")
        if source_id in active_ids or source_id in approved_ids:
            raise ValueError(f"{reference} appears in an active permission registry before approval.")
        checked.append({
            "reference": reference,
            "source_id": source_id,
            "source_text_sha256": digest,
            "scan_status": candidate.get("print_scan_verification_status"),
        })

    matrix = json.loads((root / "rambam_13_source_permission_request_matrix_2026-12-31.json").read_text(encoding="utf-8"))
    if matrix.get("status") != "pending_explicit_user_approval" or matrix.get("permissions_granted") != 0:
        raise ValueError("Permission matrix must remain pending with zero grants.")
    if matrix.get("source_count") != 13 or matrix.get("source_text_hashes_verified") != 13 or len(matrix.get("sources", [])) != 13:
        raise ValueError("Permission matrix counts are inconsistent.")
    if matrix.get("training_authorized") is not False or matrix.get("model_weights_update_allowed") is not False:
        raise ValueError("Permission packet must not authorize training or weight updates.")
    for row in matrix["sources"]:
        if set(row.get("permissions", {}).values()) != {"pending_user_decision"}:
            raise ValueError(f"{row.get('source_id')} has a non-pending permission.")
        for field in ("sft_eligible", "lora_eligible", "model_weights_update_allowed"):
            if row.get(field) is not False:
                raise ValueError(f"{row.get('source_id')} must keep {field}=false.")
    return {
        "status": "validated_pending_approval",
        "rambam_sources": len(checked),
        "source_hashes_verified": len(checked),
        "preservation_reviews_pending": len(preservation),
        "blind_requests_pending": len(blind),
        "active_permissions_granted": 0,
        "training_authorized_sources": 0,
        "model_weights_changed": False,
        "sources": checked,
    }

if __name__ == "__main__":
    print(json.dumps(validate_packet(), ensure_ascii=False, indent=2))
