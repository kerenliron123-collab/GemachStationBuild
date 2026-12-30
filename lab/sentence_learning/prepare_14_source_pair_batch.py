#!/usr/bin/env python3
"""Fail-closed preflight for a fixed 14-source read-only paired-memory experiment."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any


LOCKED_FALSE = (
    "sft_eligible",
    "lora_eligible",
    "model_rewrite_allowed",
    "model_weights_update_allowed",
)


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} must contain a JSON object.")
    return value


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        value = json.loads(line)
        if not isinstance(value, dict):
            raise ValueError(f"{path.name}:{number} is not a JSON object.")
        rows.append(value)
    return rows


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", type=Path, required=True)
    parser.add_argument("--approvals", type=Path, required=True)
    parser.add_argument("--runtime-permissions", type=Path, required=True)
    parser.add_argument("--blind-permissions", type=Path, required=True)
    parser.add_argument("--split-isolation", type=Path, required=True)
    parser.add_argument("--source-exclusions", type=Path, required=True)
    parser.add_argument("--prior-results", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()

    batch = read_json(args.batch)
    if batch.get("schema_version") != "paired-memory-source-batch-v1":
        raise ValueError("Unsupported paired-memory batch manifest.")
    targets = batch.get("sources")
    if not isinstance(targets, list) or len(targets) != 14 or batch.get("source_count") != 14:
        raise ValueError("This isolated run must contain exactly the 14 explicitly selected sources.")

    approvals = read_jsonl(args.approvals)
    runtime_permissions = read_jsonl(args.runtime_permissions)
    blind_document = read_json(args.blind_permissions)
    blind_permissions = blind_document.get("permissions", [])
    isolation = read_json(args.split_isolation).get("current_permissions_review", {})
    clean_rows = isolation.get("clean_existing_permissions", [])
    excluded_document = read_json(args.source_exclusions)
    excluded_rows = excluded_document.get("exclusions", [])
    excluded_approval_ids = {str(x.get("source_approval_id", "")) for x in excluded_rows}
    prior_results_text = args.prior_results.read_text(encoding="utf-8")

    if len({x.get("approval_id") for x in approvals}) != len(approvals):
        raise ValueError("Human source approvals contain duplicate approval IDs.")
    if len({x.get("approval_id") for x in runtime_permissions}) != len(runtime_permissions):
        raise ValueError("Runtime permission registry contains duplicate approval IDs.")
    if len({x.get("source_approval_id") for x in blind_permissions}) != len(blind_permissions):
        raise ValueError("Blind permission registry contains duplicate source approval IDs.")
    if len({x.get("source_id") for x in clean_rows}) != len(clean_rows):
        raise ValueError("Split-isolation manifest contains duplicate clean source IDs.")

    approval_by_id = {str(x["approval_id"]): x for x in approvals}
    runtime_by_id = {str(x["approval_id"]): x for x in runtime_permissions}
    blind_by_id = {str(x["source_approval_id"]): x for x in blind_permissions}
    clean_by_source = {str(x["source_id"]): x for x in clean_rows}

    target_ids = [str(x.get("approval_id", "")) for x in targets]
    target_source_ids = [str(x.get("source_id", "")) for x in targets]
    if len(set(target_ids)) != 14 or len(set(target_source_ids)) != 14:
        raise ValueError("The batch repeats an approval ID or source ID.")
    if batch.get("prior_completed_pair_excluded", {}).get("reference") != "Genesis 1:1":
        raise ValueError("The already completed Genesis 1:1 pair must remain explicitly excluded.")

    validated = []
    for target in targets:
        approval_id = str(target.get("approval_id", ""))
        source_id = str(target.get("source_id", ""))
        reference = str(target.get("reference", ""))
        expected_sha = str(target.get("source_text_sha256", "")).lower()
        approval = approval_by_id.get(approval_id)
        runtime = runtime_by_id.get(approval_id)
        blind = blind_by_id.get(approval_id)
        if approval is None or runtime is None or blind is None:
            raise ValueError(f"{reference}: missing one of the three separate approval records.")
        source_text = approval.get("source_text")
        if not isinstance(source_text, str) or not source_text:
            raise ValueError(f"{reference}: exact approved source text is missing.")
        actual_sha = sha256_text(source_text)
        if actual_sha != expected_sha or actual_sha != approval.get("source_text_sha256"):
            raise ValueError(f"{reference}: exact source SHA-256 does not match the batch manifest.")
        if approval.get("source_id") != source_id or approval.get("reference") != reference:
            raise ValueError(f"{reference}: human source approval identity mismatch.")
        source_checks = approval.get("source_checks") or {}
        for check in ("reference_checked", "edition_checked", "source_text_checked", "license_checked", "attribution_checked"):
            if source_checks.get(check) is not True:
                raise ValueError(f"{reference}: source check {check} is not verified.")

        if (
            runtime.get("source_id") != source_id
            or runtime.get("source_text_sha256") != expected_sha
            or runtime.get("runtime_retrieval_allowed") is not True
            or runtime.get("usage_scope") != "read_only_exact_source_retrieval"
        ):
            raise ValueError(f"{reference}: separate read-only runtime retrieval permission is absent or mismatched.")
        if any(runtime.get(key) is not False for key in LOCKED_FALSE):
            raise ValueError(f"{reference}: runtime permission improperly enables training/rewrite/weight changes.")

        if (
            blind.get("source_id") != source_id
            or blind.get("source_text_sha256") != expected_sha
            or blind.get("permission_status") != "approved"
            or blind.get("usage_scope") != "private_blind_evaluation_only"
            or blind.get("blind_evaluation_allowed") is not True
            or blind.get("private_blind_holdout_eligible") is not True
            or blind.get("public_test_overlap") is not False
        ):
            raise ValueError(f"{reference}: separate private Blind permission is absent or not metric eligible.")
        if any(blind.get(key) is not False for key in (
            "runtime_retrieval_allowed", "sft_eligible", "lora_eligible",
            "model_rewrite_allowed", "model_weights_update_allowed",
        )):
            raise ValueError(f"{reference}: Blind permission contains an unauthorized runtime/training capability.")

        split = clean_by_source.get(source_id)
        if (
            not isinstance(split, dict)
            or split.get("split_clean") is not True
            or split.get("source_approval_id") != approval_id
            or split.get("source_text_sha256") != expected_sha
            or split.get("reference") != reference
        ):
            raise ValueError(f"{reference}: source is not allowlisted by the current 20-source split-isolation manifest.")
        if approval_id in excluded_approval_ids:
            raise ValueError(f"{reference}: source was used in a previous Blind review and is excluded.")
        if reference in prior_results_text or approval_id in prior_results_text:
            raise ValueError(f"{reference}: a prior paired-memory result already references this source; refusing to duplicate the pair.")

        validated.append({
            "approval_id": approval_id,
            "source_id": source_id,
            "reference": reference,
            "domain": target.get("domain"),
            "work": target.get("work"),
            "source_text_sha256": expected_sha,
            "runtime_permission_id": runtime.get("permission_id"),
            "blind_permission_id": blind.get("evaluation_permission_id"),
            "split_clean": True,
            "runtime_read_only": True,
            "blind_metric_eligible": True,
            "training_rewrite_weight_updates": False,
        })

    if set(target_ids) != set(batch.get("sources", [{}])[i]["approval_id"] for i in range(14)):
        raise ValueError("Selected source list does not match the explicit batch manifest.")
    if any(x["reference"] == "Genesis 1:1" for x in validated):
        raise ValueError("Do not rerun the already completed Genesis 1:1 pair.")
    if len(validated) != 14:
        raise ValueError("Not all 14 selected source pairs passed preflight.")

    result = {
        "status": "ready_for_read_only_paired_experiment",
        "batch_id": batch["batch_id"],
        "selected_source_count": 14,
        "validated_sources": validated,
        "prior_completed_pair_excluded": batch["prior_completed_pair_excluded"],
        "blocked_public_overlap_sources_excluded": batch.get("excluded_for_blind_metric_overlap", []),
        "answer_key_opened": False,
        "blind_packet_created": False,
        "human_ratings_collected": False,
        "training_started": False,
        "model_weights_changed": False,
        "source_texts_written": False,
        "quality_claim": "Not evaluated; paired outputs require later blinded human review and the predefined confidence rule.",
    }
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "batch_id": result["batch_id"],
        "selected_source_count": result["selected_source_count"],
        "references": [x["reference"] for x in validated],
        "answer_key_opened": False,
        "blind_packet_created": False,
        "training_started": False,
        "model_weights_changed": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
