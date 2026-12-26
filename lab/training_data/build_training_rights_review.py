#!/usr/bin/env python3
"""Build a separate, fail-closed review queue for model-training rights."""
from __future__ import annotations
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

TARGET_DOMAINS = {"tanakh", "gemara_bavli", "gemara_yerushalmi", "shulchan_aruch"}
REQUIRED_CHECKS = ("reference_checked", "edition_checked", "source_text_checked", "license_checked", "attribution_checked")

def _read_jsonl(path: Path | str) -> list[dict[str, Any]]:
    rows = []
    for line_number, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Line {line_number}: invalid JSON: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"Line {line_number}: expected an object")
        rows.append(row)
    return rows

def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()

def _license_route(license_name: str) -> tuple[str, str]:
    normalized = " ".join(license_name.strip().lower().replace("_", "-").split())
    if normalized in {"public domain", "public-domain", "cc0", "cc0 1.0"}:
        return ("jurisdiction_and_public_domain_evidence_required",
                "נדרשת ראיה שהמקור בנחלת הכלל בתחום השיפוט הרלוונטי.")
    if normalized in {"cc-by", "cc-by 4.0", "cc-by-4.0"}:
        return ("cc_version_and_attribution_review_required",
                "יש לאמת את גרסת הרישיון, זהות בעל הזכויות ותוכנית הייחוס.")
    if normalized in {"cc-by-sa", "cc-by-sa 4.0", "cc-by-sa-4.0"}:
        return ("cc_version_attribution_and_sharealike_review_required",
                "יש לאמת את גרסת הרישיון, הייחוס ותוכנית ShareAlike במקרה של הפצה.")
    if "nc" in normalized:
        return ("noncommercial_restriction_review_required",
                "קיים תנאי אי-מסחר; אין לכלול באימון מסחרי ללא היתר מתאים.")
    return ("license_unresolved", "הרישיון או גרסתו אינם ברורים; יש להחריג עד לבירור.")

def _copy_approval_is_complete(row: dict[str, Any]) -> tuple[bool, str]:
    if row.get("status") != "approved":
        return False, "not_approved"
    if row.get("approval_type") != "exact_source_preservation":
        return False, "not_exact_source_approval"
    if row.get("approval_scope") != "exact_source_preservation_only":
        return False, "scope_not_exact_source_only"
    if row.get("model_rewrite_approval") is not False:
        return False, "rewrite_permission_not_explicitly_denied_or_unset"
    source_text = row.get("source_text")
    if not isinstance(source_text, str) or not source_text:
        return False, "source_text_missing"
    if row.get("approved_text") != source_text:
        return False, "approved_text_not_exact_source"
    digest = _sha256(source_text)
    if row.get("source_text_sha256") != digest:
        return False, "source_hash_mismatch"
    consent = row.get("user_consent") or {}
    if consent.get("received") is not True:
        return False, "exact_copy_user_consent_missing"
    if consent.get("scope") != "exact_source_preservation_only":
        return False, "exact_copy_consent_scope_mismatch"
    if consent.get("source_text_sha256") != digest:
        return False, "exact_copy_consent_hash_mismatch"
    checks = row.get("source_checks") or {}
    if any(checks.get(name) is not True for name in REQUIRED_CHECKS):
        return False, "source_audit_incomplete"
    if row.get("license_conflict_detected") is True:
        return False, "license_conflict_detected"
    if not row.get("source_url") or not row.get("attribution_url"):
        return False, "source_or_attribution_url_missing"
    if not row.get("version_title") or not row.get("license"):
        return False, "edition_or_license_missing"
    return True, "copy_approval_valid_for_exact_preservation_only"

def _validated_user_exclusions(
    approvals: list[dict[str, Any]],
    exclusions_path: Path | None,
) -> tuple[set[str], list[dict[str, Any]]]:
    if exclusions_path is None:
        return set(), []
    approvals_by_id = {}
    for row in approvals:
        approval_id = row.get("approval_id")
        if not isinstance(approval_id, str) or not approval_id:
            continue
        if approval_id in approvals_by_id:
            raise ValueError(f"Duplicate approval_id in source approvals: {approval_id}")
        approvals_by_id[approval_id] = row

    seen: set[str] = set()
    excluded_ids: set[str] = set()
    audit_rows: list[dict[str, Any]] = []
    for line_number, decision in enumerate(_read_jsonl(exclusions_path), 1):
        approval_id = decision.get("approval_id")
        if not isinstance(approval_id, str) or approval_id not in approvals_by_id:
            raise ValueError(f"Exclusion line {line_number}: approval_id not found in source approvals.")
        if approval_id in seen:
            raise ValueError(f"Exclusion line {line_number}: duplicate approval_id.")
        seen.add(approval_id)
        source = approvals_by_id[approval_id]
        source_text = source.get("source_text")
        if not isinstance(source_text, str) or not source_text:
            raise ValueError(f"Exclusion line {line_number}: original source text is missing.")
        actual_hash = _sha256(source_text)
        if decision.get("source_text_sha256") != actual_hash or source.get("source_text_sha256") != actual_hash:
            raise ValueError(f"Exclusion line {line_number}: source hash does not match original approval.")
        if decision.get("status") != "excluded_by_user_request":
            raise ValueError(f"Exclusion line {line_number}: unsupported status.")
        if decision.get("exclusion_scope") != "exclude_from_sft_training_candidates_only":
            raise ValueError(f"Exclusion line {line_number}: exclusion scope must be limited to SFT candidates.")
        if not isinstance(decision.get("reason"), str) or not decision["reason"].strip():
            raise ValueError(f"Exclusion line {line_number}: reason is required.")
        if not isinstance(decision.get("recorded_at"), str) or not decision["recorded_at"].strip():
            raise ValueError(f"Exclusion line {line_number}: recorded_at is required.")
        if decision.get("decision_source") != "explicit_user_request_in_conversation":
            raise ValueError(f"Exclusion line {line_number}: explicit user request provenance is required.")
        excluded_ids.add(approval_id)
        audit_rows.append({
            "approval_id": approval_id,
            "source_id": source.get("source_id"),
            "source_text_sha256": actual_hash,
            "domain": source.get("domain"),
            "work": source.get("work"),
            "reference": source.get("reference"),
            "edition": source.get("version_title"),
            "license": source.get("license"),
            "status": decision["status"],
            "exclusion_scope": decision["exclusion_scope"],
            "reason": decision["reason"],
            "recorded_at": decision["recorded_at"],
            "decision_source": decision["decision_source"],
        })
    return excluded_ids, audit_rows


def build_training_rights_queue(
    approvals_path: Path | str,
    output_path: Path | str,
    exclusions_path: Path | None = None,
) -> dict[str, Any]:
    rows = _read_jsonl(approvals_path)
    user_excluded_ids, user_exclusions = _validated_user_exclusions(rows, exclusions_path)
    queue = []
    excluded = Counter()
    license_routes = Counter()
    for row in rows:
        if row.get("approval_id") in user_excluded_ids:
            excluded["user_requested_sft_exclusion"] += 1
            continue
        if row.get("domain") not in TARGET_DOMAINS:
            excluded["outside_requested_scope"] += 1
            continue
        valid, reason = _copy_approval_is_complete(row)
        if not valid:
            excluded[reason] += 1
            continue
        route, explanation = _license_route(str(row["license"]))
        license_routes[route] += 1
        source_text = row["source_text"]
        queue.append({
            "approval_id": row["approval_id"],
            "source_id": row.get("source_id"),
            "domain": row["domain"],
            "work": row.get("work"),
            "reference": row.get("reference"),
            "edition": row.get("version_title"),
            "license": row["license"],
            "source_url": row["source_url"],
            "attribution_url": row["attribution_url"],
            "source_text": source_text,
            "source_text_sha256": _sha256(source_text),
            "existing_permission": "exact_source_preservation_only",
            "model_rewrite_approval": False,
            "training_rights_route": route,
            "rights_note_he": explanation,
            "training_authorized": False,
            "training_decision": "pending",
            "requested_training_scope": "exact_source_retrieval_and_verbatim_reconstruction_only",
        })
    queue.sort(key=lambda row: (row["domain"], row.get("work") or "", row.get("reference") or ""))
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in queue), encoding="utf-8")
    exclusion_output = output.with_name("training_rights_review_exclusions.jsonl")
    exclusion_output.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in user_exclusions),
        encoding="utf-8",
    )
    summary = {
        "status": "training_rights_review_queue_built",
        "input_approval_records": len(rows),
        "review_queue_records": len(queue),
        "user_excluded_sft_candidates": len(user_exclusions),
        "user_excluded_sources": user_exclusions,
        "exclusion_audit_path": str(exclusion_output),
        "queue_by_domain": dict(Counter(row["domain"] for row in queue)),
        "queue_by_license_route": dict(license_routes),
        "excluded_records": dict(excluded),
        "training_authorized_records": 0,
        "training_started": False,
        "model_weights_changed": False,
        "note": "Existing approvals authorize exact source preservation only. This queue does not expand consent, interpret a license as legal advice, or authorize training. Each record requires a separate, evidenced training-rights decision.",
        "output_path": str(output),
    }
    output.with_name("training_rights_review_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return summary

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approvals", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--exclusions", type=Path, default=None)
    args = parser.parse_args()
    build_training_rights_queue(args.approvals, args.output, args.exclusions)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
