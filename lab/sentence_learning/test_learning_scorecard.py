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


def complete_pair(source, baseline_id, memory_id, reviewers=("reviewer-a", "reviewer-b"),
                  baseline_scores=(3, 3, 3), memory_scores=(4, 4, 4)):
    rows = []
    for reviewer in reviewers:
        rows.append(make_row(
            source, "baseline",
            clarity=baseline_scores[1], faithfulness=baseline_scores[0],
            terminology=baseline_scores[2], approved=False, edits=2,
            blind_id=baseline_id, reviewer_id=reviewer,
        ))
        rows.append(make_row(
            source, "memory",
            clarity=memory_scores[1], faithfulness=memory_scores[0],
            terminology=memory_scores[2], approved=True, edits=0,
            blind_id=memory_id, reviewer_id=reviewer,
        ))
    return rows


class LearningScorecardTests(unittest.TestCase):
    def test_paired_scorecard_detects_consistent_memory_gain(self):
        rows = []
        for i in range(24):
            rows.extend(complete_pair(f"S{i}", f"{i}A", f"{i}B"))
        report = build_report(rows, min_paired_sources=20, bootstrap_samples=500)
        self.assertEqual(report["paired_source_count"], 24)
        self.assertEqual(report["evidence_status"], "positive_quality_signal")
        self.assertEqual(
            report["paired_comparison"]["quality_score"]["memory_minus_baseline"], 1.0
        )

    def test_small_sample_is_not_called_a_positive_proof(self):
        rows = []
        for i in range(2):
            rows.extend(complete_pair(
                f"S{i}", f"{i}A", f"{i}B",
                baseline_scores=(3, 3, 3), memory_scores=(3, 5, 3)
            ))
        report = build_report(rows, min_paired_sources=20, bootstrap_samples=300)
        self.assertEqual(report["evidence_status"], "insufficient_paired_sources")

    def test_requires_both_arms(self):
        rows = [
            make_row("S1", "baseline", blind_id="S1A", reviewer_id=reviewer)
            for reviewer in ("reviewer-a", "reviewer-b")
        ]
        with self.assertRaisesRegex(ValueError, "missing a baseline or memory partner"):
            build_report(rows)

    def test_model_must_be_held_constant(self):
        rows = complete_pair("S1", "S1A", "S1B")
        rows[1]["generator_model"] = "different-model"
        with self.assertRaisesRegex(ValueError, "generator_model changed"):
            build_report(rows)

    def test_prompt_version_must_be_held_constant(self):
        rows = complete_pair("S1", "S1A", "S1B")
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
        rows = complete_pair("S1", "S1A", "S1B")
        rows.append(dict(rows[0]))
        with self.assertRaisesRegex(ValueError, "rated blind_id .* more than once"):
            build_report(rows)

    def test_rejects_unpaired_source_even_when_other_sources_are_paired(self):
        rows = complete_pair("S1", "S1A", "S1B")
        for reviewer in ("reviewer-a", "reviewer-b"):
            rows.append(make_row("S2", "baseline", blind_id="S2A", reviewer_id=reviewer))
        with self.assertRaisesRegex(ValueError, "Source 'S2'.*missing"):
            build_report(rows)

    def test_rejects_multiple_candidates_for_one_source_arm(self):
        rows = complete_pair("S1", "S1A", "S1B")
        for reviewer in ("reviewer-a", "reviewer-b"):
            rows.append(make_row("S1", "baseline", blind_id="S1A2", reviewer_id=reviewer))
            rows.append(make_row("S1", "memory", blind_id="S1B2", reviewer_id=reviewer))
        with self.assertRaisesRegex(ValueError, "distinct blind candidates"):
            build_report(rows)

    def test_rejects_incomplete_reviewer_coverage(self):
        rows = complete_pair("S1", "S1A", "S1B")
        rows = [row for row in rows if not (
            row["reviewer_id"] == "reviewer-b" and row["blind_id"] == "S1B"
        )]
        with self.assertRaisesRegex(ValueError, "did not complete the same full blind packet"):
            build_report(rows)

    def test_rejects_blind_id_reused_for_different_source_or_arm(self):
        rows = complete_pair("S1", "SHARED", "S1B")
        rows.extend(complete_pair("S2", "SHARED", "S2B"))
        with self.assertRaisesRegex(ValueError, "maps to multiple sources or arms"):
            build_report(rows)

    def test_requires_two_distinct_reviewers(self):
        rows = complete_pair("S1", "S1A", "S1B", reviewers=("reviewer-a",))
        with self.assertRaisesRegex(ValueError, "At least two distinct reviewers"):
            build_report(rows)

    def test_complete_packet_helper_accepts_multiple_complete_reviewers(self):
        rows = complete_pair("S1", "S1A", "S1B")
        validate_complete_blind_packet(rows)


if __name__ == "__main__":
    unittest.main(verbosity=2)
