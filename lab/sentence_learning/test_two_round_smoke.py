import json
import tempfile
import unittest
from pathlib import Path

from run_two_round_smoke import (
    CI_FIXTURE_NOTE,
    CI_FIXTURE_REVIEWER,
    RecordingClient,
    SOURCE_TEXT,
    run_smoke_with_client,
)
from sentence_lab import GENERATION_SYSTEM, SentenceStore


class FakeModel:
    model = "fake-two-round-model"

    def __init__(self):
        self.generation_count = 0
        self.prompts = []

    def complete(self, system, user, temperature=0.2):
        if system == GENERATION_SYSTEM:
            self.generation_count += 1
            self.prompts.append(user)
            n = self.generation_count
            return json.dumps({
                "candidates": [{
                    "text": (
                        "המשתמש סיפק את המשפט המקורי, והמערכת מציעה ניסוח "
                        f"מסודר בלי להוסיף מידע חדש, סבב {n}."
                    ),
                    "style": "בדיקת מעבדה",
                }],
                "cannot_rewrite": False,
            }, ensure_ascii=False)
        return json.dumps({"reviews": []}, ensure_ascii=False)


class DuplicateMemoryModel:
    model = "fake-duplicate-memory-model"

    def complete(self, system, user, temperature=0.2):
        if system == GENERATION_SYSTEM:
            return json.dumps({
                "candidates": [{
                    "text": SOURCE_TEXT,
                    "style": "העתק מאושר",
                }],
                "cannot_rewrite": False,
            }, ensure_ascii=False)
        return json.dumps({"reviews": []}, ensure_ascii=False)


class MixedMemoryModel:
    model = "fake-mixed-memory-model"

    def __init__(self):
        self.calls = 0

    def complete(self, system, user, temperature=0.2):
        if system != GENERATION_SYSTEM:
            return json.dumps({"reviews": []}, ensure_ascii=False)
        self.calls += 1
        if self.calls == 1:
            candidates = [{"text": SOURCE_TEXT, "style": "העתק מקור"}]
        else:
            candidates = [
                {"text": SOURCE_TEXT, "style": "חזרה על זיכרון מאושר"},
                {
                    "text": "המשפט המקורי כפי שסיפק המשתמש יועבר למערכת לניסוח ללא מידע חדש.",
                    "style": "חלופה חדשה",
                },
            ]
        return json.dumps({"candidates": candidates, "cannot_rewrite": False}, ensure_ascii=False)


class BadFirstRoundModel:
    model = "fake-bad-first-round-model"

    def __init__(self):
        self.calls = 0

    def complete(self, system, user, temperature=0.2):
        if system != GENERATION_SYSTEM:
            return json.dumps({"reviews": []}, ensure_ascii=False)
        self.calls += 1
        if self.calls == 1:
            candidates = [{
                "text": "המשפט המקורי כפי שסיפק המשתמש יועבר למערכת לשכתוב.",
                "style": "לא שומר את כל העוגנים",
            }]
        else:
            candidates = [{
                "text": "המשפט המקורי, כפי שסיפק המשתמש, יועבר למערכת לניסוח חלופי.",
                "style": "חלופה חדשה",
            }]
        return json.dumps({"candidates": candidates, "cannot_rewrite": False}, ensure_ascii=False)


class TwoRoundMemoryFlowTests(unittest.TestCase):
    def test_ci_memory_fixture_is_not_mislabeled_as_human_approval(self):
        self.assertTrue(CI_FIXTURE_REVIEWER.startswith("CI_FIXTURE_ONLY"))
        self.assertIn("not human-reviewed", CI_FIXTURE_NOTE)

    def test_approved_variant_is_injected_into_second_real_generation_prompt(self):
        with tempfile.TemporaryDirectory() as temp:
            store = SentenceStore(Path(temp) / "smoke.sqlite3")
            raw = FakeModel()
            client = RecordingClient(raw)
            report = run_smoke_with_client(
                store, client, raw.model, "http://127.0.0.1:8080/v1/chat/completions"
            )
            self.assertEqual(report["status"], "two_round_memory_flow_verified")
            self.assertEqual(raw.generation_count, 2)
            self.assertIn(SOURCE_TEXT, raw.prompts[1])
            self.assertIn("previous_human_approved_versions_of_this_exact_source", raw.prompts[1])
            self.assertTrue(report["round_two"]["exact_approved_variant_found_in_generation_prompt"])
            self.assertFalse(report["intermediate_decision"]["is_real_human_approval"])
            self.assertFalse(report["intermediate_decision"]["is_torah_content_approval"])
            self.assertEqual(report["round_two"]["approved_memory_examples_used"], 1)
            self.assertGreaterEqual(report["round_two"]["new_candidates_remain_pending"], 1)
            pending = store.list_variants("pending")
            self.assertTrue(any(row["variant_text"].endswith("סבב 1.") for row in pending))
            self.assertTrue(any(row["variant_text"].endswith("סבב 2.") for row in pending))

    def test_exact_approved_memory_echo_is_successful_when_duplicate_is_suppressed(self):
        with tempfile.TemporaryDirectory() as temp:
            store = SentenceStore(Path(temp) / "duplicate-smoke.sqlite3")
            raw = DuplicateMemoryModel()
            report = run_smoke_with_client(
                store, RecordingClient(raw), raw.model,
                "http://127.0.0.1:8080/v1/chat/completions"
            )
            self.assertEqual(report["status"], "two_round_memory_flow_verified")
            self.assertEqual(report["round_two"]["approved_memory_examples_used"], 1)
            self.assertTrue(report["round_two"]["exact_approved_variant_found_in_generation_prompt"])
            self.assertTrue(report["round_two"]["exact_approved_variant_reproduced_in_raw_response"])
            self.assertTrue(report["round_two"]["duplicate_approved_variant_suppressed"])
            self.assertEqual(report["round_two"]["persisted_candidate_count"], 0)
            self.assertEqual(report["round_two"]["new_candidates_remain_pending"], 0)
            self.assertEqual(
                report["round_two"]["memory_outcome"],
                "exact_approved_memory_reproduced_and_duplicate_suppressed",
            )

    def test_duplicate_and_new_candidates_are_reported_as_both_outcomes(self):
        with tempfile.TemporaryDirectory() as temp:
            store = SentenceStore(Path(temp) / "mixed-smoke.sqlite3")
            raw = MixedMemoryModel()
            report = run_smoke_with_client(
                store, RecordingClient(raw), raw.model,
                "http://127.0.0.1:8080/v1/chat/completions"
            )
            round_two = report["round_two"]
            self.assertEqual(report["status"], "two_round_memory_flow_verified")
            self.assertTrue(round_two["exact_approved_variant_reproduced_in_raw_response"])
            self.assertTrue(round_two["duplicate_approved_variant_suppressed"])
            self.assertEqual(round_two["raw_generated_candidate_count"], 2)
            self.assertEqual(round_two["persisted_candidate_count"], 1)
            self.assertEqual(round_two["new_candidates_remain_pending"], 1)
            self.assertEqual(
                round_two["memory_outcome"],
                "approved_memory_echo_reproduced_and_duplicate_suppressed_with_new_pending_candidates",
            )

    def test_bad_model_proposal_stays_pending_while_exact_fixture_seeds_memory(self):
        with tempfile.TemporaryDirectory() as temp:
            store = SentenceStore(Path(temp) / "bad-first-smoke.sqlite3")
            raw = BadFirstRoundModel()
            report = run_smoke_with_client(
                store, RecordingClient(raw), raw.model,
                "http://127.0.0.1:8080/v1/chat/completions"
            )
            self.assertEqual(report["status"], "two_round_memory_flow_verified")
            variants = store.list_variants("all")
            bad = [row for row in variants if "לשכתוב" in row["variant_text"]]
            self.assertEqual(len(bad), 1)
            self.assertEqual(bad[0]["status"], "pending")
            fixture = [row for row in variants if row["variant_text"] == SOURCE_TEXT]
            self.assertEqual(len(fixture), 1)
            self.assertEqual(fixture[0]["status"], "approved")
            self.assertEqual(fixture[0]["decided_by"], CI_FIXTURE_REVIEWER)
            self.assertFalse(report["intermediate_decision"]["is_real_human_approval"])
            self.assertTrue(report["round_two"]["exact_approved_variant_found_in_generation_prompt"])

    def test_fixture_approval_is_confined_to_the_temporary_store(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "smoke.sqlite3"
            store = SentenceStore(db)
            raw = FakeModel()
            report = run_smoke_with_client(
                store, RecordingClient(raw), raw.model,
                "http://127.0.0.1:8080/v1/chat/completions"
            )
            approved = store.list_variants("approved")
            self.assertEqual(len(approved), 1)
            self.assertEqual(approved[0]["decided_by"], CI_FIXTURE_REVIEWER)
            self.assertIn("not human-reviewed", approved[0]["decision_note"])
            self.assertEqual(report["round_one"]["approved_memory_examples_used"], 0)
            self.assertTrue(report["round_one"]["model_candidates_remain_pending"] or report["round_one"]["model_candidate_count"] == 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
