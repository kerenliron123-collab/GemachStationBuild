import json
import tempfile
import unittest
from pathlib import Path

from sentence_lab import GENERATION_SYSTEM
from run_approved_memory_experiment import (
    load_approval_from_object,
    load_approval_records,
    run_experiment,
)
from run_repeated_approved_memory_experiment import run_repeated_experiment


SOURCE = (
    "מאימתי קורין את שמע בערבין. משעה שהכהנים נכנסים לאכול בתרומתן "
    "עד סוף האשמורה הראשונה דברי רבי אליעזר."
)


def approval_record():
    return {
        "approval_id": "test-approval",
        "status": "approved",
        "approval_type": "exact_source_preservation",
        "domain": "gemara_bavli",
        "work": "ברכות",
        "reference": "ברכות ב ע״א, משנה",
        "source_text": SOURCE,
        "approved_text": SOURCE,
        "required_terms": [
            "מאימתי קורין את שמע בערבין",
            "משעה שהכהנים נכנסים לאכול בתרומתן",
            "עד סוף האשמורה הראשונה",
            "דברי רבי אליעזר",
        ],
        "approved_by": "test-human",
        "approved_at": "2026-12-23",
        "decision_note": "Test only.",
    }


class FakeDictaClient:
    model = "fake-dicta-model"

    def __init__(self, endpoint="http://127.0.0.1:8080/v1/chat/completions", model=None):
        self.model = model or self.model

    def complete(self, system, user, temperature=0.2):
        if system == GENERATION_SYSTEM:
            prompt = json.loads(user)
            memory = prompt.get(
                "previous_human_approved_versions_of_this_exact_source", []
            )
            if memory:
                # Simulate the model returning the already-approved exact source.
                return json.dumps({
                    "candidates": [{"text": SOURCE, "style": "שימור מדויק"}],
                    "cannot_rewrite": False,
                }, ensure_ascii=False)
            return json.dumps({
                "candidates": [],
                "cannot_rewrite": True,
                "note": "Baseline test fixture: no candidate.",
            }, ensure_ascii=False)
        return json.dumps({
            "reviews": [
                {
                    "index": 0, "meaning_preserved": True,
                    "adds_information": False, "omits_information": False,
                    "changes_key_terms": False, "risk": "low", "notes": "test only"
                },
                {
                    "index": 1, "meaning_preserved": True,
                    "adds_information": False, "omits_information": False,
                    "changes_key_terms": False, "risk": "low", "notes": "test only"
                },
            ]
        }, ensure_ascii=False)


class ApprovedMemoryExperimentTests(unittest.TestCase):
    def test_approval_loader_accepts_pretty_json_and_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "approvals.jsonl"
            row = approval_record()
            path.write_text(json.dumps(row, ensure_ascii=False, indent=2), encoding="utf-8")
            self.assertEqual(load_approval_records(path), [row])

            second = dict(row, approval_id="second-test-approval")
            path.write_text(
                json.dumps(row, ensure_ascii=False) + "\n"
                + json.dumps(second, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            self.assertEqual(
                [item["approval_id"] for item in load_approval_records(path)],
                ["test-approval", "second-test-approval"],
            )

    def test_only_exact_approved_source_can_seed_memory(self):
        approval = load_approval_from_object(approval_record())
        self.assertEqual(approval["approved_text"], approval["source_text"])
        bad = approval_record()
        bad["approved_text"] = "נוסח אחר"
        with self.assertRaises(ValueError):
            load_approval_from_object(bad)

    def test_exact_copy_approval_does_not_require_manually_selected_anchor_phrases(self):
        row = approval_record()
        row["required_terms"] = []
        approval = load_approval_from_object(row)
        self.assertEqual(approval["required_terms"], [])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = run_experiment(
                approval,
                root / "baseline.sqlite3",
                root / "memory.sqlite3",
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-dicta-model",
                client_factory=FakeDictaClient,
            )
        self.assertEqual(report["status"], "approved_memory_comparison_completed")
        self.assertTrue(report["controls"]["memory_injection_verified"])
        self.assertEqual(report["baseline"]["approved_memory_examples_in_prompt"], 0)
        self.assertEqual(report["memory"]["approved_memory_examples_in_prompt"], 1)

    def test_repeated_experiment_counts_exact_source_reproduction_by_arm(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = run_repeated_experiment(
                approval_record(),
                Path(tmp),
                repeats=3,
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-dicta-model",
                client_factory=FakeDictaClient,
            )
        self.assertEqual(report["status"], "repeated_approved_memory_comparison_completed")
        self.assertEqual(report["repeats"], 3)
        self.assertTrue(report["controls"]["same_source_in_every_pair"])
        self.assertTrue(report["controls"]["memory_condition_verified_in_every_pair"])
        self.assertEqual(report["summary"]["pairs_with_exact_source_in_baseline"], 0)
        self.assertEqual(report["summary"]["pairs_with_exact_source_in_memory"], 3)
        self.assertEqual(report["summary"]["memory_only_exact_pairs"], 3)
        self.assertEqual(report["summary"]["baseline_only_exact_pairs"], 0)
        self.assertFalse(report["quality_evidence"]["blind_human_ratings_collected"])
        self.assertFalse(report["quality_evidence"]["model_weights_changed"])

    def test_real_arm_logic_keeps_source_same_and_injects_memory_only_in_second_arm(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = run_experiment(
                approval_record(),
                root / "baseline.sqlite3",
                root / "memory.sqlite3",
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-dicta-model",
                client_factory=FakeDictaClient,
            )
        self.assertEqual(report["status"], "approved_memory_comparison_completed")
        self.assertTrue(report["controls"]["same_source_fingerprint"])
        self.assertTrue(report["controls"]["memory_injection_verified"])
        self.assertEqual(report["baseline"]["approved_memory_examples_in_prompt"], 0)
        self.assertEqual(report["memory"]["approved_memory_examples_in_prompt"], 1)
        self.assertTrue(report["baseline"]["all_generated_candidates_pending"])
        self.assertTrue(report["memory"]["all_generated_candidates_pending"])
        self.assertEqual(report["baseline"]["model_generated_candidate_count"], 0)
        self.assertEqual(report["baseline"]["model_generated_candidates"], [])
        self.assertEqual(report["memory"]["model_generated_candidate_count"], 1)
        self.assertEqual(
            report["memory"]["model_generated_candidates"][0]["text"], SOURCE
        )
        self.assertEqual(report["baseline"]["persisted_candidate_count"], 0)
        # The exact candidate is visible in the raw response but deduplicated
        # against the human-approved source copy before pending rows are stored.
        self.assertEqual(report["memory"]["persisted_candidate_count"], 0)
        self.assertEqual(report["memory"]["candidate_count"], 0)
        self.assertEqual(report["evidence"]["output_quality_improvement"], "not_evaluated")
        self.assertFalse(report["evidence"]["model_weights_changed"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
