import unittest

from learning_scorecard import build_report, validate_record


def make_row(source, arm, clarity=3, faithfulness=3, terminology=3,
             approved=True, edits=1, blind_id="B1"):
    return {
        "experiment_id": "pilot-1",
        "source_id": source,
        "blind_id": blind_id,
        "arm": arm,
        "reviewer_id": "reviewer-a",
        "generator_model": "dicta-local",
        "prompt_version": "sentence-lab-v1",
        "faithfulness": faithfulness,
        "clarity": clarity,
        "terminology": terminology,
        "approved": approved,
        "edits_required": edits,
    }


class LearningScorecardTests(unittest.TestCase):
    def test_paired_scorecard_detects_consistent_memory_gain(self):
        rows = []
        for i in range(24):
            rows.append(make_row(f"S{i}", "baseline", 3, 3, 3, False, 2, f"{i}A"))
            rows.append(make_row(f"S{i}", "memory", 4, 4, 4, True, 0, f"{i}B"))
        report = build_report(rows, min_paired_sources=20, bootstrap_samples=500)
        self.assertEqual(report["paired_source_count"], 24)
        self.assertEqual(report["evidence_status"], "positive_quality_signal")
        self.assertEqual(
            report["paired_comparison"]["quality_score"]["memory_minus_baseline"], 1.0
        )

    def test_small_sample_is_not_called_a_positive_proof(self):
        rows = [
            make_row("S1", "baseline"),
            make_row("S1", "memory", clarity=5),
            make_row("S2", "baseline"),
            make_row("S2", "memory", clarity=5),
        ]
        report = build_report(rows, min_paired_sources=20, bootstrap_samples=300)
        self.assertEqual(report["evidence_status"], "insufficient_paired_sources")

    def test_requires_both_arms(self):
        with self.assertRaises(ValueError):
            build_report([make_row("S1", "baseline")])

    def test_model_must_be_held_constant(self):
        rows = [make_row("S1", "baseline"), make_row("S1", "memory")]
        rows[1]["generator_model"] = "different-model"
        with self.assertRaises(ValueError):
            build_report(rows)

    def test_prompt_version_must_be_held_constant(self):
        rows = [make_row("S1", "baseline"), make_row("S1", "memory")]
        rows[1]["prompt_version"] = "different-prompt"
        with self.assertRaises(ValueError):
            build_report(rows)

    def test_rejects_invalid_rating(self):
        row = make_row("S1", "baseline")
        row["faithfulness"] = 6
        with self.assertRaises(ValueError):
            validate_record(row, 1)

    def test_rejects_boolean_as_numeric_rating(self):
        row = make_row("S1", "baseline")
        row["clarity"] = True
        with self.assertRaises(ValueError):
            validate_record(row, 1)

    def test_rejects_missing_blind_id(self):
        row = make_row("S1", "baseline")
        del row["blind_id"]
        with self.assertRaises(ValueError):
            validate_record(row, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
