import unittest
import xml.etree.ElementTree as ET
from compare_tanach_snapshot_to_candidates import normalize_consonantal_text, consonantal_letter_stream, xml_verse_text, candidate_main_reading, clean_sefaria_text, compare_candidate_to_live_sefaria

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

    def test_xml_extraction_selects_ketiv_and_qere_modes(self):
        verse = ET.fromstring(
            "<v><w>וַיֹּאמֶר</w><k>מזה</k><q>מה<x>q</x></q><q>זה</q><w>בידך</w></v>"
        )
        self.assertEqual(xml_verse_text(verse), "וַיֹּאמֶר מזה מה זה בידך")
        self.assertEqual(xml_verse_text(verse, "ketiv"), "וַיֹּאמֶר מזה בידך")
        self.assertEqual(xml_verse_text(verse, "qere"), "וַיֹּאמֶר מה זה בידך")

    def test_sefaria_api_html_is_stripped_before_text_comparison(self):
        self.assertEqual(clean_sefaria_text("<i>בְּרֵאשִׁית</i>&nbsp;בָּרָא"), "בְּרֵאשִׁית\u00a0בָּרָא")

    def test_live_sefaria_exact_book_stream_matches_identical_candidate(self):
        candidate = {
            "reference": "Genesis",
            "source_text_structure": [["בְּרֵאשִׁית בָּרָא", "אֵת הַשָּׁמַיִם"]],
        }
        live = [["בְּרֵאשִׁית בָּרָא", "אֵת הַשָּׁמַיִם"]]
        report = compare_candidate_to_live_sefaria(candidate, live)
        self.assertEqual(report["consonant_mismatched_verse_count"], 0)
        self.assertTrue(report["full_book_consonantal_stream_exact_match"])

    def test_live_sefaria_comparison_detects_consonantal_difference(self):
        candidate = {
            "reference": "Genesis",
            "source_text_structure": [["בְּרֵאשִׁית בָּרָא"]],
        }
        live = [["בְּרֵאשִׁית יָצַר"]]
        report = compare_candidate_to_live_sefaria(candidate, live)
        self.assertEqual(report["consonant_mismatched_verse_count"], 1)
        self.assertFalse(report["full_book_consonantal_stream_exact_match"])
    def test_bracketed_variant_removal_is_diagnostic_only(self):
        value = "עיקר [חלופה] סוף"
        self.assertEqual(candidate_main_reading(value), "עיקר  סוף")

    def test_letter_stream_ignores_word_and_verse_spacing(self):
        self.assertEqual(
            consonantal_letter_stream("הללויה שיר חדש"),
            consonantal_letter_stream("הללו יה שיר חדש"),
        )

    def test_final_letters_are_preserved(self):
        self.assertEqual(
            normalize_consonantal_text("מלך מלכים ירושלים"),
            "מלך מלכים ירושלים",
        )

if __name__ == "__main__":
    unittest.main(verbosity=2)
