import unittest
from classify_sefaria_raw_hash_mismatches import classify_strings


class FingerprintClassificationTests(unittest.TestCase):
    def test_raw_exact_match(self):
        result = classify_strings("אב גד", "אב גד")
        self.assertEqual(result["classification"], "raw_exact_match")
        self.assertTrue(result["raw_equal"])

    def test_nfc_only_difference(self):
        expected = "e\\u0301"
        live = "é"
        result = classify_strings(expected, live)
        self.assertEqual(result["classification"], "unicode_nfc_only")
        self.assertFalse(result["raw_equal"])
        self.assertTrue(result["nfc_equal"])
        self.assertTrue(result["nfc_and_whitespace_normalised_equal"])

    def test_whitespace_difference_only(self):
        result = classify_strings("א  ב", "א\u00A0ב")
        self.assertEqual(result["classification"], "whitespace_only_after_nfc")
        self.assertFalse(result["raw_equal"])
        self.assertFalse(result["nfc_equal"])
        self.assertTrue(result["nfc_and_whitespace_normalised_equal"])
        self.assertEqual(result["expected_characters"], 4)
        self.assertEqual(result["live_characters"], 3)

    def test_content_difference_remains_pending(self):
        result = classify_strings("א ב", "א ג")
        self.assertEqual(result["classification"], "content_or_unsupported_difference")
        self.assertFalse(result["nfc_and_whitespace_normalised_equal"])


if __name__ == "__main__":
    unittest.main()
