#!/usr/bin/env python3
"""Real-model two-round memory smoke test.

The intermediate approval is explicitly a CI fixture, not a human or Torah
content approval. It exists only in a disposable smoke-test SQLite database.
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
    "This approval tests memory plumbing in a disposable DB."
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
    first = create_sentence_proposals(
        store, client, SOURCE_TEXT,
        domain="general_hebrew",
        source_ref="local-model-two-round-memory-smoke",
        context="Generic software test sentence; no Torah source.",
        count=3,
        required_terms=REQUIRED_TERMS,
    )
    if first.get("status") != "proposals_saved_for_human_review":
        raise RuntimeError(f"First model generation failed to save candidates: {first}")
    if not first.get("saved_ids"):
        raise RuntimeError("First model generation returned no persisted candidates.")

    rows = {
        int(row["id"]): row
        for row in store.list_variants("pending", limit=100)
    }
    first_id = int(first["saved_ids"][0])
    if first_id not in rows:
        raise RuntimeError("The first candidate was not found in pending review.")
    first_row = rows[first_id]
    first_variant = str(first_row["variant_text"])
    review = json.loads(first_row["review_json"])
    anchor_gate = review.get("source_anchor_gate", {})
    if anchor_gate.get("passed") is not True:
        raise RuntimeError(
            "The first fixture candidate did not preserve the exact required phrases."
        )

    # This is a transparent mechanics fixture. It must never be interpreted as
    # a real person's approval or used outside this temporary smoke database.
    # No override is used: the exact required phrases passed the deterministic gate.
    store.decide(first_id, True, CI_FIXTURE_REVIEWER, CI_FIXTURE_NOTE)

    second = create_sentence_proposals(
        store, client, SOURCE_TEXT,
        domain="general_hebrew",
        source_ref="local-model-two-round-memory-smoke",
        context="Generic software test sentence; no Torah source.",
        count=3,
        required_terms=REQUIRED_TERMS,
    )
    if second.get("status") != "proposals_saved_for_human_review":
        raise RuntimeError(f"Second model generation failed to save candidates: {second}")
    if second.get("approved_memory_examples_used") != 1:
        raise RuntimeError(
            "The second generation did not consume exactly one approved memory example."
        )
    if len(client.generation_prompts) != 2:
        raise RuntimeError("Expected exactly two real-model generation requests.")
    second_prompt = client.generation_prompts[1]
    if first_variant not in second_prompt:
        raise RuntimeError(
            "The exact approved CI fixture variant was absent from the second prompt."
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

    round_two_ids = {int(item) for item in second.get("saved_ids", [])}
    final_rows = store.list_variants("all", limit=100)
    approved = [row for row in final_rows if row["status"] == "approved"]
    pending_round_two = [
        row for row in final_rows
        if row["status"] == "pending" and int(row["id"]) in round_two_ids
    ]
    persisted_round_two_texts = [
        str(row["variant_text"]).strip() for row in pending_round_two
    ]
    duplicate_approved_reproduced = any(
        text == first_variant for text in raw_second_texts
    )
    duplicate_approved_suppressed = (
        duplicate_approved_reproduced
        and first_variant not in persisted_round_two_texts
    )
    if len(approved) != 1:
        raise RuntimeError("Expected exactly one approved CI fixture memory entry.")
    if not pending_round_two and not duplicate_approved_reproduced:
        raise RuntimeError(
            "The second round neither produced a new pending candidate nor "
            "reproduced the approved memory exactly."
        )

    if pending_round_two and duplicate_approved_suppressed:
        second_memory_outcome = (
            "approved_memory_echo_reproduced_and_duplicate_suppressed_with_new_pending_candidates"
        )
    elif pending_round_two:
        second_memory_outcome = "new_pending_candidates"
    else:
        second_memory_outcome = "exact_approved_memory_reproduced_and_duplicate_suppressed"

    return {
        "status": "two_round_memory_flow_verified",
        "generator_model": model,
        "endpoint": endpoint,
        "source_ref": "local-model-two-round-memory-smoke",
        "round_one": {
            "candidate_count": first.get("candidate_count", 0),
            "saved_ids": first.get("saved_ids", []),
            "approved_memory_examples_used": first.get("approved_memory_examples_used", 0),
            "anchor_gate": anchor_gate,
        },
        "intermediate_decision": {
            "status": "approved_in_disposable_ci_fixture_database",
            "reviewer_id": CI_FIXTURE_REVIEWER,
            "is_real_human_approval": False,
            "is_torah_content_approval": False,
            "note": CI_FIXTURE_NOTE,
        },
        "round_two": {
            "raw_generated_candidate_count": len(raw_second_texts),
            "candidate_count": second.get("candidate_count", 0),
            "persisted_candidate_count": len(second.get("saved_ids", [])),
            "saved_ids": second.get("saved_ids", []),
            "approved_memory_examples_used": second.get("approved_memory_examples_used", 0),
            "exact_approved_variant_found_in_generation_prompt": True,
            "exact_approved_variant_reproduced_in_raw_response": duplicate_approved_reproduced,
            "duplicate_approved_variant_suppressed": duplicate_approved_suppressed,
            "new_candidates_remain_pending": len(pending_round_two),
            "memory_outcome": second_memory_outcome,
        },
        "quality_claim": (
            "Not evaluated. This run proves only real-model invocation, persistence, "
            "and memory injection. It does not prove better wording or human acceptance."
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
