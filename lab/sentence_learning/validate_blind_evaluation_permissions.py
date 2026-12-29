#!/usr/bin/env python3
"""Fail-closed validation for separately approved private blind-evaluation sources."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from typing import Any
from validate_runtime_memory_permissions import git_blob_sha, read_jsonl

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PERMISSIONS = ROOT / "lab/sentence_learning/blind_evaluation_source_permissions.json"
DEFAULT_EXCLUSIONS = ROOT / "lab/sentence_learning/blind_evaluation_source_exclusions.json"
DEFAULT_APPROVALS = ROOT / "lab/sentence_learning/human_approvals.jsonl"
DEFAULT_SOURCE_REGISTRY = DEFAULT_APPROVALS
DEFAULT_RUNTIME_EXCLUSIONS = ROOT / "lab/sentence_learning/runtime_retrieval_permission_exclusions.jsonl"
SCOPE = "private_blind_evaluation_only"
APPROVER = "user_explicit_blind_evaluation_approval"
SOURCE_SCOPE = "exact_source_preservation_only"
CHECKS = ("reference_checked", "edition_checked", "source_text_checked", "license_checked", "attribution_checked")
LOCKED_FALSE = ("runtime_retrieval_allowed", "sft_eligible", "lora_eligible", "model_rewrite_allowed", "model_weights_update_allowed")
LICENSES = {"public domain", "cc-by", "cc-by-sa", "cc-by-sa 4.0"}
PUBLIC_TEST_SOURCE_ID = "tanakh-genesis-1-3-additional-20261224"
RIGHTS_BLOCKED_SOURCE_ID = "shulchan_aruch-a932a57ff15306a05af8"
PRIOR_BLIND_EVALUATION_SOURCES = {
    "tanakh-d898ea63697883bb01a8": {
        "reference": "Genesis 31:39",
        "study_id": "torah-strict-fidelity-blind-2026-12-23-run-51411248949",
    },
}


def read_json(path: Path, label: str) -> dict[str, Any]:
    if not path.is_file():
        raise ValueError(f"{label} file is missing: {path}")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{label} is invalid JSON.") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object.")
    return value


def require_https(value: Any, field: str) -> None:
    if not isinstance(value, str) or not value.startswith("https://"):
        raise ValueError(f"{field} must be an HTTPS URL.")


def unique_by(rows: list[dict[str, Any]], field: str, label: str) -> dict[str, dict[str, Any]]:
    indexed = {}
    for row in rows:
        value = row.get(field)
        if not isinstance(value, str) or not value:
            raise ValueError(f"{label} contains a row without {field}.")
        if value in indexed:
            raise ValueError(f"{label} contains duplicate {field}: {value}.")
        indexed[value] = row
    return indexed


def validate_blind_evaluation_source_permissions(
    permissions_path: Path = DEFAULT_PERMISSIONS,
    exclusions_path: Path = DEFAULT_EXCLUSIONS,
    approvals_path: Path = DEFAULT_APPROVALS,
    source_registry_path: Path = DEFAULT_SOURCE_REGISTRY,
    runtime_exclusions_path: Path = DEFAULT_RUNTIME_EXCLUSIONS,
) -> dict[str, Any]:
    document = read_json(permissions_path, "Blind-evaluation permission registry")
    if document.get("schema_version") != 1 or document.get("approval_scope") != SCOPE:
        raise ValueError("Permission registry must use schema_version=1 and private_blind_evaluation_only scope.")
    exclusions_doc = read_json(exclusions_path, "Blind-evaluation source exclusions")
    if exclusions_doc.get("schema_version") != 1 or not isinstance(exclusions_doc.get("exclusions"), list):
        raise ValueError("Blind-evaluation exclusions must use schema_version=1 and an exclusions array.")
    exclusion_by_source = unique_by(exclusions_doc["exclusions"], "source_id", "Blind-evaluation exclusions")

    if not source_registry_path.is_file():
        raise ValueError(f"Source-preservation approval register is missing: {source_registry_path}")
    registry_bytes = source_registry_path.read_bytes()
    if not approvals_path.is_file() or approvals_path.read_bytes() != registry_bytes:
        raise ValueError(
            "The blind source register must be the exact human source-preservation approval register; "
            "runtime retrieval registry files are not used for blind-only source authorization."
        )
    if document.get("source_registry_git_blob_sha") != git_blob_sha(registry_bytes):
        raise ValueError("Permission registry points to a stale source-preservation approval-register Git blob SHA.")
    source_approval_rows = read_jsonl(source_registry_path, "Source-preservation approval register")
    source_by_approval = unique_by(source_approval_rows, "approval_id", "Source-preservation approval register")
    approvals = unique_by(read_jsonl(approvals_path, "Human source approvals"), "approval_id", "Human source approvals")
    if source_by_approval != approvals:
        raise ValueError("Source-preservation register and approval log do not match exactly.")
    eligible_source_approvals = [
        row for row in source_approval_rows
        if row.get("status") == "approved"
        and row.get("approval_type") == "exact_source_preservation"
        and row.get("approval_scope") == SOURCE_SCOPE
        and row.get("user_consent", {}).get("received") is True
        and row.get("user_consent", {}).get("scope") == SOURCE_SCOPE
    ]
    source_by_id = unique_by(eligible_source_approvals, "source_id", "Eligible exact-source preservation approvals")
    runtime_exclusions = unique_by(read_jsonl(runtime_exclusions_path, "Runtime rights exclusions"), "source_id", "Runtime rights exclusions")

    public_exclusion = exclusion_by_source.get(PUBLIC_TEST_SOURCE_ID)
    if not public_exclusion or public_exclusion.get("status") != "excluded_public_test_overlap" or public_exclusion.get("public_test_overlap") is not True:
        raise ValueError("Genesis 1:3 must remain explicitly excluded for public-test overlap.")
    if PUBLIC_TEST_SOURCE_ID not in source_by_id:
        raise ValueError("The public-test-overlap exclusion no longer matches an approved exact-source record.")

    prior_blind_exclusion_count = 0
    for prior_source_id, prior_meta in PRIOR_BLIND_EVALUATION_SOURCES.items():
        prior_exclusion = exclusion_by_source.get(prior_source_id)
        prior_source = source_by_id.get(prior_source_id)
        if (
            not prior_exclusion
            or prior_exclusion.get("status") != "excluded_prior_blind_evaluation"
            or prior_exclusion.get("prior_study_id") != prior_meta["study_id"]
            or prior_exclusion.get("reference") != prior_meta["reference"]
            or prior_exclusion.get("public_test_overlap") is not False
            or prior_source is None
            or prior_source.get("reference") != prior_meta["reference"]
        ):
            raise ValueError(
                f"{prior_meta['reference']} must remain excluded because it was used in a prior blind evaluation."
            )
        prior_approval = approvals.get(prior_source.get("approval_id"))
        exact_prior_text = prior_approval.get("source_text") if prior_approval else None
        if not isinstance(exact_prior_text, str) or not exact_prior_text:
            raise ValueError(f"Prior blind-evaluation source {prior_meta['reference']} has no exact approved text.")
        prior_digest = hashlib.sha256(exact_prior_text.encode("utf-8")).hexdigest()
        if (
            prior_approval.get("source_id") != prior_source_id
            or prior_approval.get("reference") != prior_meta["reference"]
            or prior_approval.get("status") != "approved"
            or prior_approval.get("approval_scope") != SOURCE_SCOPE
            or prior_approval.get("source_text_sha256") != prior_digest
            or prior_source.get("source_text_sha256") != prior_digest
            or prior_exclusion.get("source_text_sha256") != prior_digest
        ):
            raise ValueError(f"Prior blind-evaluation exclusion for {prior_meta['reference']} does not match its exact source hash.")
        prior_blind_exclusion_count += 1
    rights_exclusion = exclusion_by_source.get(RIGHTS_BLOCKED_SOURCE_ID)
    runtime_rights_exclusion = runtime_exclusions.get(RIGHTS_BLOCKED_SOURCE_ID)
    if not rights_exclusion or not runtime_rights_exclusion or rights_exclusion.get("status") != "blocked_due_rights_conflict":
        raise ValueError("Choshen Mishpat 388:3 rights block must remain in both exclusion registers.")
    permission_rows = document.get("permissions")
    if not isinstance(permission_rows, list) or any(not isinstance(row, dict) for row in permission_rows):
        raise ValueError("Permissions must be an array of objects.")
    permission_by_source = unique_by(permission_rows, "source_id", "Blind-evaluation permissions")
    excluded_ids = set(exclusion_by_source)
    expected_ids = {source_id for source_id in source_by_id if source_id not in excluded_ids}
    if set(permission_by_source) != expected_ids:
        missing = sorted(expected_ids - set(permission_by_source))
        unexpected = sorted(set(permission_by_source) - expected_ids)
        raise ValueError(f"Permission source set mismatch; missing={missing}; unexpected={unexpected}.")

    seen_permission_ids, seen_approval_ids = set(), set()
    for row in permission_rows:
        required = (
            "evaluation_permission_id", "blind_evaluation_approval_id", "source_approval_id", "source_id",
            "source_text_sha256", "domain", "work", "reference", "version_title", "license", "source_url",
            "attribution_url", "rights_status", "rights_basis", "rights_evidence_urls", "source_checks",
            "permission_status", "approved_by", "approved_at", "approval_evidence", "usage_scope",
            "blind_evaluation_allowed", "private_blind_holdout_eligible", "public_test_overlap", *LOCKED_FALSE,
        )
        missing = [field for field in required if field not in row or row[field] in (None, "")]
        if missing:
            raise ValueError(f"{row.get('source_id', 'unknown source')} is incomplete: {', '.join(missing)}.")
        permission_id, approval_id, source_id = row["evaluation_permission_id"], row["source_approval_id"], row["source_id"]
        if permission_id in seen_permission_ids or approval_id in seen_approval_ids:
            raise ValueError("Duplicate evaluation permission ID or source approval ID.")
        seen_permission_ids.add(permission_id)
        seen_approval_ids.add(approval_id)
        source, approval = source_by_approval.get(approval_id), approvals.get(approval_id)
        if source is None or approval is None:
            raise ValueError(f"{permission_id} does not match an approved source record.")
        if source.get("source_id") != source_id or approval.get("source_id") != source_id:
            raise ValueError(f"{permission_id} has a source ID mismatch.")
        if approval.get("status") != "approved" or approval.get("approval_type") != "exact_source_preservation":
            raise ValueError(f"{permission_id} is not backed by an approved exact-source preservation record.")
        if approval.get("approval_scope") != SOURCE_SCOPE:
            raise ValueError(f"{permission_id} does not have the expected original source-preservation scope.")
        consent = approval.get("user_consent", {})
        if consent.get("received") is not True or consent.get("scope") != SOURCE_SCOPE:
            raise ValueError(f"{permission_id} is missing exact-source preservation consent evidence.")
        exact_text = approval.get("source_text")
        if not isinstance(exact_text, str) or not exact_text:
            raise ValueError(f"{permission_id} has no exact approved source text.")
        digest = hashlib.sha256(exact_text.encode("utf-8")).hexdigest()
        if digest != row["source_text_sha256"] or digest != source.get("source_text_sha256"):
            raise ValueError(f"{permission_id} exact source SHA-256 mismatch.")
        if approval.get("source_text_sha256") != digest or approval.get("approved_text") != exact_text:
            raise ValueError(f"{permission_id} original source approval does not preserve the same exact text.")
        for field in ("domain", "work", "reference", "version_title", "license", "source_url", "attribution_url"):
            if row[field] != source.get(field):
                raise ValueError(f"{permission_id} does not match source registry field {field}.")
        source_checks, approval_checks = source.get("source_checks", {}), approval.get("source_checks", {})
        if any(source_checks.get(name) is not True for name in CHECKS):
            raise ValueError(f"{permission_id} source checks are incomplete.")
        if approval_checks != source_checks or row["source_checks"] != source_checks:
            raise ValueError(f"{permission_id} source checks do not match the original source approval.")
        if row["permission_status"] != "approved" or row["approved_by"] != APPROVER:
            raise ValueError(f"{permission_id} lacks the user's separate blind-evaluation approval.")
        if row["usage_scope"] != SCOPE or row["blind_evaluation_allowed"] is not True:
            raise ValueError(f"{permission_id} has the wrong evaluation-only scope.")
        if row["private_blind_holdout_eligible"] is not True or row["public_test_overlap"] is not False:
            raise ValueError(f"{permission_id} is not eligible for a private blind holdout.")
        if source_id in exclusion_by_source:
            raise ValueError(f"{permission_id} is an excluded source.")
        if any(row[field] is not False for field in LOCKED_FALSE):
            raise ValueError(f"{permission_id} improperly authorizes retrieval, training, rewriting or weight updates.")
        if str(row["license"]).strip().lower() not in LICENSES:
            raise ValueError(f"{permission_id} has an unsupported recorded license.")
        if row["rights_status"] != "verified" or not str(row["rights_basis"]).strip():
            raise ValueError(f"{permission_id} lacks verified source-rights metadata.")
        evidence = row["rights_evidence_urls"]
        if not isinstance(evidence, list) or not evidence:
            raise ValueError(f"{permission_id} has no source-rights evidence URLs.")
        for url in evidence:
            require_https(url, "Rights evidence URL")
        require_https(row["source_url"], "Source URL")
        require_https(row["attribution_url"], "Attribution URL")
        if row["source_url"] not in evidence or row["attribution_url"] not in evidence:
            raise ValueError(f"{permission_id} must cite both exact source and attribution URLs.")
        if not str(row["approved_at"]).strip() or not str(row["approval_evidence"]).strip():
            raise ValueError(f"{permission_id} lacks approval evidence.")
        if row["blind_evaluation_approval_id"] == approval_id:
            raise ValueError(f"{permission_id} reused the source-preservation approval ID for blind evaluation.")

    return {
        "status": "validated",
        "approved_blind_evaluation_permission_records": len(permission_rows),
        "source_preservation_approval_records": len(source_by_id),
        "excluded_public_test_overlap_sources": 1,
        "excluded_prior_blind_evaluation_sources": prior_blind_exclusion_count,
        "blocked_rights_conflict_sources": 1,
        "training_authorized_sources_from_this_registry": 0,
        "runtime_retrieval_authorized_by_this_registry": 0,
        "additional_permission_records_needed_to_reach_20": max(0, 20 - len(permission_rows)),
        "pair_completeness_checked": False,
        "complete_paired_source_groups_verified": None,
        "private_blind_holdout_created": False,
        "blind_quality_gate_passed": False,
        "note": "This validator checks source permission records and provenance only. It does not inspect paired experiment outputs, prove 20 complete source pairs, create a private holdout, or authorize training."
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--permissions", type=Path, default=DEFAULT_PERMISSIONS)
    parser.add_argument("--exclusions", type=Path, default=DEFAULT_EXCLUSIONS)
    parser.add_argument("--approvals", type=Path, default=DEFAULT_APPROVALS)
    parser.add_argument(
        "--source-registry", type=Path, default=DEFAULT_SOURCE_REGISTRY,
        help="Exact-source preservation approval register (human_approvals.jsonl), not the runtime retrieval registry.",
    )
    parser.add_argument("--runtime-exclusions", type=Path, default=DEFAULT_RUNTIME_EXCLUSIONS)
    args = parser.parse_args()
    try:
        result = validate_blind_evaluation_source_permissions(
            args.permissions, args.exclusions, args.approvals, args.source_registry, args.runtime_exclusions
        )
        if result["approved_blind_evaluation_permission_records"] != 20:
            raise ValueError(
                "Expected exactly 20 approved private blind-evaluation permission records after "
                "applying source exclusions; "
                f"found {result['approved_blind_evaluation_permission_records']}."
            )
    except Exception as exc:
        print(json.dumps({"status": "failed", "error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False, indent=2))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
