import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "lab" / "sentence_learning"

class BlindEvaluationSplitIsolationTests(unittest.TestCase):
    def test_current_permissions_are_exactly_classified(self):
        manifest = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        clean = manifest["current_permissions_review"]["clean_existing_permissions"]
        blocked = manifest["current_permissions_review"]["blocked_existing_permissions"]
        self.assertEqual(manifest["current_permissions_review"]["approved_permission_records"], 17)
        self.assertEqual(len(clean), 3)
        self.assertEqual(len(blocked), 14)
        ids = [row["source_id"] for row in clean + blocked]
        self.assertEqual(len(ids), len(set(ids)))

    def test_only_split_clean_current_permissions_are_allowlisted(self):
        manifest = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        clean = {row["source_id"] for row in manifest["current_permissions_review"]["clean_existing_permissions"]}
        blocked = {row["source_id"] for row in manifest["current_permissions_review"]["blocked_existing_permissions"]}
        self.assertEqual(len(clean), 3)
        self.assertEqual(len(blocked), 14)
        self.assertFalse(clean & blocked)
        self.assertNotIn("rambam-01d3a81648ce5276f727", clean)

    def test_new_candidates_are_pending_not_active_permissions(self):
        request_path = LAB / "blind_evaluation_split_clean_candidate_requests.jsonl"
        rows = [json.loads(line) for line in request_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual(len(rows), 18)
        self.assertTrue(all(row["request_status"] == "pending_user_decision" for row in rows))
        self.assertTrue(all(row["requires_separate_explicit_user_approval"] is True for row in rows))
        self.assertTrue(all(row["source_checks"]["source_text_checked"] is True for row in rows))
        self.assertTrue(all(row["source_page_review_status"] == "unreviewed" for row in rows))
        self.assertTrue(all(row["source_authority_review_status"] == "pending_rights_clearance; secondary_torat_emet_witness_recorded" for row in rows))
        self.assertEqual(sum(row["primary_print_scan_authority_status"] == "verified" for row in rows), 9)
        self.assertEqual(sum(row["primary_print_scan_authority_status"] == "pending" for row in rows), 5)
        self.assertTrue(all(row["source_text_section"] == "דפוס" for row in rows))
        self.assertTrue(all(row["secondary_witness"]["sefaria_metadata_license"] == "Public Domain" for row in rows))
        self.assertTrue(all(row["secondary_witness"]["rights_conflict"] is True for row in rows))
        self.assertTrue(all(row["secondary_witness"]["license"].startswith("CC-BY-NC-SA-2.5") for row in rows))
        self.assertTrue(all(row["secondary_witness"]["is_source"] is True for row in rows))
        self.assertTrue(all(row["secondary_witness"]["is_primary"] is True for row in rows))
        self.assertTrue(all(row["secondary_witness"]["normalized_similarity_pct"] >= 95 for row in rows))
        self.assertTrue(all(row["secondary_witness"]["authority_use"] == "secondary_witness_only; rights_pending" for row in rows))
        self.assertTrue(all(row["runtime_retrieval_allowed"] is False for row in rows))
        self.assertTrue(all(row["sft_eligible"] is False and row["lora_eligible"] is False for row in rows))

    def test_candidate_manifest_contains_no_plaintext_or_answer_material(self):
        manifest = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        serialized = json.dumps(manifest, ensure_ascii=False).casefold()
        self.assertNotIn('"source_text"', serialized)
        self.assertNotIn('"answer_key"', serialized)
        self.assertNotIn('"candidate_text"', serialized)

    def test_previously_named_non_holdout_sources_remain_excluded(self):
        manifest = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        exclusions = {row["reference"]: row for row in manifest["named_exclusions"]}
        bava = exclusions["Bava Metzia 27a:1"]
        kiddushin = exclusions["Jerusalem Talmud Kiddushin Chapter 1 — Leiden Or. 4720"]
        self.assertFalse(bava["separate_private_blind_evaluation_permission"])
        self.assertFalse(bava["private_blind_holdout_eligible"])
        self.assertTrue(bava["exact_train_overlap"])
        self.assertFalse(kiddushin["separate_private_blind_evaluation_permission"])
        self.assertFalse(kiddushin["private_blind_holdout_eligible"])
        self.assertEqual(kiddushin["public_question_overlap_count"], 4)

    def test_slaves_1_6_source_hash_metadata_was_corrected(self):
        candidates = json.loads((LAB / "blind_evaluation_split_clean_candidates.json").read_text(encoding="utf-8"))["clean_candidates"]
        row = next(item for item in candidates if item["reference"] == "Mishneh Torah, Slaves 1:6")
        self.assertEqual(row["source_text_sha256"], "b2054f29d22df405d26209f31d2a52c061467168870989a0cb045e614893e01f")
        self.assertEqual(row["source_text_length"], 645)
        self.assertEqual(row["source_page_oldid"], "2722808")
        self.assertEqual(row["source_text_section"], "דפוס")
        self.assertEqual(row["source_page_review_status"], "unreviewed")


    def test_torat_emet_alternatives_are_split_clean_but_rights_pending(self):
        path = LAB / "blind_evaluation_torat_emet_candidate_permission_requests.jsonl"
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual(len(rows), 17)
        self.assertTrue(all(row["request_status"] == "pending_rights_clearance" for row in rows))
        self.assertTrue(all(row["rights_conflict"] is True for row in rows))
        self.assertTrue(all(row["sefaria_export_license"] == "Public Domain" for row in rows))
        self.assertTrue(all(row["conservative_upstream_license"] == "CC-BY-NC-SA-2.5" for row in rows))
        self.assertTrue(all(row["source_checks"]["license_checked"] is False for row in rows))
        self.assertTrue(all(row["requires_separate_explicit_user_approval"] is True for row in rows))
        self.assertTrue(all(row["evaluation_permission_granted"] is False for row in rows))
        self.assertTrue(all(row["private_blind_holdout_eligible"] is False for row in rows))
        self.assertTrue(all(row["runtime_retrieval_allowed"] is False for row in rows))
        self.assertTrue(all(row["sft_eligible"] is False and row["lora_eligible"] is False for row in rows))

    def test_torat_emet_overlap_result_is_17_clean_and_one_excluded(self):
        audit = json.loads((LAB / "blind_evaluation_torat_emet_split_audit.json").read_text(encoding="utf-8"))
        self.assertEqual(audit["candidates_scanned"], 18)
        self.assertEqual(audit["split_clean_candidates"], 17)
        self.assertEqual(audit["split_overlapping_candidates"], 1)
        self.assertFalse(audit["answer_key_included_or_read"])
        self.assertEqual(audit["excluded_candidates"][0]["reference"], "Mishneh Torah, Slaves 1:1")
        self.assertEqual(audit["rights"]["evaluation_permissions_granted"], 0)
        self.assertEqual(audit["rights"]["rights_clearance_pending"], 17)


    def test_primary_print_scan_verification_is_recorded_without_granting_eval_permission(self):
        path = LAB / "blind_evaluation_split_clean_candidate_requests.jsonl"
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        verified = [row for row in rows if row["print_scan_verification_status"] == "verified"]
        variants = [row for row in rows if row["print_scan_verification_status"] == "verified_with_orthographic_variants"]
        pending = [row for row in rows if row["print_scan_verification_status"] == "pending"]
        all_verified = verified + variants
        self.assertEqual(len(rows), 18)
        self.assertEqual(len(verified), 9)
        self.assertEqual(len(variants), 4)
        self.assertEqual(len(pending), 5)
        self.assertTrue(all(row["primary_print_scan_authority_status"] == "verified" for row in verified))
        self.assertTrue(all(row["primary_print_scan_authority_status"] == "verified_with_orthographic_variants" for row in variants))
        self.assertTrue(all(row["primary_print_scan_authority_status"] == "pending" for row in pending))
        self.assertEqual(sum(row["primary_print_scan_evidence"]["wikisource_scan_page_status"] == "proofread" for row in all_verified), 5)
        self.assertEqual(sum(row["primary_print_scan_evidence"]["wikisource_scan_page_status"] == "not_proofread" for row in all_verified), 8)
        self.assertTrue(all(row["primary_print_scan_evidence"]["scan_image_visually_compared"] is True for row in all_verified))
        self.assertTrue(all(row["primary_print_scan_evidence"]["source_file_commons_license"] == "Public Domain" for row in all_verified))
        self.assertTrue(all(row["primary_print_scan_evidence"]["transcription_license"] == "CC BY-SA 4.0" for row in all_verified))
        self.assertTrue(all(row["request_status"] == "pending_user_decision" for row in rows))
        self.assertTrue(all(row["evaluation_permission_granted"] is False for row in rows))
        self.assertTrue(all(row["runtime_retrieval_allowed"] is False for row in rows))
        self.assertTrue(all(row["sft_eligible"] is False and row["lora_eligible"] is False for row in rows))

    def test_print_scan_verification_does_not_change_holdout_authorization_count(self):
        manifest = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        gate = manifest["quality_gate"]
        self.assertEqual(gate["current_clean_authorized_sources"], 3)
        self.assertFalse(gate["evaluation_gate_passed"])
        self.assertEqual(manifest["candidate_alternatives"]["print_scan_verification"]["evaluation_permissions_granted_for_these_candidates"], 0)


    def test_prayer_candidates_have_print_scan_location_but_keep_variant_and_permission_flags(self):
        path = LAB / "blind_evaluation_split_clean_candidate_requests.jsonl"
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        prayer = [row for row in rows if row["reference"].startswith("Mishneh Torah, Prayer and the Priestly Blessing 1:")]
        self.assertEqual(len(prayer), 4)
        self.assertTrue(all(row["print_scan_verification_status"] == "verified_with_orthographic_variants" for row in prayer))
        self.assertTrue(all(row["primary_print_scan_authority_status"] == "verified_with_orthographic_variants" for row in prayer))
        self.assertTrue(all(row["primary_print_scan_evidence"]["scan_page_index"] in (156, 157) for row in prayer))
        self.assertTrue(all(row["primary_print_scan_evidence"]["wikisource_scan_page_status"] == "not_proofread" for row in prayer))
        self.assertTrue(all("character-for-character identity" in row["primary_print_scan_evidence"]["comparison_note"] for row in prayer))
        self.assertTrue(all(row["evaluation_permission_granted"] is False for row in prayer))
        self.assertTrue(all(row["runtime_retrieval_allowed"] is False and row["sft_eligible"] is False and row["lora_eligible"] is False for row in prayer))

    def test_quality_gate_stays_blocked_until_20_clean_authorized_sources(self):
        manifest = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        gate = manifest["quality_gate"]
        self.assertEqual(gate["minimum_paired_sources"], 20)
        self.assertEqual(gate["current_clean_authorized_sources"], 3)
        self.assertFalse(gate["evaluation_gate_passed"])
        self.assertFalse(gate["positive_quality_claim_allowed"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
