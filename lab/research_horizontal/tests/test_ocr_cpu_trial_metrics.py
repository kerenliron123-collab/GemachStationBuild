"""Unit tests for the Hebrew OCR metric profile."""
from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS_DIR))

import ocr_cpu_trial as ocr  # noqa: E402


class HebrewNormalizationTests(unittest.TestCase):
    def test_marks_and_punctuation_are_removed(self):
        self.assertEqual(ocr.normalize_letters("אָב, ג׳!"), "אבג")

    def test_final_letters_remain_distinct(self):
        self.assertNotEqual(ocr.normalize_letters("מלך"), ocr.normalize_letters("מלכ"))

    def test_word_normalization_uses_hebrew_letter_runs(self):
        self.assertEqual(ocr.normalize_words("אָב, ג׳!  ד"), ["אב", "ג", "ד"])

    def test_maqaf_splits_word_tokens(self):
        self.assertEqual(ocr.normalize_words("בית־הכנסת"), ["בית", "הכנסת"])

    def test_exact_match_scores_zero(self):
        result = ocr.metric("אָב ג", "אב, ג!")
        self.assertEqual(result["cer_letters"], 0.0)
        self.assertEqual(result["wer"], 0.0)

    def test_single_letter_substitution(self):
        result = ocr.metric("אבג", "אבד")
        self.assertAlmostEqual(result["cer_letters"], 1 / 3)
        self.assertAlmostEqual(result["wer"], 1.0)

    def test_insertions_and_deletions(self):
        self.assertEqual(ocr.edit_distance("אבג", "אב"), 1)
        self.assertEqual(ocr.edit_distance("אב", "אבג"), 1)

    def test_empty_reference_is_non_crashing(self):
        result = ocr.metric("", "אב")
        self.assertEqual(result["cer_letters"], 2.0)
        self.assertEqual(result["wer"], 1.0)

    def test_reference_hash_helper_is_content_based(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "reference.txt"
            payload = "אבג".encode("utf-8")
            path.write_bytes(payload)
            self.assertEqual(ocr.sha256_file(path), hashlib.sha256(payload).hexdigest())


if __name__ == "__main__":
    unittest.main()
