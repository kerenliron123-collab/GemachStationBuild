import unittest
import xml.etree.ElementTree as ET
from compare_tanach_snapshot_to_candidates import normalize_consonantal_text, consonantal_letter_stream, xml_verse_text, candidate_main_reading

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
