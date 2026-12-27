import hashlib
import unittest

from validate_public_domain_training_candidates import validate_candidates


def candidate(candidate_id="tanakh-genesis", domain="tanakh"):
    text = "א\nב"
    return {
        "candidate_id": candidate_id,
        "domain": domain,
        "work": "Genesis" if domain == "tanakh" else "Shulchan Arukh",
        "reference": "Genesis" if domain == "tanakh" else "Shulchan Arukh, Orach Chayim",
        "edition": "Tanach with Text Only" if domain == "tanakh" else "Lemberg print, 1893",
        "license": "Public Domain",
        "license_evidence": "Sefaria exact-version Texts API returned Public Domain",
        "source_url": "https://example.org/source",
        "version_source_url": "https://example.org/version",
        "source_text": text,
        "source_text_structure": [["א", "ב"]],
        "reference_structure": {
            "node_type": "JaggedArrayNode",
            "depth": 2,
            "section_names": ["Chapter", "Verse"] if domain == "tanakh" else ["Siman", "Seif"],
            "address_types": ["Perek", "Pasuk"] if domain == "tanakh" else ["Siman", "Seif"],
        },
        "source_text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "source_language": "he",
        "source_segment_count": 2,
        "source_character_count": len(text),
        "api_reference_verified": True,
        "api_exact_version_found": True,
        "api_license_matches": True,
        "api_language_matches": True,
        "source_text_returned_from_exact_api_version": True,
        "human_review_status": "pending_source_and_rights_review",
        "training_rights_verified": False,
        "training_authorized": False,
        "dataset_imported": False,
        "model_weights_changed": False,
        "source_group_id": candidate_id,
    }


class PublicDomainCandidatePreflightTests(unittest.TestCase):
    def test_exact_pd_candidate_passes_but_is_not_training_authorized(self):
        report, rows = validate_candidates([candidate()])
        self.assertEqual(report["metadata_precheck_passed_count"], 1)
        self.assertEqual(report["segment_count"], 2)
        self.assertEqual(report["training_authorized_count"], 0)
        self.assertFalse(rows[0]["training_authorized"])
        self.assertIn("pending_jurisdiction_and_source_review", rows[0]["status"])

    def test_shulchan_aruch_is_a_distinct_supported_domain(self):
        report, rows = validate_candidates([candidate(domain="shulchan_aruch")])
        self.assertEqual(report["counts_by_domain"], {"shulchan_aruch": 1})
        self.assertEqual(report["segment_counts_by_domain"], {"shulchan_aruch": 2})
        self.assertFalse(rows[0]["dataset_imported"])

    def test_cc_or_noncommercial_record_is_not_in_pd_route(self):
        row = candidate()
        row["license"] = "CC-BY-SA"
        report, results = validate_candidates([row])
        self.assertEqual(report["metadata_precheck_failed_count"], 1)
        self.assertIn("license_not_exact_public_domain", results[0]["reasons"])

    def test_missing_exact_version_api_flag_is_blocked(self):
        row = candidate()
        row["api_exact_version_found"] = False
        report, results = validate_candidates([row])
        self.assertEqual(report["metadata_precheck_failed_count"], 1)
        self.assertIn("required_api_evidence_api_exact_version_found_missing", results[0]["reasons"])

    def test_mixed_commentary_requires_separate_layer_review(self):
        row = candidate()
        row["requires_text_layer_separation"] = True
        row["content_layer"] = "mixed_commentary"
        report, results = validate_candidates([row])
        self.assertEqual(report["metadata_precheck_failed_count"], 1)
        self.assertIn("mixed_content_requires_layer_separation", results[0]["reasons"])
        self.assertIn("mixed_commentary_not_eligible_as_base_text", results[0]["reasons"])

    def test_duplicate_ids_are_blocked(self):
        first = candidate()
        second = candidate()
        report, results = validate_candidates([first, second])
        self.assertEqual(report["metadata_precheck_failed_count"], 1)
        self.assertIn("duplicate_candidate_id", results[1]["reasons"])

    def test_invalid_nested_text_hash_fails_closed(self):
        row = candidate()
        row["source_text_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "parent source SHA-256 mismatch"):
            validate_candidates([row])


if __name__ == "__main__":
    unittest.main(verbosity=2)
