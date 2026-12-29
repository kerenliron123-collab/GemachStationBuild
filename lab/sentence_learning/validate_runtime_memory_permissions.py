#!/usr/bin/env python3
"""Fail-closed consistency check for source approvals and read-only runtime permissions."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

APPROVALS = Path("lab/sentence_learning/human_approvals.jsonl")
PERMISSIONS = Path("lab/sentence_learning/runtime_memory_permissions.jsonl")
RUNTIME_JS = Path("lab/sentence_learning/approved_pd_source_memory_data.js")
EXCLUSIONS = Path("lab/sentence_learning/runtime_retrieval_permission_exclusions.jsonl")
EXPECTED_JS_PATH = "lab/sentence_learning/approved_pd_source_memory_data.js"
SCOPE = "read_only_exact_source_retrieval"
SOURCE_CHECKS = (
    "reference_checked", "edition_checked", "source_text_checked",
    "license_checked", "attribution_checked",
)
LOCKED_FALSE = (
    "sft_eligible", "lora_eligible", "model_rewrite_allowed",
    "model_weights_update_allowed",
)
REQUIRED_PERMISSION = (
    "permission_id", "permission_status", "approval_id", "source_id",
    "source_text_sha256", "runtime_retrieval_allowed", "usage_scope",
    *LOCKED_FALSE, "permission_source_path", "permission_source_git_blob_sha",
)


def read_jsonl(path: Path, label: str) -> list[dict[str, Any]]:
    if not path.is_file():
        raise ValueError(f"{label} file is missing: {path}")
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{label} contains invalid JSON on line {number}.") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{label} line {number} must be a JSON object.")
        rows.append(row)
    return rows


def git_blob_sha(data: bytes) -> str:
    """Calculate Git's SHA-1 blob identifier directly from the exact file bytes."""
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def parse_runtime_js(text: str) -> list[dict[str, Any]]:
    marker = "Object.freeze("
    marker_at = text.find(marker)
    start = text.find("[", marker_at + len(marker)) if marker_at >= 0 else -1
    if start < 0:
        raise ValueError("Runtime JS registry has no Object.freeze([...]) records array.")
    depth = 0
    in_string = escaped = False
    end = None
    for index in range(start, len(text)):
        char = text[index]
        if in_string:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
            if depth == 0:
                end = index + 1
                break
    if end is None:
        raise ValueError("Runtime JS registry records array is incomplete.")
    try:
        rows = json.loads(text[start:end])
    except json.JSONDecodeError as exc:
        raise ValueError("Runtime JS registry records must be JSON-compatible.") from exc
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("Runtime JS registry must contain an array of objects.")
    return rows


def unique_index(rows: list[dict[str, Any]], key: str, label: str) -> dict[str, dict[str, Any]]:
    result = {}
    for number, row in enumerate(rows, 1):
        value = row.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{label} record {number} is missing {key}.")
        if value in result:
            raise ValueError(f"{label} contains duplicate {key}: {value}.")
        result[value] = row
    return result


def validate_runtime_memory_permissions(
    approvals_path: Path = APPROVALS,
    permissions_path: Path = PERMISSIONS,
    runtime_js_path: Path = RUNTIME_JS,
    exclusions_path: Path = EXCLUSIONS,
) -> dict[str, Any]:
    approvals = read_jsonl(approvals_path, "Human approvals")
    permissions = read_jsonl(permissions_path, "Runtime permissions")
    exclusions = read_jsonl(exclusions_path, "Runtime retrieval exclusions")
    if not runtime_js_path.is_file():
        raise ValueError(f"Runtime JS registry is missing: {runtime_js_path}")
    js_bytes = runtime_js_path.read_bytes()
    js_rows = parse_runtime_js(js_bytes.decode("utf-8"))

    approval_by_id = unique_index(approvals, "approval_id", "Human approvals")
    permission_by_id = unique_index(permissions, "permission_id", "Runtime permissions")
    permission_by_approval = unique_index(permissions, "approval_id", "Runtime permissions")
    js_by_approval = unique_index(js_rows, "approval_id", "Runtime JS registry")
    exclusion_by_approval = unique_index(exclusions, "approval_id", "Runtime retrieval exclusions")
    active_source_ids = {row.get("source_id") for row in permissions} | {row.get("source_id") for row in js_rows}
    for approval_id, exclusion in exclusion_by_approval.items():
        if exclusion.get("status") != "blocked_due_rights_conflict":
            raise ValueError(f"Runtime exclusion {approval_id} has an unsupported status.")
        if exclusion.get("exclusion_scope") != "exclude_from_runtime_retrieval_until_rights_resolved":
            raise ValueError(f"Runtime exclusion {approval_id} has an unsupported scope.")
        if exclusion.get("runtime_retrieval_allowed") is not False or exclusion.get("training_authorized") is not False:
            raise ValueError(f"Runtime exclusion {approval_id} must keep retrieval and training disabled.")
        if approval_id in permission_by_approval or approval_id in js_by_approval or exclusion.get("source_id") in active_source_ids:
            raise ValueError(f"Rights-conflicted source {approval_id} must not appear in active runtime permissions or registry.")
    if set(permission_by_approval) != set(js_by_approval):
        raise ValueError("Runtime permissions and JS registry contain different approval IDs.")

    expected_blob = git_blob_sha(js_bytes)
    for permission_id, permission in permission_by_id.items():
        missing = [key for key in REQUIRED_PERMISSION if key not in permission or permission[key] in (None, "")]
        if missing:
            raise ValueError(f"Runtime permission {permission_id} is incomplete: {', '.join(missing)}.")
        if permission["permission_status"] != "approved" or permission["runtime_retrieval_allowed"] is not True:
            raise ValueError(f"Runtime permission {permission_id} is not explicitly approved for retrieval.")
        if permission["usage_scope"] != SCOPE:
            raise ValueError(f"Runtime permission {permission_id} has an unsupported usage scope.")
        for field in LOCKED_FALSE:
            if permission[field] is not False:
                raise ValueError(f"Runtime permission {permission_id} must explicitly keep {field}=false.")
        if permission["permission_source_path"] != EXPECTED_JS_PATH:
            raise ValueError(f"Runtime permission {permission_id} points to an unexpected JS registry.")
        if permission["permission_source_git_blob_sha"] != expected_blob:
            raise ValueError(f"Runtime permission {permission_id} has a stale JS registry Git blob SHA.")

        approval_id = permission["approval_id"]
        approval = approval_by_id.get(approval_id)
        if approval is None:
            raise ValueError(f"Runtime permission {permission_id} references an unknown source approval.")
        if approval.get("status") != "approved" or approval.get("approval_type") != "exact_source_preservation":
            raise ValueError(f"Underlying approval for {permission_id} is not an approved exact-source record.")
        if approval.get("approval_scope") != "exact_source_preservation_only":
            raise ValueError(f"Underlying approval for {permission_id} does not retain exact-only scope.")
        if approval.get("source_id") != permission["source_id"]:
            raise ValueError(f"Runtime permission {permission_id} has a different source_id.")
        source_text = approval.get("source_text")
        if not isinstance(source_text, str) or not source_text:
            raise ValueError(f"Underlying approval for {permission_id} has no exact source text.")
        source_sha = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
        if permission["source_text_sha256"] != source_sha or approval.get("source_text_sha256") != source_sha:
            raise ValueError(f"Runtime permission {permission_id} source SHA-256 does not match.")
        if approval.get("approved_text") != source_text:
            raise ValueError(f"Underlying approval for {permission_id} is not a verbatim source copy.")
        consent = approval.get("user_consent")
        if not isinstance(consent, dict) or consent.get("received") is not True:
            raise ValueError(f"Underlying approval for {permission_id} lacks explicit user consent.")
        if consent.get("scope") != "exact_source_preservation_only" or consent.get("source_text_sha256") != source_sha:
            raise ValueError(f"Underlying approval for {permission_id} has a mismatched consent scope or hash.")
        checks = approval.get("source_checks")
        if not isinstance(checks, dict) or any(checks.get(key) is not True for key in SOURCE_CHECKS):
            raise ValueError(f"Underlying approval for {permission_id} has incomplete source checks.")

        js_record = js_by_approval[approval_id]
        expected_js = {
            "source_id": permission["source_id"],
            "source_text_sha256": source_sha,
            "source_text": source_text,
            "usage_scope": SCOPE,
            "runtime_retrieval_allowed": True,
            "sft_eligible": False,
            "lora_eligible": False,
            "model_rewrite_approved": False,
            "model_weights_update_allowed": False,
        }
        for field, expected in expected_js.items():
            if js_record.get(field) != expected:
                raise ValueError(f"Runtime JS entry {approval_id} does not match {field}.")

    return {
        "status": "validated",
        "runtime_retrieval_permissions": len(permissions),
        "runtime_registry_records": len(js_rows),
        "blocked_rights_exclusions": len(exclusions),
        "training_authorized_sources_from_this_registry": 0,
        "sft_eligible": False,
        "lora_eligible": False,
        "model_rewrite_allowed": False,
        "model_weights_update_allowed": False,
        "training_started": False,
        "model_weights_changed": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approvals", type=Path, default=APPROVALS)
    parser.add_argument("--permissions", type=Path, default=PERMISSIONS)
    parser.add_argument("--runtime-registry", type=Path, default=RUNTIME_JS)
    parser.add_argument("--exclusions", type=Path, default=EXCLUSIONS)
    args = parser.parse_args(argv)
    try:
        result = validate_runtime_memory_permissions(args.approvals, args.permissions, args.runtime_registry, args.exclusions)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "training_started": False,
            "model_weights_changed": False,
        }, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
