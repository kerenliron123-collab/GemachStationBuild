#!/usr/bin/env python3
"""Build pending, source-specific requests for read-only runtime retrieval.

This tool never grants permission. It creates a review queue only. Every
request remains pending until a separate explicit decision is recorded.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

APPROVALS = Path("lab/sentence_learning/human_approvals.jsonl")
RUNTIME_PERMISSIONS = Path("lab/sentence_learning/runtime_memory_permissions.jsonl")
EXCLUSIONS = Path("lab/training_data/sft_source_exclusions.jsonl")
INITIAL_TEST = Path("lab/sentence_learning/initial_test_sources.jsonl")
EXPANDED_TEST = Path("lab/sentence_learning/expanded_test_sources.jsonl")
RUNTIME_BLOCKS = Path("lab/sentence_learning/runtime_retrieval_permission_exclusions.jsonl")

REQUESTED_SCOPE = "read_only_exact_source_retrieval"
EXACT_ONLY_SCOPE = "exact_source_preservation_only"
SUPPORTED_LICENSES = {"public domain", "cc-by", "cc-by-sa"}
SOURCE_CHECKS = (
    "reference_checked", "edition_checked", "source_text_checked",
    "license_checked", "attribution_checked",
)
LOCKED_FALSE = (
    "sft_eligible", "lora_eligible", "model_rewrite_allowed",
    "model_weights_update_allowed",
)


def read_jsonl(path: Path, label: str, *, optional: bool = False) -> list[dict[str, Any]]:
    if not path.is_file():
        if optional:
            return []
        raise ValueError(f"{label} file is missing: {path}")
    rows: list[dict[str, Any]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{label} has invalid JSON on line {number}.") from exc
        if not isinstance(item, dict):
            raise ValueError(f"{label} line {number} must be a JSON object.")
        rows.append(item)
    return rows


def _safe_http_url(value: Any) -> bool:
    return isinstance(value, str) and value.startswith(("https://", "http://"))


def _evidence_links(provenance: dict[str, Any]) -> dict[str, list[str]]:
    evidence = provenance.get("evidence_by_check")
    if not isinstance(evidence, dict):
        raise ValueError("Missing per-check source verification evidence.")
    output: dict[str, list[str]] = {}
    for check in SOURCE_CHECKS:
        links = evidence.get(check)
        if not isinstance(links, list) or not links or any(not _safe_http_url(url) for url in links):
            raise ValueError(f"Missing valid evidence URL for {check}.")
        output[check] = sorted(set(links))
    return output


def _validate_approval(row: dict[str, Any]) -> tuple[str, dict[str, list[str]]]:
    approval_id = row.get("approval_id")
    if not isinstance(approval_id, str) or not approval_id.strip():
        raise ValueError("Approval record has no approval_id.")
    if row.get("status") != "approved" or row.get("approval_type") != "exact_source_preservation":
        raise ValueError(f"{approval_id}: not an approved exact-source-preservation record.")
    if row.get("approval_scope") != EXACT_ONLY_SCOPE:
        raise ValueError(f"{approval_id}: the existing approval is not exact-copy-only.")
    if row.get("approved_text") != row.get("source_text") or not isinstance(row.get("source_text"), str) or not row.get("source_text"):
        raise ValueError(f"{approval_id}: approved text is not an exact, non-empty source copy.")
    source_hash = hashlib.sha256(row["source_text"].encode("utf-8")).hexdigest()
    if row.get("source_text_sha256") != source_hash:
        raise ValueError(f"{approval_id}: source_text_sha256 mismatch.")
    consent = row.get("user_consent")
    if not isinstance(consent, dict) or consent.get("received") is not True:
        raise ValueError(f"{approval_id}: explicit existing source-preservation consent is missing.")
    if consent.get("scope") != EXACT_ONLY_SCOPE or consent.get("source_text_sha256") != source_hash:
        raise ValueError(f"{approval_id}: existing consent scope/hash mismatch.")
    if not isinstance(consent.get("evidence"), str) or not consent["evidence"].strip():
        raise ValueError(f"{approval_id}: existing source-preservation consent evidence is missing.")
    checks = row.get("source_checks")
    if not isinstance(checks, dict) or any(checks.get(name) is not True for name in SOURCE_CHECKS):
        raise ValueError(f"{approval_id}: one or more source checks are incomplete.")
    provenance = row.get("source_verification_provenance")
    if not isinstance(provenance, dict) or provenance.get("source_text_sha256") != source_hash:
        raise ValueError(f"{approval_id}: source verification provenance/hash mismatch.")
    if not _safe_http_url(row.get("source_url")):
        raise ValueError(f"{approval_id}: source URL is missing or invalid.")
    attribution = row.get("attribution_url") or row.get("declared_attribution_url")
    if not _safe_http_url(attribution):
        raise ValueError(f"{approval_id}: attribution URL is missing or invalid.")
    if not row.get("version_title") or not row.get("reference") or not row.get("domain") or not row.get("work"):
        raise ValueError(f"{approval_id}: source reference or edition metadata is incomplete.")
    license_name = str(row.get("license", "")).strip().casefold()
    if license_name not in SUPPORTED_LICENSES:
        raise ValueError(f"{approval_id}: unsupported or missing declared license.")
    return source_hash, _evidence_links(provenance)


def build_requests(
    approvals_path: Path = APPROVALS,
    permissions_path: Path = RUNTIME_PERMISSIONS,
    exclusions_path: Path = EXCLUSIONS,
    initial_test_path: Path = INITIAL_TEST,
    expanded_test_path: Path = EXPANDED_TEST,
    runtime_blocks_path: Path = RUNTIME_BLOCKS,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    approvals = read_jsonl(approvals_path, "Human approvals")
    permissions = read_jsonl(permissions_path, "Runtime permissions")
    exclusions = read_jsonl(exclusions_path, "User exclusions", optional=True)
    initial_test = read_jsonl(initial_test_path, "Initial test sources", optional=True)
    expanded_test = read_jsonl(expanded_test_path, "Expanded test sources", optional=True)
    runtime_blocks = read_jsonl(runtime_blocks_path, "Runtime retrieval rights blocks", optional=True)

    approval_by_id: dict[str, dict[str, Any]] = {}
    for row in approvals:
        approval_id = row.get("approval_id")
        if not isinstance(approval_id, str) or not approval_id.strip():
            raise ValueError("Every approval row must have a non-empty approval_id.")
        if approval_id in approval_by_id:
            raise ValueError(f"Duplicate approval_id: {approval_id}")
        approval_by_id[approval_id] = row

    permission_by_approval: dict[str, dict[str, Any]] = {}
    for permission in permissions:
        approval_id = permission.get("approval_id")
        if not isinstance(approval_id, str) or not approval_id.strip():
            raise ValueError("Every runtime permission must identify an approval_id.")
        if approval_id in permission_by_approval:
            raise ValueError(f"Duplicate runtime permission for {approval_id}.")
        permission_by_approval[approval_id] = permission

    exclusions_by_approval = {
        str(row["approval_id"]): row
        for row in exclusions
        if row.get("approval_id")
    }
    # A source exclusion scoped only to SFT is not a ban on read-only retrieval.
    # Keep such sources out of training while allowing a separate retrieval request.
    globally_excluded_ids = {
        approval_id for approval_id, row in exclusions_by_approval.items()
        if row.get("exclusion_scope") != "exclude_from_sft_training_candidates_only"
    }

    runtime_blocks_by_approval: dict[str, dict[str, Any]] = {}
    for block in runtime_blocks:
        approval_id = block.get("approval_id")
        if not isinstance(approval_id, str) or not approval_id.strip():
            raise ValueError("Every runtime rights block must identify an approval_id.")
        if approval_id in runtime_blocks_by_approval:
            raise ValueError(f"Duplicate runtime rights block for {approval_id}.")
        approval = approval_by_id.get(approval_id)
        if approval is None:
            raise ValueError(f"Runtime rights block references unknown approval_id {approval_id}.")
        expected_hash = hashlib.sha256(str(approval.get("source_text", "")).encode("utf-8")).hexdigest()
        if block.get("source_text_sha256") != expected_hash or approval.get("source_text_sha256") != expected_hash:
            raise ValueError(f"Runtime rights block SHA-256 mismatch for {approval_id}.")
        if block.get("status") != "blocked_due_rights_conflict":
            raise ValueError(f"Runtime rights block for {approval_id} is not explicitly blocked.")
        if block.get("exclusion_scope") != "exclude_from_runtime_retrieval_until_rights_resolved":
            raise ValueError(f"Runtime rights block for {approval_id} has an invalid scope.")
        if not isinstance(block.get("reason"), str) or not block["reason"].strip():
            raise ValueError(f"Runtime rights block for {approval_id} lacks a reason.")
        if not isinstance(block.get("evidence_urls"), list) or not block["evidence_urls"] or any(not _safe_http_url(url) for url in block["evidence_urls"]):
            raise ValueError(f"Runtime rights block for {approval_id} lacks evidence URLs.")
        if approval_id in permission_by_approval:
            raise ValueError(f"Runtime rights block conflicts with an active permission for {approval_id}.")
        runtime_blocks_by_approval[approval_id] = block

    # Public/test source IDs are noted for audit; these records are never
    # promoted to a private blind holdout by this tool.
    public_test_ids = {
        str(row.get("source_id"))
        for row in [*initial_test, *expanded_test]
        if row.get("source_id")
    }
    public_test_references = {
        (str(row.get("domain", "")), str(row.get("reference", "")))
        for row in [*initial_test, *expanded_test]
        if row.get("reference")
    }
    public_test_hashes = {
        hashlib.sha256(row["text"].encode("utf-8")).hexdigest()
        for row in [*initial_test, *expanded_test]
        if isinstance(row.get("text"), str) and row.get("text")
    }
    active_permissions_overlapping_public_test = 0
    for approval_id in permission_by_approval:
        active_approval = approval_by_id.get(approval_id, {})
        active_text = active_approval.get("source_text")
        active_hash = (
            hashlib.sha256(active_text.encode("utf-8")).hexdigest()
            if isinstance(active_text, str) and active_text else ""
        )
        if (
            str(active_approval.get("source_id", "")) in public_test_ids
            or (str(active_approval.get("domain", "")), str(active_approval.get("reference", ""))) in public_test_references
            or active_hash in public_test_hashes
        ):
            active_permissions_overlapping_public_test += 1

    requests: list[dict[str, Any]] = []
    excluded_count = 0
    already_authorized_count = 0
    incomplete_count = 0
    public_test_count = 0
    blocked_rights_count = 0

    for approval_id in sorted(approval_by_id):
        row = approval_by_id[approval_id]
        if approval_id in globally_excluded_ids:
            excluded_count += 1
            continue
        if approval_id in runtime_blocks_by_approval:
            blocked_rights_count += 1
            continue
        if approval_id in permission_by_approval:
            already_authorized_count += 1
            continue
        try:
            source_hash, evidence = _validate_approval(row)
        except ValueError:
            incomplete_count += 1
            continue

        public_test_overlap = (
            str(row.get("source_id", "")) in public_test_ids
            or (str(row.get("domain", "")), str(row.get("reference", ""))) in public_test_references
            or source_hash in public_test_hashes
        )
        sft_exclusion = exclusions_by_approval.get(approval_id)
        if public_test_overlap:
            public_test_count += 1

        requests.append({
            "request_id": "runtime-retrieval-request-" + hashlib.sha256(approval_id.encode("utf-8")).hexdigest()[:16],
            "request_status": "pending_user_decision",
            "permission_status": "not_approved",
            "permission_id": None,
            "approval_id": approval_id,
            "source_id": row["source_id"],
            "domain": row["domain"],
            "work": row["work"],
            "reference": row["reference"],
            "version_title": row["version_title"],
            "license": row["license"],
            "source_text_sha256": source_hash,
            "source_url": row["source_url"],
            "attribution_url": row.get("attribution_url") or row.get("declared_attribution_url"),
            "existing_approval_scope": EXACT_ONLY_SCOPE,
            "existing_source_checks": {name: True for name in SOURCE_CHECKS},
            "sft_training_excluded_by_user": bool(
                sft_exclusion
                and sft_exclusion.get("exclusion_scope") == "exclude_from_sft_training_candidates_only"
            ),
            "sft_training_exclusion_scope": (
                sft_exclusion.get("exclusion_scope") if sft_exclusion else None
            ),
            "sft_training_exclusion_reason": (
                sft_exclusion.get("reason") if sft_exclusion else None
            ),
            "source_verification_evidence": evidence,
            "requested_usage_scope": REQUESTED_SCOPE,
            "requested_usage_description": (
                "Permit this exact, already-approved source text to be retrieved read-only "
                "and supplied unchanged as context in a source-memory comparison. This request "
                "does not permit paraphrase, editorial rewriting, independent generated-source "
                "approval, SFT, LoRA, training, or model-weight updates. Every generated candidate "
                "remains pending human review."
            ),
            "runtime_retrieval_allowed": False,
            "sft_eligible": False,
            "lora_eligible": False,
            "model_rewrite_allowed": False,
            "model_weights_update_allowed": False,
            "private_blind_holdout_eligible": False,
            "public_test_overlap": public_test_overlap,
            "approval_required_from_user": True,
            "decision_evidence": None,
        })

    summary = {
        "status": "pending_review_queue_built",
        "approval_records_seen": len(approvals),
        "existing_runtime_permissions": len(permissions),
        "new_permission_requests": len(requests),
        "globally_excluded_by_user_exclusion_register": excluded_count,
        "blocked_due_known_rights_conflict": blocked_rights_count,
        "sft_only_excluded_sources_retained_for_separate_retrieval_review": sum(
            1 for approval_id, row in exclusions_by_approval.items()
            if row.get("exclusion_scope") == "exclude_from_sft_training_candidates_only"
            and approval_id not in globally_excluded_ids
            and approval_id not in runtime_blocks_by_approval
        ),
        "already_authorized_not_duplicated": already_authorized_count,
        "incomplete_or_unverifiable_approval_records": incomplete_count,
        "overlaps_public_test_sources_not_private_holdout": public_test_count,
        "active_runtime_permissions_overlapping_public_test_sources_not_private_holdout": active_permissions_overlapping_public_test,
        "requests_pending_user_decision": len(requests),
        "runtime_retrieval_authorized_by_this_queue": 0,
        "training_authorized_by_this_queue": 0,
        "private_blind_holdout_sources_created": 0,
        "training_started": False,
        "model_weights_changed": False,
        "domains": dict(sorted(Counter(item["domain"] for item in requests).items())),
        "limitations": [
            "This queue is a request packet only; it does not create a runtime permission.",
            "Existing exact-source-preservation consent is not treated as runtime-retrieval consent.",
            "Sources overlapping public test sets are flagged and cannot be counted as a private blind holdout.",
            "Known source-rights conflicts are excluded from runtime retrieval until resolved and are recorded in a separate block registry.",
            "Only sources with complete source, edition, attribution, license, consent, and hash evidence are included.",
        ],
    }
    return requests, summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approvals", type=Path, default=APPROVALS)
    parser.add_argument("--permissions", type=Path, default=RUNTIME_PERMISSIONS)
    parser.add_argument("--exclusions", type=Path, default=EXCLUSIONS)
    parser.add_argument("--initial-test", type=Path, default=INITIAL_TEST)
    parser.add_argument("--expanded-test", type=Path, default=EXPANDED_TEST)
    parser.add_argument("--runtime-blocks", type=Path, default=RUNTIME_BLOCKS)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        requests, summary = build_requests(
            args.approvals, args.permissions, args.exclusions,
            args.initial_test, args.expanded_test, args.runtime_blocks,
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            "".join(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n" for item in requests),
            encoding="utf-8",
        )
        args.summary.write_text(
            json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "runtime_retrieval_authorized_by_this_queue": 0,
            "training_started": False,
            "model_weights_changed": False,
        }, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
