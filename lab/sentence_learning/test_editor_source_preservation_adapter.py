import hashlib
import json
import unittest
from pathlib import Path

from editor_source_preservation_adapter import evaluate_editor_candidate


def approved_record():
    source = "טְרֵפָה֙ לֹא־הֵבֵ֣אתִי אֵלֶ֔יךָ׃"
    digest = hashlib.sha256(source.encode("utf-8")).hexdigest()
    checks = {
        "reference_checked": True,
        "edition_checked": True,
        "source_text_checked": True,
        "license_checked": True,
        "attribution_checked": True,
    }
    evidence = {name: ["https://example.org/evidence"] for name in checks}
    return {
        "approval_id": "test-approved-source",
        "status": "approved",
        "approval_type": "exact_source_preservation",
        "approval_scope": "exact_source_preservation_only",
        "model_rewrite_approval": False,
        "source_text": source,
        "approved_text": source,
        "source_text_sha256": digest,
        "source_checks": checks,
        "user_consent": {
            "received": True,
            "scope": "exact_source_preservation_only",
            "source_text_sha256": digest,
            "evidence": "Explicit exact-copy consent recorded for this test fixture.",
        },
        "approved_by": "user_explicit_chat_approval",
        "version_title": "Test edition",
        "license": "CC-BY-SA",
        "attribution_url": "https://example.org/source",
        "source_verification_provenance": {
            "reviewer_type": "assistant_independent_source_audit",
            "source_text_sha256": digest,
            "canonical_attribution_url": "https://example.org/source",
            "evidence_by_check": evidence,
        },
    }


class EditorSourcePreservationAdapterTests(unittest.TestCase):
    def test_exact_copy_only_routes_to_human_review(self):
        record = approved_record()
        result = evaluate_editor_candidate(record, record["source_text"])
        self.assertEqual(result["status"], "eligible_for_human_review")
        self.assertFalse(result["auto_approved"])
        self.assertTrue(result["human_approval_required"])
        self.assertFalse(result["persisted"])
        self.assertFalse(result["model_rewrite_allowed"])

    def test_changed_candidate_is_blocked(self):
        record = approved_record()
        candidate = record["source_text"].replace("לֹא", "לא")
        result = evaluate_editor_candidate(record, candidate)
        self.assertEqual(result["status"], "blocked_candidate_not_exact")
        self.assertFalse(result["persisted"])

    def test_missing_source_record_is_blocked(self):
        result = evaluate_editor_candidate(None, "טקסט")
        self.assertEqual(result["status"], "blocked_source_approval")
        self.assertEqual(result["reason"], "missing_approval_record")

    def test_pending_source_is_blocked(self):
        record = approved_record()
        record["status"] = "pending"
        result = evaluate_editor_candidate(record, record["source_text"])
        self.assertEqual(result["status"], "blocked_source_approval")
        self.assertEqual(result["reason"], "source_not_approved")

    def test_legacy_approval_without_audit_is_blocked(self):
        record = {
            "approval_id": "legacy",
            "status": "approved",
            "approval_type": "exact_source_preservation",
            "source_text": "טקסט",
            "approved_text": "טקסט",
        }
        result = evaluate_editor_candidate(record, "טקסט")
        self.assertEqual(result["status"], "blocked_source_approval")
        self.assertEqual(result["reason"], "approval_scope_missing_or_too_broad")

    def test_license_conflict_is_blocked(self):
        record = approved_record()
        record["license_conflict_detected"] = True
        result = evaluate_editor_candidate(record, record["source_text"])
        self.assertEqual(result["reason"], "license_conflict_detected")

    def test_incomplete_source_check_is_blocked(self):
        record = approved_record()
        record["source_checks"]["license_checked"] = False
        result = evaluate_editor_candidate(record, record["source_text"])
        self.assertEqual(result["reason"], "source_checks_incomplete")

    def test_tampered_source_hash_is_blocked(self):
        record = approved_record()
        record["source_text_sha256"] = "0" * 64
        result = evaluate_editor_candidate(record, record["source_text"])
        self.assertEqual(result["reason"], "source_sha256_missing_or_mismatched")

    def test_user_consent_hash_mismatch_is_blocked(self):
        record = approved_record()
        record["user_consent"]["source_text_sha256"] = "0" * 64
        result = evaluate_editor_candidate(record, record["source_text"])
        self.assertEqual(result["reason"], "user_consent_hash_mismatch")

    def test_rewrite_permission_cannot_be_enabled(self):
        record = approved_record()
        record["model_rewrite_approval"] = True
        result = evaluate_editor_candidate(record, record["source_text"])
        self.assertEqual(result["reason"], "model_rewrite_not_explicitly_disallowed")

    def test_current_approval_registry_routes_only_fully_audited_records(self):
        registry = Path(__file__).resolve().parent / "human_approvals.jsonl"
        rows = [
            json.loads(line)
            for line in registry.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        outcomes = [
            evaluate_editor_candidate(row, row.get("source_text", ""))
            for row in rows
        ]
        eligible = [row for row in outcomes if row["status"] == "eligible_for_human_review"]
        blocked = [row for row in outcomes if row["status"] != "eligible_for_human_review"]
        self.assertEqual(len(rows), 21)
        self.assertEqual(len(eligible), 20)
        self.assertEqual(len(blocked), 1)
        self.assertEqual(blocked[0]["reason"], "approval_scope_missing_or_too_broad")
        self.assertTrue(all(row["auto_approved"] is False for row in outcomes))
        self.assertTrue(all(row["persisted"] is False for row in outcomes))

    def test_empty_candidate_is_blocked(self):
        record = approved_record()
        result = evaluate_editor_candidate(record, "")
        self.assertEqual(result["status"], "blocked_candidate_not_exact")


if __name__ == "__main__":
    unittest.main(verbosity=2)
