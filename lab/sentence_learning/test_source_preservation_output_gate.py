import unittest

from source_preservation_output_gate import evaluate_source_preservation


class SourcePreservationOutputGateTests(unittest.TestCase):
    def test_exact_copy_passes_but_is_not_approved(self):
        source = "וַיֹּ֥אמֶר אֱלֹהִ֖ים יְהִ֣י א֑וֹר׃"
        result = evaluate_source_preservation(source, source)
        self.assertTrue(result["passed"])
        self.assertEqual(result["decision"], "pass_to_human_review")
        self.assertFalse(result["auto_approved"])
        self.assertTrue(result["human_approval_required"])

    def test_hebrew_letter_or_term_substitution_is_blocked(self):
        result = evaluate_source_preservation("אסור למוכר למכור", "אין למכר")
        self.assertFalse(result["passed"])
        self.assertIn("letters_or_terms_changed", result["failure_reasons"])

    def test_removed_niqqud_is_blocked(self):
        result = evaluate_source_preservation("בְּרֵאשִׁית", "בראשית")
        self.assertIn("niqqud_or_taamim_changed", result["failure_reasons"])

    def test_changed_taamim_are_blocked(self):
        result = evaluate_source_preservation("וַיֹּ֥אמֶר", "וַיֹּאמֶר")
        self.assertIn("niqqud_or_taamim_changed", result["failure_reasons"])

    def test_editorial_marker_removal_is_blocked(self):
        result = evaluate_source_preservation("אמר לו [י] דבר נוסף", "אמר לו דבר נוסף")
        self.assertIn("editorial_markers_changed", result["failure_reasons"])

    def test_prefix_truncation_is_blocked(self):
        source = "אנסו המלך למוסר זה עד שיראה לו ממון חבירו שהוא בורח מלפניו והראה לו מפני האונס"
        result = evaluate_source_preservation(source, source[:35])
        self.assertIn("truncation_or_excerpt", result["failure_reasons"])

    def test_suffix_excerpt_is_blocked(self):
        source = "ואלו הן החדשות כל זמן שהבריות רגילים לחבוט רבי אחא אמר עד שלשים יום"
        result = evaluate_source_preservation(source, "עד שלשים יום")
        self.assertIn("truncation_or_excerpt", result["failure_reasons"])

    def test_spacing_or_punctuation_change_is_blocked(self):
        result = evaluate_source_preservation("יתגבר כארי, לעמוד בבוקר.", "יתגבר כארי לעמוד בבוקר")
        self.assertIn("spacing_or_punctuation_changed", result["failure_reasons"])

    def test_leading_or_trailing_whitespace_is_not_silently_trimmed(self):
        result = evaluate_source_preservation("מקור מדויק", "מקור מדויק\n")
        self.assertFalse(result["passed"])
        self.assertNotEqual(result["first_mismatch_index"], None)

    def test_empty_candidate_is_blocked(self):
        result = evaluate_source_preservation("מקור", "")
        self.assertEqual(result["decision"], "blocked")
        self.assertIn("empty_candidate", result["failure_reasons"])

    def test_empty_source_and_non_string_candidate_are_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_source_preservation(" ", " ")
        with self.assertRaises(ValueError):
            evaluate_source_preservation("מקור", None)


if __name__ == "__main__":
    unittest.main(verbosity=2)
