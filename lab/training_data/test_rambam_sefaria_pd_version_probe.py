import hashlib
import json
import unittest

from rambam_sefaria_pd_version_probe import probe_candidate, run_probe


SPEC = {
    "candidate_id": "rambam-test",
    "work": "משנה תורה — בדיקה",
    "reference": "Mishneh Torah, Foundations of the Torah 5:1",
    "expected_license": "Public Domain",
    "about_url": "https://www.sefaria.org/example?with=About",
}


class FakeResponse:
    status = 200

    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def read(self):
        return self.payload

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def payload(
    *,
    ref=SPEC["reference"],
    version_title="Torat Emet 363",
    language="he",
    license_name="Public Domain",
    source="https://toratemetfreeware.com/",
    text="הלכה א",
):
    return {
        "ref": ref,
        "versions": [{
            "versionTitle": version_title,
            "language": language,
            "license": license_name,
            "versionSource": source,
            "text": [text],
        }],
    }


def opener_for(data):
    def opener(_request, timeout=30):
        return FakeResponse(data)
    return opener


class RambamSefariaProbeTests(unittest.TestCase):
    def test_exact_public_domain_hebrew_version_is_verified(self):
        report = probe_candidate(SPEC, opener_for(payload()))
        self.assertEqual(report["edition"], "Torat Emet 363")
        self.assertEqual(report["license"], "Public Domain")
        self.assertEqual(report["source_language"], "he")
        self.assertTrue(report["api_exact_reference_verified"])
        self.assertTrue(report["api_exact_version_verified"])
        self.assertEqual(
            report["source_text_sha256"],
            hashlib.sha256("הלכה א".encode("utf-8")).hexdigest(),
        )
        self.assertFalse(report["source_text_exported"])
        self.assertFalse(report["training_authorized"])

    def test_noncommercial_license_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "License mismatch"):
            probe_candidate(SPEC, opener_for(payload(license_name="CC-BY-NC")))

    def test_wrong_version_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "exact 'Torat Emet 363' version"):
            probe_candidate(SPEC, opener_for(payload(version_title="Wikisource Mishneh Torah")))

    def test_wrong_reference_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Reference mismatch"):
            probe_candidate(SPEC, opener_for(payload(ref="Mishneh Torah, Torah Study 1:6")))

    def test_non_hebrew_version_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Expected Hebrew"):
            probe_candidate(SPEC, opener_for(payload(language="en")))

    def test_empty_text_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "No Hebrew text"):
            probe_candidate(SPEC, opener_for(payload(text="")))

    def test_parallel_report_never_authorizes_training(self):
        report = run_probe([SPEC], opener=opener_for(payload()))
        self.assertEqual(report["verified_candidate_count"], 1)
        self.assertEqual(report["failed_candidate_count"], 0)
        self.assertEqual(report["training_authorized_count"], 0)
        self.assertFalse(report["dataset_created"])
        self.assertFalse(report["training_started"])
        self.assertFalse(report["model_weights_changed"])
        self.assertFalse(report["source_text_exported"])


if __name__ == "__main__":
    unittest.main()
