#!/usr/bin/env python3
"""Run paired baseline-vs-approved-memory experiments for every explicit approval.

A source-level model failure is recorded and does not stop later sources. Each source
gets isolated baseline/memory databases, atomic progress checkpoints, and an attempt
record. Malformed JSON and transient request timeouts receive one controlled retry by default.
No approval is created and no semantic-quality or weight-training claim is made.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any, Callable

from sentence_lab import DEFAULT_ENDPOINT, DEFAULT_MODEL, PROMPT_VERSION, OpenAICompatibleClient, source_fingerprint
from run_approved_memory_experiment import (
    ExperimentArmError,
    load_approval_from_object,
    load_approval_records,
    load_runtime_permission_records,
    validate_runtime_permission,
    run_experiment,
)
from validate_blind_evaluation_permissions import validate_blind_evaluation_source_permissions

ISOLATED_PAIR_SCOPE = "private_blind_memory_comparison_only"
ISOLATED_PAIR_SOURCE_IDS = {
    "rambam-98766ba89f5e6384fad2",
    "rambam-12ba488370b34dfbb4e4",
    "rambam-9e06d101e394534c5d28",
}


def _safe_key(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", value).strip("-_").lower()[:48]
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()[:10]
    return f"{slug or 'approval'}-{digest}"


def _write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    temporary.replace(path)


def _is_malformed_json_failure(exc: Exception) -> bool:
    message = str(exc).casefold()
    return (
        "model response did not contain a json object" in message
        or "response did not contain a json object" in message
    )


def _is_timeout_failure(exc: Exception) -> bool:
    message = str(exc).casefold()
    return (
        isinstance(exc, TimeoutError)
        or "timeouterror" in message
        or "timed out" in message
    )


def _is_retryable_failure(exc: Exception) -> bool:
    return _is_malformed_json_failure(exc) or _is_timeout_failure(exc)


def load_isolated_pair_permissions(path: Path) -> dict[str, dict[str, Any]]:
    """Load exactly the three user-approved, experiment-only Rambam grants."""
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Could not read isolated pair permissions: {exc}") from exc
    if (
        not isinstance(document, dict)
        or document.get("schema_version") != 1
        or document.get("approval_scope") != ISOLATED_PAIR_SCOPE
    ):
        raise ValueError("Isolated pair permission file has an unsupported schema or scope.")
    rows = document.get("permissions")
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("Isolated pair permissions must be an array of objects.")
    indexed: dict[str, dict[str, Any]] = {}
    for row in rows:
        approval_id = str(row.get("approval_id", "")).strip()
        if not approval_id or approval_id in indexed:
            raise ValueError("Isolated pair permission has a missing or duplicate approval_id.")
        required = (
            "permission_id", "source_id", "source_text_sha256",
            "blind_evaluation_permission_id", "permission_status", "approved_by",
            "approved_at", "approval_evidence", "usage_scope", "execution_context",
            "allowed_operations", "pair_generation_allowed", "memory_injection_allowed",
            "private_blind_evaluation_only", "editor_runtime_retrieval_allowed",
            "runtime_retrieval_allowed", "sft_eligible", "lora_eligible",
            "model_rewrite_allowed", "model_weights_update_allowed",
            "training_dataset_change_allowed",
        )
        missing = [field for field in required if field not in row or row[field] in (None, "")]
        if missing:
            raise ValueError(f"{approval_id} isolated permission is incomplete: {', '.join(missing)}.")
        if row["usage_scope"] != ISOLATED_PAIR_SCOPE:
            raise ValueError(f"{approval_id} has an invalid isolated pair scope.")
        if row["execution_context"] != "isolated_experiment_databases_only":
            raise ValueError(f"{approval_id} is not restricted to isolated experiment databases.")
        if row["approved_by"] != "user_explicit_blind_memory_comparison_approval":
            raise ValueError(f"{approval_id} has no separate user approval for memory-pair generation.")
        if row["permission_status"] != "approved":
            raise ValueError(f"{approval_id} isolated pair permission is not approved.")
        if row["pair_generation_allowed"] is not True or row["memory_injection_allowed"] is not True:
            raise ValueError(f"{approval_id} does not authorize both baseline/memory pair arms.")
        if row["private_blind_evaluation_only"] is not True:
            raise ValueError(f"{approval_id} is not restricted to private blind evaluation.")
        locked_false = (
            "editor_runtime_retrieval_allowed", "runtime_retrieval_allowed",
            "sft_eligible", "lora_eligible", "model_rewrite_allowed",
            "model_weights_update_allowed", "training_dataset_change_allowed",
        )
        if any(row[field] is not False for field in locked_false):
            raise ValueError(f"{approval_id} improperly opens runtime retrieval or training.")
        expected_operations = {
            "generate_baseline_memory_pair",
            "inject_exact_approved_source_into_isolated_memory_arm",
            "prepare_private_blind_evaluation_pair",
        }
        if (
            not isinstance(row["allowed_operations"], list)
            or len(row["allowed_operations"]) != len(expected_operations)
            or set(row["allowed_operations"]) != expected_operations
        ):
            raise ValueError(f"{approval_id} has an unexpected isolated operation set.")
        if not str(row["approval_evidence"]).strip():
            raise ValueError(f"{approval_id} lacks user-approval evidence.")
        if row["source_id"] not in ISOLATED_PAIR_SOURCE_IDS:
            raise ValueError(f"{approval_id} is outside the three-source isolated grant allowlist.")
        if not re.fullmatch(r"[a-f0-9]{64}", str(row["source_text_sha256"])):
            raise ValueError(f"{approval_id} has an invalid source SHA-256.")
        indexed[approval_id] = row

    if {row["source_id"] for row in rows} != ISOLATED_PAIR_SOURCE_IDS or len(rows) != 3:
        raise ValueError("Isolated pair permission registry must contain exactly the three approved Rambam sources.")
    return indexed


def select_approved_records(
    rows: list[dict[str, Any]],
    runtime_permissions: list[dict[str, Any]],
    approval_ids: list[str] | None = None,
    max_sources: int | None = None,
    *,
    blind_permissions: list[dict[str, Any]] | None = None,
    isolated_pair_permissions: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Select exact sources with either read-only runtime permission or a narrow isolated pair grant."""
    seen_ids: set[str] = set()
    seen_sources: set[str] = set()
    approved: list[dict[str, Any]] = []
    by_id = {
        str(row.get("approval_id", "")): row
        for row in rows
        if isinstance(row, dict) and str(row.get("approval_id", "")).strip()
    }
    permission_by_id: dict[str, dict[str, Any]] = {}
    for permission in runtime_permissions:
        if not isinstance(permission, dict):
            raise ValueError("Every runtime permission must be a JSON object.")
        permission_id = str(permission.get("permission_id", "")).strip()
        approval_id = str(permission.get("approval_id", "")).strip()
        if not permission_id or not approval_id:
            raise ValueError("Runtime permission is missing permission_id or approval_id.")
        if approval_id in permission_by_id:
            raise ValueError(f"Duplicate runtime retrieval permission for {approval_id}.")
        permission_by_id[approval_id] = permission

    blind_by_approval: dict[str, dict[str, Any]] | None = None
    if blind_permissions is not None:
        blind_by_approval = {}
        for permission in blind_permissions:
            if not isinstance(permission, dict):
                raise ValueError("Every blind-evaluation permission must be an object.")
            approval_id = str(permission.get("source_approval_id", "")).strip()
            if not approval_id or approval_id in blind_by_approval:
                raise ValueError("Blind-evaluation registry has a missing or duplicate source approval ID.")
            if (
                permission.get("permission_status") != "approved"
                or permission.get("usage_scope") != "private_blind_evaluation_only"
                or permission.get("blind_evaluation_allowed") is not True
                or permission.get("private_blind_holdout_eligible") is not True
                or permission.get("public_test_overlap") is not False
            ):
                raise ValueError(f"{approval_id} is not eligible for private blind evaluation.")
            blind_by_approval[approval_id] = permission

    isolated_by_approval = isolated_pair_permissions or {}
    if isolated_by_approval and blind_by_approval is None:
        raise ValueError("Isolated memory-pair permission requires the separate blind-only registry.")

    if blind_by_approval is not None:
        selected_ids = list(approval_ids) if approval_ids else list(blind_by_approval)
        missing_blind = [value for value in selected_ids if value not in blind_by_approval]
        if missing_blind:
            raise ValueError("Requested approval is absent from the blind-only registry: " + ", ".join(missing_blind))
        missing_approvals = [value for value in selected_ids if value not in by_id]
        if missing_approvals:
            raise ValueError("Blind-only registry has no matching exact-source approval: " + ", ".join(missing_approvals))
        candidates = [by_id[value] for value in selected_ids]
    elif approval_ids:
        missing = [value for value in approval_ids if value not in by_id]
        if missing:
            raise ValueError("Requested approval IDs were not found: " + ", ".join(missing))
        candidates = [by_id[value] for value in approval_ids]
    else:
        permitted_ids = {
            approval_id for approval_id, permission in permission_by_id.items()
            if permission.get("runtime_retrieval_allowed") is True
        }
        candidates = [by_id[value] for value in by_id if value in permitted_ids]

    for row in candidates:
        approval_id = str(row.get("approval_id", "")).strip()
        if not approval_id:
            raise ValueError("An approval record is missing approval_id.")
        if approval_id in seen_ids:
            raise ValueError(f"Duplicate approval_id in selected records: {approval_id}")
        seen_ids.add(approval_id)
        validated = load_approval_from_object(row)

        blind_permission = blind_by_approval.get(approval_id) if blind_by_approval is not None else None
        if blind_by_approval is not None:
            if blind_permission is None:
                raise ValueError(f"{approval_id} lacks a private blind-evaluation permission.")
            if (
                blind_permission.get("source_id") != validated.get("source_id")
                or blind_permission.get("source_text_sha256") != validated.get("source_text_sha256")
                or blind_permission.get("reference") != validated.get("reference")
                or blind_permission.get("work") != validated.get("work")
            ):
                raise ValueError(f"{approval_id} blind permission does not match the exact approved source.")
            if validated.get("source_text_sha256") != hashlib.sha256(
                str(validated.get("source_text", "")).encode("utf-8")
            ).hexdigest():
                raise ValueError(f"{approval_id} exact source SHA-256 does not match its approved text.")

        runtime_permission = permission_by_id.get(approval_id)
        isolated_permission = isolated_by_approval.get(approval_id)
        if runtime_permission is not None and isolated_permission is not None:
            raise ValueError(f"{approval_id} has overlapping runtime and isolated pair permission paths.")
        if runtime_permission is not None:
            validate_runtime_permission(validated, runtime_permission)
            pair_permission = {
                "permission_id": runtime_permission["permission_id"],
                "permission_type": "read_only_runtime_retrieval",
                "usage_scope": runtime_permission["usage_scope"],
                "runtime_retrieval_allowed": True,
                "editor_runtime_retrieval_allowed": True,
                "sft_eligible": False,
                "lora_eligible": False,
                "model_weights_update_allowed": False,
            }
            validated["_runtime_retrieval_permission"] = pair_permission
        elif isolated_permission is not None:
            if blind_permission is None:
                raise ValueError(f"{approval_id} isolated pair grant has no matching blind-only permission.")
            if (
                isolated_permission.get("source_id") != validated.get("source_id")
                or isolated_permission.get("source_text_sha256") != validated.get("source_text_sha256")
                or isolated_permission.get("blind_evaluation_permission_id") != blind_permission.get("evaluation_permission_id")
                or isolated_permission.get("usage_scope") != ISOLATED_PAIR_SCOPE
                or isolated_permission.get("memory_injection_allowed") is not True
                or isolated_permission.get("runtime_retrieval_allowed") is not False
                or isolated_permission.get("editor_runtime_retrieval_allowed") is not False
                or isolated_permission.get("sft_eligible") is not False
                or isolated_permission.get("lora_eligible") is not False
                or isolated_permission.get("model_rewrite_allowed") is not False
                or isolated_permission.get("model_weights_update_allowed") is not False
            ):
                raise ValueError(f"{approval_id} isolated pair permission does not match the blind-approved exact source.")
            validated["_isolated_pair_permission"] = {
                "permission_id": isolated_permission["permission_id"],
                "permission_type": "isolated_private_blind_memory_comparison",
                "usage_scope": isolated_permission["usage_scope"],
                "runtime_retrieval_allowed": False,
                "editor_runtime_retrieval_allowed": False,
                "sft_eligible": False,
                "lora_eligible": False,
                "model_weights_update_allowed": False,
            }
        else:
            raise ValueError(
                f"{approval_id} has no explicit permission for either read-only runtime retrieval "
                "or isolated private blind memory comparison."
            )

        source_key = source_fingerprint(
            str(validated["source_text"]),
            str(validated["domain"]),
            f'{validated["work"]} — {validated["reference"]}',
            "Controlled cumulative-memory experiment. Treat the cited source as the sole "
            "authority. Do not add explanation, commentary, interpretation, or facts. "
            "Preserve every source term. If a faithful wording change is not safe, return "
            "no candidates. The approved memory example is guidance for source preservation, "
            "not permission to alter the source.",
        )
        if source_key in seen_sources:
            raise ValueError(
                "Two selected approval records identify the same source text/context; "
                "deduplicate them before running."
            )
        seen_sources.add(source_key)
        validated = dict(validated)
        validated["_pair_execution_permission"] = (
            validated.get("_isolated_pair_permission")
            or validated.get("_runtime_retrieval_permission")
        )
        approved.append(validated)

    if not approved:
        raise ValueError(
            "No exact-source approvals with explicit pair-generation permission were selected."
        )
    if max_sources is not None:
        if max_sources < 1:
            raise ValueError("max_sources must be positive.")
        approved = approved[:max_sources]
    return approved

def _build_report(
    approvals: list[dict[str, Any]],
    reports: list[dict[str, Any]],
    failures: list[dict[str, Any]],
    source_attempts: list[dict[str, Any]],
    model: str,
    final: bool,
    run_level_errors: list[str] | None = None,
) -> dict[str, Any]:
    versions = {
        (
            item["baseline"]["generator_model"],
            item["baseline"]["prompt_version"],
            item["baseline"]["generation_temperature"],
        )
        for item in reports
    }
    validation_errors = list(run_level_errors or [])
    if len(versions) > 1:
        validation_errors.append(
            "Completed source pairs did not share one model, prompt version, and temperature."
        )

    completed = len(reports)
    attempted = len(source_attempts)
    failed = len(failures) + len(validation_errors)
    status = (
        "multi_source_memory_comparison_completed"
        if final and failed == 0 and completed == len(approvals)
        else "multi_source_memory_comparison_partial"
        if final
        else "multi_source_memory_comparison_in_progress"
    )
    first = reports[0] if reports else None
    return {
        "status": status,
        "study_id": "torah-multi-source-approved-memory-v2-resilient",
        "source_count": completed,
        "pair_execution_permissions": [
            {
                "permission_id": approval["_pair_execution_permission"]["permission_id"],
                "permission_type": approval["_pair_execution_permission"]["permission_type"],
                "approval_id": approval["approval_id"],
                "source_id": approval["source_id"],
                "usage_scope": approval["_pair_execution_permission"]["usage_scope"],
                "runtime_retrieval_allowed": approval["_pair_execution_permission"]["runtime_retrieval_allowed"],
                "editor_runtime_retrieval_allowed": approval["_pair_execution_permission"]["editor_runtime_retrieval_allowed"],
                "sft_eligible": False,
                "lora_eligible": False,
                "model_weights_update_allowed": False,
            }
            for approval in approvals
        ],
        "runtime_retrieval_permissions": [
            {
                "permission_id": approval["_runtime_retrieval_permission"]["permission_id"],
                "approval_id": approval["approval_id"],
                "source_id": approval["source_id"],
                "usage_scope": approval["_runtime_retrieval_permission"]["usage_scope"],
                "sft_eligible": False,
                "lora_eligible": False,
                "model_weights_update_allowed": False,
            }
            for approval in approvals if "_runtime_retrieval_permission" in approval
        ],
        "isolated_blind_memory_comparison_permissions": [
            {
                "permission_id": approval["_isolated_pair_permission"]["permission_id"],
                "approval_id": approval["approval_id"],
                "source_id": approval["source_id"],
                "usage_scope": approval["_isolated_pair_permission"]["usage_scope"],
                "runtime_retrieval_allowed": False,
                "editor_runtime_retrieval_allowed": False,
                "sft_eligible": False,
                "lora_eligible": False,
                "model_weights_update_allowed": False,
            }
            for approval in approvals if "_isolated_pair_permission" in approval
        ],
        "selected_source_count": len(approvals),
        "attempted_source_count": attempted,
        "completed_source_count": completed,
        "failed_source_count": len(failures),
        "source_coverage_complete": attempted == len(approvals) and completed == len(approvals),
        "generator_model": first["baseline"]["generator_model"] if first else model,
        "prompt_version": first["baseline"]["prompt_version"] if first else PROMPT_VERSION,
        "generation_temperature": (
            first["baseline"]["generation_temperature"] if first else None
        ),
        "controls": {
            "same_model_prompt_and_temperature_across_sources": len(versions) <= 1,
            "each_source_has_separate_baseline_and_memory_databases": True,
            "memory_is_scoped_to_exact_source_only": True,
            "only_explicitly_approved_records_included": True,
            "runtime_retrieval_permission_required_for_runtime_sources": True,
            "isolated_private_blind_pair_permission_required_for_blind_only_sources": True,
            "only_explicitly_approved_pair_generation_permissions_included": True,
            "isolated_pair_grants_open_editor_runtime_retrieval": False,
            "training_permission_granted_by_this_run": False,
            "preservation_approval_does_not_imply_retrieval_or_pair_generation_permission": True,
            "one_retry_for_malformed_json_or_transient_timeout": True,
            "failure_of_one_source_does_not_stop_remaining_sources": True,
            "progress_is_written_after_each_source": True,
        },
        "retry_policy": (
            "One retry is allowed for a malformed JSON response or a transient request timeout. "
            "The retry uses the same source, model, prompt version, temperature, and controls, "
            "in a fresh isolated pair of databases. Both attempts remain recorded. "
            "Other failures are not automatically retried."
        ),
        "all_new_candidates_pending": bool(reports) and all(
            arm["all_generated_candidates_pending"]
            for report in reports
            for arm in (report["baseline"], report["memory"])
        ),
        "human_blind_ratings_collected": False,
        "independent_semantic_review": False,
        "model_weights_changed": False,
        "quality_claim": (
            "Not evaluated. This bundle provides paired outputs for blinded human review. "
            "A positive general quality claim requires at least 20 complete paired sources "
            "and the blind scorecard's predefined confidence rule."
        ),
        "run_level_errors": validation_errors,
        "reports": reports,
        "failures": failures,
        "source_attempts": source_attempts,
    }


def run_multi_source_experiment(
    approvals: list[dict[str, Any]],
    db_root: Path,
    endpoint: str = DEFAULT_ENDPOINT,
    model: str = DEFAULT_MODEL,
    client_factory: Callable[..., Any] = OpenAICompatibleClient,
    progress_path: Path | None = None,
    max_json_retries: int = 1,
) -> dict[str, Any]:
    if not approvals:
        raise ValueError("At least one explicitly approved source is required.")
    if max_json_retries < 0:
        raise ValueError("max_json_retries cannot be negative.")
    db_root.mkdir(parents=True, exist_ok=True)
    progress_path = progress_path or (db_root / "multi-source-memory-progress.json")
    reports: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    source_attempts: list[dict[str, Any]] = []
    seen_source_keys: set[str] = set()

    for source_index, approval in enumerate(approvals, 1):
        approval_id = str(approval["approval_id"])
        key = _safe_key(approval_id)
        source_key = source_fingerprint(
            str(approval["source_text"]),
            str(approval["domain"]),
            f'{approval["work"]} — {approval["reference"]}',
            "Controlled cumulative-memory experiment. Treat the cited source as the sole "
            "authority. Do not add explanation, commentary, interpretation, or facts. "
            "Preserve every source term. If a faithful wording change is not safe, return "
            "no candidates. The approved memory example is guidance for source preservation, "
            "not permission to alter the source.",
        )
        if source_key in seen_source_keys:
            raise ValueError("Duplicate source identity in multi-source experiment.")
        seen_source_keys.add(source_key)

        attempts: list[dict[str, Any]] = []
        source_report: dict[str, Any] | None = None
        source_failure: dict[str, Any] | None = None
        max_attempts = max_json_retries + 1

        for attempt_number in range(1, max_attempts + 1):
            attempt_dir = db_root / "attempts" / f"{key}-attempt-{attempt_number:02d}"
            baseline_db = attempt_dir / "baseline.sqlite3"
            memory_db = attempt_dir / "memory.sqlite3"
            attempt_record: dict[str, Any] = {
                "attempt": attempt_number,
                "baseline_db": str(baseline_db),
                "memory_db": str(memory_db),
            }
            try:
                paired_report = run_experiment(
                    approval=approval,
                    baseline_db=baseline_db,
                    memory_db=memory_db,
                    endpoint=endpoint,
                    model=model,
                    client_factory=client_factory,
                )
                if paired_report.get("status") != "approved_memory_comparison_completed":
                    raise RuntimeError(
                        f"Approval {approval_id} did not complete its paired experiment."
                    )
                attempt_record["status"] = "completed"
                attempts.append(attempt_record)
                paired_report["runner_attempts"] = attempts
                source_report = paired_report
                _write_json_atomic(
                    db_root / "attempt-reports" / f"{key}-attempt-{attempt_number:02d}.json",
                    {
                        "approval_id": approval_id,
                        "source_index": source_index,
                        "attempt": attempt_record,
                        "status": "completed",
                        "paired_report": paired_report,
                    },
                )
                break
            except Exception as exc:
                diagnostic = (
                    exc.diagnostic if isinstance(exc, ExperimentArmError) else None
                )
                attempt_record.update({
                    "status": "failed",
                    "error": f"{type(exc).__name__}: {exc}",
                    "retryable_malformed_json": _is_malformed_json_failure(exc),
                    "retryable_timeout": _is_timeout_failure(exc),
                    "retryable_transient_failure": _is_retryable_failure(exc),
                    "baseline_db_exists": baseline_db.exists(),
                    "memory_db_exists": memory_db.exists(),
                    "diagnostic": diagnostic,
                })
                attempts.append(attempt_record)
                _write_json_atomic(
                    db_root / "attempt-reports" / f"{key}-attempt-{attempt_number:02d}.json",
                    {
                        "approval_id": approval_id,
                        "source_index": source_index,
                        "attempt": attempt_record,
                        "status": "failed",
                    },
                )
                if _is_retryable_failure(exc) and attempt_number < max_attempts:
                    attempt_record["retry_scheduled"] = True
                    continue
                source_failure = {
                    "approval_id": approval_id,
                    "domain": approval["domain"],
                    "work": approval["work"],
                    "reference": approval["reference"],
                    "source_text_sha256": hashlib.sha256(
                        str(approval["source_text"]).encode("utf-8")
                    ).hexdigest(),
                    "status": "failed",
                    "attempts": attempts,
                    "error": attempt_record["error"],
                    "note": (
                        "This source failure was isolated; subsequent approved sources "
                        "will continue. Any captured raw response is preserved in diagnostic."
                    ),
                }
                break

        if source_report is not None:
            reports.append(source_report)
            source_attempts.append({
                "approval_id": approval_id,
                "source_index": source_index,
                "status": "completed",
                "attempt_count": len(attempts),
                "attempts": attempts,
            })
            source_record = {
                "approval_id": approval_id,
                "source_index": source_index,
                "status": "completed",
                "attempts": attempts,
                "paired_report": source_report,
            }
        else:
            assert source_failure is not None
            failures.append(source_failure)
            source_attempts.append({
                "approval_id": approval_id,
                "source_index": source_index,
                "status": "failed",
                "attempt_count": len(attempts),
                "attempts": attempts,
            })
            source_record = source_failure

        _write_json_atomic(
            db_root / "reports" / f"{key}.json",
            source_record,
        )
        _write_json_atomic(
            progress_path,
            _build_report(
                approvals, reports, failures, source_attempts, model, final=False
            ),
        )

    final_report = _build_report(
        approvals, reports, failures, source_attempts, model, final=True
    )
    _write_json_atomic(progress_path, final_report)
    return final_report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--approvals", type=Path,
        default=Path("lab/sentence_learning/human_approvals.jsonl"),
    )
    parser.add_argument(
        "--runtime-permissions", type=Path,
        default=Path("lab/sentence_learning/runtime_memory_permissions.jsonl"),
        help="Separate source-specific read-only runtime retrieval permissions.",
    )
    parser.add_argument("--approval-id", action="append", default=None,
                        help="Select a retrieval-authorized approval ID. Repeat for multiple sources.")
    parser.add_argument("--blind-permissions", type=Path, default=None,
                        help="Validated private blind-evaluation registry; selects only its exact approved sources.")
    parser.add_argument("--isolated-pair-permissions", type=Path, default=None,
                        help="Separate narrow permission file for isolated private blind memory-pair generation.")
    parser.add_argument("--max-sources", type=int, default=None)
    parser.add_argument("--db-root", type=Path, default=Path("smoke/multi-source-memory"))
    parser.add_argument("--output", type=Path, default=Path("multi-source-memory-experiment.json"))
    parser.add_argument("--progress-output", type=Path, default=None,
                        help="Atomic JSON checkpoint rewritten after every source.")
    parser.add_argument("--max-json-retries", type=int, default=1,
                        help="Retries malformed-JSON responses and transient timeouts; default is one retry.")
    parser.add_argument("--endpoint", default=DEFAULT_ENDPOINT)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    args = parser.parse_args()
    try:
        records = load_approval_records(args.approvals)
        permissions = load_runtime_permission_records(args.runtime_permissions)
        if bool(args.blind_permissions) != bool(args.isolated_pair_permissions):
            raise ValueError(
                "--blind-permissions and --isolated-pair-permissions must be supplied together."
            )
        blind_rows = None
        isolated_rows = None
        if args.blind_permissions:
            blind_validation = validate_blind_evaluation_source_permissions(
                permissions_path=args.blind_permissions
            )
            if blind_validation.get("status") != "validated":
                raise ValueError("Private blind-evaluation permission chain did not validate.")
            blind_document = json.loads(args.blind_permissions.read_text(encoding="utf-8"))
            blind_rows = blind_document.get("permissions")
            isolated_rows = load_isolated_pair_permissions(args.isolated_pair_permissions)
        approvals = select_approved_records(
            records,
            permissions,
            args.approval_id,
            args.max_sources,
            blind_permissions=blind_rows,
            isolated_pair_permissions=isolated_rows,
        )
        progress_output = args.progress_output or args.output.with_name(
            args.output.stem + ".progress.json"
        )
        report = run_multi_source_experiment(
            approvals,
            args.db_root,
            args.endpoint,
            args.model,
            progress_path=progress_output,
            max_json_retries=args.max_json_retries,
        )
        _write_json_atomic(args.output, report)
        print(json.dumps({
            "status": report["status"],
            "selected_source_count": report["selected_source_count"],
            "attempted_source_count": report["attempted_source_count"],
            "completed_source_count": report["completed_source_count"],
            "failed_source_count": report["failed_source_count"],
            "pair_generation_permission_required": True,
            "runtime_retrieval_permissions": [
                item["_runtime_retrieval_permission"]["permission_id"]
                for item in approvals if "_runtime_retrieval_permission" in item
            ],
            "isolated_blind_memory_comparison_permissions": [
                item["_isolated_pair_permission"]["permission_id"]
                for item in approvals if "_isolated_pair_permission" in item
            ],
            "generator_model": report["generator_model"],
            "prompt_version": report["prompt_version"],
            "progress_output": str(progress_output),
            "output": str(args.output),
            "quality_claim": report["quality_claim"],
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        failure = {
            "status": "failed_before_source_loop",
            "error": f"{type(exc).__name__}: {exc}",
            "runtime_retrieval_permission_required": True,
            "quality_claim": "No multi-source learning or quality claim may be made from a failed or unauthorized run.",
            "training_started": False,
            "model_weights_changed": False,
        }
        _write_json_atomic(args.output, failure)
        if args.progress_output:
            _write_json_atomic(args.progress_output, failure)
        print(json.dumps(failure, ensure_ascii=False, indent=2))
        return 2




if __name__ == "__main__":
    raise SystemExit(main())
