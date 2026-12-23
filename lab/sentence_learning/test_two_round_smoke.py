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
