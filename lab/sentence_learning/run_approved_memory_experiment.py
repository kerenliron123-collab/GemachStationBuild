#!/usr/bin/env python3
"""Compare the same Torah source with and without an explicitly approved memory.

This experiment verifies memory delivery to a second real-model generation call.
It does not prove improved wording, validate Torah content, or train model weights.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Callable

from sentence_lab import (
    DEFAULT_ENDPOINT,
    DEFAULT_MODEL,
    GENERATION_SYSTEM,
    PROMPT_VERSION,
    OpenAICompatibleClient,
    SentenceStore,
    create_sentence_proposals,
    parse_json_object,
    source_fingerprint,
    source_anchor_check,
    source_mark_gate,
    source_letter_sequence_gate,
    source_exact_text_gate,
)


EXPERIMENT_CONTEXT = (
    "Controlled cumulative-memory experiment. Treat the cited source as the sole "
    "authority. Do not add explanation, commentary, interpretation, or facts. "
    "Preserve every source term. If a faithful wording change is not safe, return "
    "no candidates. The approved memory example is guidance for source preservation, "
    "not permission to alter the source."
)


class RecordingClient:
    """Capture generation prompts, exact responses, and available API metadata."""

    def __init__(self, inner: Any) -> None:
        self.inner = inner
        self.model = inner.model
        self.generation_prompts: list[str] = []
        self.generation_temperatures: list[float] = []
        self.generation_responses: list[str] = []
        self.generation_metadata: list[dict[str, Any]] = []

    def complete(self, system: str, user: str, temperature: float = 0.2) -> str:
        try:
            metadata_method = getattr(self.inner, "complete_with_metadata", None)
            if callable(metadata_method):
                result = metadata_method(system, user, temperature)
                if not isinstance(result, dict) or "content" not in result:
                    raise TypeError("complete_with_metadata must return a content field.")
                response = str(result["content"])
                metadata = result.get("metadata")
                if not isinstance(metadata, dict):
                    metadata = {
                        "metadata_available": False,
                        "metadata_unavailable_reason": "provider_returned_no_metadata_object",
                    }
                else:
                    metadata = dict(metadata)
                    metadata.setdefault("metadata_available", True)
            else:
                response = self.inner.complete(system, user, temperature)
                metadata = {
                    "metadata_available": False,
                    "metadata_unavailable_reason": (
                        "client_does_not_expose_complete_with_metadata"
                    ),
                }
        except Exception as exc:
            if system == GENERATION_SYSTEM:
                self.generation_prompts.append(user)
                self.generation_temperatures.append(float(temperature))
                self.generation_metadata.append({
                    "metadata_available": False,
                    "metadata_capture_error": f"{type(exc).__name__}: {exc}",
                })
            raise

        if system == GENERATION_SYSTEM:
            self.generation_prompts.append(user)
            self.generation_temperatures.append(float(temperature))
            # Preserve the exact response before parsing, deduplication, or persistence.
            self.generation_responses.append(str(response))
            self.generation_metadata.append(metadata)
        return str(response)


def extract_model_generated_candidates(raw_response: str) -> list[dict[str, str]]:
    """Extract candidates from the untouched model response before persistence/deduplication."""
    payload = parse_json_object(raw_response)
    raw_candidates = payload.get("candidates", payload.get("variants", []))
    if not isinstance(raw_candidates, list):
        raise ValueError("The raw model response must contain a candidates array.")
    output: list[dict[str, str]] = []
    for item in raw_candidates:
        if isinstance(item, dict):
            text = str(item.get("text", ""))
            style = str(item.get("style", ""))
        else:
            text = str(item)
            style = ""
        output.append({"text": text, "style": style})
    return output


def score_candidate_fidelity(
    source_text: str,
    candidate_text: str,
    required_terms: list[str] | None = None,
) -> dict[str, Any]:
    """Measure mechanical source fidelity; this is not semantic or halakhic verification."""
    terms = list(required_terms or [])
    anchor = source_anchor_check(candidate_text, terms)
    anchor = {
        **anchor,
        "applicable": bool(terms),
        # No operator-supplied anchors means the anchor gate is not applicable.
        "passed": (anchor.get("passed") is True) if terms else True,
    }
    gates = {
        "exact_text": source_exact_text_gate(source_text, candidate_text),
        "letter_sequence": source_letter_sequence_gate(source_text, candidate_text),
        "source_marks": source_mark_gate(source_text, candidate_text),
        "required_phrases": anchor,
    }
    return {
        "all_mechanical_gates_passed": all(
            gate.get("passed") is True for gate in gates.values()
        ),
        "gates": gates,
        "interpretation_limit": (
            "These checks measure exact text, Hebrew-letter order, source marks, and "
            "declared phrase presence only. They do not verify meaning, interpretation, "
            "historical context, or halakhic correctness."
        ),
    }


def load_approval_records(path: Path) -> list[dict[str, Any]]:
    """Read either a JSON object/array or newline-delimited JSON objects."""
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        raise ValueError("The approval file is empty.")
    try:
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        records = []
        for line_number, line in enumerate(raw.splitlines(), 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Approval JSONL line {line_number} is invalid: {exc}"
                ) from exc
            if not isinstance(item, dict):
                raise ValueError(
                    f"Approval JSONL line {line_number} must contain a JSON object."
                )
            records.append(item)
    else:
        if isinstance(parsed, dict):
            records = [parsed]
        elif isinstance(parsed, list) and all(isinstance(row, dict) for row in parsed):
            records = parsed
        else:
            raise ValueError("Approval JSON must be an object or an array of objects.")
    if not records:
        raise ValueError("No approval records were found.")
    return records


DEFAULT_RUNTIME_APPROVAL_ID = "human-source-preservation-source-preservation-shulchan_aruch-8b59fda9120fb9e9"


def load_runtime_permission_records(path: Path) -> list[dict[str, Any]]:
    """Load the separate, source-specific registry for read-only runtime retrieval."""
    records = load_approval_records(path)
    for index, record in enumerate(records, 1):
        if not isinstance(record, dict):
            raise ValueError(f"Runtime permission record {index} must be an object.")
    return records


def validate_runtime_permission(
    approval: dict[str, Any],
    permission: dict[str, Any],
) -> dict[str, Any]:
    """Require explicit retrieval scope, exact source hash, and closed training/weight scopes."""
    if not isinstance(permission, dict):
        raise ValueError("A separate runtime retrieval permission record is required.")
    required = (
        "permission_id", "permission_status", "approval_id", "source_id",
        "source_text_sha256", "runtime_retrieval_allowed", "usage_scope",
        "sft_eligible", "lora_eligible", "model_rewrite_allowed",
        "model_weights_update_allowed", "permission_source_path",
        "permission_source_git_blob_sha",
    )
    missing = [field for field in required if field not in permission or permission[field] in (None, "")]
    if missing:
        raise ValueError("Runtime permission record is incomplete: " + ", ".join(missing))
    if permission["permission_status"] != "approved":
        raise ValueError("Runtime retrieval permission is not approved.")
    if permission["runtime_retrieval_allowed"] is not True:
        raise ValueError("Source has no explicit runtime retrieval permission.")
    if permission["usage_scope"] != "read_only_exact_source_retrieval":
        raise ValueError("Only read-only exact-source retrieval permission is accepted.")
    if permission["approval_id"] != approval.get("approval_id"):
        raise ValueError("Runtime permission approval_id does not match the source approval.")
    if permission["source_id"] != approval.get("source_id"):
        raise ValueError("Runtime permission source_id does not match the source approval.")
    actual_hash = hashlib.sha256(str(approval.get("source_text", "")).encode("utf-8")).hexdigest()
    if permission["source_text_sha256"] != actual_hash:
        raise ValueError("Runtime permission SHA-256 does not match the exact source text.")
    if approval.get("source_text_sha256") and approval["source_text_sha256"] != actual_hash:
        raise ValueError("Source approval SHA-256 does not match the exact source text.")
    for field in (
        "sft_eligible", "lora_eligible", "model_rewrite_allowed",
        "model_weights_update_allowed",
    ):
        if permission[field] is not False:
            raise ValueError(f"Runtime retrieval permission must explicitly keep {field}=false.")
    if approval.get("approval_scope") != "exact_source_preservation_only":
        raise ValueError("The underlying preservation approval must retain its exact-only scope.")
    return permission


def select_runtime_permission(
    approval: dict[str, Any],
    permissions: list[dict[str, Any]],
) -> dict[str, Any]:
    matches = [
        row for row in permissions
        if isinstance(row, dict) and row.get("approval_id") == approval.get("approval_id")
    ]
    if len(matches) != 1:
        raise ValueError(
            "Expected exactly one separate runtime retrieval permission for approval_id "
            + str(approval.get("approval_id"))
            + f"; found {len(matches)}."
        )
    return validate_runtime_permission(approval, matches[0])


def load_approval(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    required = (
        "approval_id", "status", "approval_type", "domain", "work",
        "reference", "source_text", "approved_text",
        "approved_by", "approved_at", "decision_note",
    )
    missing = [key for key in required if not data.get(key)]
    if missing:
        raise ValueError("Approval record missing: " + ", ".join(missing))
    required_terms = data.get("required_terms", [])
    if not isinstance(required_terms, list):
        raise ValueError("required_terms must be a list; an empty list is valid for exact-copy approval.")
    if data["status"] != "approved":
        raise ValueError("Only an explicitly approved record may seed memory.")
    if data["approval_type"] != "exact_source_preservation":
        raise ValueError("This runner accepts only exact-source-preservation approvals.")
    if data["approved_text"] != data["source_text"]:
        raise ValueError("This experiment requires a verbatim copy of the canonical source.")
    if required_terms:
        gate = source_anchor_check(data["approved_text"], required_terms)
        if gate["passed"] is not True:
            raise ValueError("The approved text does not pass its declared source-anchor gate.")
    return data


def _candidate_rows(store: SentenceStore, saved_ids: list[int]) -> list[dict[str, Any]]:
    by_id = {int(row["id"]): row for row in store.list_variants("all", limit=500)}
    output = []
    for item_id in saved_ids:
        row = by_id.get(int(item_id))
        if row is None:
            continue
        review = json.loads(row.get("review_json") or "{}")
        output.append({
            "variant_id": int(item_id),
            "version": int(row["version"]),
            "status": row["status"],
            "text": row["variant_text"],
            "source_anchor_gate": review.get("source_anchor_gate", {}),
            "model_review_is_independent": review.get("review_is_separate_model", False),
        })
    return output


class ExperimentArmError(RuntimeError):
    """Generation-arm failure with the exact prompt/response retained for diagnostics."""

    def __init__(self, message: str, diagnostic: dict[str, Any]) -> None:
        super().__init__(message)
        self.diagnostic = diagnostic


def _run_arm(
    approval: dict[str, Any],
    db_path: Path,
    endpoint: str,
    model: str,
    include_memory: bool,
    client_factory: Callable[..., Any],
) -> dict[str, Any]:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    store = SentenceStore(db_path)
    source_text = str(approval["source_text"])
    domain = str(approval["domain"])
    source_ref = f'{approval["work"]} — {approval["reference"]}'
    source_id = store.get_or_create_source(
        source_text, domain, source_ref, EXPERIMENT_CONTEXT
    )

    seeded_memory_id = None
    if include_memory:
        review = {
            "review_status": "human_approved_exact_source_preservation",
            "human_approval_required": False,
            "approval_id": approval["approval_id"],
            "source_anchor_gate": source_anchor_check(
                str(approval["approved_text"]), list(approval["required_terms"])
            ),
            "review_is_separate_model": False,
            "note": "Verbatim source copy approved by the user; no paraphrase was approved.",
        }
        ids = store.add_proposals(
            source_id,
            [{"text": str(approval["approved_text"]), "review": review}],
            model_name="user-approved-source-preservation",
        )
        if len(ids) != 1:
            raise RuntimeError("Could not insert the approved source-preservation memory.")
        seeded_memory_id = ids[0]
        store.decide(
            seeded_memory_id,
            True,
            str(approval["approved_by"]),
            str(approval["decision_note"]),
        )

    client = RecordingClient(client_factory(endpoint=endpoint, model=model))
    try:
        result = create_sentence_proposals(
            store=store,
            client=client,
            source_text=source_text,
            domain=domain,
            source_ref=source_ref,
            context=EXPERIMENT_CONTEXT,
            count=2,
            required_terms=list(approval["required_terms"]),
            # Both arms must receive identical exact-copy instructions. Memory is
            # the only experimental difference between the paired prompts.
            strict_source_fidelity=True,
        )
    except Exception as exc:
        captured_prompt = client.generation_prompts[-1] if client.generation_prompts else None
        captured_response = client.generation_responses[-1] if client.generation_responses else None
        diagnostic = {
            "arm": "memory" if include_memory else "baseline",
            "database": str(db_path),
            "generator_model": client.model,
            "error_type": type(exc).__name__,
            "error_message": str(exc),
            "generation_prompt_sha256": (
                hashlib.sha256(captured_prompt.encode("utf-8")).hexdigest()
                if captured_prompt is not None else None
            ),
            "generation_prompt_raw": captured_prompt,
            "model_generation_response_raw": captured_response,
            "generation_response_metadata": (
                client.generation_metadata[-1]
                if client.generation_metadata else {"metadata_available": False}
            ),
            "response_captured_before_parse_failure": captured_response is not None,
        }
        raise ExperimentArmError(
            f"{type(exc).__name__}: {exc}",
            diagnostic,
        ) from exc
    if len(client.generation_prompts) != 1:
        raise RuntimeError(
            f"Expected one generation prompt for this arm; found {len(client.generation_prompts)}."
        )

    raw_generation_response = client.generation_responses[0]
    generation_response_metadata = (
        dict(client.generation_metadata[0])
        if client.generation_metadata else {"metadata_available": False}
    )
    generation_response_metadata.setdefault(
        "response_character_count", len(raw_generation_response)
    )
    finish_reason = generation_response_metadata.get("finish_reason")
    generation_token_limit_reached = (
        isinstance(finish_reason, str)
        and finish_reason.casefold() in {"length", "max_tokens", "max_tokens_reached"}
    )
    model_generated_candidates = extract_model_generated_candidates(
        raw_generation_response
    )
    candidate_fidelity = [
        {
            "candidate_index": index,
            "text": item["text"],
            "style": item["style"],
            **score_candidate_fidelity(
                source_text, item["text"], list(approval["required_terms"])
            ),
            "candidate_character_count": len(item["text"]),
            "is_strict_source_prefix": (
                item["text"] != source_text and source_text.startswith(item["text"])
            ),
            "is_strict_source_suffix": (
                item["text"] != source_text and source_text.endswith(item["text"])
            ),
            "candidate_to_source_length_ratio": round(
                len(item["text"]) / max(1, len(source_text)), 4
            ),
        }
        for index, item in enumerate(model_generated_candidates)
    ]
    fidelity_summary = {
        "candidate_count": len(candidate_fidelity),
        "exact_text_match_count": sum(
            1 for item in candidate_fidelity
            if item["gates"]["exact_text"]["passed"] is True
        ),
        "letter_sequence_pass_count": sum(
            1 for item in candidate_fidelity
            if item["gates"]["letter_sequence"]["passed"] is True
        ),
        "source_marks_pass_count": sum(
            1 for item in candidate_fidelity
            if item["gates"]["source_marks"]["passed"] is True
        ),
        "required_phrases_pass_count": sum(
            1 for item in candidate_fidelity
            if item["gates"]["required_phrases"]["passed"] is True
        ),
        "all_mechanical_gates_pass_count": sum(
            1 for item in candidate_fidelity
            if item["all_mechanical_gates_passed"]
        ),
    }

    response_payload = parse_json_object(raw_generation_response)
    model_declared_abstention = response_payload.get("cannot_rewrite") is True
    exact_source_candidate_count = sum(
        1 for item in candidate_fidelity
        if item["gates"]["exact_text"]["passed"] is True
    )
    mechanically_accepted_candidate_count = sum(
        1 for item in candidate_fidelity
        if item["all_mechanical_gates_passed"] is True
    )
    strict_fidelity_blocked_candidate_count = (
        len(candidate_fidelity) - mechanically_accepted_candidate_count
    )
    duplicate_of_seeded_memory_count = sum(
        1 for item in model_generated_candidates
        if include_memory and item["text"] == source_text
    )

    prompt_payload = json.loads(client.generation_prompts[0])
    strict_mode = prompt_payload.get("strict_source_fidelity_mode")
    if strict_mode is not True:
        raise RuntimeError("Both exact-source experiment arms must enable strict_source_fidelity.")
    expected_memory = [str(approval["approved_text"])] if include_memory else []
    actual_memory = prompt_payload.get(
        "previous_human_approved_versions_of_this_exact_source"
    )
    if actual_memory != expected_memory:
        raise RuntimeError(
            "The generation prompt did not contain the expected approved-memory condition."
        )

    candidates = _candidate_rows(store, list(result.get("saved_ids", [])))
    if model_declared_abstention:
        persistence_outcome = (
            "model_abstained_with_nonempty_candidate"
            if model_generated_candidates else "model_abstained"
        )
    elif not model_generated_candidates:
        persistence_outcome = "model_returned_empty_candidate_list"
    elif strict_mode is True and mechanically_accepted_candidate_count == 0:
        persistence_outcome = "strict_fidelity_blocked_all_candidates"
    elif include_memory and duplicate_of_seeded_memory_count and not candidates:
        persistence_outcome = "exact_copy_deduplicated_against_seeded_approved_memory"
    elif candidates:
        persistence_outcome = "candidate_saved_pending_human_review"
    else:
        persistence_outcome = "no_new_candidate_persisted"

    if any(row["status"] != "pending" for row in candidates):
        raise RuntimeError("A generated candidate was not left pending for human review.")

    approved_rows = store.list_variants("approved", limit=100)
    if include_memory:
        seeded = [row for row in approved_rows if int(row["id"]) == int(seeded_memory_id)]
        if len(seeded) != 1 or seeded[0]["variant_text"] != source_text:
            raise RuntimeError("Approved memory entry was not persisted exactly.")
    elif approved_rows:
        raise RuntimeError("Baseline arm unexpectedly contains approved memory.")

    return {
        "arm": "memory" if include_memory else "baseline",
        "database": str(db_path),
        "source_fingerprint": source_fingerprint(
            source_text, domain, source_ref, EXPERIMENT_CONTEXT
        ),
        "source_id": source_id,
        "seeded_approval_variant_id": seeded_memory_id,
        "approved_memory_examples_in_prompt": len(actual_memory),
        "strict_source_fidelity": strict_mode,
        "generation_prompt_sha256": hashlib.sha256(
            client.generation_prompts[0].encode("utf-8")
        ).hexdigest(),
        "generator_model": model,
        "generation_temperature": client.generation_temperatures[0],
        "prompt_version": PROMPT_VERSION,
        "proposal_status": result.get("status"),
        # Raw output is recorded separately from rows retained after deduplication.
        "model_generation_response_raw": raw_generation_response,
        "generation_response_metadata": generation_response_metadata,
        "model_generated_candidate_count": len(model_generated_candidates),
        "model_generated_candidates": model_generated_candidates,
        "candidate_fidelity": candidate_fidelity,
        "candidate_fidelity_summary": fidelity_summary,
        "strict_fidelity_diagnostics": {
            "model_declared_abstention": model_declared_abstention,
            "candidate_present_despite_abstention": (
                model_declared_abstention and bool(model_generated_candidates)
            ),
            "exact_source_candidate_count": exact_source_candidate_count,
            "mechanically_accepted_candidate_count": mechanically_accepted_candidate_count,
            "strict_fidelity_blocked_candidate_count": strict_fidelity_blocked_candidate_count,
            "duplicate_of_seeded_memory_candidate_count": duplicate_of_seeded_memory_count,
            "source_character_count": len(source_text),
            "candidate_character_counts": [
                len(item["text"]) for item in model_generated_candidates
            ],
            "source_prefix_candidate_count": sum(
                1 for item in candidate_fidelity
                if item["is_strict_source_prefix"]
            ),
            "source_suffix_candidate_count": sum(
                1 for item in candidate_fidelity
                if item["is_strict_source_suffix"]
            ),
            "generation_response": {
                "metadata_available": generation_response_metadata.get("metadata_available") is True,
                "finish_reason": finish_reason,
                "prompt_tokens": generation_response_metadata.get("prompt_tokens"),
                "completion_tokens": generation_response_metadata.get("completion_tokens"),
                "total_tokens": generation_response_metadata.get("total_tokens"),
                "requested_max_tokens": generation_response_metadata.get("requested_max_tokens"),
                "response_character_count": generation_response_metadata.get("response_character_count"),
                "token_limit_reached": generation_token_limit_reached,
            },
            "persistence_outcome": persistence_outcome,
        },
        "candidate_count": len(candidates),
        "persisted_candidate_count": len(candidates),
        "candidates": candidates,
        "all_generated_candidates_pending": all(
            row["status"] == "pending" for row in candidates
        ),
        "review_is_independent": False,
        "review_note": (
            "The configured generator also performed the advisory review; "
            "this is self-review, not independent verification."
        ),
    }


def run_experiment(
    approval: dict[str, Any],
    baseline_db: Path,
    memory_db: Path,
    endpoint: str = DEFAULT_ENDPOINT,
    model: str = DEFAULT_MODEL,
    client_factory: Callable[..., Any] = OpenAICompatibleClient,
) -> dict[str, Any]:
    if baseline_db.resolve() == memory_db.resolve():
        raise ValueError("Baseline and memory arms must use separate disposable databases.")

    baseline = _run_arm(
        approval, baseline_db, endpoint, model, False, client_factory
    )
    memory = _run_arm(
        approval, memory_db, endpoint, model, True, client_factory
    )

    same_source = baseline["source_fingerprint"] == memory["source_fingerprint"]
    same_model = baseline["generator_model"] == memory["generator_model"]
    same_prompt_version = baseline["prompt_version"] == memory["prompt_version"]
    same_temperature = baseline["generation_temperature"] == memory["generation_temperature"]
    memory_injected = (
        baseline["approved_memory_examples_in_prompt"] == 0
        and memory["approved_memory_examples_in_prompt"] == 1
    )
    strict_fidelity_enabled = (
        baseline["strict_source_fidelity"] is True
        and memory["strict_source_fidelity"] is True
    )
    if not all((
        same_source, same_model, same_prompt_version, same_temperature,
        memory_injected, strict_fidelity_enabled,
    )):
        raise RuntimeError("The paired experiment controls, strict-fidelity mode, or memory-injection check failed.")

    return {
        "status": "approved_memory_comparison_completed",
        "experiment_id": f"exact-source-memory-{approval['approval_id']}-{PROMPT_VERSION}",
        "approval_id": approval["approval_id"],
        "approval_scope": "Exact source preservation only; no AI-generated paraphrase approved.",
        "source": {
            "work": approval["work"],
            "reference": approval["reference"],
            "text": approval["source_text"],
        },
        "controls": {
            "same_source_fingerprint": same_source,
            "same_generator_model": same_model,
            "same_prompt_version": same_prompt_version,
            "same_generation_temperature": same_temperature,
            "strict_source_fidelity_enabled_in_both_arms": strict_fidelity_enabled,
            "only_intended_arm_difference": "previous human-approved exact-source memory",
            "memory_injection_verified": memory_injected,
        },
        "baseline": baseline,
        "memory": memory,
        "evidence": {
            "cumulative_memory_mechanics": "verified" if memory_injected else "not_verified",
            "output_quality_improvement": "not_evaluated",
            "human_blind_ratings_collected": False,
            "independent_semantic_review": False,
            "model_weights_changed": False,
            "claim_limit": (
                "This run proves that the user-approved exact-source memory was persisted "
                "and supplied to a second controlled generation arm. It does not prove "
                "better wording, semantic correctness, Torah correctness, or weight training. "
                "All new model proposals remain pending human review."
            ),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--approval",
        type=Path,
        default=Path("lab/sentence_learning/human_approvals.jsonl"),
    )
    parser.add_argument("--approval-id", default=DEFAULT_RUNTIME_APPROVAL_ID)
    parser.add_argument(
        "--runtime-permissions",
        type=Path,
        default=Path("lab/sentence_learning/runtime_memory_permissions.jsonl"),
        help="Separate source-specific read-only runtime-retrieval permission register.",
    )
    parser.add_argument("--baseline-db", type=Path, default=Path("smoke/shulchan-117-baseline.sqlite3"))
    parser.add_argument("--memory-db", type=Path, default=Path("smoke/shulchan-117-memory.sqlite3"))
    parser.add_argument("--output", type=Path, default=Path("shulchan-117-memory-experiment.json"))
    parser.add_argument("--endpoint", default=DEFAULT_ENDPOINT)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    args = parser.parse_args()
    try:
        approval_rows = load_approval_records(args.approval)
        matches = [item for item in approval_rows if item.get("approval_id") == args.approval_id]
        if len(matches) != 1:
            raise ValueError("Expected exactly one matching exact-source approval record.")
        approval = load_approval_from_object(matches[0])
        permission_rows = load_runtime_permission_records(args.runtime_permissions)
        permission = select_runtime_permission(approval, permission_rows)
        report = run_experiment(
            approval, args.baseline_db, args.memory_db, args.endpoint, args.model
        )
        report["runtime_retrieval_permission"] = {
            "permission_id": permission["permission_id"],
            "usage_scope": permission["usage_scope"],
            "sft_eligible": False,
            "lora_eligible": False,
            "model_weights_update_allowed": False,
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        report = {
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "claim_limit": "No memory-injection or quality claim may be made from a failed or unauthorized run.",
            "runtime_retrieval_permission_required": True,
            "training_started": False,
            "model_weights_changed": False,
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2


def load_approval_from_object(data: dict[str, Any]) -> dict[str, Any]:
    """Validate an already-decoded JSONL row; empty required_terms is valid for exact-copy approvals."""
    required = (
        "approval_id", "status", "approval_type", "domain", "work",
        "reference", "source_text", "approved_text",
        "approved_by", "approved_at", "decision_note",
    )
    missing = [key for key in required if not data.get(key)]
    if missing:
        raise ValueError("Approval record missing: " + ", ".join(missing))
    required_terms = data.get("required_terms", [])
    if not isinstance(required_terms, list):
        raise ValueError("required_terms must be a list; an empty list is valid for exact-copy approval.")
    if data["status"] != "approved":
        raise ValueError("Only an explicitly approved record may seed memory.")
    if data["approval_type"] != "exact_source_preservation":
        raise ValueError("Only exact-source-preservation approvals are accepted.")
    if data["approved_text"] != data["source_text"]:
        raise ValueError("Approval is not an exact source copy.")

    source_text = str(data["source_text"])
    actual_hash = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
    declared_hash = data.get("source_text_sha256")
    if declared_hash is not None and declared_hash != actual_hash:
        raise ValueError("Approved source_text_sha256 does not match the exact source text.")

    rewrite_approval = data.get("model_rewrite_approval")
    if rewrite_approval is not None and rewrite_approval is not False:
        raise ValueError("Model rewrite permission must remain false for exact-source memory.")
    approval_scope = data.get("approval_scope")
    if approval_scope is not None and approval_scope != "exact_source_preservation_only":
        raise ValueError("Approval scope must remain exact-source preservation only.")

    provenance = data.get("source_verification_provenance")
    if provenance is not None:
        if not isinstance(provenance, dict):
            raise ValueError("source_verification_provenance must be an object.")
        if provenance.get("reviewer_type") != "assistant_independent_source_audit":
            raise ValueError("Unsupported source verification provenance type.")
        if provenance.get("source_text_sha256") != actual_hash:
            raise ValueError("Source-audit provenance hash does not match the approved text.")
        if "human_checks" in data:
            raise ValueError("Assistant audit must not be mislabeled as human checks.")
        checks = data.get("source_checks")
        required_checks = (
            "reference_checked", "edition_checked", "source_text_checked",
            "license_checked", "attribution_checked",
        )
        if not isinstance(checks, dict) or any(checks.get(name) is not True for name in required_checks):
            raise ValueError("Assistant-audited source is missing one or more verified source checks.")
        consent = data.get("user_consent")
        if not isinstance(consent, dict) or consent.get("received") is not True:
            raise ValueError("Assistant-audited source requires explicit user consent.")
        if consent.get("scope") != "exact_source_preservation_only":
            raise ValueError("User consent does not authorize exact-source preservation.")
        if consent.get("source_text_sha256") != actual_hash:
            raise ValueError("User consent hash does not match the approved source text.")
        if provenance.get("canonical_attribution_url") != data.get("attribution_url"):
            raise ValueError("Canonical attribution URL does not match source-audit provenance.")
        if not isinstance(provenance.get("evidence_by_check"), dict):
            raise ValueError("Source-audit evidence_by_check is missing.")

    if required_terms and source_anchor_check(data["approved_text"], required_terms)["passed"] is not True:
        raise ValueError("The approved text failed its source-anchor gate.")
    return data


if __name__ == "__main__":
    raise SystemExit(main())
