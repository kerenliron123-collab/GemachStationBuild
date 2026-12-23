import json
import tempfile
import unittest
from pathlib import Path

from sentence_lab import GENERATION_SYSTEM
from run_multi_source_memory_experiment import (
    run_multi_source_experiment,
    select_approved_records,
)


def approval(approval_id, source_text, domain, work, reference):
    return {
        "approval_id": approval_id,
        "status": "approved",
        "approval_type": "exact_source_preservation",
        "domain": domain,
        "work": work,
        "reference": reference,
        "source_text": source_text,
        "approved_text": source_text,
        "required_terms": [],
        "approved_by": "test-human",
        "approved_at": "2026-12-23",
        "decision_note": "Test fixture only.",
    }


class MultiSourceFakeClient:
    model = "fake-multi-source-model"

    def __init__(self, endpoint=None, model=None):
        self.model = model or self.model

    def complete(self, system, user, temperature=0.2):
        if system == GENERATION_SYSTEM:
            prompt = json.loads(user)
            source = prompt["source_text_to_rewrite"]
            memory = prompt.get("previous_human_approved_versions_of_this_exact_source", [])
            if memory:
                candidate = source
                style = "exact-source-memory-copy"
            else:
                candidate = source + " נוסח בסיס לניסוי"
                style = "baseline-test-candidate"
            return json.dumps({
                "candidates": [{"text": candidate, "style": style}],
                "cannot_rewrite": False,
            }, ensure_ascii=False)
        return json.dumps({
            "reviews": [{
                "index": 0, "meaning_preserved": False,
                "adds_information": True, "omits_information": False,
                "changes_key_terms": False, "risk": "uncertain", "notes": "test only"
            }]
        }, ensure_ascii=False)


class MultiSourceMemoryTests(unittest.TestCase):
    def rows(self):
        return [
            approval("approval-a", "מקור ראשון לצורך ניסוי רב מקורי.", "tanakh", "בראשית", "א׳:א׳"),
            approval("approval-b", "מקור שני לצורך ניסוי רב מקורי.", "gemara_bavli", "ברכות", "ב׳ ע״א"),
        ]

    def test_selects_only_explicitly_approved_exact_source_records(self):
        rows = self.rows() + [{
            **self.rows()[0],
            "approval_id": "pending-candidate",
            "status": "pending_human_review",
        }]
        selected = select_approved_records(rows)
        self.assertEqual([row["approval_id"] for row in selected], ["approval-a", "approval-b"])

    def test_requested_unapproved_record_is_rejected(self):
        pending = self.rows()[0]
        pending["status"] = "pending_human_review"
        with self.assertRaises(ValueError):
            select_approved_records([pending], ["approval-a"])

    def test_multi_source_run_keeps_each_source_in_separate_baseline_and_memory_arms(self):
        approvals = select_approved_records(self.rows())
        with tempfile.TemporaryDirectory() as tmp:
            report = run_multi_source_experiment(
                approvals,
                Path(tmp),
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-multi-source-model",
                client_factory=MultiSourceFakeClient,
            )
        self.assertEqual(report["status"], "multi_source_memory_comparison_completed")
        self.assertEqual(report["source_count"], 2)
        self.assertTrue(report["controls"]["same_model_prompt_and_temperature_across_sources"])
        self.assertTrue(report["controls"]["each_source_has_separate_baseline_and_memory_databases"])
        self.assertTrue(report["all_new_candidates_pending"])
        self.assertFalse(report["human_blind_ratings_collected"])
        self.assertFalse(report["model_weights_changed"])
        self.assertEqual(
            {item["source"]["text"] for item in report["reports"]},
            {"מקור ראשון לצורך ניסוי רב מקורי.", "מקור שני לצורך ניסוי רב מקורי."},
        )
        self.assertEqual(
            {item["baseline"]["approved_memory_examples_in_prompt"] for item in report["reports"]},
            {0},
        )
        self.assertEqual(
            {item["memory"]["approved_memory_examples_in_prompt"] for item in report["reports"]},
            {1},
        )

    def test_duplicate_source_approvals_are_rejected(self):
        first = self.rows()[0]
        duplicate = dict(first, approval_id="approval-a-duplicate")
        with self.assertRaisesRegex(ValueError, "same source"):
            select_approved_records([first, duplicate])


if __name__ == "__main__":
    unittest.main(verbosity=2)
