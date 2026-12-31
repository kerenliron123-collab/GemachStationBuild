import importlib.util
import re
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("probe_sefaria_tosafot_vilna.py")
spec = importlib.util.spec_from_file_location("probe", SCRIPT)
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


class ProbeHelpersTests(unittest.TestCase):
    def test_metadata_fields_keep_version_and_license(self):
        payload = {
            "ref": "Tosafot on Pesachim 49a:6",
            "versionTitle": "Vilna Edition",
            "versionSource": "https://www.nli.org.il/",
            "license": "Public Domain",
            "he": ["ושורפו לפני הבירה"],
        }
        fields = probe.metadata_fields(payload)
        self.assertEqual(fields["versionTitle"], "Vilna Edition")
        self.assertEqual(fields["license"], "Public Domain")
        self.assertNotIn("he", fields)

    def test_walk_strings_traverses_nested_text_without_mutating(self):
        value = {"he": [["ושורפו לפני הבירה"]], "metadata": {"source": "NLI"}}
        self.assertIn("ושורפו לפני הבירה", list(probe.walk_strings(value)))

    def test_candidate_anchor_is_specific_phrase(self):
        self.assertTrue(re.search(probe.TARGET_REF, "דיבור המתחיל ושורפו לפני הבירה"))
        self.assertFalse(re.search(probe.TARGET_REF, "דיבור המתחיל לפני הבירה"))


if __name__ == "__main__":
    unittest.main()
