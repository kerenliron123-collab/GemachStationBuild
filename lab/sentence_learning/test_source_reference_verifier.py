import json
import unittest

from verify_source_reference_candidates import (
    build_report, verify_one, _expected_api_address_types, resolve_source_url,
)


SOURCE = "מִקְרָא מְדֻיָּק לִבְדִיקָה׃"


def queue_row():
    return {
        "review_id": "review-one",
        "source_id": "tanakh-test-one",
        "status": "pending_human_review",
        "approval_type": "exact_source_preservation",
        "domain": "tanakh",
        "work": "Genesis",
        "reference_candidate": "Genesis 1:1",
        "reference_status": "candidate_unverified",
        "version_title": "Edition A",
        "license": "CC-BY-SA",
        "attribution_url": "https://example.org/source",
        "source_text": SOURCE,
        "source_structure": {
            "schema_url": "https://example.org/schema.json",
            "schema_status": "single_jagged_array_node",
            "depth": 2,
            "section_names": ["Chapter", "Verse"],
            "address_types": ["Integer", "Integer"],
        },
    }


def ref_response(**changes):
    value = {
        "is_ref": True,
        "normalized": "Genesis 1:1",
        "node_type": "JaggedArrayNode",
        "depth": 2,
        "section_names": ["Chapter", "Verse"],
        "address_types": ["Perek", "Pasuk"],
    }
    value.update(changes)
    return value


def text_response(text=SOURCE, **version_changes):
    version = {
        "versionTitle": "Edition A",
        "license": "CC-BY-SA 4.0",
        "versionSource": "https://example.org/source",
        "text": [text],
    }
    version.update(version_changes)
    return {"versions": [version], "warnings": []}


class FakeResponse:
    def __init__(self, url, payload=None):
        self.url = url
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def geturl(self):
        return self.url

    def read(self):
        return json.dumps(self.payload or {}).encode("utf-8")


class ReferenceVerifierTests(unittest.TestCase):
    def fake_fetcher(self, payloads):
        calls = []

        def fetcher(url, timeout=30):
            calls.append(url)
            index = len(calls) - 1
            if index >= len(payloads):
                raise AssertionError("Unexpected additional API request.")
            value = payloads[index]
            if isinstance(value, Exception):
                raise value
            return value

        return fetcher, calls

    def test_resolves_internal_mediawiki_redirect_to_canonical_page(self):
        calls = []
        old_url = "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%AA%D7%9E%D7%A9:Dovi/old"
        api_payload = {
            "query": {
                "redirects": [{"from": "משתמש:Dovi/old", "to": "מקרא על פי המסורה"}],
                "pages": {
                    "258063": {
                        "pageid": 258063,
                        "ns": 0,
                        "title": "מקרא על פי המסורה",
                    }
                },
            }
        }

        def opener(request, timeout=30):
            calls.append(request.full_url)
            if len(calls) == 1:
                return FakeResponse(old_url)
            return FakeResponse(request.full_url, api_payload)

        resolved = resolve_source_url(old_url, opener=opener)
        self.assertEqual(
            resolved,
            "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94",
        )
        self.assertEqual(len(calls), 2)
        self.assertIn("redirects=1", calls[1])

    def test_legacy_http_wikisource_attribution_is_canonicalized_to_https(self):
        calls = []
        old_url = "http://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99"
        api_payload = {
            "query": {
                "pages": {
                    "1": {"pageid": 1, "ns": 0, "title": "תלמוד בבלי"}
                }
            }
        }

        def opener(request, timeout=30):
            calls.append(request.full_url)
            if len(calls) == 1:
                return FakeResponse(old_url)
            return FakeResponse(request.full_url, api_payload)

        resolved = resolve_source_url(old_url, opener=opener)
        self.assertEqual(
            resolved,
            "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99",
        )
        self.assertEqual(len(calls), 2)
        self.assertTrue(calls[1].startswith("https://he.wikisource.org/w/api.php"))

    def test_export_integer_addresses_map_to_semantic_sefaria_address_types(self):
        self.assertEqual(
            _expected_api_address_types({
                "section_names": ["Chapter", "Verse"],
                "address_types": ["Integer", "Integer"],
            }),
            ["Perek", "Pasuk"],
        )
        self.assertEqual(
            _expected_api_address_types({
                "section_names": ["Daf", "Line"],
                "address_types": ["Talmud", "Integer"],
            }),
            ["Talmud", "Integer"],
        )
        self.assertEqual(
            _expected_api_address_types({
                "section_names": ["Siman", "Seif"],
                "address_types": ["Integer", "Integer"],
            }),
            ["Siman", "Seif"],
        )

    def test_accepts_exact_ref_structure_version_license_and_text(self):
        fetcher, calls = self.fake_fetcher([
            ref_response(),
            text_response(),
        ])
        result = verify_one(queue_row(), fetcher=fetcher)

        self.assertTrue(result["is_ref"])
        self.assertTrue(result["structure_matches"])
        self.assertTrue(result["version_found"])
        self.assertTrue(result["license_matches"])
        self.assertTrue(result["source_text_matches_exactly"])
        self.assertTrue(result["verified_against_ref_and_exact_version"])
        self.assertTrue(result["requires_human_review"])
        self.assertEqual(len(calls), 2)
        self.assertIn("/api/ref/", calls[0])
        self.assertIn("/api/v3/texts/", calls[1])

    def test_rejects_invalid_ref_without_fetching_text_version(self):
        fetcher, calls = self.fake_fetcher([ref_response(is_ref=False)])
        result = verify_one(queue_row(), fetcher=fetcher)
        self.assertFalse(result["verified_against_ref_and_exact_version"])
        self.assertIn("sefaria_ref_api_rejected_candidate", result["failure_reasons"])
        self.assertEqual(len(calls), 1)

    def test_rejects_ref_structure_mismatch(self):
        fetcher, _ = self.fake_fetcher([
            ref_response(section_names=["Chapter", "Halakhah"]),
            text_response(),
        ])
        result = verify_one(queue_row(), fetcher=fetcher)
        self.assertFalse(result["structure_matches"])
        self.assertFalse(result["verified_against_ref_and_exact_version"])
        self.assertIn(
            "sefaria_ref_structure_differs_from_source_export_schema",
            result["failure_reasons"],
        )

    def test_rejects_missing_exact_version(self):
        fetcher, _ = self.fake_fetcher([
            ref_response(),
            {"versions": [], "warnings": ["requested version unavailable"]},
        ])
        result = verify_one(queue_row(), fetcher=fetcher)
        self.assertFalse(result["version_found"])
        self.assertIn(
            "exact_requested_edition_missing_or_ambiguous_in_text_api",
            result["failure_reasons"],
        )

    def test_rejects_text_mismatch_including_missing_niqqud(self):
        fetcher, _ = self.fake_fetcher([
            ref_response(),
            text_response(text="מקרא מדויק לבדיקה"),
        ])
        result = verify_one(queue_row(), fetcher=fetcher)
        self.assertFalse(result["source_text_matches_exactly"])
        self.assertFalse(result["verified_against_ref_and_exact_version"])
        self.assertIn("api_segment_text_differs_from_corpus_source", result["failure_reasons"])

    def test_api_http_wikisource_version_source_records_https_canonical_attribution(self):
        row = queue_row()
        row["attribution_url"] = "http://he.wikisource.org/wiki/תלמוד_בבלי"
        payloads = {
            "https://www.sefaria.org/api/ref/Genesis%201%3A1": ref_response(),
            "https://www.sefaria.org/api/v3/texts/Genesis%201%3A1?version=hebrew%7CEdition+A&return_format=text_only&fill_in_missing_segments=0": text_response(
                versionSource="http://he.wikisource.org/wiki/תלמוד_בבלי"
            ),
        }
        result = verify_one(row, fetcher=self.fake_fetcher(payloads))
        self.assertTrue(result["verified_against_ref_and_exact_version"])
        self.assertTrue(result["version_source_matches"])
        self.assertEqual(
            result["version_source_resolved"],
            "https://he.wikisource.org/wiki/תלמוד_בבלי",
        )

    def test_accepts_attribution_url_alias_that_redirects_to_api_source(self):
        fetcher, _ = self.fake_fetcher([
            ref_response(),
            text_response(),
        ])
        row = queue_row()
        row["attribution_url"] = "https://example.org/old-attribution"
        result = verify_one(
            row,
            fetcher=fetcher,
            source_resolver=lambda url, timeout=30: "https://example.org/source",
        )
        self.assertTrue(result["version_source_matches"])
        self.assertEqual(result["version_source_resolved"], "https://example.org/source")
        self.assertTrue(result["verified_against_ref_and_exact_version"])

    def test_rejects_attribution_url_that_resolves_to_another_source(self):
        fetcher, _ = self.fake_fetcher([
            ref_response(),
            text_response(),
        ])
        row = queue_row()
        row["attribution_url"] = "https://example.org/old-attribution"
        result = verify_one(
            row,
            fetcher=fetcher,
            source_resolver=lambda url, timeout=30: "https://example.org/other-source",
        )
        self.assertFalse(result["version_source_matches"])
        self.assertFalse(result["verified_against_ref_and_exact_version"])
        self.assertIn(
            "declared_attribution_url_does_not_resolve_to_api_version_source",
            result["failure_reasons"],
        )

    def test_missing_attribution_url_prevents_full_verification(self):
        fetcher, _ = self.fake_fetcher([
            ref_response(),
            text_response(versionSource=""),
        ])
        row = queue_row()
        row["attribution_url"] = ""
        result = verify_one(row, fetcher=fetcher)
        self.assertFalse(result["version_source_matches"])
        self.assertFalse(result["verified_against_ref_and_exact_version"])
        self.assertIn(
            "missing_declared_or_api_attribution_source",
            result["failure_reasons"],
        )

    def test_rejects_license_family_mismatch(self):
        fetcher, _ = self.fake_fetcher([
            ref_response(),
            text_response(license="CC-BY 4.0"),
        ])
        result = verify_one(queue_row(), fetcher=fetcher)
        self.assertFalse(result["license_matches"])
        self.assertIn("api_license_does_not_match_corpus_license", result["failure_reasons"])

    def test_never_reports_human_approval_or_mutates_queue_status(self):
        row = queue_row()
        report = build_report(
            [row],
            fetcher=self.fake_fetcher([ref_response(), text_response()])[0],
            sleeper=lambda _: None,
        )
        self.assertEqual(report["approved_memory_records_created"], 0)
        self.assertFalse(report["source_queue_records_modified"])
        self.assertEqual(row["status"], "pending_human_review")
        self.assertTrue(report["all_references_remain_pending_human_review"])
        self.assertTrue(report["results"][0]["requires_human_review"])

    def test_refusal_to_verify_non_pending_input(self):
        row = queue_row()
        row["status"] = "approved"
        fetcher, calls = self.fake_fetcher([])
        result = verify_one(row, fetcher=fetcher)
        self.assertEqual(result["api_status"], "input_rejected")
        self.assertEqual(calls, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
