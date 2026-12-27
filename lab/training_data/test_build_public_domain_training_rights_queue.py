import hashlib
import unittest

from build_public_domain_training_rights_queue import build_public_domain_rights_queue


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


class PublicDomainTrainingRightsQueueTests(unittest.TestCase):
    def test_candidate_becomes_pending_pd_review_record_not_authorization(self):
        queue, summary = build_public_domain_rights_queue([candidate()])
        self.assertEqual(summary["queue_count"], 1)
        self.assertEqual(summary["training_authorized_count"], 0)
        self.assertFalse(summary["dataset_created"])
        self.assertEqual(queue[0]["training_decision"], "pending_public_domain_basis_review")
        self.assertFalse(queue[0]["eligible_for_independent_pd_basis_review"])
        self.assertFalse(queue[0]["training_authorized"])
        self.assertFalse(queue[0]["dataset_imported"])
        self.assertEqual(queue[0]["source_text_sha256"], candidate()["source_text_sha256"])
        self.assertTrue(queue[0]["candidate_manifest_evidence_sha256"])

    def test_tanakh_and_shulchan_aruch_stay_in_separate_domains(self):
        queue, summary = build_public_domain_rights_queue([
            candidate("tanakh-1", "tanakh"),
            candidate("shulchan-1", "shulchan_aruch"),
        ])
        self.assertEqual(summary["queue_counts_by_domain"], {"shulchan_aruch": 1, "tanakh": 1})
        self.assertEqual({row["domain"] for row in queue}, {"tanakh", "shulchan_aruch"})

    def test_cc_license_cannot_enter_public_domain_queue(self):
        row = candidate()
        row["license"] = "CC-BY-SA"
        with self.assertRaisesRegex(ValueError, "failed preflight"):
            build_public_domain_rights_queue([row])

    def test_hash_mismatch_fails_closed(self):
        row = candidate()
        row["source_text"] = "נוסח אחר"
        with self.assertRaisesRegex(ValueError, "parent source SHA-256 mismatch"):
            build_public_domain_rights_queue([row])

    def test_duplicate_candidate_ids_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "failed preflight"):
            build_public_domain_rights_queue([candidate(), candidate()])


    def test_exact_nli_rights_conflict_is_blocked_from_pd_review(self):
        row = candidate("shulchan-aruch-cm-full-lemberg-1898", "shulchan_aruch")
        audit = {
            "candidate_id": row["candidate_id"],
            "edition": row["edition"],
            "source_text_sha256": row["source_text_sha256"],
            "external_review_status": "blocked_exact_source_rights_conflict",
            "sefaria_vs_nli_rights_conflict": True,
            "nli_record_rights_status": "copyright_restricted_no_license",
            "nli_canonical_record_id": "NNL_ALEPH990020977730205171",
            "blockers": ["NLI exact source record is marked copyright restricted."],
            "evidence_urls": ["https://www.nli.org.il/he/books/NNL_ALEPH990020977730205171/NLI"],
        }
        queue, summary = build_public_domain_rights_queue([row], [audit])
        self.assertEqual(queue[0]["training_decision"], "blocked_source_rights_conflict")
        self.assertFalse(queue[0]["eligible_for_independent_pd_basis_review"])
        self.assertEqual(summary["source_rights_conflict_count"], 1)
        self.assertFalse(queue[0]["training_authorized"])
        self.assertEqual(summary["training_authorized_count"], 0)

    def test_pd_record_with_free_use_but_commentaries_remains_pending_layer_review(self):
        row = candidate("shulchan-aruch-oc-full-maginei-1893", "shulchan_aruch")
        audit = {
            "candidate_id": row["candidate_id"],
            "edition": row["edition"],
            "source_text_sha256": row["source_text_sha256"],
            "external_review_status": "pending_exact_edition_and_base_layer_review",
            "sefaria_vs_nli_rights_conflict": False,
            "nli_record_rights_status": "public_domain_unrestricted",
            "nli_canonical_record_id": "NNL_ALEPH990020840800205171",
            "blockers": ["The NLI record includes multiple commentaries; the base layer and print year remain pending."],
            "evidence_urls": ["https://www.nli.org.il/he/books/NNL_ALEPH990020840800205171/NLI"],
        }
        queue, summary = build_public_domain_rights_queue([row], [audit])
        self.assertEqual(queue[0]["training_decision"], "pending_public_domain_basis_review")
        self.assertTrue(queue[0]["eligible_for_independent_pd_basis_review"])
        self.assertEqual(summary["eligible_for_independent_pd_basis_review_count"], 1)
        self.assertEqual(summary["pending_exact_edition_and_layer_review_count"], 1)
        self.assertFalse(queue[0]["training_authorized"])

    def test_source_audit_hash_and_edition_must_match_candidate(self):
        row = candidate("shulchan-aruch-yd-full-ashlei-1888", "shulchan_aruch")
        audit = {
            "candidate_id": row["candidate_id"],
            "edition": row["edition"],
            "source_text_sha256": "0" * 64,
            "external_review_status": "pending_exact_edition_and_base_layer_review",
            "sefaria_vs_nli_rights_conflict": False,
            "nli_record_rights_status": "public_domain_unrestricted",
        }
        with self.assertRaisesRegex(ValueError, "text hash mismatch"):
            build_public_domain_rights_queue([row], [audit])

    def test_rights_conflict_cannot_be_downgraded_to_pending(self):
        row = candidate("shulchan-aruch-cm-full-lemberg-1898", "shulchan_aruch")
        audit = {
            "candidate_id": row["candidate_id"],
            "edition": row["edition"],
            "source_text_sha256": row["source_text_sha256"],
            "external_review_status": "pending_exact_edition_and_base_layer_review",
            "sefaria_vs_nli_rights_conflict": True,
            "nli_record_rights_status": "copyright_restricted_no_license",
        }
        with self.assertRaisesRegex(ValueError, "Rights conflict must remain blocked"):
            build_public_domain_rights_queue([row], [audit])


    def test_orach_chaim_two_part_lemberg_1893_coverage_evidence_is_preserved(self):
        row = candidate("shulchan-aruch-oc-full-maginei-1893", "shulchan_aruch")
        audit = {
            "candidate_id": row["candidate_id"],
            "edition": row["edition"],
            "source_text_sha256": row["source_text_sha256"],
            "external_review_status": "pending_exact_edition_and_base_layer_review",
            "sefaria_vs_nli_rights_conflict": False,
            "nli_record_rights_status": "public_domain_unrestricted",
            "nli_canonical_record_id": "NNL_ALEPH990020840800205171",
            "bibliographic_evidence": [
                {"part": 1, "siman_start": 1, "siman_end": 416, "edition": "Lemberg, 1893"},
                {"part": 2, "siman_start": 417, "siman_end": 697, "edition": "Lemberg, 1893"},
            ],
            "text_coverage": {"first_siman": 1, "last_siman": 697, "missing_simanim": []},
            "blockers": ["Exact NLI scan identity and base-text layer remain pending."],
            "evidence_urls": ["https://www.nli.org.il/he/books/NNL_ALEPH990020840800205171/NLI"],
        }
        queue, summary = build_public_domain_rights_queue([row], [audit])
        self.assertTrue(queue[0]["eligible_for_independent_pd_basis_review"])
        self.assertEqual(queue[0]["source_text_coverage_audit"]["missing_simanim"], [])
        self.assertEqual(
            [(x["siman_start"], x["siman_end"]) for x in queue[0]["external_bibliographic_evidence"]],
            [(1, 416), (417, 697)],
        )
        self.assertEqual(summary["training_authorized_count"], 0)
        self.assertFalse(queue[0]["training_authorized"])

    def test_yoreh_deah_part_records_and_siman_169_gap_are_preserved(self):
        row = candidate("shulchan-aruch-yd-full-ashlei-1888", "shulchan_aruch")
        audit = {
            "candidate_id": row["candidate_id"],
            "edition": row["edition"],
            "source_text_sha256": row["source_text_sha256"],
            "external_review_status": "pending_exact_edition_and_base_layer_review",
            "sefaria_vs_nli_rights_conflict": False,
            "nli_record_rights_status": "public_domain_unrestricted",
            "nli_canonical_record_id": "NNL_ALEPH990020977650205171",
            "bibliographic_evidence": [
                {"part": 1, "record_id": "NNL_ALEPH990020976550205171"},
                {"part": 2, "record_id": "NNL_ALEPH990020977650205171", "year": 1888},
            ],
            "text_coverage": {"first_siman": 1, "last_siman": 403, "missing_simanim": [169]},
            "blockers": ["Siman 169 is absent from the source text structure."],
        }
        queue, summary = build_public_domain_rights_queue([row], [audit])
        self.assertTrue(queue[0]["eligible_for_independent_pd_basis_review"])
        self.assertEqual(queue[0]["source_text_coverage_audit"]["missing_simanim"], [169])
        self.assertEqual(len(queue[0]["external_bibliographic_evidence"]), 2)
        self.assertEqual(queue[0]["training_decision"], "pending_public_domain_basis_review")
        self.assertFalse(queue[0]["training_authorized"])

    def test_scan_access_evidence_is_preserved_without_claiming_scan_verification(self):
        row = candidate("shulchan-aruch-yd-full-ashlei-1888", "shulchan_aruch")
        scan_review = {
            "status": "catalogue_confirms_open_viewer_scan_not_examined",
            "rsl_catalogue_record_id": "01008884803",
            "rsl_catalogue_year": 1888,
            "rsl_catalogue_part": 2,
            "rsl_catalogue_extent": "292, 38 leaves",
            "reader_url_resolved": False,
            "pages_inspected": 0,
            "title_page_verified": False,
            "imprint_year_verified_from_scan": False,
            "base_text_layer_verified": False,
            "commentary_layer_separation_verified": False,
        }
        audit = {
            "candidate_id": row["candidate_id"],
            "edition": row["edition"],
            "source_text_sha256": row["source_text_sha256"],
            "external_review_status": "pending_exact_edition_and_base_layer_review",
            "sefaria_vs_nli_rights_conflict": False,
            "nli_record_rights_status": "public_domain_unrestricted",
            "scan_access_review": scan_review,
        }
        queue, summary = build_public_domain_rights_queue([row], [audit])
        self.assertEqual(queue[0]["scan_access_review"], scan_review)
        self.assertEqual(summary["scan_review_records_with_evidence_count"], 1)
        self.assertEqual(summary["scan_pages_inspected_count"], 0)
        self.assertEqual(summary["scan_title_pages_verified_count"], 0)
        self.assertEqual(queue[0]["training_decision"], "pending_public_domain_basis_review")
        self.assertFalse(queue[0]["training_authorized"])
        self.assertFalse(summary["dataset_created"])
        self.assertFalse(summary["model_weights_changed"])

    def test_external_title_page_previews_and_combined_digital_locator_are_preserved(self):
        oc = candidate("shulchan-aruch-oc-full-maginei-1893", "shulchan_aruch")
        yd = candidate("shulchan-aruch-yd-full-ashlei-1888", "shulchan_aruch")
        oc_audit = {
            "candidate_id": oc["candidate_id"], "edition": oc["edition"], "source_text_sha256": oc["source_text_sha256"],
            "external_review_status": "pending_exact_edition_and_base_layer_review",
            "sefaria_vs_nli_rights_conflict": False, "nli_record_rights_status": "public_domain_unrestricted",
            "bibliographic": [{"part": 1, "siman_start": 1, "siman_end": 416}, {"part": 2, "siman_start": 417, "siman_end": 697}],
            "external_scan_title_page_evidence": [
                {"part": 1, "printed_edition_year": 1893, "title_page_visual_inspection": True, "pdf_downloaded_and_rehashed": False, "text_to_scan_match_verified": False},
                {"part": 2, "printed_edition_year": 1893, "title_page_visual_inspection": True, "pdf_downloaded_and_rehashed": False, "text_to_scan_match_verified": False},
            ],
            "scan_access_review": {"pages_inspected": 0, "title_page_verified": False},
        }
        yd_audit = {
            "candidate_id": yd["candidate_id"], "edition": yd["edition"], "source_text_sha256": yd["source_text_sha256"],
            "external_review_status": "pending_exact_edition_and_base_layer_review",
            "sefaria_vs_nli_rights_conflict": False, "nli_record_rights_status": "public_domain_unrestricted",
            "digital_locator_findings": {
                "interpretation": "probable_combined_168_169_digital_locator_not_verified_against_physical_scan",
                "physical_scan_match_verified": False,
                "independent_digital_witness": {"combined_siman_168_section_count": 27},
            },
            "text_coverage": {"first_siman": 1, "last_siman": 403, "missing_simanim": [169]},
        }
        queue, summary = build_public_domain_rights_queue([oc, yd], [oc_audit, yd_audit])
        by_id = {item["candidate_id"]: item for item in queue}
        oc_row = by_id["shulchan-aruch-oc-full-maginei-1893"]
        self.assertEqual([(x["part"], x["siman_start"], x["siman_end"]) for x in oc_row["external_bibliographic_evidence"]], [(1, 1, 416), (2, 417, 697)])
        self.assertEqual(len(oc_row["external_scan_title_page_evidence"]), 2)
        self.assertEqual(summary["external_scan_title_page_previews_visually_inspected_count"], 2)
        self.assertEqual(summary["external_scan_title_page_imprints_1893_count"], 2)
        self.assertEqual(summary["external_scan_pdf_bytes_verified_count"], 0)
        self.assertEqual(summary["external_candidate_text_to_scan_matches_verified_count"], 0)
        self.assertEqual(summary["combined_digital_locator_findings_count"], 1)
        self.assertEqual(by_id["shulchan-aruch-yd-full-ashlei-1888"]["source_text_coverage_audit"]["missing_simanim"], [169])
        self.assertEqual(summary["training_authorized_count"], 0)
        self.assertFalse(summary["dataset_created"])

    def test_alternative_scan_thumbnail_review_is_not_an_exact_edition_match(self):
        row = candidate("shulchan-aruch-cm-full-lemberg-1898", "shulchan_aruch")
        audit = {
            "candidate_id": row["candidate_id"], "edition": row["edition"], "source_text_sha256": row["source_text_sha256"],
            "external_review_status": "blocked_exact_source_rights_conflict",
            "sefaria_vs_nli_rights_conflict": True, "nli_record_rights_status": "copyright_restricted_no_license",
            "alternative_scan_review": {"evidence_level": "interior_page_thumbnails_only", "exact_match_to_lemberg_1898_verified": False},
            "blockers": ["Exact-source conflict remains unresolved."],
        }
        queue, summary = build_public_domain_rights_queue([row], [audit])
        self.assertEqual(queue[0]["training_decision"], "blocked_source_rights_conflict")
        self.assertEqual(queue[0]["alternative_scan_review"]["evidence_level"], "interior_page_thumbnails_only")
        self.assertEqual(summary["alternative_scan_interior_thumbnail_only_reviews_count"], 1)
        self.assertFalse(queue[0]["training_authorized"])

    def test_choshen_mishpat_preserves_pd_alternatives_and_noncommercial_exclusion(self):
        row = candidate("shulchan-aruch-cm-full-lemberg-1898", "shulchan_aruch")
        audit = {
            "candidate_id": row["candidate_id"],
            "edition": row["edition"],
            "source_text_sha256": row["source_text_sha256"],
            "external_review_status": "blocked_exact_source_rights_conflict",
            "sefaria_vs_nli_rights_conflict": True,
            "nli_record_rights_status": "copyright_restricted_no_license",
            "alternative_pd_scan_candidates": [
                {
                    "nli_record_id": "NNL_ALEPH990020846100205171",
                    "rights_status": "public_domain_unrestricted",
                    "thumbnail_asset_id": "FL250465272",
                    "catalogue_imprint_year_present": False,
                    "full_scan_pages_inspected": 0,
                    "edition_year_verified_from_scan": False,
                    "text_match_verified": False,
                },
                {
                    "nli_record_id": "NNL_ALEPH990020845910205171",
                    "rights_status": "public_domain_unrestricted",
                    "reader_control": "לקריאה מקוונת",
                    "reader_url_resolved": False,
                    "catalogue_imprint_year_present": False,
                    "pages_inspected": 0,
                    "edition_year_verified_from_scan": False,
                    "text_match_verified": False,
                },
                {
                    "nli_record_id": "NNL_ALEPH990020698480205171",
                    "rights_status": "public_domain_unrestricted",
                    "thumbnail_asset_id": "FL240889428",
                    "catalogue_imprint_year_present": False,
                    "full_scan_pages_inspected": 0,
                    "edition_year_verified_from_scan": False,
                    "text_match_verified": False,
                },
                {
                    "nli_record_id": "NNL_ALEPH990013055810205171",
                    "rights_status": "public_domain_unrestricted",
                    "catalogue_imprint_year_present": False,
                    "edition_year_verified_from_scan": False,
                    "text_match_verified": False,
                },
            ],
            "excluded_alternative_records": [
                {"nli_record_id": "NNL_ALEPH990020845870205171", "rights_status": "public_domain_noncommercial_only"},
                {"nli_record_id": "NNL_ALEPH990021078850205171", "rights_status": "public_domain_noncommercial_only"}
            ],
            "blockers": ["Resolve exact-source rights conflict."],
        }
        queue, summary = build_public_domain_rights_queue([row], [audit])
        self.assertEqual(queue[0]["training_decision"], "blocked_source_rights_conflict")
        alternatives = {x["nli_record_id"]: x for x in queue[0]["alternative_pd_scan_candidates"]}
        self.assertEqual(
            set(alternatives),
            {
                "NNL_ALEPH990020846100205171",
                "NNL_ALEPH990020845910205171",
                "NNL_ALEPH990020698480205171",
                "NNL_ALEPH990013055810205171",
            },
        )
        self.assertEqual(alternatives["NNL_ALEPH990020846100205171"]["thumbnail_asset_id"], "FL250465272")
        self.assertEqual(alternatives["NNL_ALEPH990020698480205171"]["thumbnail_asset_id"], "FL240889428")
        for alternative in alternatives.values():
            self.assertFalse(alternative.get("edition_year_verified_from_scan", False))
            self.assertFalse(alternative.get("text_match_verified", False))
        self.assertEqual(queue[0]["training_decision"], "blocked_source_rights_conflict")
        excluded_ids = {x["nli_record_id"] for x in queue[0]["excluded_alternative_records"]}
        self.assertIn("NNL_ALEPH990020845870205171", excluded_ids)
        self.assertIn("NNL_ALEPH990021078850205171", excluded_ids)
        self.assertFalse(queue[0]["eligible_for_independent_pd_basis_review"])
        self.assertFalse(queue[0]["training_authorized"])


    def test_no_rights_evidence_or_jurisdiction_is_marked_complete_by_builder(self):
        queue, summary = build_public_domain_rights_queue([candidate()])
        self.assertIsNone(queue[0]["rights_basis"])
        self.assertIsNone(queue[0]["jurisdiction"])
        self.assertIsNone(queue[0]["external_evidence_reference"])
        self.assertEqual(summary["external_rights_evidence_verified_count"], 0)
        self.assertEqual(summary["jurisdiction_reviews_complete_count"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
