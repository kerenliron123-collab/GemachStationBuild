import json
import tempfile
import unittest
from pathlib import Path

from run_two_round_smoke import (
    CI_FIXTURE_NOTE,
    CI_FIXTURE_REVIEWER,
    RecordingClient,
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
                    "text": "המשתמש סיפק את המשפט המקורי, והמערכת תציע לו כמה דרכי ניסוח בלי להוסיף מידע חדש.",
                    "style": "העתק מאושר",
                }],
                "cannot_rewrite": False,
            }, ensure_ascii=False)
        return json.dumps({"reviews": []}, ensure_ascii=False)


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
            self.assertIn("previous_human_approved_versions_of_this_exact_source", raw.prompts[1])
            self.assertIn("סבב 1", raw.prompts[1])
            self.assertTrue(report["round_two"]["exact_approved_variant_found_in_generation_prompt"])
            self.assertFalse(report["intermediate_decision"]["is_real_human_approval"])
            self.assertFalse(report["intermediate_decision"]["is_torah_content_approval"])
            self.assertEqual(report["round_two"]["approved_memory_examples_used"], 1)
            self.assertEqual(report["round_two"]["new_candidates_remain_pending"], 1)

    def test_exact_approved_memory_echo_is_a_successful_round_two_when_deduped(self):
        with tempfile.TemporaryDirectory() as temp:
            store = SentenceStore(Path(temp) / "duplicate-smoke.sqlite3")
            raw = DuplicateMemoryModel()
            client = RecordingClient(raw)
            report = run_smoke_with_client(
                store, client, raw.model, "http://127.0.0.1:8080/v1/chat/completions"
            )
            self.assertEqual(report["status"], "two_round_memory_flow_verified")
            self.assertEqual(report["round_one"]["anchor_gate"]["passed"], True)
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
        class MixedMemoryModel:
            model = "fake-mixed-memory-model"
            calls = 0

            def complete(self, system, user, temperature=0.2):
                if system != GENERATION_SYSTEM:
                    return json.dumps({"reviews": []}, ensure_ascii=False)
                self.calls += 1
                if self.calls == 1:
                    candidates = [{
                        "text": "המשתמש סיפק את המשפט המקורי, והמערכת תציע לו כמה דרכי ניסוח בלי להוסיף מידע חדש.",
                        "style": "העתק מקור",
                    }]
                else:
                    candidates = [
                        {
                            "text": "המשתמש סיפק את המשפט המקורי, והמערכת תציע לו כמה דרכי ניסוח בלי להוסיף מידע חדש.",
                            "style": "חזרה על זיכרון מאושר",
                        },
                        {
                            "text": "המשתמש מסר משפט מקורי והמערכת תציע ניסוח מסודר ללא מידע חדש.",
                            "style": "חלופה חדשה",
                        },
                    ]
                return json.dumps({"candidates": candidates, "cannot_rewrite": False}, ensure_ascii=False)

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


if __name__ == "__main__":
    unittest.main(verbosity=2)
