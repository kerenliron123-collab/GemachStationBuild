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


def select_approved_records(
    rows: list[dict[str, Any]],
    runtime_permissions: list[dict[str, Any]],
    approval_ids: list[str] | None = None,
    max_sources: int | None = None,
) -> list[dict[str, Any]]:
    """Select only exact-source approvals with a separate read-only retrieval permission."""
    seen_ids: set[str] = set()
    seen_sources: set[str] = set()
    approved: list[dict[str, Any]] = []
    by_id: dict[str, dict[str, Any]] = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        approval_id = str(row.get("approval_id", "")).strip()
        if not approval_id:
            continue
        if approval_id in by_id:
            raise ValueError(
                f"Duplicate source approval record for {approval_id}; refusing ambiguous selection."
            )
        by_id[approval_id] = row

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

    permitted_ids = {
        approval_id for approval_id, permission in permission_by_id.items()
        if permission.get("runtime_retrieval_allowed") is True
    }
    if approval_ids:
        missing = [value for value in approval_ids if value not in by_id]
        if missing:
            raise ValueError("Requested approval IDs were not found: " + ", ".join(missing))
        unpermitted = [value for value in approval_ids if value not in permitted_ids]
        if unpermitted:
            raise ValueError(
                "Requested source has no explicit runtime retrieval permission: "
                + ", ".join(unpermitted)
            )
        candidates = [by_id[value] for value in approval_ids]
    else:
        candidates = [by_id[value] for value in by_id if value in permitted_ids]

    for row in candidates:
        approval_id = str(row.get("approval_id", "")).strip()
        if not approval_id:
            raise ValueError("An approval record is missing approval_id.")
        if approval_id in seen_ids:
            raise ValueError(f"Duplicate approval_id in selected records: {approval_id}")
        seen_ids.add(approval_id)
        validated = load_approval_from_object(row)
        permission = permission_by_id.get(approval_id)
        if permission is None:
            raise ValueError(f"Missing runtime retrieval permission for {approval_id}.")
        validate_runtime_permission(validated, permission)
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
        validated["_runtime_retrieval_permission"] = {
            "permission_id": permission["permission_id"],
            "usage_scope": permission["usage_scope"],
            "sft_eligible": False,
            "lora_eligible": False,
            "model_weights_update_allowed": False,
        }
        approved.append(validated)

    if not approved:
        raise ValueError(
            "No exact-source approvals with separate read-only runtime retrieval permission were selected."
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
            for approval in approvals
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
            "runtime_retrieval_permission_required": True,
            "only_explicitly_approved_runtime_retrieval_records_included": True,
            "preservation_approval_does_not_imply_retrieval_permission": True,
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
        approvals = select_approved_records(
            records, permissions, args.approval_id, args.max_sources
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
            "runtime_retrieval_permission_required": True,
            "runtime_retrieval_permissions": [
                item["_runtime_retrieval_permission"]["permission_id"]
                for item in approvals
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
