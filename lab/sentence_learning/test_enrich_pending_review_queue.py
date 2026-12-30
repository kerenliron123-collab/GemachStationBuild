import unittest

from enrich_pending_review_queue import enrich_queue


def row(review_id, text):
    return {
        "review_id": review_id,
        "source_id": f"source-{review_id}",
        "domain": "tanakh",
        "status": "pending_human_review",
        "human_decision": None,
        "source_text": text,
        "proposed_text": text,
        "source_text_sha256": f"hash-{review_id}",
        "reference_status": "candidate_unverified",
        "reference_verified_in_source_api": False,
        "license": "CC-BY-SA",
    }


def result(review_id, verified=True, reasons=None):
    return {
        "review_id": review_id,
        "domain": "tanakh",
        "api_status": "reference_and_exact_version_verified" if verified else "requires_human_review",
        "is_ref": True,
        "normalized_reference": f"Genesis 1:{review_id[-1]}",
        "version_title_returned": "Edition A" if verified else None,
        "license_returned": "CC-BY-SA" if verified else None,
        "structure_matches": verified,
        "license_matches": verified,
        "source_text_matches_exactly": verified,
        "verified_against_ref_and_exact_version": verified,
        "failure_reasons": reasons or ([] if verified else ["api_segment_text_differs_from_corpus_source"]),
        "version_source_matches": verified,
        "version_source_resolved": "https://example.org/source" if verified else None,
    }


class EnrichPendingQueueTests(unittest.TestCase):
    def test_marks_api_verified_and_unresolved_without_approving(self):
        source_rows = [row("review-1", "מקור אחד"), row("review-2", "מקור שני")]
        original_texts = [x["source_text"] for x in source_rows]
        report = {
            "status": "source_reference_validation_completed",
            "results": [result("review-1", True), result("review-2", False)],
        }
        enriched, summary = enrich_queue(source_rows, report)

        self.assertEqual(enriched[0]["reference_status"], "api_verified_exact_reference_edition_license_and_text")
        self.assertTrue(enriched[0]["reference_verified_in_source_api"])
        self.assertIn("Sefaria API verified", enriched[0]["api_validation_note"])
        self.assertIn("not approved memory", enriched[0]["api_validation_note"])
        self.assertIn("verification passed", enriched[0]["approval_note"])
        self.assertTrue(enriched[0]["reference_attribution_matches"])
        self.assertEqual(enriched[0]["canonical_attribution_url"], "https://example.org/source")
        self.assertNotIn("reference candidate is not verified", enriched[0]["approval_note"])
        self.assertFalse(enriched[1]["reference_verified_in_source_api"])
        self.assertIn("did not fully verify", enriched[1]["api_validation_note"])
        self.assertIn("not approved memory", enriched[1]["api_validation_note"])
        self.assertIn("verification is incomplete", enriched[1]["approval_note"])
        self.assertFalse(enriched[1]["reference_attribution_matches"])
        self.assertNotIn("reference candidate is not verified", enriched[1]["approval_note"])
        self.assertEqual(enriched[1]["reference_validation_reasons"], ["api_segment_text_differs_from_corpus_source"])
        self.assertEqual([x["source_text"] for x in enriched], original_texts)
        self.assertEqual([x["proposed_text"] for x in enriched], original_texts)
        self.assertTrue(all(x["status"] == "pending_human_review" for x in enriched))
        self.assertTrue(all(x["human_decision"] is None for x in enriched))
        self.assertEqual(summary["api_verified_reference_and_exact_version_count"], 1)
        self.assertEqual(summary["requires_human_reference_review_count"], 1)
        self.assertEqual(summary["approved_memory_records_created"], 0)
        self.assertFalse(summary["source_texts_modified"])
        self.assertFalse(summary["original_queue_modified"])

    def test_rejects_failed_validation_report(self):
        with self.assertRaisesRegex(ValueError, "not a completed"):
            enrich_queue([row("review-1", "מקור")], {"status": "failed", "results": []})

    def test_rejects_validation_report_with_missing_queue_review(self):
        with self.assertRaisesRegex(ValueError, "missing for source queue review IDs"):
            enrich_queue(
                [row("review-1", "מקור")],
                {"status": "source_reference_validation_completed", "results": []},
            )

    def test_rejects_unmatched_validation_result(self):
        with self.assertRaisesRegex(ValueError, "absent from the source queue"):
            enrich_queue(
                [row("review-1", "מקור")],
                {"status": "source_reference_validation_completed", "results": [result("other")]},
            )

    def test_never_accepts_queue_rows_with_existing_human_decision(self):
        source = row("review-1", "מקור")
        source["human_decision"] = "approved"
        with self.assertRaisesRegex(ValueError, "already has a human decision"):
            enrich_queue(
                [source],
                {"status": "source_reference_validation_completed", "results": [result("review-1")]},
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
