#!/usr/bin/env python3
"""Run repeated paired comparisons for one explicitly approved exact source.

Each pair holds the source, model, prompt version and temperature constant.
The only intended difference between arms is the approved exact-source memory.
This measures literal source reproduction only; it is not semantic verification
or a general model-quality evaluation.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Callable

from sentence_lab import (
    DEFAULT_ENDPOINT,
    DEFAULT_MODEL,
    source_anchor_check,
)
from run_approved_memory_experiment import (
    load_approval_from_object,
    load_approval_records,
    load_runtime_permission_records,
    select_runtime_permission,
    validate_runtime_permission,
    run_experiment,
)
from sentence_lab import OpenAICompatibleClient


APPROVAL_ID = "human-source-preservation-source-preservation-shulchan_aruch-8b59fda9120fb9e9"


def _score_arm(arm: dict[str, Any], source_text: str, required_terms: list[str]) -> dict[str, Any]:
    candidates = arm.get("model_generated_candidates", [])
    scored = []
    for item in candidates:
        text = str(item.get("text", ""))
        gate = source_anchor_check(text, required_terms)
        scored.append({
            "text": text,
            "style": str(item.get("style", "")),
            "exact_source_match": text == source_text,
            "required_phrases_passed": gate.get("passed") is True,
            "missing_required_phrases": gate.get("missing_required_terms", []),
        })
    return {
        "arm": arm["arm"],
        "approved_memory_examples_in_prompt": arm["approved_memory_examples_in_prompt"],
        "raw_candidate_count": arm["model_generated_candidate_count"],
        "persisted_candidate_count": arm["persisted_candidate_count"],
        "exact_source_match_count": sum(1 for item in scored if item["exact_source_match"]),
        "required_phrases_pass_count": sum(
            1 for item in scored if item["required_phrases_passed"]
        ),
        "all_persisted_candidates_pending": arm["all_generated_candidates_pending"],
        "candidates": scored,
        "raw_response": arm["model_generation_response_raw"],
        "prompt_sha256": arm["generation_prompt_sha256"],
    }


def run_repeated_experiment(
    approval: dict[str, Any],
    db_dir: Path,
    repeats: int = 5,
    endpoint: str = DEFAULT_ENDPOINT,
    model: str = DEFAULT_MODEL,
    client_factory: Callable[..., Any] = OpenAICompatibleClient,
) -> dict[str, Any]:
    if isinstance(repeats, bool) or not isinstance(repeats, int) or not 2 <= repeats <= 20:
        raise ValueError("repeats must be an integer between 2 and 20.")

    db_dir.mkdir(parents=True, exist_ok=True)
    source_text = str(approval["source_text"])
    required_terms = list(approval["required_terms"])
    pair_results: list[dict[str, Any]] = []

    for pair_number in range(1, repeats + 1):
        prefix = f"pair-{pair_number:02d}"
        single = run_experiment(
            approval=approval,
            baseline_db=db_dir / f"{prefix}-baseline.sqlite3",
            memory_db=db_dir / f"{prefix}-memory.sqlite3",
            endpoint=endpoint,
            model=model,
            client_factory=client_factory,
        )
        if single.get("status") != "approved_memory_comparison_completed":
            raise RuntimeError(f"Pair {pair_number} did not complete: {single}")
        controls = single["controls"]
        if not all((
            controls.get("same_source_fingerprint"),
            controls.get("same_generator_model"),
            controls.get("same_prompt_version"),
            controls.get("same_generation_temperature"),
            controls.get("memory_injection_verified"),
            controls.get("strict_source_fidelity_enabled_in_both_arms"),
        )):
            raise RuntimeError(f"Pair {pair_number} failed its experiment controls.")

        baseline = _score_arm(single["baseline"], source_text, required_terms)
        memory = _score_arm(single["memory"], source_text, required_terms)
        if baseline["approved_memory_examples_in_prompt"] != 0:
            raise RuntimeError(f"Pair {pair_number} baseline unexpectedly received memory.")
        if memory["approved_memory_examples_in_prompt"] != 1:
            raise RuntimeError(f"Pair {pair_number} memory arm did not receive exactly one example.")
        if not baseline["all_persisted_candidates_pending"] or not memory["all_persisted_candidates_pending"]:
            raise RuntimeError(f"Pair {pair_number} has a generated row that is not pending.")

        baseline_exact = baseline["exact_source_match_count"] > 0
        memory_exact = memory["exact_source_match_count"] > 0
        if baseline_exact and memory_exact:
            outcome = "both_exact"
        elif baseline_exact:
            outcome = "baseline_only_exact"
        elif memory_exact:
            outcome = "memory_only_exact"
        else:
            outcome = "neither_exact"

        pair_results.append({
            "pair": pair_number,
            "experiment_id": single["experiment_id"],
            "prompt_version": single["baseline"]["prompt_version"],
            "generator_model": single["baseline"]["generator_model"],
            "generation_temperature": single["baseline"]["generation_temperature"],
            "same_source_fingerprint": controls["same_source_fingerprint"],
            "memory_injection_verified": controls["memory_injection_verified"],
            "strict_source_fidelity_enabled": controls["strict_source_fidelity_enabled_in_both_arms"],
            "outcome": outcome,
            "baseline": baseline,
            "memory": memory,
        })

    outcome_counts = {
        label: sum(1 for item in pair_results if item["outcome"] == label)
        for label in (
            "memory_only_exact",
            "baseline_only_exact",
            "both_exact",
            "neither_exact",
        )
    }
    baseline_exact_pairs = sum(
        1 for item in pair_results if item["baseline"]["exact_source_match_count"] > 0
    )
    memory_exact_pairs = sum(
        1 for item in pair_results if item["memory"]["exact_source_match_count"] > 0
    )

    return {
        "status": "repeated_approved_memory_comparison_completed",
        "experiment_id": "berakhot-2a-exact-source-memory-repeated-v2",
        "approval_id": approval["approval_id"],
        "source": {
            "work": approval["work"],
            "reference": approval["reference"],
            "text": source_text,
            "required_phrases": required_terms,
        },
        "repeats": repeats,
        "controls": {
            "same_source_in_every_pair": all(x["same_source_fingerprint"] for x in pair_results),
            "same_generator_model_in_every_pair": len({
                x["generator_model"] for x in pair_results
            }) == 1,
            "same_prompt_version_in_every_pair": len({
                x["prompt_version"] for x in pair_results
            }) == 1,
            "memory_condition_verified_in_every_pair": all(
                x["memory_injection_verified"] for x in pair_results
            ),
            "same_temperature_in_every_pair": len({
                x["generation_temperature"] for x in pair_results
            }) == 1,
            "strict_source_fidelity_enabled_in_every_pair": all(
                x["strict_source_fidelity_enabled"] for x in pair_results
            ),
            "only_intended_arm_difference": "one explicitly approved exact-source memory example",
        },
        "summary": {
            "pairs_with_exact_source_in_baseline": baseline_exact_pairs,
            "pairs_with_exact_source_in_memory": memory_exact_pairs,
            "memory_only_exact_pairs": outcome_counts["memory_only_exact"],
            "baseline_only_exact_pairs": outcome_counts["baseline_only_exact"],
            "both_exact_pairs": outcome_counts["both_exact"],
            "neither_exact_pairs": outcome_counts["neither_exact"],
            "memory_minus_baseline_exact_pairs": memory_exact_pairs - baseline_exact_pairs,
            "interpretation": (
                "Literal exact-source reproduction counts only. This is a small repeated "
                "single-source experiment, not a semantic quality score, human review, "
                "or evidence of generalization."
            ),
        },
        "quality_evidence": {
            "blind_human_ratings_collected": False,
            "independent_semantic_review": False,
            "model_weights_changed": False,
            "new_model_candidates_auto_approved": False,
            "claim_limit": (
                "No general quality-improvement claim. Each newly stored model candidate "
                "remains pending; exact approved copies may be deduplicated from storage "
                "but are preserved in each raw response."
            ),
        },
        "pairs": pair_results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--approval",
        type=Path,
        default=Path("lab/sentence_learning/human_approvals.jsonl"),
    )
    parser.add_argument("--approval-id", default=APPROVAL_ID)
    parser.add_argument(
        "--runtime-permissions",
        type=Path,
        default=Path("lab/sentence_learning/runtime_memory_permissions.jsonl"),
        help="Separate source-specific read-only runtime-retrieval permission register.",
    )
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--db-dir", type=Path, default=Path("smoke/shulchan-117-repeats"))
    parser.add_argument("--output", type=Path, default=Path("shulchan-117-memory-repeats.json"))
    parser.add_argument("--endpoint", default=DEFAULT_ENDPOINT)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    args = parser.parse_args()

    try:
        records = load_approval_records(args.approval)
        matches = [item for item in records if item.get("approval_id") == args.approval_id]
        if len(matches) != 1:
            raise ValueError("Expected exactly one matching exact-source approval record.")
        approval = load_approval_from_object(matches[0])
        permission_rows = load_runtime_permission_records(args.runtime_permissions)
        permission = select_runtime_permission(approval, permission_rows)
        result = run_repeated_experiment(
            approval=approval,
            db_dir=args.db_dir,
            repeats=args.repeats,
            endpoint=args.endpoint,
            model=args.model,
        )
        result["runtime_retrieval_permission"] = {
            "permission_id": permission["permission_id"],
            "usage_scope": permission["usage_scope"],
            "sft_eligible": False,
            "lora_eligible": False,
            "model_weights_update_allowed": False,
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        failure = {
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "claim_limit": "No repeatability or quality claim may be made from an unauthorized or failed run.",
            "runtime_retrieval_permission_required": True,
            "training_started": False,
            "model_weights_changed": False,
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(failure, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps(failure, ensure_ascii=False, indent=2))
        return 2



if __name__ == "__main__":
    raise SystemExit(main())
