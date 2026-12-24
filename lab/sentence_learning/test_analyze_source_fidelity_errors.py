import unittest

from analyze_source_fidelity_errors import (
    build_diagnostic_report,
    compare_text,
)


class SourceFidelityDiagnosticsTests(unittest.TestCase):
    def test_exact_copy(self):
        result = compare_text("טקסט מקור", "טקסט מקור")
        self.assertEqual(result["category"], "exact_copy")
        self.assertTrue(result["exact_match"])

    def test_spacing_and_punctuation_only(self):
        result = compare_text("אם לא שאל מטר", "אם לא שאל מטר,")
        self.assertEqual(result["category"], "spacing_or_punctuation_only")
        self.assertFalse(result["exact_match"])
        self.assertTrue(result["same_after_removing_spacing_and_punctuation"])

    def test_marks_only(self):
        result = compare_text("בְּרֵאשִׁית", "בראשית")
        self.assertEqual(result["category"], "marks_only")
        self.assertTrue(result["source_marks_missing_from_output"])

    def test_lexical_substitution(self):
        result = compare_text("אסור למוכר למכור", "אין למכר")
        self.assertEqual(result["category"], "lexical_or_spelling_changes")
        self.assertTrue(result["word_changes"])

    def test_short_source_excerpt_is_detected(self):
        result = compare_text(
            "ואלו הן החדשות כל זמן שהבריות רגילים לחבוט רבי אחא אמר עד שלשים יום",
            "עד שלושים יום",
        )
        self.assertEqual(result["category"], "excerpt_or_truncation")

    def test_truncated_prefix(self):
        result = compare_text(
            "אנסו המלך למוסר זה עד שיראה לו ממון חבירו שהוא בורח מלפניו "
            "והראה לו מפני האונס הזר פטור שאם לא יראה לו יכהו או ימיתהו",
            "אנסו המלך למוסר זה עד שיראה לו ממון חבירו שהוא בורח מלפניו "
            "והראה לו מפני האונס ה",
        )
        self.assertEqual(result["category"], "excerpt_or_truncation")

    def test_multi_source_bundle_reports_paired_exact_results(self):
        source = "מילה מקורית"
        bundle = {
            "status": "multi_source_memory_comparison_completed",
            "study_id": "test-study",
            "generator_model": "dicta-test",
            "prompt_version": "test-v1",
            "reports": [{
                "approval_id": "approval-1",
                "source": {"work": "Test", "reference": "Test 1:1", "text": source},
                "baseline": {
                    "source_fingerprint": "same",
                    "model_generated_candidates": [{"text": "מילה מקורית"}],
                },
                "memory": {
                    "source_fingerprint": "same",
                    "model_generated_candidates": [{"text": "מילה אחרת"}],
                },
            }],
        }
        report = build_diagnostic_report(bundle)
        self.assertEqual(report["source_count"], 1)
        self.assertEqual(report["baseline_exact_count"], 1)
        self.assertEqual(report["memory_exact_count"], 0)
        self.assertEqual(report["paired_outcomes"]["baseline_only_exact"], 1)

    def test_rejects_mismatched_source_fingerprints(self):
        bundle = {
            "status": "multi_source_memory_comparison_completed",
            "reports": [{
                "source": {"text": "מקור"},
                "baseline": {"source_fingerprint": "a"},
                "memory": {"source_fingerprint": "b"},
            }],
        }
        with self.assertRaisesRegex(ValueError, "source fingerprint"):
            build_diagnostic_report(bundle)


if __name__ == "__main__":
    unittest.main(verbosity=2)
