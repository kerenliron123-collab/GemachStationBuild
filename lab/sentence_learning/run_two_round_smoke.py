#!/usr/bin/env python3
"""Real-model two-round memory smoke test.

The memory entry is an exact-source CI fixture, never an AI-approved or human
approved Torah version. Model proposals from round one remain pending.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from sentence_lab import (
    DEFAULT_ENDPOINT,
    DEFAULT_MODEL,
    GENERATION_SYSTEM,
    OpenAICompatibleClient,
    SentenceStore,
    create_sentence_proposals,
    parse_json_object,
    source_anchor_check,
    source_mark_gate,
)

SOURCE_TEXT = (
    "המשתמש סיפק את המשפט המקורי, והמערכת תציע לו כמה דרכי ניסוח "
    "בלי להוסיף מידע חדש."
)
REQUIRED_TERMS = [
    "המשתמש",
    "המשפט המקורי",
    "והמערכת",
    "ניסוח",
    "בלי להוסיף מידע חדש",
]
CI_FIXTURE_REVIEWER = "CI_FIXTURE_ONLY_NOT_HUMAN_REVIEW"
CI_FIXTURE_NOTE = (
    "CI fixture only; not human-reviewed and not approved for Torah use. "
    "This exact-source row tests memory plumbing in a disposable DB."
)


class RecordingClient:
    def __init__(self, inner: Any) -> None:
        self.inner = inner
        self.model = inner.model
        self.generation_prompts: list[str] = []
        self.generation_responses: list[str] = []

    def complete(self, system: str, user: str, temperature: float = 0.2) -> str:
        response = self.inner.complete(system, user, temperature)
        if system == GENERATION_SYSTEM:
            self.generation_prompts.append(user)
            self.generation_responses.append(response)
        return response


def run_smoke_with_client(
    store: SentenceStore, client: RecordingClient,
    model: str, endpoint: str,
) -> dict[str, Any]:
    # Round one is a real DictaLM call. Every model-generated proposal is left
    # pending, regardless of its anchor/review score.
    first = create_sentence_proposals(
        store, client, SOURCE_TEXT,
        domain="general_hebrew",
        source_ref="local-model-two-round-memory-smoke",
        context="Generic software test sentence; no Torah source.",
        count=3,
        required_terms=REQUIRED_TERMS,
    )
    if first.get("status") not in {
        "proposals_saved_for_human_review",
        "no_candidates",
    }:
        raise RuntimeError(f"First model generation failed: {first}")
    if len(client.generation_prompts) != 1:
        raise RuntimeError("Expected one real model generation in round one.")
    if not first.get("source_id"):
        raise RuntimeError("First round did not establish a source group.")

    first_model_ids = [int(value) for value in first.get("saved_ids", [])]
    pending_after_round_one = [
        row for row in store.list_variants("pending", limit=100)
        if int(row["source_id"]) == int(first["source_id"])
    ]

    # Seed the exact original sentence as a clearly labelled CI-only memory
    # fixture. This is not a model proposal and not a human/Torah approval.
    # This isolates the memory plumbing from whether the generator happens to
    # produce an approvable rewrite in round one.
    fixture_review = {
        "source_anchor_gate": source_anchor_check(SOURCE_TEXT, REQUIRED_TERMS),
        "source_mark_gate": source_mark_gate(SOURCE_TEXT, SOURCE_TEXT),
        "review_status": "ci_exact_source_memory_fixture",
        "human_approval_required": True,
        "is_real_human_approval": False,
        "is_torah_content_approval": False,
    }
    if fixture_review["source_anchor_gate"].get("passed") is not True:
        raise RuntimeError("The exact-source CI fixture failed its own anchor gate.")
    if fixture_review["source_mark_gate"].get("passed") is not True:
        raise RuntimeError("The exact-source CI fixture failed its source-mark gate.")

    fixture_ids = store.add_proposals(
        int(first["source_id"]),
        [{"text": SOURCE_TEXT, "style": "CI exact-source memory fixture", "review": fixture_review}],
        model,
    )
    fixture_rows = [
        row for row in store.list_variants("pending", limit=100)
        if int(row["source_id"]) == int(first["source_id"])
        and str(row["variant_text"]).strip() == SOURCE_TEXT
    ]
    if fixture_ids:
        fixture_variant_id = int(fixture_ids[0])
    elif fixture_rows:
        # If the model itself returned the exact source, reuse that already
        # persisted row as the disposable fixture. It remains clearly CI-only.
        fixture_variant_id = int(fixture_rows[0]["id"])
    else:
        raise RuntimeError("Could not create the exact-source CI memory fixture.")

    store.decide(
        fixture_variant_id, True, CI_FIXTURE_REVIEWER, CI_FIXTURE_NOTE
    )

    # Round two must receive the exact fixture in the real generation prompt.
    second = create_sentence_proposals(
        store, client, SOURCE_TEXT,
        domain="general_hebrew",
        source_ref="local-model-two-round-memory-smoke",
        context="Generic software test sentence; no Torah source.",
        count=3,
        required_terms=REQUIRED_TERMS,
    )
    if second.get("status") not in {
        "proposals_saved_for_human_review",
        "no_candidates",
    }:
        raise RuntimeError(f"Second model generation failed: {second}")
    approved_memory_used = int(
        second.get("approved_memory_examples_used")
        if second.get("approved_memory_examples_used") is not None
        else len(store.approved_memory(int(first["source_id"])))
    )
    if approved_memory_used != 1:
        raise RuntimeError(
            f"Expected exactly one approved memory example; got {approved_memory_used}."
        )
    if len(client.generation_prompts) != 2:
        raise RuntimeError("Expected exactly two real-model generation requests.")
    second_prompt = client.generation_prompts[1]
    if SOURCE_TEXT not in second_prompt:
        raise RuntimeError(
            "The exact CI fixture source was absent from the second generation prompt."
        )

    second_generated = parse_json_object(client.generation_responses[1])
    raw_second_candidates = second_generated.get("candidates", [])
    if not isinstance(raw_second_candidates, list):
        raw_second_candidates = []
    raw_second_texts = []
    for candidate in raw_second_candidates:
        value = candidate.get("text", "") if isinstance(candidate, dict) else candidate
        value = str(value).strip()
        if value:
            raw_second_texts.append(value)

    round_two_ids = {int(value) for value in second.get("saved_ids", [])}
    final_rows = store.list_variants("all", limit=200)
    approved = [row for row in final_rows if row["status"] == "approved"]
    pending_round_two = [
        row for row in final_rows
        if row["status"] == "pending" and int(row["id"]) in round_two_ids
    ]
    pending_round_two_texts = [
        str(row["variant_text"]).strip() for row in pending_round_two
    ]
    duplicate_approved_reproduced = any(
        text == SOURCE_TEXT for text in raw_second_texts
    )
    duplicate_approved_suppressed = (
        duplicate_approved_reproduced
        and SOURCE_TEXT not in pending_round_two_texts
    )
    if len(approved) != 1 or int(approved[0]["id"]) != fixture_variant_id:
        raise RuntimeError("Expected exactly one approved CI fixture memory entry.")
    if not pending_round_two and not duplicate_approved_reproduced:
        raise RuntimeError(
            "Round two neither proposed a new pending candidate nor repeated "
            "the exact approved fixture."
        )

    if pending_round_two and duplicate_approved_suppressed:
        outcome = "approved_memory_echo_reproduced_and_duplicate_suppressed_with_new_pending_candidates"
    elif pending_round_two:
        outcome = "new_pending_candidates"
    else:
        outcome = "exact_approved_memory_reproduced_and_duplicate_suppressed"

    return {
        "status": "two_round_memory_flow_verified",
        "generator_model": model,
        "endpoint": endpoint,
        "source_ref": "local-model-two-round-memory-smoke",
        "round_one": {
            "status": first.get("status"),
            "model_candidate_count": first.get("candidate_count", 0),
            "model_saved_ids": first_model_ids,
            "model_candidates_left_pending": len(pending_after_round_one),
            "approved_memory_examples_used": first.get("approved_memory_examples_used", 0),
            "ci_fixture_variant_id": fixture_variant_id,
            "ci_fixture_is_exact_source": True,
            "ci_fixture_anchor_gate": fixture_review["source_anchor_gate"],
            "ci_fixture_source_mark_gate": fixture_review["source_mark_gate"],
        },
        "intermediate_decision": {
            "status": "approved_in_disposable_ci_fixture_database",
            "reviewer_id": CI_FIXTURE_REVIEWER,
            "is_real_human_approval": False,
            "is_torah_content_approval": False,
            "note": CI_FIXTURE_NOTE,
            "model_generated_candidates_were_not_approved": True,
        },
        "round_two": {
            "status": second.get("status"),
            "raw_generated_candidate_count": len(raw_second_texts),
            "candidate_count": second.get("candidate_count", 0),
            "persisted_candidate_count": len(second.get("saved_ids", [])),
            "saved_ids": second.get("saved_ids", []),
            "approved_memory_examples_used": approved_memory_used,
            "exact_approved_variant_found_in_generation_prompt": True,
            "exact_approved_variant_reproduced_in_raw_response": duplicate_approved_reproduced,
            "duplicate_approved_variant_suppressed": duplicate_approved_suppressed,
            "new_candidates_remain_pending": len(pending_round_two),
            "memory_outcome": outcome,
        },
        "quality_claim": (
            "Not evaluated. The CI memory row is an exact-source fixture in a "
            "disposable database, not a human approval. Model proposals from round "
            "one remain pending. This run verifies only real-model calls, memory "
            "injection, deduplication and pending-state persistence."
        ),
    }


def run_smoke(db_path: Path, endpoint: str, model: str) -> dict[str, Any]:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    store = SentenceStore(db_path)
    raw_client = OpenAICompatibleClient(endpoint=endpoint, model=model)
    client = RecordingClient(raw_client)
    return run_smoke_with_client(store, client, model, endpoint)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("smoke/two-round-memory.sqlite3"))
    parser.add_argument("--output", type=Path, default=Path("two-round-memory-result.json"))
    parser.add_argument("--endpoint", default=DEFAULT_ENDPOINT)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    args = parser.parse_args()
    try:
        result = run_smoke(args.db, args.endpoint, args.model)
    except Exception as exc:
        result = {
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "important_note": "No quality or learning claim may be made from a failed smoke run.",
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
