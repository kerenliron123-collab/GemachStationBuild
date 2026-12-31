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



    def test_vilna_pd_filter_rejects_translation_and_unknown_license(self):
        payload = [
            {
                "versionTitle": "Vilna Edition",
                "language": "he",
                "versionSource": "https://www.nli.org.il/",
                "license": "Public Domain",
                "status": "locked",
            },
            {
                "versionTitle": "Sefaria Community Translation",
                "language": "en",
                "license": "CC0",
            },
            {
                "versionTitle": "Vilna Edition",
                "language": "he",
                "license": "unknown",
            },
        ]
        result = probe.extract_vilna_pd_versions("Tosafot_on_Pesachim", payload)
        self.assertEqual(len(result), 2)
        by_source = {item["versionSource"]: item for item in result}
        self.assertTrue(
            by_source["https://www.nli.org.il/"]["rights_verified_as_public_domain"]
        )
        self.assertFalse(
            by_source[None]["rights_verified_as_public_domain"]
        )
        self.assertEqual(result[0]["versionTitle"], "Vilna Edition")

    def test_dot_and_colon_notation_collapse_to_one_canonical_ref(self):
        probes = [
            {
                "http_status": 200,
                "requested_ref": "Tosafot_on_Pesachim.49a.5",
                "metadata": {"ref": "Tosafot on Pesachim 49a:5"},
                "candidate_anchor_found_in_returned_hebrew": True,
                "returned_hebrew_sha256": "abc123",
            },
            {
                "http_status": 200,
                "requested_ref": "Tosafot_on_Pesachim.49a:5",
                "metadata": {"ref": "Tosafot on Pesachim 49a:5"},
                "candidate_anchor_found_in_returned_hebrew": True,
                "returned_hebrew_sha256": "abc123",
            },
        ]
        summary = probe.summarize_matches(probes)
        self.assertEqual(summary["unique_canonical_candidate_refs"], 1)
        self.assertEqual(summary["matching_refs"], ["Tosafot on Pesachim 49a:5"])
        self.assertEqual(summary["status"], "exact_candidate_ref_located")
        self.assertTrue(summary["canonical_text_hash_consistent"])

    def test_candidate_anchor_is_specific_phrase(self):
        self.assertTrue(re.search(probe.TARGET_REF, "דיבור המתחיל ושורפו לפני הבירה"))
        self.assertFalse(re.search(probe.TARGET_REF, "דיבור המתחיל לפני הבירה"))


if __name__ == "__main__":
    unittest.main()
