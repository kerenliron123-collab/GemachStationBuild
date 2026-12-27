import unittest
from compare_tanach_snapshot_to_candidates import normalize_consonantal_text

class TanachSnapshotComparisonTests(unittest.TestCase):
    def test_vowels_cantillation_and_punctuation_are_ignored_for_body_comparison(self):
        self.assertEqual(
            normalize_consonantal_text("בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים׃"),
            "בראשית ברא אלהים",
        )

    def test_maqqef_and_paseq_are_not_treated_as_words(self):
        self.assertEqual(
            normalize_consonantal_text("עַל־פְּנֵ֣י אֱלֹהִ֔ים ׀"),
            "על פני אלהים",
        )

    def test_combining_grapheme_joiner_does_not_split_a_word(self):
        self.assertEqual(
            normalize_consonantal_text("וֽ͏ַיְהִ֗י"),
            "ויהי",
        )

    def test_final_letters_are_preserved(self):
        self.assertEqual(
            normalize_consonantal_text("מלך מלכים ירושלים"),
            "מלך מלכים ירושלים",
        )

if __name__ == "__main__":
    unittest.main(verbosity=2)
