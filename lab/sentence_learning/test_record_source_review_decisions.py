import unittest

from record_source_review_decisions import build_approval_candidate


SOURCE = "טקסט מקור מדויק לשימור, ללא שינוי."


def queue_row(review_id="review-1"):
    return {
        "review_id": review_id,
        "status": "pending_human_review",
        "human_decision": None,
        "approval_type": "exact_source_preservation",
        "source_id": "tanakh-source-1",
        "domain": "tanakh",
        "work": "Genesis",
        "reference_candidate": "Genesis 1:1",
        "reference_verified_in_source_api": True,
        "reference_attribution_matches": True,
        "normalized_reference": "Genesis 1:1",
        "verified_version_title": "Miqra according to the Masorah",
        "canonical_attribution_url": "https://example.org/source",
        "version_title": "Miqra according to the Masorah",
        "license": "CC-BY-SA",
        "attribution_url": "https://example.org/attribution",
        "source_url": "https://example.org/source",
        "source_text_sha256": "opaque-canonical-source-hash",
        "source_text": SOURCE,
        "proposed_text": SOURCE,
        "scope": "exact_source_preservation_only",
        "model_rewrite_approval": False,
    }


def decision_row(review_id="review-1", decision="approved"):
    return {
        "review_id": review_id,
        "source_text_sha256": "opaque-canonical-source-hash",
        "source_text": SOURCE,
        "decision": decision,
        "checks": {
            "reference_checked": True,
            "edition_checked": True,
            "source_text_checked": True,
            "license_checked": True,
            "attribution_checked": True,
        },
        "confirmed_reference": "Genesis 1:1",
        "confirmed_version_title": "Miqra according to the Masorah",
        "approved_by": "human-reviewer",
        "approved_at": "2026-12-23",
        "decision_note": "Checked against the cited edition; exact-copy preservation only.",
    }


def assistant_audited_decision_row():
    row = decision_row()
    row["approved_by"] = "user_explicit_chat_approval"
    row["user_consent"] = {
        "received": True,
        "scope": "exact_source_preservation_only",
        "received_at": "2026-12-23",
        "evidence": "User explicitly approved exact-copy preservation in chat.",
        "source_text_sha256": "opaque-canonical-source-hash",
    }
    row["verification_provenance"] = {
        "reviewer_type": "assistant_independent_source_audit",
        "reviewer_id": "GPT-6",
        "checked_at": "2026-12-23",
        "canonical_attribution_url": "https://example.org/source",
        "source_text_sha256": "opaque-canonical-source-hash",
        "evidence_by_check": {
            "reference_checked": ["https://example.org/ref"],
            "edition_checked": ["https://example.org/edition"],
            "source_text_checked": ["https://example.org/text"],
            "license_checked": ["https://example.org/license"],
            "attribution_checked": ["https://example.org/attribution"],
        },
        "limitations": "Exact source text was compared by the source API; no model rewrite was approved.",
    }
    return row


class SourceReviewDecisionTests(unittest.TestCase):
    def test_explicit_approval_creates_only_exact_source_copy(self):
        combined, summary = build_approval_candidate(
            [queue_row()], [decision_row()], []
        )
        self.assertEqual(len(combined), 1)
        approval = combined[0]
        self.assertEqual(approval["status"], "approved")
        self.assertEqual(approval["source_text"], SOURCE)
        self.assertEqual(approval["approved_text"], SOURCE)
        self.assertEqual(approval["required_terms"], [])
        self.assertEqual(approval["reference"], "Genesis 1:1")
        self.assertEqual(approval["approved_by"], "human-reviewer")
        self.assertFalse(approval["model_rewrite_approval"])
        self.assertEqual(summary["new_approved_memory_records_created"], 1)

    def test_assistant_audit_plus_explicit_user_consent_creates_verbatim_memory(self):
        combined, summary = build_approval_candidate(
            [queue_row()], [assistant_audited_decision_row()], []
        )
        self.assertEqual(len(combined), 1)
        approval = combined[0]
        self.assertEqual(approval["approved_text"], SOURCE)
        self.assertEqual(approval["source_text_sha256"], "opaque-canonical-source-hash")
        self.assertEqual(approval["approved_by"], "user_explicit_chat_approval")
        self.assertEqual(approval["attribution_url"], "https://example.org/source")
        self.assertEqual(approval["declared_attribution_url"], "https://example.org/attribution")
        self.assertEqual(approval["source_checks"], {name: True for name in (
            "reference_checked", "edition_checked", "source_text_checked",
            "license_checked", "attribution_checked"
        )})
        self.assertNotIn("human_checks", approval)
        self.assertEqual(
            approval["source_verification_provenance"]["reviewer_type"],
            "assistant_independent_source_audit",
        )
        self.assertTrue(approval["user_consent"]["received"])
        self.assertEqual(summary["new_approved_memory_records_created"], 1)

    def test_assistant_audit_cannot_approve_without_explicit_user_consent(self):
        row = assistant_audited_decision_row()
        row.pop("user_consent")
        with self.assertRaisesRegex(ValueError, "requires explicit user consent"):
            build_approval_candidate([queue_row()], [row], [])

    def test_assistant_audit_requires_evidence_for_every_check(self):
        row = assistant_audited_decision_row()
        row["verification_provenance"]["evidence_by_check"].pop("license_checked")
        with self.assertRaisesRegex(ValueError, "license_checked"):
            build_approval_candidate([queue_row()], [row], [])

    def test_assistant_audit_must_match_verified_queue_attribution(self):
        source = queue_row()
        source["reference_attribution_matches"] = False
        with self.assertRaisesRegex(ValueError, "verified attribution URL"):
            build_approval_candidate([source], [assistant_audited_decision_row()], [])

    def test_assistant_audit_must_match_canonical_attribution_from_queue(self):
        source = queue_row()
        row = assistant_audited_decision_row()
        row["verification_provenance"]["canonical_attribution_url"] = "https://example.org/other"
        with self.assertRaisesRegex(ValueError, "canonical attribution differs"):
            build_approval_candidate([source], [row], [])

    def test_assistant_audit_must_match_exact_verified_edition(self):
        source = queue_row()
        source["verified_version_title"] = "Different Edition"
        with self.assertRaisesRegex(ValueError, "edition differs"):
            build_approval_candidate([source], [assistant_audited_decision_row()], [])

    def test_assistant_audit_rejects_wrong_reviewer_identity(self):
        row = assistant_audited_decision_row()
        row["verification_provenance"]["reviewer_id"] = "unknown"
        with self.assertRaisesRegex(ValueError, "Unsupported source-audit reviewer"):
            build_approval_candidate([queue_row()], [row], [])

    def test_pending_rejected_and_clarification_do_not_create_memory(self):
        for selected, expected in (
            (None, "pending"),
            ("rejected", "rejected"),
            ("needs_clarification", "needs_clarification"),
        ):
            with self.subTest(decision=selected):
                existing = [{"approval_id": "prior", "status": "approved", "source_id": "prior-source"}]
                combined, summary = build_approval_candidate(
                    [queue_row()], [decision_row(decision=selected)], existing
                )
                self.assertEqual(combined, existing)
                self.assertEqual(summary["decision_counts"][expected], 1)
                self.assertEqual(summary["new_approved_memory_records_created"], 0)

    def test_explicit_exact_copy_consent_is_recorded_but_does_not_create_memory(self):
        row = decision_row(decision=None)
        row["checks"] = {
            "reference_checked": False,
            "edition_checked": False,
            "source_text_checked": False,
            "license_checked": False,
            "attribution_checked": False,
        }
        row["user_consent"] = {
            "received": True,
            "scope": "exact_source_preservation_only",
            "received_at": "2026-12-23",
            "evidence": "Explicit user consent to exact-copy preservation.",
            "source_text_sha256": "opaque-canonical-source-hash",
        }
        combined, summary = build_approval_candidate([queue_row()], [row], [])
        self.assertEqual(combined, [])
        self.assertEqual(summary["decision_counts"]["pending"], 1)
        self.assertEqual(summary["decision_counts"]["consented_pending"], 1)
        self.assertEqual(summary["explicit_exact_copy_consents_waiting_for_checks"], 1)
        self.assertEqual(summary["new_approved_memory_records_created"], 0)

    def test_approval_fails_if_any_human_check_is_missing(self):
        row = decision_row()
        row["checks"]["source_text_checked"] = False
        with self.assertRaisesRegex(ValueError, "source_text_checked"):
            build_approval_candidate([queue_row()], [row], [])

    def test_edited_source_text_in_decision_file_is_rejected(self):
        row = decision_row()
        row["source_text"] += " שינוי"
        with self.assertRaisesRegex(ValueError, "Source text was edited"):
            build_approval_candidate([queue_row()], [row], [])

    def test_source_hash_must_match_canonical_queue(self):
        row = decision_row()
        row["source_text_sha256"] = "different"
        with self.assertRaisesRegex(ValueError, "Source hash mismatch"):
            build_approval_candidate([queue_row()], [row], [])

    def test_unresolved_queue_text_mismatch_cannot_be_approved(self):
        source = queue_row()
        source["proposed_text"] = "טקסט אחר"
        with self.assertRaisesRegex(ValueError, "proposed_text differs"):
            build_approval_candidate([source], [decision_row()], [])

    def test_approved_row_requires_reference_version_and_reviewer_fields(self):
        row = decision_row()
        row["confirmed_reference"] = ""
        with self.assertRaisesRegex(ValueError, "confirmed_reference"):
            build_approval_candidate([queue_row()], [row], [])

    def test_date_must_be_iso_format(self):
        row = decision_row()
        row["approved_at"] = "yesterday"
        with self.assertRaisesRegex(ValueError, "YYYY-MM-DD"):
            build_approval_candidate([queue_row()], [row], [])

    def test_every_queue_id_must_have_exactly_one_decision(self):
        with self.assertRaisesRegex(ValueError, "exactly match"):
            build_approval_candidate([queue_row("a"), queue_row("b")], [decision_row("a")], [])

    def test_duplicate_decision_ids_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate review_id"):
            build_approval_candidate(
                [queue_row()],
                [decision_row(), decision_row()],
                [],
            )

    def test_existing_approvals_are_preserved_and_not_duplicated(self):
        existing = [{
            "approval_id": "prior-approval",
            "status": "approved",
            "source_id": "prior-source",
            "source_text": "prior exact source",
            "approved_text": "prior exact source",
        }]
        combined, summary = build_approval_candidate(
            [queue_row()], [decision_row()], existing
        )
        self.assertEqual(combined[0], existing[0])
        self.assertEqual(len(combined), 2)
        self.assertEqual(summary["existing_approved_records_preserved"], 1)

    def test_existing_published_decision_is_idempotent(self):
        source = queue_row()
        decision = assistant_audited_decision_row()
        first, first_summary = build_approval_candidate([source], [decision], [])
        self.assertEqual(first_summary["new_approved_memory_records_created"], 1)

        second, second_summary = build_approval_candidate([source], [decision], first)
        self.assertEqual(second, first)
        self.assertEqual(second_summary["decision_counts"]["approved"], 1)
        self.assertEqual(second_summary["new_approved_memory_records_created"], 0)
        self.assertEqual(second_summary["existing_approved_records_preserved"], 1)

    def test_existing_published_decision_rejects_changed_source(self):
        source = queue_row()
        decision = assistant_audited_decision_row()
        first, _ = build_approval_candidate([source], [decision], [])
        tampered = dict(first[0])
        tampered["approved_text"] = "טקסט ששונה"
        with self.assertRaisesRegex(ValueError, "does not exactly match"):
            build_approval_candidate([source], [decision], [tampered])

    def test_existing_published_approval_cannot_be_reversed_by_decision_file(self):
        source = queue_row()
        decision = assistant_audited_decision_row()
        first, _ = build_approval_candidate([source], [decision], [])
        changed = dict(decision)
        changed["decision"] = "rejected"
        with self.assertRaisesRegex(ValueError, "already-published approval"):
            build_approval_candidate([source], [changed], first)

    def test_duplicate_source_id_is_rejected(self):
        existing = [{
            "approval_id": "prior-approval",
            "status": "approved",
            "source_id": "tanakh-source-1",
        }]
        with self.assertRaisesRegex(ValueError, "Source already exists"):
            build_approval_candidate([queue_row()], [decision_row()], existing)

    def test_queue_must_remain_pending_and_untouched(self):
        source = queue_row()
        source["human_decision"] = "approved"
        with self.assertRaisesRegex(ValueError, "not pending and untouched"):
            build_approval_candidate([source], [decision_row()], [])


    def test_license_metadata_conflict_blocks_approval(self):
        source = queue_row()
        source["license_conflict_detected"] = True
        source["license_review_status"] = "conflicting_metadata_pending"
        with self.assertRaisesRegex(ValueError, "license metadata conflict is unresolved"):
            build_approval_candidate([source], [decision_row()], [])



if __name__ == "__main__":
    unittest.main(verbosity=2)
