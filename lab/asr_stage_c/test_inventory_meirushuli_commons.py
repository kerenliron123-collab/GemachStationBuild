import unittest
from unittest.mock import patch
from urllib.parse import parse_qs

from inventory_meirushuli_commons import (
    COMMONS_API,
    request_json,
    assemble_rows,
    classify_file,
    enrich_globalusage,
    fetch_globalusage,
    fetch_imageinfo,
    fetch_user_file_rows,
    html_to_text,
    normalize_title_key,
    retry_delay_seconds,
    summarize,
    select_candidate_titles,
)


class FakeApi:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def __call__(self, url, params):
        self.calls.append((url, dict(params)))
        if not self.responses:
            raise AssertionError("unexpected_extra_api_call")
        return self.responses.pop(0)


class MeirushuliInventoryTests(unittest.TestCase):
    def test_request_json_uses_post_for_large_title_queries(self):
        class Response:
            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def read(self):
                return b'{"query":{"pages":[]}}'

        titles = "|".join(["כותרת ארוכה " * 12 for _ in range(50)])
        with patch("inventory_meirushuli_commons.urlopen", return_value=Response()) as opened:
            payload = request_json(COMMONS_API, {"action": "query", "titles": titles})
        request = opened.call_args.args[0]
        self.assertEqual(request.get_method(), "POST")
        self.assertIsNotNone(request.data)
        body = parse_qs(request.data.decode("ascii"))
        self.assertEqual(body["titles"], [titles])
        self.assertEqual(payload, {"query": {"pages": []}})

    def test_retry_after_seconds_honors_seconds_header(self):
        self.assertEqual(retry_delay_seconds("12", 0), 12.0)

    def test_retry_after_seconds_uses_minimum_exponential_fallback(self):
        self.assertEqual(retry_delay_seconds(None, 0), 5.0)
        self.assertEqual(retry_delay_seconds(None, 2), 20.0)

    def test_allimages_paginates_and_deduplicates_titles(self):
        api = FakeApi([
            {
                "query": {"allimages": [
                    {"name": "תוס פסחים א א.ogg", "user": "מאירושולי", "sha1": "abc"},
                    {"name": "תוס שבת ב ב.ogg", "user": "מאירושולי", "sha1": "def"},
                ]},
                "continue": {"aicontinue": "next-key", "continue": "-||"},
            },
            {
                "query": {"allimages": [
                    {"name": "תוס שבת ב ב.ogg", "user": "מאירושולי", "sha1": "def"},
                    {"name": "תוס עירובין ג א.ogg", "user": "מאירושולי", "sha1": "ghi"},
                ]}
            },
        ])
        rows = fetch_user_file_rows(api_request=api, page_limit=2, sleep_seconds=0)
        self.assertEqual(
            [row["title"] for row in rows],
            ["File:תוס פסחים א א.ogg", "File:תוס שבת ב ב.ogg", "File:תוס עירובין ג א.ogg"],
        )
        self.assertEqual(api.calls[1][1]["aicontinue"], "next-key")
        self.assertEqual(api.calls[1][1]["continue"], "-||")

    def test_select_candidate_titles_limits_extmetadata_requests_to_tosafot_audio(self):
        rows = [
            {"title": "File:תוס פסחים א א.ogg", "mime": "audio/ogg"},
            {"title": "File:תוס עירובין ב ב.oga", "mime": "application/octet-stream"},
            {"title": "File:דרשה בפסחים.mp3", "mime": "audio/mpeg"},
            {"title": "File:תוס שבת ג ג.pdf", "mime": "application/pdf"},
            {"title": "File:תמונה.png", "mime": "image/png"},
        ]
        self.assertEqual(
            select_candidate_titles(rows),
            ["File:תוס פסחים א א.ogg", "File:תוס עירובין ב ב.oga"],
        )

    def test_title_normalization_collapses_spacing(self):
        self.assertEqual(
            normalize_title_key("File:תוס_פסחים__א   א.ogg"),
            "File:תוס פסחים א א.ogg",
        )

    def test_allimages_rejects_invalid_limit(self):
        with self.assertRaises(ValueError):
            fetch_user_file_rows(api_request=FakeApi([]), page_limit=501)

    def test_allimages_fails_closed_when_continuation_is_malformed(self):
        api = FakeApi([{
            "query": {"allimages": [{"name": "sample.ogg"}]},
            "continue": {"continue": "-||"},
        }])
        with self.assertRaisesRegex(RuntimeError, "invalid_continuation"):
            fetch_user_file_rows(api_request=api, sleep_seconds=0)

    def test_imageinfo_extracts_only_requested_metadata(self):
        api = FakeApi([{
            "query": {"pages": [{
                "title": "File:תוס פסחים א א.ogg",
                "pageid": 123,
                "imageinfo": [{
                    "timestamp": "2026-06-01T00:00:00Z",
                    "user": "מאירושולי",
                    "mime": "audio/ogg",
                    "mediatype": "AUDIO",
                    "size": 1000,
                    "sha1": "abc123",
                    "extmetadata": {
                        "Artist": {"value": "מאירושולי"},
                        "LicenseShortName": {"value": "CC0 1.0"},
                        "LicenseUrl": {"value": "https://creativecommons.org/publicdomain/zero/1.0/"},
                        "UsageTerms": {"value": "Public domain"},
                        "Attribution": {"value": "No attribution required"},
                    },
                }],
            }]}
        }])
        result = fetch_imageinfo(["File:תוס פסחים א א.ogg"], api_request=api, sleep_seconds=0)
        row = result["File:תוס פסחים א א.ogg"]
        self.assertEqual(row["sha1"], "abc123")
        self.assertEqual(row["license_short_name_raw"], "CC0 1.0")
        self.assertEqual(row["author_as_listed"], "מאירושולי")
        self.assertNotIn("original_audio_url", row)
        self.assertIn("extmetadata", api.calls[0][1]["iiprop"])

    def test_imageinfo_title_normalization_joins_underscores_and_spaces(self):
        api = FakeApi([{
            "query": {"pages": [{
                "title": "File:תוס פסחים א א.ogg",
                "pageid": 321,
                "imageinfo": [{
                    "timestamp": "2026-06-01T00:00:00Z",
                    "user": "מאירושולי",
                    "mime": "audio/ogg",
                    "mediatype": "AUDIO",
                    "size": 1000,
                    "sha1": "abc123",
                    "extmetadata": {
                        "Artist": {"value": "מאירושולי"},
                        "LicenseShortName": {"value": "CC0 1.0"},
                    },
                }],
            }]}
        }])
        requested = "File:תוס_פסחים_א_א.ogg"
        result = fetch_imageinfo([requested], api_request=api, sleep_seconds=0)
        self.assertIn(normalize_title_key(requested), result)
        row = assemble_rows(
            [{"title": requested, "mime": "audio/ogg", "sha1": "abc123", "size": 1000}],
            result,
        )[0]
        self.assertEqual(row["license_short_name_raw"], "CC0 1.0")
        self.assertEqual(row["commons_metadata_status"], "metadata_found")
        self.assertEqual(row["mime_type"], "audio/ogg")


    def test_globalusage_collects_wikisource_and_keeps_text_rights_pending(self):
        title = "File:תוס_פסחים_מט_א.ogg"
        api = FakeApi([{
            "query": {"pages": [{
                "title": "File:תוס פסחים מט א.ogg",
                "globalusage": [
                    {
                        "wiki": "he.wikisource.org",
                        "title": "משתמש:מאירושולי/ביאור:הל״מ פסחים מט א",
                        "pageid": 456,
                        "namespace": 2,
                        "url": "https://he.wikisource.org/wiki/משתמש:מאירושולי/ביאור"
                    },
                    {
                        "wiki": "en.wikipedia.org",
                        "title": "Example",
                        "pageid": 789,
                        "namespace": 0,
                        "url": "https://en.wikipedia.org/wiki/Example"
                    }
                ]
            }]}
        }])
        usage = fetch_globalusage([title], api_request=api, sleep_seconds=0)
        row = {
            "commons_file_title": title,
            "commons_file_page_url": "https://commons.wikimedia.org/wiki/File",
            "sha1": "a" * 40,
            "license_short_name_raw": "CC0",
        }
        enriched = enrich_globalusage([row], usage)[0]
        self.assertEqual(len(enriched["commons_globalusage"]), 2)
        self.assertEqual(len(enriched["wikisource_candidate_usages"]), 1)
        self.assertEqual(
            enriched["text_rights_review_status"],
            "pending_separate_text_rights_review"
        )
        self.assertEqual(
            enriched["audio_rights_review_status"],
            "cc0_metadata_observed_pending_project_review"
        )
        self.assertIn("prop", api.calls[0][1])
        self.assertEqual(api.calls[0][1]["prop"], "globalusage")
        self.assertEqual(api.calls[0][1]["gulimit"], "max")

    def test_globalusage_paginates_and_rejects_invalid_batch_size(self):
        api = FakeApi([
            {
                "query": {"pages": [{
                    "title": "File:תוס פסחים א א.ogg",
                    "globalusage": [{"wiki": "he.wikisource.org", "title": "A", "url": "https://he.wikisource.org/wiki/A"}]
                }]},
                "continue": {"gucontinue": "next", "continue": "-||"}
            },
            {
                "query": {"pages": [{
                    "title": "File:תוס פסחים א א.ogg",
                    "globalusage": [{"wiki": "he.wikisource.org", "title": "B", "url": "https://he.wikisource.org/wiki/B"}]
                }]}
            }
        ])
        usage = fetch_globalusage(["File:תוס_פסחים_א_א.ogg"], api_request=api, sleep_seconds=0)
        self.assertEqual(len(usage["File:תוס פסחים א א.ogg"]), 2)
        self.assertEqual(api.calls[1][1]["gucontinue"], "next")
        with self.assertRaises(ValueError):
            fetch_globalusage(["x"], api_request=FakeApi([]), batch_size=51, sleep_seconds=0)

    def test_classifies_audio_tosafot_and_other_files(self):
        self.assertEqual(
            classify_file("File:תוס_עירובין_א_א.ogg", "application/ogg")["tractate_hint_from_filename"],
            "עירובין",
        )
        self.assertTrue(classify_file("File:תוס_פסחים_א_א.oga", "audio/ogg")["is_tosafot_filename_candidate"])
        self.assertFalse(classify_file("File:דרשה_בפסחים.mp3", "audio/mpeg")["is_tosafot_filename_candidate"])
        self.assertFalse(classify_file("File:תוס_פסחים.pdf", "application/pdf")["is_tosafot_filename_candidate"])

    def test_assemble_rows_fail_closed_on_rights_and_download_flags(self):
        uploader = [{"title": "File:תוס פסחים א א.ogg", "user": "מאירושולי", "sha1": "abc"}]
        metadata = {"File:תוס פסחים א א.ogg": {
            "commons_metadata_status": "metadata_found",
            "mime_type": "audio/ogg",
            "sha1": "abc",
            "license_short_name_raw": "CC0 1.0",
        }}
        row = assemble_rows(uploader, metadata)[0]
        self.assertEqual(row["rights_review_status"], "pending_manual_per_file_review")
        self.assertEqual(row["training_approval"], "not_approved")
        self.assertFalse(row["audio_payload_downloaded"])
        self.assertIsNone(row["local_sha256"])

    def test_summary_reports_duplicates_but_never_approves_training(self):
        rows = [
            {
                "commons_file_title": "File:תוס פסחים א א.ogg",
                "sha1": "same",
                "license_short_name_raw": "CC0 1.0",
                "mime_type": "audio/ogg",
                "is_audio": True,
                "is_tosafot_filename_candidate": True,
                "tractate_hint_from_filename": "פסחים",
                "classification_status": "tosafot_audio_candidate_by_filename",
            },
            {
                "commons_file_title": "File:תוס שבת א א.ogg",
                "sha1": "same",
                "license_short_name_raw": "CC0 1.0",
                "mime_type": "audio/ogg",
                "is_audio": True,
                "is_tosafot_filename_candidate": True,
                "tractate_hint_from_filename": "שבת",
                "classification_status": "tosafot_audio_candidate_by_filename",
            },
        ]
        report = summarize(rows)
        self.assertEqual(report["listed_file_count"], 2)
        self.assertEqual(report["duplicate_sha1_group_count"], 1)
        self.assertEqual(report["candidate_count_with_cc0_metadata_label"], 2)
        self.assertEqual(report["training_approved_count"], 0)

    def test_html_metadata_is_cleaned(self):
        self.assertEqual(html_to_text("<span>CC0&nbsp;1.0</span>"), "CC0 1.0")


if __name__ == "__main__":
    unittest.main()
