import unittest
from urllib.parse import parse_qs, urlparse

from diagnose_unresolved_source_versions import (
    _extract_versions,
    _is_hebrew_version,
    _text_url,
    diagnose_one,
)


SOURCE = "טקסט מקור מנוקד לניתוח התאמת מהדורות."


def row():
    return {
        "review_id": "pending-review",
        "work": "Shulchan Arukh, Choshen Mishpat",
        "normalized_reference": "Shulchan Arukh, Choshen Mishpat 312:14",
        "reference_candidate": "Shulchan Arukh, Choshen Mishpat 312.14",
        "version_title": "Lemberg 1898",
        "source_text": SOURCE,
    }


class VersionDiagnosticTests(unittest.TestCase):
    def test_extract_versions_supports_list_and_wrapped_payload(self):
        versions = [{"versionTitle": "Edition A", "language": "he"}]
        self.assertEqual(_extract_versions(versions), versions)
        self.assertEqual(_extract_versions({"versions": versions}), versions)
        self.assertEqual(_extract_versions({"available_versions": versions}), versions)

    def test_hebrew_filter_is_explicit(self):
        self.assertTrue(_is_hebrew_version({"language": "he"}))
        self.assertTrue(_is_hebrew_version({"language": "Hebrew"}))
        self.assertFalse(_is_hebrew_version({"language": "en"}))

    def test_text_url_requests_the_exact_selected_version(self):
        parsed = urlparse(_text_url("Work 1:2", "Edition | 1898"))
        query = parse_qs(parsed.query)
        self.assertEqual(query["version"], ["hebrew|Edition | 1898"])
        self.assertIn("Work%201%3A2", parsed.path)

    def test_reports_matching_alternative_edition_without_approving_or_mutating(self):
        versions = [
            {"versionTitle": "Lemberg 1898", "language": "he", "license": "Public Domain"},
            {"versionTitle": "Alternate Lemberg 1900", "language": "he", "license": "Public Domain"},
            {"versionTitle": "English translation", "language": "en"},
        ]
        def fetcher(url):
            if "/api/texts/versions/" in url:
                return versions
            if "Alternate+Lemberg+1900" in url or "Alternate%20Lemberg%201900" in url:
                return {"versions": [{
                    "versionTitle": "Alternate Lemberg 1900",
                    "text": [SOURCE],
                }]}
            if "Lemberg+1898" in url or "Lemberg%201898" in url:
                return {"versions": [{
                    "versionTitle": "Lemberg 1898",
                    "text": ["טקסט שונה"],
                }]}
            raise AssertionError(url)

        result = diagnose_one(row(), fetcher=fetcher)
        self.assertEqual(result["diagnostic_status"], "one_or_more_editions_match_source")
        self.assertEqual(result["exact_source_text_matches"], ["Alternate Lemberg 1900"])
        self.assertFalse(result["source_queue_changed"])
        self.assertFalse(result["human_approval_created"])

    def test_no_match_does_not_produce_a_false_approval(self):
        versions = [{"versionTitle": "Lemberg 1898", "language": "he"}]
        def fetcher(url):
            if "/api/texts/versions/" in url:
                return versions
            return {"versions": [{"versionTitle": "Lemberg 1898", "text": ["other text"]}]}
        result = diagnose_one(row(), fetcher=fetcher)
        self.assertEqual(result["diagnostic_status"], "no_match_in_probed_editions")
        self.assertEqual(result["exact_source_text_matches"], [])
        self.assertFalse(result["human_approval_created"])

    def test_missing_requested_edition_is_reported(self):
        versions = [{"versionTitle": "Other Lemberg", "language": "he"}]
        def fetcher(url):
            if "/api/texts/versions/" in url:
                return versions
            return {"versions": [{"versionTitle": "Other Lemberg", "text": [SOURCE]}]}
        result = diagnose_one(row(), fetcher=fetcher)
        self.assertFalse(result["requested_edition_found_in_versions_api"])
        self.assertIsNone(result["requested_edition_text_matches"])
        self.assertIn("Other Lemberg", result["exact_source_text_matches"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
