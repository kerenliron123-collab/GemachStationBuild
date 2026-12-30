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
        self.assertEqual(manifest["current_permissions_review"]["approved_permission_records"], 22)
        self.assertEqual(len(clean), 20)
        self.assertEqual(len(blocked), 2)
        ids = [row["source_id"] for row in clean + blocked]
        self.assertEqual(len(ids), len(set(ids)))

    def test_only_split_clean_current_permissions_are_allowlisted(self):
        manifest = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        clean = {row["source_id"] for row in manifest["current_permissions_review"]["clean_existing_permissions"]}
        blocked = {row["source_id"] for row in manifest["current_permissions_review"]["blocked_existing_permissions"]}
        self.assertEqual(len(clean), 20)
        self.assertEqual(len(blocked), 2)
        self.assertFalse(clean & blocked)
        self.assertNotIn("rambam-01d3a81648ce5276f727", clean)
        self.assertNotIn("rambam-cbd2cd997cb2aad9034c", clean)

    def test_split_clean_candidates_have_distinct_pending_and_approved_states(self):
        request_path = LAB / "blind_evaluation_split_clean_candidate_requests.jsonl"
        rows = [json.loads(line) for line in request_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        pending = [row for row in rows if row["request_status"] == "pending_user_decision"]
        approved = [row for row in rows if row["request_status"] == "approved_by_user"]
        self.assertEqual(len(rows), 18)
        self.assertEqual(len(pending), 13)
        self.assertEqual(len(approved), 5)
        self.assertTrue(all(row["requires_separate_explicit_user_approval"] is True for row in pending))
        self.assertTrue(all(row["requires_separate_explicit_user_approval"] is False for row in approved))
        self.assertTrue(all(row["source_checks"]["source_text_checked"] is True for row in rows))
        self.assertTrue(all(row["source_page_review_status"] == "unreviewed" for row in rows))
        self.assertTrue(all(row["source_authority_review_status"] == "pending_unreviewed_source_page" for row in pending))
        self.assertTrue(all(row["source_authority_review_status"] == "verified_against_proofread_print_scan_with_reprint_caveat" for row in approved))
        self.assertTrue(all(row["separate_blind_permission_status"] == "approved" for row in approved))
        self.assertTrue(all(row["source_approval_id"] and row["evaluation_permission_id"] and row["blind_evaluation_approval_id"] for row in approved))
        self.assertTrue(all(row["source_text_section"] == "דפוס" for row in rows))
        self.assertTrue(all(row["runtime_retrieval_allowed"] is False for row in rows))
        self.assertTrue(all(row["sft_eligible"] is False and row["lora_eligible"] is False for row in rows))


    def test_split_audit_candidate_text_status_matches_detailed_candidate_manifest(self):
        split_manifest = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        detailed_manifest = json.loads((LAB / "blind_evaluation_split_clean_candidates.json").read_text(encoding="utf-8"))
        split_rows = split_manifest["candidate_alternatives"]["split_clean_sources"]
        detailed_rows = detailed_manifest["clean_candidates"]
        detailed_by_id = {row["candidate_id"]: row for row in detailed_rows}
        self.assertEqual(len(split_rows), 18)
        self.assertEqual(len(detailed_rows), 18)
        self.assertEqual(set(row["candidate_id"] for row in split_rows), set(detailed_by_id))
        for row in split_rows:
            detailed = detailed_by_id[row["candidate_id"]]
            for field in (
                "source_text_sha256",
                "source_text_checked",
                "source_text_verification_status",
                "source_page_review_status",
                "source_authority_review_status",
                "print_scan_verification_status",
                "primary_print_scan_authority_status",
            ):
                self.assertEqual(row.get(field), detailed.get(field), f"{row['candidate_id']}: {field}")
        pending = [row for row in split_rows if row["separate_blind_permission_status"] == "pending_user_decision"]
        approved = [row for row in split_rows if row["separate_blind_permission_status"] == "approved"]
        self.assertEqual(len(pending), 13)
        self.assertEqual(len(approved), 5)
        self.assertTrue(all(row["source_text_checked"] is True for row in pending + approved))
        self.assertTrue(all(row["source_page_review_status"] == "unreviewed" for row in pending + approved))
        self.assertTrue(all(row["source_authority_review_status"] == "pending_unreviewed_source_page" for row in pending))
        self.assertTrue(all(row["requires_separate_explicit_user_approval"] is True for row in pending))
        self.assertEqual(split_manifest["candidate_alternatives"]["source_page_reviewed_count"], 0)
        self.assertEqual(split_manifest["candidate_alternatives"]["source_authority_review_pending_count"], 13)
        reconciliation = split_manifest["candidate_alternatives"]["candidate_text_status_reconciliation"]
        self.assertEqual(reconciliation["permissions_created_by_reconciliation"], 0)
        self.assertFalse(reconciliation["training_or_runtime_rights_changed"])


    def test_slaves_candidates_name_volume_iv_but_do_not_claim_page_verification(self):
        request_path = LAB / "blind_evaluation_split_clean_candidate_requests.jsonl"
        requests = [json.loads(line) for line in request_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        slaves = [row for row in requests if row["work"] == "Mishneh Torah, Slaves"]
        self.assertEqual(len(slaves), 5)
        expected_refs = {
            "Mishneh Torah, Slaves 1:1",
            "Mishneh Torah, Slaves 1:2",
            "Mishneh Torah, Slaves 1:4",
            "Mishneh Torah, Slaves 1:5",
            "Mishneh Torah, Slaves 1:6",
        }
        self.assertEqual({row["reference"] for row in slaves}, expected_refs)
        for row in slaves:
            evidence = row["primary_print_scan_evidence"]
            self.assertEqual(row["print_scan_verification_status"], "pending")
            self.assertEqual(row["primary_print_scan_authority_status"], "pending")
            self.assertEqual(evidence["status"], "pending")
            self.assertIn("כרך רביעי", evidence["source_file"])
            self.assertEqual(evidence["source_file_page_count_pdf"], 904)
            self.assertEqual(evidence["archive_item_page_count"], 906)
            self.assertIsNone(evidence["scan_page_index"])
            self.assertFalse(evidence["image_visually_compared"])
            self.assertEqual(evidence["page_mapping_status"], "pending")
            self.assertEqual(row["source_authority_review_status"], "pending_unreviewed_source_page")
            self.assertEqual(row["separate_blind_permission_status"], "pending_user_decision")
        isolation = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        volume_iv = isolation["candidate_alternatives"]["print_scan_verification"]["source_files_by_volume"]["volume_iv"]
        self.assertEqual(volume_iv["candidate_count"], 5)
        self.assertEqual(volume_iv["mapped_slave_candidate_pages"], 0)
        self.assertFalse(isolation["quality_gate"]["evaluation_gate_passed"])


    def test_direct_scan_image_access_review_adds_evidence_without_promoting_source_authority(self):
        requests_path = LAB / "blind_evaluation_split_clean_candidate_requests.jsonl"
        requests = [json.loads(line) for line in requests_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        candidates = json.loads((LAB / "blind_evaluation_split_clean_candidates.json").read_text(encoding="utf-8"))["clean_candidates"]
        isolation = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        split_rows = isolation["candidate_alternatives"]["split_clean_sources"]
        direct_refs = {
            "Mishneh Torah, Torah Study 1:1": 50,
            "Mishneh Torah, Prayer and the Priestly Blessing 1:1": 156,
            "Mishneh Torah, Prayer and the Priestly Blessing 1:2": 156,
            "Mishneh Torah, Prayer and the Priestly Blessing 1:3": 156,
        }
        request_by_ref = {row["reference"]: row for row in requests}
        candidate_by_ref = {row["reference"]: row for row in candidates}
        split_by_ref = {row["reference"]: row for row in split_rows}
        for reference, page in direct_refs.items():
            request = request_by_ref[reference]
            candidate = candidate_by_ref[reference]
            split = split_by_ref[reference]
            evidence = request["primary_print_scan_evidence"]["image_access_review"]
            self.assertEqual(evidence["scan_page_index"], page)
            self.assertTrue(evidence["direct_image_reopened"])
            self.assertEqual(evidence["page_transcription_status"], "not_proofread")
            self.assertEqual(evidence["source_page_review_status"], "unreviewed")
            self.assertEqual(candidate["primary_print_scan_evidence"]["image_access_review"], evidence)
            self.assertEqual(split["primary_print_scan_evidence"]["image_access_review"], evidence)
            self.assertEqual(request["source_page_review_status"], "unreviewed")
            self.assertEqual(request["source_authority_review_status"], "pending_unreviewed_source_page")
            self.assertEqual(request["request_status"], "pending_user_decision")
        for reference in (
            "Mishneh Torah, Torah Study 1:3",
            "Mishneh Torah, Torah Study 1:4",
            "Mishneh Torah, Torah Study 1:6",
            "Mishneh Torah, Prayer and the Priestly Blessing 1:5",
        ):
            evidence = request_by_ref[reference]["primary_print_scan_evidence"]["latest_direct_image_access_attempt"]
            self.assertFalse(evidence["direct_image_reopened"])
            self.assertTrue(evidence["existing_prior_visual_comparison_record_preserved"])
        audit = isolation["candidate_alternatives"]["direct_scan_image_access_review"]
        self.assertEqual(audit["direct_scan_pages_reopened"], 2)
        self.assertEqual(audit["direct_image_reopened_candidate_count"], 4)
        self.assertEqual(audit["source_page_reviewed_count_unchanged"], 0)
        self.assertEqual(audit["source_authority_review_pending_count_unchanged"], 13)
        self.assertEqual(audit["new_blind_permissions_created"], 0)
        self.assertTrue(audit["no_authority_promotion"])
        self.assertEqual(isolation["quality_gate"]["current_clean_authorized_sources"], 20)
        self.assertTrue(isolation["quality_gate"]["source_split_permission_gate_passed"])
        self.assertFalse(isolation["quality_gate"]["evaluation_gate_passed"])

    def test_authoritative_combined_split_snapshot_is_20_of_20_and_keeps_quality_gate_closed(self):
        manifest = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        review = manifest["current_permissions_review"]
        snapshot = review["authoritative_split_snapshot"]
        self.assertEqual(review["approved_permission_records"], 22)
        self.assertEqual(review["split_clean_permission_records"], 20)
        self.assertEqual(review["split_blocked_permission_records"], 2)
        self.assertEqual(snapshot["metric_eligible_private_sources"], 20)
        self.assertEqual(snapshot["public_overlap_excluded_private_sources"], 2)
        self.assertEqual(snapshot["public_excerpt_question_ids_reserved"], 15)
        self.assertEqual(snapshot["combined_train_records"], 112763)
        self.assertEqual(snapshot["combined_validation_records"], 13703)
        self.assertEqual(snapshot["stagec_artifact_id"], 18280447202)
        self.assertEqual(snapshot["stagec_artifact_zip_sha256"], "2c940244d48918bd31113f30ea6e6cbc4e4814e0a850df7b4bfd6b86cb93dfb2")
        self.assertEqual(snapshot["stagec_pending_source_quarantine"]["source_count"], 2)
        self.assertEqual(snapshot["stagec_pending_source_quarantine"]["record_count"], 60)
        self.assertEqual(snapshot["stagec_supersedes_artifact"]["reconciliation"]["new_records_added"], 0)
        self.assertEqual(snapshot["stagec_supersedes_artifact"]["reconciliation"]["old_records_removed"], 60)
        for permission in review["clean_existing_permissions"] + review["blocked_existing_permissions"]:
            self.assertEqual(permission["stagec_train_validation_artifact_id"], 18280447202)
            self.assertEqual(permission["stagec_train_validation_zip_sha256"], "2c940244d48918bd31113f30ea6e6cbc4e4814e0a850df7b4bfd6b86cb93dfb2")
        self.assertEqual(snapshot["cross_corpus_public_split_leakage_count"], 0)
        self.assertFalse(snapshot["blind_packet_created"])
        self.assertFalse(snapshot["answer_key_opened"])
        self.assertFalse(snapshot["inference_run"])
        self.assertFalse(snapshot["training_started"])
        self.assertTrue(manifest["historical_permissions_review_2026_12_29"]["split_clean_permission_records"] == 8)
        self.assertTrue(manifest["quality_gate"]["source_split_permission_gate_passed"])
        self.assertFalse(manifest["quality_gate"]["evaluation_gate_passed"])
        self.assertFalse(manifest["quality_gate"]["paired_blind_review_completed"])
        self.assertFalse(manifest["quality_gate"]["positive_confidence_interval_verified"])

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

    def test_quality_gate_stays_blocked_until_20_clean_authorized_sources(self):
        manifest = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        gate = manifest["quality_gate"]
        self.assertEqual(gate["minimum_paired_sources"], 20)
        self.assertEqual(gate["current_clean_authorized_sources"], 20)
        self.assertTrue(gate["source_split_permission_gate_passed"])
        self.assertFalse(gate["evaluation_gate_passed"])
        self.assertFalse(gate["positive_quality_claim_allowed"])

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
        self.assertEqual(sum(row["request_status"] == "approved_by_user" for row in rows), 5)
        self.assertEqual(sum(row["request_status"] == "pending_user_decision" for row in rows), 13)
        self.assertTrue(all(row["runtime_retrieval_allowed"] is False for row in rows))
        self.assertTrue(all(row["sft_eligible"] is False and row["lora_eligible"] is False for row in rows))

    def test_only_five_proofread_scan_candidates_receive_separate_blind_permissions(self):
        manifest = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        gate = manifest["quality_gate"]
        self.assertEqual(gate["current_clean_authorized_sources"], 20)
        self.assertEqual(gate["minimum_paired_sources"], 20)
        self.assertEqual(gate["minimum_additional_approvals_and_source_checks_required"], 0)
        self.assertFalse(gate["evaluation_gate_passed"])
        self.assertEqual(manifest["candidate_alternatives"]["print_scan_verification"]["evaluation_permissions_granted_for_these_candidates"], 5)
        self.assertEqual(manifest["candidate_alternatives"]["separate_eval_permissions_granted"], 5)
        permission_doc = json.loads((LAB / "blind_evaluation_source_permissions.json").read_text(encoding="utf-8"))
        new_rows = [row for row in permission_doc["permissions"] if row["source_id"].startswith("rambam-blind-candidate-")]
        self.assertEqual(len(new_rows), 5)
        self.assertTrue(all(row["usage_scope"] == "private_blind_evaluation_only" for row in new_rows))
        self.assertTrue(all(row["runtime_retrieval_allowed"] is False for row in new_rows))
        self.assertTrue(all(row["sft_eligible"] is False and row["lora_eligible"] is False for row in new_rows))
        self.assertTrue(all(row["model_rewrite_allowed"] is False and row["model_weights_update_allowed"] is False for row in new_rows))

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
        self.assertTrue(all(row["request_status"] == "pending_user_decision" for row in prayer))
        self.assertTrue(all(row["runtime_retrieval_allowed"] is False and row["sft_eligible"] is False and row["lora_eligible"] is False for row in prayer))


    def test_foundations_candidates_have_separate_preservation_and_blind_approvals_only(self):
        audit = json.loads((LAB / "blind_evaluation_primary_print_scan_review.json").read_text(encoding="utf-8"))
        self.assertEqual(audit["audit_id"], "torah-foundations-of-torah-primary-scan-review-2026-12-30")
        self.assertEqual(len(audit["candidates"]), 5)
        self.assertEqual({row["reference"].rsplit(" ", 1)[-1] for row in audit["candidates"]}, {"1:1", "1:2", "1:3", "1:4", "1:5"})
        self.assertTrue(audit["print_witness"]["proofread_status_confirmed_for_both_pages"])
        self.assertTrue(audit["print_witness"]["images_visually_inspected"])
        self.assertIn("later mechanical reprint", audit["print_witness"]["bibliographic_caveat"])
        self.assertTrue(all(row["scan_page_proofread"] for row in audit["candidates"]))
        self.assertTrue(all(row["source_page_review_status"] == "unreviewed" for row in audit["candidates"]))
        self.assertTrue(all(row["blind_evaluation_permission_granted"] is True for row in audit["candidates"]))
        self.assertTrue(all(row["training_authorized"] is False for row in audit["candidates"]))
        self.assertEqual(audit["gate"]["new_sources_added_to_permission_registry"], 5)
        self.assertFalse(audit["gate"]["evaluation_gate_passed"])
        manifest = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["primary_print_scan_review"]["verified_candidates"], 5)
        self.assertEqual(manifest["primary_print_scan_review"]["new_blind_permissions_granted"], 5)
        self.assertEqual(manifest["quality_gate"]["current_clean_authorized_sources"], 20)
        self.assertTrue(manifest["quality_gate"]["source_split_permission_gate_passed"])
        self.assertFalse(manifest["quality_gate"]["evaluation_gate_passed"])

    def test_public_blind_excerpt_collisions_are_not_independent_evidence(self):
        path = LAB / "blind_public_question_collision_exclusions_2026-12-30.json"
        sidecar = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(sidecar["collisions"]["total_pairs"], 18)
        self.assertEqual(sidecar["collisions"]["train_validation_pairs"], 10)
        self.assertEqual(sidecar["collisions"]["train_blind_pairs"], 7)
        self.assertEqual(sidecar["collisions"]["validation_blind_pairs"], 1)
        self.assertEqual(sidecar["collisions"]["affected_blind_excerpt_questions"], 8)
        self.assertEqual(len(sidecar["affected_question_ids"]), 8)
        self.assertTrue(sidecar["disposition"]["do_not_count_as_independent_heldout_excerpt_evidence"])
        self.assertEqual(sidecar["disposition"]["status"], "excluded_from_independent_excerpt_metrics")
        self.assertTrue(sidecar["disposition"]["excluded_from_independent_excerpt_metrics"])
        self.assertEqual(len(sidecar["affected_question_ids"]), 8)
        self.assertFalse(sidecar["privacy"]["answer_key_opened"])
        self.assertFalse(sidecar["privacy"]["answer_key_downloaded"])
        manifest = json.loads((LAB / "blind_evaluation_split_isolation.json").read_text(encoding="utf-8"))
        self.assertTrue(manifest["quality_gate"]["independent_public_question_metric_gate_passed"])
        self.assertEqual(manifest["quality_gate"]["public_question_excerpt_collisions_excluded_from_independent_metrics"], 15)
        self.assertEqual(len(sidecar["source_to_public_question_overlap_audit"]["questions"]), 7)
        self.assertEqual(len(sidecar["all_excluded_question_ids"]), 15)
        self.assertEqual(manifest["public_question_collision_audit"]["excluded_excerpt_question_count"], 15)
        self.assertEqual(manifest["public_question_collision_audit"]["additional_source_overlap_question_count"], 7)
        self.assertFalse(manifest["public_question_collision_audit"]["original_artifacts_modified"])
        self.assertFalse(manifest["public_question_collision_audit"]["answer_key_opened"])
        self.assertFalse(manifest["public_question_collision_audit"]["answer_key_downloaded"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
