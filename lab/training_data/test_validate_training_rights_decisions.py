import hashlib
import tempfile
import unittest
from pathlib import Path

from validate_training_rights_decisions import validate_decisions


def source(license_name="CC-BY-SA"):
    return {
        "approval_id": "a1",
        "source_text_sha256": hashlib.sha256("טקסט".encode("utf-8")).hexdigest(),
        "domain": "tanakh",
        "reference": "Genesis 1:1",
        "license": license_name,
        "source_text": "טקסט",
        "eligible_for_independent_pd_basis_review": True,
        "training_rights_route": (
            "cc_version_attribution_and_sharealike_review_required"
            if "SA" in license_name else "jurisdiction_and_public_domain_evidence_required"
        ),
    }


def decision(src):
    return {
        "approval_id": src["approval_id"],
        "source_text_sha256": src["source_text_sha256"],
        "domain": src["domain"],
        "reference": src["reference"],
        "license": src["license"],
        "decision": "approved_for_independent_review",
        "requested_scope": "sft_lora_model_weight_training_for_exact_source_retrieval_verbatim_reconstruction_and_fidelity_evaluation",
        "rights_basis": "cc_license_terms_checked",
        "license_version": "4.0",
        "jurisdiction": "",
        "evidence_reference": "https://creativecommons.org/licenses/by-sa/4.0/",
        "evidence_sha256": "a" * 64,
        "rights_holder_or_basis": "מקור הרישיון שנבדק",
        "ai_training_permission_confirmed": True,
        "weight_updates_permission_confirmed": True,
        "commercial_use_status": "allowed",
        "distribution_plan": "internal_only",
        "attribution_plan_confirmed": True,
        "share_alike_plan_confirmed": True,
        "reviewer_name": "Reviewer",
        "reviewer_role": "rights reviewer",
        "authorized_to_submit_for_review": True,
        "user_scope_acknowledged": True,
        "decided_at": "2026-12-26T12:00:00Z",
    }


class TrainingRightsDecisionValidationTests(unittest.TestCase):
    def test_complete_packet_is_ready_only_for_independent_review(self):
        src = source()
        report, rows = validate_decisions([src], [decision(src)])
        self.assertEqual(report["ready_for_independent_rights_review"], 1)
        self.assertFalse(rows[0]["training_authorized"])
        self.assertTrue(report["independent_rights_review_required"])
        self.assertEqual(report["training_authorized_records"], 0)

    def test_source_hash_mismatch_is_rejected(self):
        src = source()
        item = decision(src)
        item["source_text_sha256"] = "b" * 64
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("source_text_sha256_does_not_match_review_queue", rows[0]["reasons"])

    def test_unknown_source_is_rejected(self):
        src = source()
        item = decision(src)
        item["approval_id"] = "unknown"
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("approval_id_not_found_in_review_queue", rows[0]["reasons"])

    def test_duplicate_decisions_are_rejected(self):
        src = source()
        duplicate = decision(src)
        second = dict(duplicate)
        report, rows = validate_decisions([src], [duplicate, second])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("duplicate_decision_for_approval_id", rows[1]["reasons"])

    def test_cc_by_sa_requires_share_alike_plan(self):
        src = source()
        item = decision(src)
        item["share_alike_plan_confirmed"] = False
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("share_alike_plan_not_confirmed", rows[0]["reasons"])

    def test_public_domain_requires_jurisdiction_and_matching_basis(self):
        src = source("Public Domain")
        item = decision(src)
        item["rights_basis"] = "public_domain_verified"
        item["license_version"] = "not_applicable"
        item["jurisdiction"] = ""
        item["public_domain_training_scope_assessed"] = True
        item["public_domain_weight_update_scope_assessed"] = True
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("public_domain_jurisdiction_missing", rows[0]["reasons"])

    def test_public_domain_can_reach_independent_review_without_rights_holder_permission(self):
        src = source("Public Domain")
        item = decision(src)
        item["rights_basis"] = "public_domain_verified"
        item["license_version"] = "not_applicable"
        item["jurisdiction"] = "Israel"
        item["rights_holder_or_basis"] = "Public Domain basis evidenced by the exact NLI edition record"
        item["ai_training_permission_confirmed"] = False
        item["weight_updates_permission_confirmed"] = False
        item["public_domain_training_scope_assessed"] = True
        item["public_domain_weight_update_scope_assessed"] = True
        item["commercial_use_status"] = "not_in_scope"
        item["distribution_plan"] = "internal_only"
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 0)
        self.assertEqual(report["ready_for_independent_rights_review"], 1)
        self.assertTrue(report["independent_rights_review_required"])
        self.assertFalse(rows[0]["training_authorized"])
        self.assertEqual(report["training_authorized_records"], 0)
        self.assertFalse(report["training_started"])
        self.assertFalse(report["model_weights_changed"])

    def test_public_domain_requires_explicit_scope_assessment_for_sft_and_weight_updates(self):
        src = source("Public Domain")
        item = decision(src)
        item["rights_basis"] = "public_domain_verified"
        item["license_version"] = "not_applicable"
        item["jurisdiction"] = "Israel"
        item["ai_training_permission_confirmed"] = False
        item["weight_updates_permission_confirmed"] = False
        item["public_domain_training_scope_assessed"] = True
        item["public_domain_weight_update_scope_assessed"] = False
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("public_domain_weight_update_scope_not_assessed", rows[0]["reasons"])

    def test_source_not_audited_or_blocked_cannot_enter_independent_review(self):
        for eligibility in (False, None):
            src = source("Public Domain")
            if eligibility is None:
                src.pop("eligible_for_independent_pd_basis_review")
            else:
                src["eligible_for_independent_pd_basis_review"] = eligibility
            item = decision(src)
            item["rights_basis"] = "public_domain_verified"
            item["jurisdiction"] = "Israel"
            item["public_domain_training_scope_assessed"] = True
            item["public_domain_weight_update_scope_assessed"] = True
            report, rows = validate_decisions([src], [item])
            self.assertEqual(report["invalid"], 1)
            self.assertIn("source_not_eligible_for_independent_pd_basis_review", rows[0]["reasons"])
            self.assertEqual(report["training_authorized_records"], 0)

    def test_evidence_must_be_https_and_have_sha256(self):
        src = source()
        item = decision(src)
        item["evidence_reference"] = "http://example.org/evidence"
        item["evidence_sha256"] = "bad"
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("evidence_reference_must_be_https_url", rows[0]["reasons"])
        self.assertIn("evidence_sha256_missing_or_invalid", rows[0]["reasons"])

    def test_commercial_or_distribution_scope_must_be_explicit(self):
        src = source()
        item = decision(src)
        item["commercial_use_status"] = "unresolved"
        item["distribution_plan"] = "internal_only"
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("commercial_scope_must_be_explicit_for_internal_only", rows[0]["reasons"])

    def test_distribution_plan_must_be_selected(self):
        src = source()
        item = decision(src)
        item["distribution_plan"] = "not_assessed"
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("model_distribution_plan_missing", rows[0]["reasons"])

    def test_model_weight_update_permission_is_required(self):
        src = source()
        item = decision(src)
        item["weight_updates_permission_confirmed"] = False
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("model_weight_updates_permission_not_explicitly_confirmed", rows[0]["reasons"])

    def test_legacy_retrieval_only_scope_is_rejected(self):
        src = source()
        item = decision(src)
        item["requested_scope"] = "exact_source_retrieval_and_verbatim_reconstruction_only"
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("training_scope_missing_or_too_broad", rows[0]["reasons"])

    def test_internal_only_permission_can_exclude_commercial_use(self):
        src = source()
        item = decision(src)
        item["commercial_use_status"] = "not_in_scope"
        item["distribution_plan"] = "internal_only"
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["ready_for_independent_rights_review"], 1)
        self.assertEqual(report["invalid"], 0)

    def test_open_weights_require_explicit_commercial_permission(self):
        src = source()
        item = decision(src)
        item["commercial_use_status"] = "prohibited"
        item["distribution_plan"] = "open_weights"
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("commercial_use_not_confirmed_allowed_for_distribution", rows[0]["reasons"])

    def test_other_distribution_requires_details(self):
        src = source()
        item = decision(src)
        item["distribution_plan"] = "other"
        item["distribution_plan_details"] = ""
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("other_distribution_plan_details_missing", rows[0]["reasons"])

    def test_pending_and_excluded_do_not_need_approval_fields(self):
        src = source()
        pending = {key: src[key] for key in ("approval_id", "source_text_sha256", "domain", "reference", "license")}
        pending["decision"] = "pending"
        second_source = source()
        second_source["approval_id"] = "a2"
        second_source["reference"] = "Genesis 1:2"
        excluded = {
            key: second_source[key]
            for key in ("approval_id", "source_text_sha256", "domain", "reference", "license")
        }
        excluded["decision"] = "excluded"
        report, rows = validate_decisions([src, second_source], [pending, excluded])
        self.assertEqual(report["pending"], 1)
        self.assertEqual(report["excluded"], 1)
        self.assertEqual(report["training_authorized_records"], 0)


    def test_noncommercial_cc_license_requires_direct_permission(self):
        src = source("CC-BY-NC")
        item = decision(src)
        item["rights_basis"] = "cc_license_terms_checked"
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("noncommercial_license_requires_separate_direct_permission", rows[0]["reasons"])

    def test_review_queue_source_hash_is_recomputed(self):
        src = source()
        src["source_text"] = "נוסח שהשתנה"
        item = decision(src)
        report, rows = validate_decisions([src], [item])
        self.assertEqual(report["invalid"], 1)
        self.assertIn("review_queue_source_text_hash_mismatch", rows[0]["reasons"])

    def test_empty_decision_file_is_a_safe_noop(self):
        report, rows = validate_decisions([source()], [])
        self.assertEqual(report["decision_records"], 0)
        self.assertEqual(report["ready_for_independent_rights_review"], 0)
        self.assertFalse(rows)
        self.assertFalse(report["training_started"])
        self.assertFalse(report["model_weights_changed"])


if __name__ == "__main__":
    unittest.main()
