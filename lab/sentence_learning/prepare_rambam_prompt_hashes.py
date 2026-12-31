#!/usr/bin/env python3
"""Prepare reproducible per-source/arm prompt hashes. No model requests are made."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from run_approved_memory_experiment import EXPERIMENT_CONTEXT
from sentence_lab import (
    DEFAULT_MODEL,
    GENERATION_SYSTEM,
    PROMPT_VERSION,
    build_generation_prompt,
)

ROOT = Path(__file__).resolve().parent
APPROVALS_PATH = ROOT / "human_approvals.jsonl"
CANDIDATES_PATH = ROOT / "blind_evaluation_split_clean_candidates.json"
PERMISSIONS_PATH = ROOT / "rambam_13_inference_permissions.json"
LOCK_PATH = ROOT / "rambam_13_inference_config_lock_2026-12-31.json"

TEMPERATURE = 0.45
MAX_TOKENS = 1800
RESPONSE_FORMAT = {"type": "json_object"}
STREAM = False
VARIANT_COUNT = 2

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


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def load_inputs() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    lock = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
    candidate_doc = json.loads(CANDIDATES_PATH.read_text(encoding="utf-8"))
    approvals = read_jsonl(APPROVALS_PATH)
    permission_doc = json.loads(PERMISSIONS_PATH.read_text(encoding="utf-8"))

    candidate_rows = [
        row for row in candidate_doc.get("clean_candidates", [])
        if row.get("domain") == "rambam" and row.get("reference") in EXPECTED_REFERENCES
    ]
    approval_rows = [
        row for row in approvals
        if row.get("domain") == "rambam" and row.get("reference") in EXPECTED_REFERENCES
    ]
    permission_rows = permission_doc.get("permissions", [])

    if len(candidate_rows) != 13 or {row.get("reference") for row in candidate_rows} != EXPECTED_REFERENCES:
        raise ValueError("Canonical split-clean candidate manifest must contain the exact 13 Rambam sources.")
    if len(approval_rows) != 13 or {row.get("reference") for row in approval_rows} != EXPECTED_REFERENCES:
        raise ValueError("Human source approvals must contain the exact 13 Rambam sources.")
    if len(permission_rows) != 13:
        raise ValueError("Inference permission file must contain 13 user-approved source records.")

    approval_by_source = {row["source_id"]: row for row in approval_rows}
    candidate_by_source = {row["source_id"]: row for row in candidate_rows}
    permission_by_source = {row["source_id"]: row for row in permission_rows}

    if len(approval_by_source) != 13 or len(candidate_by_source) != 13 or len(permission_by_source) != 13:
        raise ValueError("Source IDs must be unique across approval, candidate and inference permission registries.")

    for source_id, approval in approval_by_source.items():
        candidate = candidate_by_source.get(source_id)
        permission = permission_by_source.get(source_id)
        if candidate is None or permission is None:
            raise ValueError(f"Missing source-linked candidate or inference permission for {source_id}.")
        text = approval.get("source_text")
        approved_text = approval.get("approved_text")
        if not isinstance(text, str) or not text or approved_text != text:
            raise ValueError(f"Missing or non-verbatim approved source text for {source_id}.")
        digest = sha256_text(text)
        for label, row in (
            ("approval", approval), ("candidate", candidate), ("permission", permission)
        ):
            if row.get("source_text_sha256") != digest:
                raise ValueError(f"{label} SHA-256 mismatch for {source_id}.")
        if permission.get("user_approval_status") != "approved":
            raise ValueError(f"User inference permission decision missing for {source_id}.")
        if permission.get("inference_execution_allowed") is not False:
            raise ValueError(f"Inference must remain non-executable while prompt preparation runs for {source_id}.")
        for field in ("training_authorized", "sft_eligible", "lora_eligible", "model_weights_update_allowed"):
            if permission.get(field) is True:
                raise ValueError(f"Training/weight permission unexpectedly enabled for {source_id}: {field}.")

    if lock.get("inference_execution_allowed") is not False:
        raise ValueError("The top-level inference lock must remain non-executable.")
    if lock.get("model", {}).get("revision") != permission_doc.get("model_revision"):
        raise ValueError("Model revision differs between the inference lock and permission file.")
    if lock.get("prompt", {}).get("prompt_version") != PROMPT_VERSION:
        raise ValueError("Prompt version differs from the pinned lock.")
    return lock, [approval_by_source[sid] for sid in sorted(approval_by_source)]


def build_arm_hashes(
    approval: dict[str, Any],
    *,
    include_memory: bool,
    model_id: str,
) -> dict[str, Any]:
    source_text = str(approval["source_text"])
    source_ref = f'{approval["work"]} — {approval["reference"]}'
    memory = [str(approval["approved_text"])] if include_memory else []
    user_prompt = build_generation_prompt(
        source_text=source_text,
        domain=str(approval["domain"]),
        context=EXPERIMENT_CONTEXT,
        memory=memory,
        count=VARIANT_COUNT,
        required_terms=list(approval.get("required_terms") or []),
        strict_source_fidelity=True,
    )
    messages = [
        {"role": "system", "content": GENERATION_SYSTEM},
        {"role": "user", "content": user_prompt},
    ]
    # This object mirrors the current OpenAICompatibleClient request body exactly.
    request_body = {
        "model": model_id,
        "messages": messages,
        "temperature": TEMPERATURE,
        "response_format": RESPONSE_FORMAT,
        "max_tokens": MAX_TOKENS,
        "stream": STREAM,
    }
    request_body_json = json.dumps(request_body, ensure_ascii=False)
    payload = json.loads(user_prompt)
    if payload.get("strict_source_fidelity_mode") is not True:
        raise ValueError(f"Strict source-fidelity mode is absent for {approval['source_id']}.")
    if payload.get("previous_human_approved_versions_of_this_exact_source") != memory:
        raise ValueError(f"Memory examples differ from the intended arm for {approval['source_id']}.")
    if payload.get("source_text_to_rewrite") != source_text:
        raise ValueError(f"Prompt source text does not match the approved source for {approval['source_id']}.")

    return {
        "arm": "memory" if include_memory else "baseline",
        "approved_memory_examples": len(memory),
        "memory_example_source_sha256": sha256_text(memory[0]) if memory else None,
        "user_prompt_utf8_bytes": len(user_prompt.encode("utf-8")),
        "user_prompt_sha256": sha256_text(user_prompt),
        "messages_sha256": sha256_text(json.dumps(messages, ensure_ascii=False)),
        "request_body_utf8_bytes": len(request_body_json.encode("utf-8")),
        "request_body_sha256": sha256_text(request_body_json),
        "request_parameters": {
            "model": model_id,
            "temperature": TEMPERATURE,
            "max_tokens": MAX_TOKENS,
            "response_format": RESPONSE_FORMAT,
            "stream": STREAM,
            "top_p": None,
            "top_k": None,
            "seed": None,
        },
        "not_sent_by_current_client": ["top_p", "top_k", "seed"],
        "network_request_made": False,
    }


def build_report() -> dict[str, Any]:
    lock, approvals = load_inputs()
    model_id = str(lock["model"]["repo_id"])
    if model_id != DEFAULT_MODEL:
        raise ValueError("Model ID differs from the pinned sentence-lab default.")
    system_hash = sha256_text(GENERATION_SYSTEM)
    context_hash = sha256_text(EXPERIMENT_CONTEXT)
    if system_hash != lock["prompt"]["generation_system_sha256"]:
        raise ValueError("Generation system prompt hash differs from the pinned lock.")
    if context_hash != lock["prompt"]["experiment_context_sha256"]:
        raise ValueError("Experiment context hash differs from the pinned lock.")

    source_reports = []
    for approval in approvals:
        baseline = build_arm_hashes(approval, include_memory=False, model_id=model_id)
        memory = build_arm_hashes(approval, include_memory=True, model_id=model_id)
        if baseline["user_prompt_sha256"] == memory["user_prompt_sha256"]:
            raise ValueError(f"Baseline and memory prompts unexpectedly match for {approval['source_id']}.")
        if baseline["approved_memory_examples"] != 0 or memory["approved_memory_examples"] != 1:
            raise ValueError(f"Expected a 0-versus-1 memory example difference for {approval['source_id']}.")
        source_reports.append({
            "source_id": approval["source_id"],
            "work": approval["work"],
            "reference": approval["reference"],
            "source_text_sha256": approval["source_text_sha256"],
            "source_text_length": len(approval["source_text"]),
            "prompt_version": PROMPT_VERSION,
            "strict_source_fidelity": True,
            "baseline": baseline,
            "memory": memory,
        })

    return {
        "schema_version": 1,
        "study_id": "torah-rambam-confirmatory-blind-2026-12",
        "status": "source_specific_prompt_hashes_prepared_no_inference",
        "created_at_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(timespec="seconds"),
        "source_count": len(source_reports),
        "model_id": model_id,
        "model_revision": lock["model"]["revision"],
        "model_revision_pinned": True,
        "prompt_version": PROMPT_VERSION,
        "sentence_lab_code_git_blob_sha1": lock["prompt"]["prompt_code_git_blob_sha1"],
        "generation_system_sha256": system_hash,
        "experiment_context_sha256": context_hash,
        "temperature": TEMPERATURE,
        "max_tokens": MAX_TOKENS,
        "response_format": RESPONSE_FORMAT,
        "stream": STREAM,
        "top_p": None,
        "top_k": None,
        "seed": None,
        "runtime_engine_version": None,
        "effective_generation_config_policy": None,
        "source_reports": source_reports,
        "inference_started": False,
        "blind_packet_created": False,
        "training_started": False,
        "sft_eligible": False,
        "lora_eligible": False,
        "model_weights_update_allowed": False,
        "model_weights_changed": False,
        "note": (
            "Hashes are computed from the actual sentence-lab prompt builder and current API request body. "
            "This prepares reproducibility metadata only; it does not contact a model endpoint. "
            "top_p/top_k/seed and runtime engine version remain unresolved and block inference."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts" / "rambam_13_prompt_hashes.json")
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    args.output.write_text(rendered, encoding="utf-8")
    print("PROMPT_HASH_REPORT_JSON_BEGIN")
    print(rendered, end="")
    print("PROMPT_HASH_REPORT_JSON_END")
    print(json.dumps({
        "status": report["status"],
        "sources": report["source_count"],
        "baseline_prompt_hashes": sum(1 for row in report["source_reports"] if row["baseline"]["user_prompt_sha256"]),
        "memory_prompt_hashes": sum(1 for row in report["source_reports"] if row["memory"]["user_prompt_sha256"]),
        "requests_sent": 0,
        "artifact": str(args.output),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
