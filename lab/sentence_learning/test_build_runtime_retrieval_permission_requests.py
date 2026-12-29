import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from build_runtime_retrieval_permission_requests import build_requests


SOURCE = "מקור בדיקה מדויק לצורך בקשת שליפה לקריאה בלבד."
APPROVAL_ID = "approval-fixture-001"
SOURCE_ID = "source-fixture-001"


def _valid_approval():
    digest = hashlib.sha256(SOURCE.encode("utf-8")).hexdigest()
    evidence = {
        key: ["https://example.org/" + key]
        for key in (
            "reference_checked", "edition_checked", "source_text_checked",
            "license_checked", "attribution_checked",
        )
    }
    return {
        "approval_id": APPROVAL_ID,
        "status": "approved",
        "approval_type": "exact_source_preservation",
        "source_id": SOURCE_ID,
        "domain": "tanakh",
        "work": "Genesis",
        "reference": "Genesis 1:1",
        "version_title": "Miqra according to the Masorah",
        "license": "CC-BY-SA",
        "source_url": "https://example.org/source",
        "attribution_url": "https://example.org/attribution",
        "source_text": SOURCE,
        "approved_text": SOURCE,
        "source_text_sha256": digest,
        "approval_scope": "exact_source_preservation_only",
        "source_checks": {key: True for key in (
            "reference_checked", "edition_checked", "source_text_checked",
            "license_checked", "attribution_checked",
        )},
        "source_verification_provenance": {
            "source_text_sha256": digest,
            "evidence_by_check": evidence,
        },
        "user_consent": {
            "received": True,
            "scope": "exact_source_preservation_only",
            "source_text_sha256": digest,
            "evidence": "Explicit consent to preserve this exact source text only.",
        },
    }


class RuntimeRetrievalPermissionRequestTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.approvals = self.root / "approvals.jsonl"
        self.permissions = self.root / "permissions.jsonl"
        self.exclusions = self.root / "exclusions.jsonl"
        self.initial = self.root / "initial.jsonl"
        self.expanded = self.root / "expanded.jsonl"
        self.runtime_blocks = self.root / "runtime-blocks.jsonl"
        self._write(self.approvals, [_valid_approval()])
        self._write(self.permissions, [])
        self._write(self.exclusions, [])
        self._write(self.initial, [])
        self._write(self.expanded, [])
        self._write(self.runtime_blocks, [])

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def _write(path, rows):
        path.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
            encoding="utf-8",
        )

    def _build(self):
        return build_requests(
            self.approvals, self.permissions, self.exclusions,
            self.initial, self.expanded, self.runtime_blocks,
        )

    def test_exact_source_approval_becomes_pending_request_not_permission(self):
        requests, summary = self._build()
        self.assertEqual(len(requests), 1)
        request = requests[0]
        self.assertEqual(request["request_status"], "pending_user_decision")
        self.assertEqual(request["permission_status"], "not_approved")
        self.assertIsNone(request["permission_id"])
        self.assertFalse(request["runtime_retrieval_allowed"])
        self.assertEqual(request["requested_usage_scope"], "read_only_exact_source_retrieval")
        self.assertFalse(request["sft_eligible"])
        self.assertFalse(request["lora_eligible"])
        self.assertFalse(request["model_rewrite_allowed"])
        self.assertFalse(request["model_weights_update_allowed"])
        self.assertFalse(request["private_blind_holdout_eligible"])
        self.assertNotIn("source_text", request)
        self.assertEqual(summary["runtime_retrieval_authorized_by_this_queue"], 0)
        self.assertEqual(summary["training_authorized_by_this_queue"], 0)

    def test_sft_only_exclusion_does_not_become_retrieval_permission_or_block_request(self):
        exclusion = {
            "approval_id": APPROVAL_ID,
            "status": "excluded_by_user_request",
            "exclusion_scope": "exclude_from_sft_training_candidates_only",
            "reason": "Excluded from current SFT cycle only.",
        }
        self._write(self.exclusions, [exclusion])
        requests, summary = self._build()
        self.assertEqual(len(requests), 1)
        self.assertTrue(requests[0]["sft_training_excluded_by_user"])
        self.assertFalse(requests[0]["sft_eligible"])
        self.assertFalse(requests[0]["runtime_retrieval_allowed"])
        self.assertEqual(
            summary["sft_only_excluded_sources_retained_for_separate_retrieval_review"], 1
        )

    def test_public_test_overlap_is_flagged_and_not_private_holdout(self):
        test_source = {
            "source_id": "unrelated-public-test-id",
            "domain": "tanakh",
            "reference": "Different display reference",
            "text": SOURCE,
        }
        self._write(self.initial, [test_source])
        requests, summary = self._build()
        self.assertTrue(requests[0]["public_test_overlap"])
        self.assertFalse(requests[0]["private_blind_holdout_eligible"])
        self.assertEqual(summary["overlaps_public_test_sources_not_private_holdout"], 1)

    def test_already_authorized_source_is_not_requested_twice(self):
        approval = _valid_approval()
        permission = {
            "approval_id": APPROVAL_ID,
            "permission_id": "existing-permission",
        }
        self._write(self.permissions, [permission])
        requests, summary = self._build()
        self.assertEqual(requests, [])
        self.assertEqual(summary["already_authorized_not_duplicated"], 1)

    def test_active_public_test_overlap_is_reported_after_permission_activation(self):
        permission = {
            "approval_id": APPROVAL_ID,
            "permission_id": "active-permission",
        }
        public_test = {
            "source_id": "unrelated-public-test-id",
            "domain": "tanakh",
            "reference": "Different display reference",
            "text": SOURCE,
        }
        self._write(self.permissions, [permission])
        self._write(self.initial, [public_test])
        requests, summary = self._build()
        self.assertEqual(requests, [])
        self.assertEqual(
            summary["active_runtime_permissions_overlapping_public_test_sources_not_private_holdout"], 1
        )

    def test_wrong_source_hash_is_not_eligible(self):
        approval = _valid_approval()
        approval["source_text_sha256"] = "0" * 64
        self._write(self.approvals, [approval])
        requests, summary = self._build()
        self.assertEqual(requests, [])
        self.assertEqual(summary["incomplete_or_unverifiable_approval_records"], 1)

    def test_exact_copy_consent_is_required_but_is_not_upgraded(self):
        approval = _valid_approval()
        approval["user_consent"]["received"] = False
        self._write(self.approvals, [approval])
        requests, summary = self._build()
        self.assertEqual(requests, [])
        self.assertEqual(summary["runtime_retrieval_authorized_by_this_queue"], 0)

    def test_known_rights_conflict_is_blocked_from_new_permission_requests(self):
        approval = _valid_approval()
        digest = approval["source_text_sha256"]
        block = {
            "approval_id": APPROVAL_ID,
            "source_text_sha256": digest,
            "status": "blocked_due_rights_conflict",
            "exclusion_scope": "exclude_from_runtime_retrieval_until_rights_resolved",
            "reason": "Exact catalogue entry has an unresolved copyright restriction.",
            "evidence_urls": ["https://example.org/rights-record"],
        }
        self._write(self.runtime_blocks, [block])
        requests, summary = self._build()
        self.assertEqual(requests, [])
        self.assertEqual(summary["blocked_due_known_rights_conflict"], 1)
        self.assertEqual(summary["runtime_retrieval_authorized_by_this_queue"], 0)

    def test_rights_block_with_mismatched_source_hash_fails_closed(self):
        block = {
            "approval_id": APPROVAL_ID,
            "source_text_sha256": "0" * 64,
            "status": "blocked_due_rights_conflict",
            "exclusion_scope": "exclude_from_runtime_retrieval_until_rights_resolved",
            "reason": "Unresolved rights conflict.",
            "evidence_urls": ["https://example.org/rights-record"],
        }
        self._write(self.runtime_blocks, [block])
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            self._build()

    def test_duplicate_approval_ids_fail_closed(self):
        row = _valid_approval()
        self._write(self.approvals, [row, row])
        with self.assertRaisesRegex(ValueError, "Duplicate approval_id"):
            self._build()


if __name__ == "__main__":
    unittest.main(verbosity=2)
