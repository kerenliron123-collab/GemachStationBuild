import unittest
from urllib.error import HTTPError
from io import BytesIO

from probe_nli_iiif_manifest import (
    fetch_manifest,
    manifest_url_candidates,
    _manifest_metadata_summary,
)


class NliManifestTests(unittest.TestCase):
    def manifest(self):
        return {
            "@type": "sc:Manifest",
            "label": {"@value": "Maginei Eretz Orach Chaim"},
            "metadata": [{"label": {"@value": "Title"}, "value": {"@value": "Maginei Eretz"}}],
            "sequences": [{
                "canvases": [
                    {
                        "@id": "canvas-1", "label": {"@value": "1"},
                        "images": [{"resource": {
                            "@id": "image-1", "service": {"@id": "service-1"}
                        }}],
                    },
                    {"@id": "canvas-2", "label": {"@value": "2"}, "images": []},
                ]
            }],
        }

    def test_manifest_summary_keeps_page_images_unfetched(self):
        result = fetch_manifest("NNL_ALEPH001157672", lambda url: self.manifest())
        self.assertEqual(result["status"], "nli_iiif_manifest_retrieved")
        self.assertEqual(result["canvas_count"], 2)
        self.assertEqual(result["canvas_page_map"][0]["canvas_id"], "canvas-1")
        self.assertEqual(result["canvas_page_map"][0]["image_service"], "service-1")
        self.assertEqual(result["canvas_page_map"][1]["page_number_one_based"], 2)
        self.assertEqual(result["identifier_type_used"], "unverified_numeric_record_id_candidate")
        self.assertFalse(result["record_id_verified"])
        self.assertFalse(result["page_images_downloaded"])
        self.assertFalse(result["training_authorized"])
        self.assertFalse(result["dataset_created"])
        self.assertFalse(result["model_weights_changed"])

    def test_documented_route_candidates_include_recordid_and_docid_http_and_https(self):
        candidates = manifest_url_candidates("NNL_ALEPH001157672")
        self.assertEqual([item["route"] for item in candidates], [
            "record_id_numeric_candidate_https", "record_id_numeric_candidate_http", "docid_https", "docid_http"
        ])
        self.assertEqual(candidates[0]["url"], "https://iiif.nli.org.il/IIIFv21/001157672/manifest")
        self.assertEqual(candidates[1]["url"], "http://iiif.nli.org.il/IIIFv21/001157672/manifest")
        self.assertEqual(candidates[0]["record_id_candidate"], "001157672")
        self.assertIn("/DOCID/NNL_ALEPH001157672/manifest", candidates[2]["url"])
        self.assertIn("/DOCID/NNL_ALEPH001157672/manifest", candidates[3]["url"])

    def test_fallback_reaches_documented_http_docid_route_after_three_failures(self):
        seen = []
        def route_fetcher(url):
            seen.append(url)
            if len(seen) < 4:
                raise HTTPError(url, 403, "Forbidden", {}, BytesIO(b"forbidden"))
            return self.manifest()
        result = fetch_manifest("NNL_ALEPH001157672", route_fetcher)
        self.assertEqual(len(seen), 4)
        self.assertTrue(seen[3].startswith("http://"))
        self.assertIn("/DOCID/", seen[3])
        self.assertEqual(result["manifest_route_used"], "docid_http")
        self.assertEqual(len(result["attempts"]), 4)
        self.assertFalse(result["page_images_downloaded"])

    def test_all_four_403_attempts_are_retained_without_claiming_item_rights(self):
        def denied(url):
            raise HTTPError(url, 403, "Forbidden", {}, BytesIO(b"forbidden"))
        result = fetch_manifest("NNL_ALEPH001157672", denied)
        self.assertEqual(result["status"], "nli_iiif_access_denied")
        self.assertEqual(len(result["attempts"]), 4)
        self.assertEqual([a["http_status"] for a in result["attempts"]], [403] * 4)
        self.assertFalse(result["record_id_verified"])
        self.assertFalse(result["manifest_bytes_downloaded"])
        self.assertFalse(result["page_images_downloaded"])
        self.assertFalse(result["training_authorized"])

    def test_valid_manifest_without_canvases_is_retained_as_metadata_only_manifest(self):
        result = fetch_manifest(
            "NNL_ALEPH990020840800205171",
            lambda url: {
                "@context": "http://iiif.io/api/presentation/2/context.json",
                "@id": "https://iiif.nli.org.il/IIIFv21/DOCID/NNL_ALEPH990020840800205171/manifest",
                "@type": "sc:Manifest",
                "label": "זה שולחן הטהור",
                "license": ["https://example.invalid/public-domain"],
                "related": "https://www.nli.org.il/he/books/NNL_ALEPH990020840800205171/NLI",
                "metadata": [
                    {"label": "Title", "value": "Maginei Eretz"},
                    {"label": "Doc Id", "value": "NNL_ALEPH990020840800205171"},
                    {"label": "Format", "value": "Book"},
                ],
                "sequences": [{"canvases": []}],
            },
        )
        self.assertEqual(result["status"], "nli_iiif_manifest_no_canvases")
        self.assertTrue(result["manifest_bytes_downloaded"])
        self.assertFalse(result["page_images_downloaded"])
        self.assertEqual(result["manifest_label"], "זה שולחן הטהור")
        self.assertEqual(result["sequence_count"], 1)
        self.assertEqual(result["canvas_counts_by_sequence"], [0])
        self.assertIn("Doc Id", [item["label"] for item in result["selected_catalog_metadata"]])
        self.assertFalse(result["record_id_verified"])
        self.assertFalse(result["training_authorized"])

    def test_non_manifest_json_is_not_accepted_and_safe_shape_is_recorded(self):
        result = fetch_manifest(
            "NNL_ALEPH001157672",
            lambda url: {
                "@type": "sc:Collection",
                "label": {"@value": "No IIIF manifest"},
                "message": "No presentation object was found.",
                "sequences": [{"canvases": []}],
            },
        )
        self.assertEqual(result["status"], "nli_iiif_no_resolvable_manifest")
        attempt = result["attempts"][0]
        self.assertEqual(attempt["status"], "invalid_manifest_no_canvases")
        self.assertEqual(attempt["content_type"], "application/json (test fetcher)")
        self.assertEqual(attempt["response_diagnostics"]["response_type"], "sc:Collection")
        self.assertEqual(
            attempt["response_diagnostics"]["response_error_fields"]["message"],
            "No presentation object was found.",
        )
        self.assertTrue(result["api_response_payload_received"])
        self.assertFalse(result["manifest_bytes_downloaded"])
        self.assertFalse(result["page_images_downloaded"])

    def test_invalid_manifest_diagnostics_keep_only_safe_shape_and_error_fields(self):
        details = _invalid_manifest_diagnostics({
            "@type": "sc:Collection",
            "label": {"@value": "NLI no manifest"},
            "message": "No presentation object was found.",
            "internal_payload": "must not be copied",
        })
        self.assertEqual(details["response_type"], "sc:Collection")
        self.assertIn("internal_payload", details["response_top_level_keys"])
        self.assertEqual(details["response_error_fields"]["message"], "No presentation object was found.")
        self.assertNotIn("internal_payload", details["response_error_fields"])
        self.assertEqual(details["manifest_label"], "NLI no manifest")
        self.assertIn("manifest_id", details)

    def test_non_nli_id_rejected(self):
        with self.assertRaises(ValueError):
            manifest_url_candidates("some-other-id")
        with self.assertRaises(ValueError):
            fetch_manifest("some-other-id", lambda url: self.manifest())


if __name__ == "__main__":
    unittest.main()
