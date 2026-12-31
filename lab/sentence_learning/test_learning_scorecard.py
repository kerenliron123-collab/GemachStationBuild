import unittest

from learning_scorecard import (
    build_report,
    validate_complete_blind_packet,
    validate_record,
)


def make_row(source, arm, clarity=3, faithfulness=3, terminology=3,
             approved=True, edits=1, blind_id="B1", reviewer_id="reviewer-a"):
    return {
        "experiment_id": "pilot-1",
        "source_id": source,
        "blind_id": blind_id,
        "arm": arm,
        "reviewer_id": reviewer_id,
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
            make_row("S1", "baseline", blind_id="S1A"),
            make_row("S1", "memory", clarity=5, blind_id="S1B"),
            make_row("S2", "baseline", blind_id="S2A"),
            make_row("S2", "memory", clarity=5, blind_id="S2B"),
        ]
        report = build_report(rows, min_paired_sources=20, bootstrap_samples=300)
        self.assertEqual(report["evidence_status"], "insufficient_paired_sources")

    def test_requires_both_arms(self):
        with self.assertRaisesRegex(ValueError, "missing a baseline or memory partner"):
            build_report([make_row("S1", "baseline", blind_id="S1A")])

    def test_model_must_be_held_constant(self):
        rows = [make_row("S1", "baseline", blind_id="S1A"),
                make_row("S1", "memory", blind_id="S1B")]
        rows[1]["generator_model"] = "different-model"
        with self.assertRaisesRegex(ValueError, "generator_model changed"):
            build_report(rows)

    def test_prompt_version_must_be_held_constant(self):
        rows = [make_row("S1", "baseline", blind_id="S1A"),
                make_row("S1", "memory", blind_id="S1B")]
        rows[1]["prompt_version"] = "different-prompt"
        with self.assertRaisesRegex(ValueError, "prompt_version changed"):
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

    def test_rejects_duplicate_rating_by_same_reviewer(self):
        rows = [
            make_row("S1", "baseline", blind_id="S1A"),
            make_row("S1", "memory", blind_id="S1B"),
            make_row("S1", "baseline", blind_id="S1A"),
        ]
        with self.assertRaisesRegex(ValueError, "rated blind_id .* more than once"):
            build_report(rows)

    def test_rejects_unpaired_source_even_when_other_sources_are_paired(self):
        rows = [
            make_row("S1", "baseline", blind_id="S1A"),
            make_row("S1", "memory", blind_id="S1B"),
            make_row("S2", "baseline", blind_id="S2A"),
        ]
        with self.assertRaisesRegex(ValueError, "Source 'S2'.*missing"):
            build_report(rows)

    def test_rejects_multiple_candidates_for_one_source_arm(self):
        rows = [
            make_row("S1", "baseline", blind_id="S1A"),
            make_row("S1", "baseline", blind_id="S1A2"),
            make_row("S1", "memory", blind_id="S1B"),
        ]
        with self.assertRaisesRegex(ValueError, "distinct blind candidates"):
            build_report(rows)

    def test_rejects_incomplete_reviewer_coverage(self):
        rows = [
            make_row("S1", "baseline", blind_id="S1A"),
            make_row("S1", "memory", blind_id="S1B"),
            make_row("S1", "baseline", blind_id="S1A", reviewer_id="reviewer-b"),
        ]
        with self.assertRaisesRegex(ValueError, "did not complete the same full blind packet"):
            build_report(rows)

    def test_rejects_blind_id_reused_for_different_source_or_arm(self):
        rows = [
            make_row("S1", "baseline", blind_id="SHARED"),
            make_row("S1", "memory", blind_id="S1B"),
            make_row("S2", "baseline", blind_id="SHARED"),
            make_row("S2", "memory", blind_id="S2B"),
        ]
        with self.assertRaisesRegex(ValueError, "maps to multiple sources or arms"):
            build_report(rows)

    def test_complete_packet_helper_accepts_multiple_complete_reviewers(self):
        rows = []
        for reviewer in ("reviewer-a", "reviewer-b"):
            rows.extend([
                make_row("S1", "baseline", blind_id="S1A", reviewer_id=reviewer),
                make_row("S1", "memory", blind_id="S1B", reviewer_id=reviewer),
            ])
        validate_complete_blind_packet(rows)


if __name__ == "__main__":
    unittest.main(verbosity=2)
