import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from validate_runtime_memory_permissions import git_blob_sha
from validate_blind_evaluation_permissions import validate_blind_evaluation_source_permissions

TEXT = "קטע מקור מדויק לצורך בדיקת הרשאת הערכה עיוורת."
DIGEST = hashlib.sha256(TEXT.encode("utf-8")).hexdigest()
CHECKS = {
    "reference_checked": True, "edition_checked": True, "source_text_checked": True,
    "license_checked": True, "attribution_checked": True,
}
SOURCE_ID = "fixture-source-1"
APPROVAL_ID = "fixture-source-approval-1"
PUBLIC_TEST_ID = "tanakh-genesis-1-3-additional-20261224"
RIGHTS_BLOCKED_ID = "shulchan_aruch-a932a57ff15306a05af8"
PRIOR_BLIND_ID = "tanakh-d898ea63697883bb01a8"
PRIOR_BLIND_APPROVAL_ID = "prior-blind-source-approval"
PRIOR_BLIND_TEXT = "טקסט בראשית ל״א:ל״ט שכבר שימש בהערכה עיוורת קודמת."
PRIOR_BLIND_DIGEST = hashlib.sha256(PRIOR_BLIND_TEXT.encode("utf-8")).hexdigest()


def fixture_rows():
    source = {
        "record_type": "approved_public_domain_source_memory",
        "usage_scope": "read_only_exact_source_retrieval",
        "source_id": SOURCE_ID, "approval_id": APPROVAL_ID, "domain": "tanakh",
        "work": "Test Work", "reference": "Test Work 1:1", "version_title": "Verified Test Edition",
        "license": "Public Domain", "source_url": "https://example.org/source",
        "attribution_url": "https://example.org/catalogue", "source_text_sha256": DIGEST,
        "source_text": TEXT, "source_checks": dict(CHECKS),
    }
    approval = {
        "approval_id": APPROVAL_ID, "status": "approved", "approval_type": "exact_source_preservation",
        "source_id": SOURCE_ID, "domain": "tanakh", "work": "Test Work",
        "reference": "Test Work 1:1", "version_title": "Verified Test Edition",
        "license": "Public Domain", "source_url": source["source_url"],
        "attribution_url": source["attribution_url"],
        "source_text": TEXT, "approved_text": TEXT, "source_text_sha256": DIGEST,
        "approval_scope": "exact_source_preservation_only", "source_checks": dict(CHECKS),
        "user_consent": {"received": True, "scope": "exact_source_preservation_only"},
    }
    permission = {
        "evaluation_permission_id": "blind-evaluation-only-fixture-source-1",
        "blind_evaluation_approval_id": "user-blind-evaluation-only-fixture-1",
        "source_approval_id": APPROVAL_ID, "source_id": SOURCE_ID, "source_text_sha256": DIGEST,
        "domain": "tanakh", "work": "Test Work", "reference": "Test Work 1:1",
        "version_title": "Verified Test Edition", "license": "Public Domain",
        "source_url": source["source_url"], "attribution_url": source["attribution_url"],
        "rights_status": "verified", "rights_basis": "Verified exact source and catalogue record; blind evaluation only.",
        "rights_evidence_urls": [source["source_url"], source["attribution_url"]],
        "source_checks": dict(CHECKS), "permission_status": "approved",
        "approved_by": "user_explicit_blind_evaluation_approval", "approved_at": "2026-12-29",
        "approval_evidence": "User approved private blind evaluation only.",
        "usage_scope": "private_blind_evaluation_only", "blind_evaluation_allowed": True,
        "private_blind_holdout_eligible": True, "public_test_overlap": False,
        "runtime_retrieval_allowed": False, "sft_eligible": False, "lora_eligible": False,
        "model_rewrite_allowed": False, "model_weights_update_allowed": False,
    }
    public_source = dict(source)
    public_source.update({"source_id": PUBLIC_TEST_ID, "approval_id": "public-test-source-approval",
                          "reference": "Genesis 1:3", "source_text_sha256": "1"*64, "source_text": "public test text"})
    public_approval = dict(approval)
    public_approval.update({"source_id": PUBLIC_TEST_ID, "approval_id": "public-test-source-approval",
                            "source_text": "public test text", "approved_text": "public test text",
                            "source_text_sha256": "1"*64})
    public_exclusion = {"source_id": PUBLIC_TEST_ID, "status": "excluded_public_test_overlap",
                        "public_test_overlap": True, "source_text_sha256": "1"*64}
    rights_exclusion = {"source_id": RIGHTS_BLOCKED_ID, "status": "blocked_due_rights_conflict",
                        "source_text_sha256": "2"*64}
    prior_source = dict(source)
    prior_source.update({
        "source_id": PRIOR_BLIND_ID, "approval_id": PRIOR_BLIND_APPROVAL_ID,
        "reference": "Genesis 31:39", "source_text": PRIOR_BLIND_TEXT,
        "source_text_sha256": PRIOR_BLIND_DIGEST,
    })
    prior_approval = dict(approval)
    prior_approval.update({
        "source_id": PRIOR_BLIND_ID, "approval_id": PRIOR_BLIND_APPROVAL_ID,
        "reference": "Genesis 31:39", "source_text": PRIOR_BLIND_TEXT,
        "approved_text": PRIOR_BLIND_TEXT, "source_text_sha256": PRIOR_BLIND_DIGEST,
    })
    prior_exclusion = {
        "source_id": PRIOR_BLIND_ID, "status": "excluded_prior_blind_evaluation",
        "reference": "Genesis 31:39", "public_test_overlap": False,
        "prior_study_id": "torah-strict-fidelity-blind-2026-12-23-run-51411248949",
        "source_text_sha256": PRIOR_BLIND_DIGEST,
    }
    return (
        source, approval, permission, public_source, public_approval,
        public_exclusion, rights_exclusion, prior_source, prior_approval, prior_exclusion,
    )


class BlindEvaluationPermissionTests(unittest.TestCase):
    def write_fixture(self, root, *, permission_changes=None):
        (
            source, approval, permission, public_source, public_approval,
            public_exclusion, rights_exclusion, prior_source, prior_approval, prior_exclusion,
        ) = fixture_rows()
        if permission_changes:
            permission.update(permission_changes)
        # The blind-only source register is the human exact-source-preservation log,
        # not the runtime retrieval registry. The same file is supplied to both
        # validator parameters to prove that no retrieval permission is required.
        approvals_path = root / "human_approvals.jsonl"
        approvals_path.write_text(
            json.dumps(approval, ensure_ascii=False) + "\n"
            + json.dumps(public_approval, ensure_ascii=False) + "\n"
            + json.dumps(prior_approval, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        permissions_path = root / "permissions.json"
        permissions_path.write_text(json.dumps({
            "schema_version": 1, "approval_scope": "private_blind_evaluation_only",
            "source_registry_path": "human_approvals.jsonl",
            "source_registry_git_blob_sha": git_blob_sha(approvals_path.read_bytes()),
            "permissions": [permission],
        }), encoding="utf-8")
        exclusions_path = root / "exclusions.json"
        exclusions_path.write_text(json.dumps({
            "schema_version": 1, "exclusions": [public_exclusion, rights_exclusion, prior_exclusion],
        }), encoding="utf-8")
        runtime_exclusions_path = root / "runtime-exclusions.jsonl"
        runtime_exclusions_path.write_text(json.dumps(rights_exclusion) + "\n", encoding="utf-8")
        return permissions_path, exclusions_path, approvals_path, approvals_path, runtime_exclusions_path

    def test_valid_private_blind_permission_passes_without_opening_training_or_retrieval(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = validate_blind_evaluation_source_permissions(*self.write_fixture(Path(tmp)))
            self.assertEqual(result["approved_blind_evaluation_permission_records"], 1)
            self.assertEqual(result["training_authorized_sources_from_this_registry"], 0)
            self.assertEqual(result["runtime_retrieval_authorized_by_this_registry"], 0)

    def test_permission_validator_does_not_claim_complete_experiment_pairs(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = validate_blind_evaluation_source_permissions(*self.write_fixture(Path(tmp)))
            self.assertEqual(result["approved_blind_evaluation_permission_records"], 1)
            self.assertEqual(result["additional_permission_records_needed_to_reach_20"], 19)
            self.assertIs(result["pair_completeness_checked"], False)
            self.assertIsNone(result["complete_paired_source_groups_verified"])
            self.assertIs(result["private_blind_holdout_created"], False)
            self.assertIs(result["blind_quality_gate_passed"], False)

    def test_public_test_overlap_is_rejected_when_added_to_permissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_fixture(Path(tmp))
            doc_path = Path(tmp) / "permissions.json"
            document = json.loads(doc_path.read_text())
            public_permission = dict(document["permissions"][0])
            public_permission.update({"source_approval_id": "public-test-source-approval",
                                      "source_id": PUBLIC_TEST_ID,
                                      "blind_evaluation_approval_id": "blind-public-test",
                                      "evaluation_permission_id": "blind-evaluation-public-test"})
            document["permissions"].append(public_permission)
            doc_path.write_text(json.dumps(document))
            with self.assertRaisesRegex(ValueError, "source set mismatch"):
                validate_blind_evaluation_source_permissions(*paths)

    def test_previously_blind_reviewed_source_is_excluded_from_new_holdout(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_fixture(Path(tmp))
            doc_path = Path(tmp) / "permissions.json"
            document = json.loads(doc_path.read_text())
            prior_permission = dict(document["permissions"][0])
            prior_permission.update({
                "source_id": PRIOR_BLIND_ID,
                "source_approval_id": PRIOR_BLIND_APPROVAL_ID,
                "blind_evaluation_approval_id": "blind-prior-review",
                "evaluation_permission_id": "blind-evaluation-prior-review",
            })
            document["permissions"].append(prior_permission)
            doc_path.write_text(json.dumps(document))
            with self.assertRaisesRegex(ValueError, "source set mismatch"):
                validate_blind_evaluation_source_permissions(*paths)

    def test_prior_blind_evaluation_exclusion_cannot_be_removed(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_fixture(Path(tmp))
            exclusions_path = Path(tmp) / "exclusions.json"
            document = json.loads(exclusions_path.read_text())
            document["exclusions"] = [
                row for row in document["exclusions"] if row["source_id"] != PRIOR_BLIND_ID
            ]
            exclusions_path.write_text(json.dumps(document))
            with self.assertRaisesRegex(ValueError, "Genesis 31:39 must remain excluded"):
                validate_blind_evaluation_source_permissions(*paths)

    def test_runtime_retrieval_permission_cannot_be_reused(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_fixture(Path(tmp), permission_changes={"runtime_retrieval_allowed": True})
            with self.assertRaisesRegex(ValueError, "improperly authorizes"):
                validate_blind_evaluation_source_permissions(*paths)

    def test_training_permission_cannot_be_reused(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_fixture(Path(tmp), permission_changes={"sft_eligible": True})
            with self.assertRaisesRegex(ValueError, "improperly authorizes"):
                validate_blind_evaluation_source_permissions(*paths)

    def test_exact_source_hash_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_fixture(Path(tmp), permission_changes={"source_text_sha256": "0"*64})
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                validate_blind_evaluation_source_permissions(*paths)

    def test_changed_source_edition_metadata_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_fixture(Path(tmp), permission_changes={"version_title": "Different Edition"})
            with self.assertRaisesRegex(ValueError, "does not match source registry field version_title"):
                validate_blind_evaluation_source_permissions(*paths)

    def test_source_registry_blob_change_requires_permission_registry_refresh(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_fixture(Path(tmp))
            paths[3].write_text(paths[3].read_text() + "// changed\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "stale source-preservation approval-register Git blob SHA"):
                validate_blind_evaluation_source_permissions(*paths)

    def test_separate_blind_approval_id_is_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_fixture(Path(tmp), permission_changes={"blind_evaluation_approval_id": APPROVAL_ID})
            with self.assertRaisesRegex(ValueError, "reused the source-preservation"):
                validate_blind_evaluation_source_permissions(*paths)

    def test_original_source_preservation_consent_does_not_replace_user_blind_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_fixture(Path(tmp), permission_changes={"approved_by": "user_explicit_chat_approval"})
            with self.assertRaisesRegex(ValueError, "lacks the user's separate"):
                validate_blind_evaluation_source_permissions(*paths)

    def test_missing_license_attribution_evidence_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_fixture(Path(tmp), permission_changes={"rights_evidence_urls": []})
            with self.assertRaisesRegex(ValueError, "no source-rights evidence"):
                validate_blind_evaluation_source_permissions(*paths)


if __name__ == "__main__":
    unittest.main(verbosity=2)
