import hashlib
import tempfile
import unittest
from pathlib import Path
from pypdf import PdfWriter
from scan_text_layer_diagnostics import classify_text_layer, inspect_pdf, hebrew_character_count


class ScanTextLayerTests(unittest.TestCase):
    def test_hebrew_characters_counted(self):
        self.assertEqual(hebrew_character_count("בראשית abc 123"), 6)

    def test_image_only_pdf_classified_as_image_only(self):
        writer = PdfWriter()
        writer.add_blank_page(width=300, height=400)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "image-only.pdf"
            with path.open("wb") as handle:
                writer.write(handle)
            result = inspect_pdf({
                "candidate_id": "image-only",
                "title": "Image-only test",
                "domain": "gemara_bavli",
                "path": str(path),
            })
        self.assertEqual(result["text_layer_status"], "image_only_no_embedded_text")
        self.assertFalse(result["usable_as_training_text"])
        self.assertFalse(result["ocr_performed"])

    def test_non_hebrew_embedded_layer_not_accepted(self):
        result = classify_text_layer(["* ^ • < > 123", "\n"])
        self.assertEqual(result["text_layer_status"], "embedded_text_has_no_hebrew_characters")
        self.assertFalse(result["usable_as_training_text"])

    def test_hebrew_layer_still_requires_source_comparison(self):
        result = classify_text_layer(["בראשית ברא אלהים"])
        self.assertEqual(result["text_layer_status"], "embedded_hebrew_text_present_pending_source_comparison")
        self.assertFalse(result["usable_as_training_text"])

if __name__ == "__main__":
    unittest.main()
