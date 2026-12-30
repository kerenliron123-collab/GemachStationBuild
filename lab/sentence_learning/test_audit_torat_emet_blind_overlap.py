import io
import tempfile
import unittest
import zipfile
from pathlib import Path
from audit_torat_emet_blind_overlap import MIN_SHARED, longest_shared_span, nested_zip, normalize_text, rolling_hashes

class ToratEmetBlindOverlapTests(unittest.TestCase):
    def test_nested_zip_supports_both_artifact_packaging_modes(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "artifact.zip"
            nested_buffer = io.BytesIO()
            with zipfile.ZipFile(nested_buffer, "w") as inner:
                inner.writestr("manifest.json", '{"ok": true}')
            with zipfile.ZipFile(path, "w") as outer:
                outer.writestr("inner.zip", nested_buffer.getvalue())
            with nested_zip(path) as opened:
                self.assertIn("manifest.json", opened.namelist())

            direct_path = Path(tmp) / "direct.zip"
            with zipfile.ZipFile(direct_path, "w") as direct:
                direct.writestr("manifest.json", '{"ok": true}')
            with nested_zip(direct_path) as opened:
                self.assertIn("manifest.json", opened.namelist())

    def test_normalize_removes_diacritics_markup_and_punctuation(self):
        self.assertEqual(normalize_text('<small>(דברים יא יט)</small> בְּרֵאשִׁ֖ית, בָּרָ֣א!'), "דבריםיאיטבראשיתברא")
    def test_rolling_hashes_include_each_24_character_window(self):
        text = "אבגדהוזחטיכלמנסעפצקרשת0123456789"
        hashes = list(rolling_hashes(text))
        self.assertEqual(len(hashes), len(text) - MIN_SHARED + 1)
        self.assertEqual(hashes[0][1], 0)
        self.assertEqual(hashes[-1][1], len(text) - MIN_SHARED)
    def test_longest_shared_span_extends_left_and_right(self):
        candidate = "אבגדהוזחטיכלמנסעפצקרשתאבגדהוזחטיכלמנ"
        corpus = "XXאבגדהוזחטיכלמנסעפצקרשתאבגדהוזחטיכלמנYY"
        self.assertEqual(longest_shared_span(candidate, 0, corpus, 2), len(candidate))

if __name__ == "__main__":
    unittest.main(verbosity=2)
