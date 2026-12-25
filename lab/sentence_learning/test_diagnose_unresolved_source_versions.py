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

    def test_all_available_hebrew_editions_are_probed_even_without_keyword_match(self):
        versions = [
            {"versionTitle": "Unrelated Edition A", "language": "he"},
            {"versionTitle": "Unrelated Edition B", "language": "he"},
        ]
        def fetcher(url):
            if "/api/texts/versions/" in url:
                return versions
            if "Unrelated+Edition+B" in url or "Unrelated%20Edition%20B" in url:
                return {"versions": [{"versionTitle": "Unrelated Edition B", "text": [SOURCE]}]}
            return {"versions": [{"versionTitle": "Unrelated Edition A", "text": ["other"]}]}
        result = diagnose_one(row(), fetcher=fetcher)
        self.assertEqual(result["available_hebrew_version_count"], 2)
        self.assertEqual(len(result["versions_probed"]), 2)
        self.assertEqual(result["exact_source_text_matches"], ["Unrelated Edition B"])

    def test_mismatch_includes_short_diff_context(self):
        versions = [{"versionTitle": "Lemberg 1898", "language": "he"}]
        def fetcher(url):
            if "/api/texts/versions/" in url:
                return versions
            return {"versions": [{"versionTitle": "Lemberg 1898", "text": ["נוסח שונה לגמרי"]}]}
        result = diagnose_one(row(), fetcher=fetcher)
        diff = result["versions_probed"][0]["text_diff"]
        self.assertIsNotNone(diff["first_difference_index"])
        self.assertIn("api_context", diff)
        self.assertIn("source_context", diff)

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

    def test_space_before_colon_is_classified_as_spacing_only_not_exact(self):
        versions = [{"versionTitle": "Lemberg 1898", "language": "he"}]
        source_row = row()
        source_row["source_text"] = SOURCE[:-1] + ":"
        def fetcher(url):
            if "/api/texts/versions/" in url:
                return versions
            return {"versions": [{
                "versionTitle": "Lemberg 1898",
                "text": [SOURCE[:-1] + " :"],
            }]}
        result = diagnose_one(source_row, fetcher=fetcher)
        version = result["versions_probed"][0]
        self.assertFalse(version["text_match"])
        self.assertTrue(version["matches_after_punctuation_whitespace_normalization"])
        self.assertEqual(
            version["text_difference_classification"],
            "punctuation_adjacent_whitespace_only",
        )
        self.assertEqual(result["diagnostic_status"], "punctuation_spacing_only_difference")
        self.assertEqual(
            result["punctuation_spacing_only_matches"], ["Lemberg 1898"]
        )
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


    def test_choshen_mishpat_export_rows_differ_only_by_space_before_final_colon(self):
        edition = "Shulhan Arukh, Hoshen ha-Mishpat, Lemberg, 1898"
        cases = [
            {
                "reference": "Shulchan Arukh, Choshen Mishpat 312:14",
                "source_text": "מקום שנוהגין שיש להם ראש שנה קבוע לשכירות הבתים וראובן שכר בית משמעון לשנה אחת ואחר שכלתה השנה  נשאר בבית  חדש אחד ולא דברו זה עם זה כלום בשכירות שנה הבאה ורצה ראובן לצאת מהבית ושמעון מעכב על ידו שלא לצאת עד תשלום שנה שניה  הדין עם  שמעון:  הגה  שנים שהיו דרים בבית והיו חולקים על הבית ואח\\"כ נתחייב אחד בדין צריך לצאת אפי' באמצע החורף  אע\\"פ שלא הודיעו חבירו  מקודם (עיין ב\\"י) :",
                "api_text": "מקום שנוהגין שיש להם ראש שנה קבוע לשכירות הבתים וראובן שכר בית משמעון לשנה אחת ואחר שכלתה השנה נשאר בבית חדש אחד ולא דברו זה עם זה כלום בשכירות שנה הבאה ורצה ראובן לצאת מהבית ושמעון מעכב על ידו שלא לצאת עד תשלום שנה שניה הדין עם שמעון: הגה שנים שהיו דרים בבית והיו חולקים על הבית ואח\\"כ נתחייב אחד בדין צריך לצאת אפי' באמצע החורף אע\\"פ שלא הודיעו חבירו מקודם (עיין ב\\"י):",
            },
            {
                "reference": "Shulchan Arukh, Choshen Mishpat 34:34",
                "source_text": "חזרת טבח שהיה בודק לעצמו ומוכר ויצא טריפה מתחת ידו  שילבש  שחורים ויתכסה שחורים  וילך למקום שאין מכירים אותו ויחזיר אבידה בדבר חשוב או יוציא טריפה מתחת ידו בדבר חשוב  (וע' בי\\"ד סי' קי\\"ט) :",
                "api_text": "חזרת טבח שהיה בודק לעצמו ומוכר ויצא טריפה מתחת ידו שילבש שחורים ויתכסה שחורים וילך למקום שאין מכירים אותו ויחזיר אבידה בדבר חשוב או יוציא טריפה מתחת ידו בדבר חשוב (וע' בי\\"ד סי' קי\\"ט):",
            },
        ]
        for case in cases:
            with self.subTest(reference=case["reference"]):
                source_row = {
                    "review_id": case["reference"],
                    "work": "Shulchan Arukh, Choshen Mishpat",
                    "normalized_reference": case["reference"],
                    "reference_candidate": case["reference"].replace(":", "."),
                    "version_title": edition,
                    "source_text": case["source_text"],
                }

                def fetcher(url):
                    if "/api/texts/versions/" in url:
                        return [{
                            "versionTitle": edition,
                            "language": "he",
                            "license": "Public Domain",
                            "versionSource": "https://www.nli.org.il/he/books/NNL_ALEPH002097773",
                        }]
                    return {"versions": [{
                        "versionTitle": edition,
                        "text": [case["api_text"]],
                    }]}

                result = diagnose_one(source_row, fetcher=fetcher)
                self.assertEqual(
                    result["diagnostic_status"],
                    "punctuation_spacing_only_difference",
                )
                self.assertEqual(result["requested_edition_text_matches"], False)
                self.assertEqual(result["exact_source_text_matches"], [])
                self.assertEqual(
                    result["punctuation_spacing_only_matches"],
                    [edition],
                )
                version = result["versions_probed"][0]
                self.assertEqual(
                    version["text_difference_classification"],
                    "punctuation_adjacent_whitespace_only",
                )
                self.assertFalse(result["source_queue_changed"])
                self.assertFalse(result["human_approval_created"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
