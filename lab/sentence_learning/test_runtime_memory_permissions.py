import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from validate_runtime_memory_permissions import (
    EXPECTED_JS_PATH,
    git_blob_sha,
    validate_runtime_memory_permissions,
)


SOURCE = "טקסט מקור מדויק לבדיקת הרשאת שליפה לקריאה בלבד."
APPROVAL_ID = "approval-read-only-fixture"
SOURCE_ID = "source-read-only-fixture"


def build_fixture(root: Path, *, permission_changes=None, js_changes=None):
    source_sha = hashlib.sha256(SOURCE.encode("utf-8")).hexdigest()
    approval = {
        "approval_id": APPROVAL_ID,
        "status": "approved",
        "approval_type": "exact_source_preservation",
        "source_id": SOURCE_ID,
        "source_text": SOURCE,
        "approved_text": SOURCE,
        "source_text_sha256": source_sha,
        "domain": "tanakh",
        "work": "Genesis",
        "reference": "Genesis 1:1",
        "version_title": "Miqra according to the Masorah",
        "license": "CC-BY-SA",
        "source_url": "https://example.org/source",
        "attribution_url": "https://example.org/attribution",
        "approval_scope": "exact_source_preservation_only",
        "user_consent": {
            "received": True,
            "scope": "exact_source_preservation_only",
            "source_text_sha256": source_sha,
        },
        "source_checks": {
            "reference_checked": True,
            "edition_checked": True,
            "source_text_checked": True,
            "license_checked": True,
            "attribution_checked": True,
        },
    }
    js_record = {
        "record_type": "approved_runtime_source_memory",
        "approval_id": APPROVAL_ID,
        "domain": "tanakh",
        "work": "Genesis",
        "reference": "Genesis 1:1",
        "version_title": "Miqra according to the Masorah",
        "license": "CC-BY-SA",
        "source_url": "https://example.org/source",
        "attribution_url": "https://example.org/attribution",
        "approval_scope": "exact_source_preservation_only",
        "source_checks": {
            "reference_checked": True, "edition_checked": True, "source_text_checked": True,
            "license_checked": True, "attribution_checked": True,
        },
        "runtime_retrieval_approved_by": "user_explicit_chat_approval",
        "runtime_retrieval_approved_at": "2026-12-29",
        "runtime_retrieval_approval_evidence": "Explicit read-only retrieval approval.",
        "sft_training_excluded_by_user": False,
        "public_test_overlap": False,
        "private_blind_holdout_eligible": False,
        "blind_evaluation_allowed": False,
        "source_id": SOURCE_ID,
        "source_text_sha256": source_sha,
        "source_text": SOURCE,
        "usage_scope": "read_only_exact_source_retrieval",
        "runtime_retrieval_allowed": True,
        "sft_eligible": False,
        "lora_eligible": False,
        "model_rewrite_approved": False,
        "model_weights_update_allowed": False,
    }
    if js_changes:
        js_record.update(js_changes)
    js_text = (
        "(function (root) {\n"
        "  const records = Object.freeze("
        + json.dumps([js_record], ensure_ascii=False, indent=2)
        + ");\n"
        "  if (typeof module !== 'undefined' && module.exports) module.exports = records;\n"
        "  if (root) root.ApprovedRuntimeSourceMemory = records;\n"
        "})(typeof globalThis !== 'undefined' ? globalThis : this);\n"
    )
    js_bytes = js_text.encode("utf-8")
    permission = {
        "permission_id": "permission-read-only-fixture",
        "permission_status": "approved",
        "permission_approved_by": "user_explicit_chat_approval",
        "permission_approved_at": "2026-12-29",
        "permission_approval_evidence": "Explicit read-only retrieval approval.",
        "permission_approval_scope": "read_only_exact_source_retrieval",
        "sft_training_excluded_by_user": False,
        "public_test_overlap": False,
        "private_blind_holdout_eligible": False,
        "blind_evaluation_allowed": False,
        "approval_id": APPROVAL_ID,
        "source_id": SOURCE_ID,
        "source_text_sha256": source_sha,
        "runtime_retrieval_allowed": True,
        "usage_scope": "read_only_exact_source_retrieval",
        "sft_eligible": False,
        "lora_eligible": False,
        "model_rewrite_allowed": False,
        "model_weights_update_allowed": False,
        "permission_source_path": EXPECTED_JS_PATH,
        "permission_source_git_blob_sha": git_blob_sha(js_bytes),
    }
    if permission_changes:
        permission.update(permission_changes)

    approvals_path = root / "human_approvals.jsonl"
    permissions_path = root / "runtime_memory_permissions.jsonl"
    js_path = root / "approved_runtime_source_memory_data.js"
    approvals_path.write_text(json.dumps(approval, ensure_ascii=False) + "\n", encoding="utf-8")
    permissions_path.write_text(json.dumps(permission, ensure_ascii=False) + "\n", encoding="utf-8")
    js_path.write_bytes(js_bytes)
    return approvals_path, permissions_path, js_path


class RuntimeMemoryPermissionRegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_valid_three_part_permission_chain_passes(self):
        paths = build_fixture(self.root)
        report = validate_runtime_memory_permissions(*paths)
        self.assertEqual(report["status"], "validated")
        self.assertEqual(report["runtime_retrieval_permissions"], 1)
        self.assertEqual(report["training_authorized_sources_from_this_registry"], 0)
        self.assertFalse(report["model_weights_changed"])

    def test_training_and_rewrite_flags_must_remain_false(self):
        for field in (
            "sft_eligible", "lora_eligible", "model_rewrite_allowed",
            "model_weights_update_allowed",
        ):
            with self.subTest(field=field):
                paths = build_fixture(self.root, permission_changes={field: True})
                with self.assertRaisesRegex(ValueError, field):
                    validate_runtime_memory_permissions(*paths)
                for path in self.root.iterdir():
                    path.unlink()

    def test_stale_git_blob_sha_is_rejected(self):
        paths = build_fixture(
            self.root,
            permission_changes={"permission_source_git_blob_sha": "0" * 40},
        )
        with self.assertRaisesRegex(ValueError, "stale JS registry Git blob SHA"):
            validate_runtime_memory_permissions(*paths)

    def test_source_sha_mismatch_is_rejected(self):
        paths = build_fixture(
            self.root,
            permission_changes={"source_text_sha256": "0" * 64},
        )
        with self.assertRaisesRegex(ValueError, "source SHA-256 does not match"):
            validate_runtime_memory_permissions(*paths)

    def test_js_source_text_must_match_the_approved_source(self):
        paths = build_fixture(self.root, js_changes={"source_text": SOURCE + " תוספת"})
        with self.assertRaisesRegex(ValueError, "does not match source_text"):
            validate_runtime_memory_permissions(*paths)

    def test_duplicate_permission_id_is_rejected(self):
        paths = build_fixture(self.root)
        row = paths[1].read_text(encoding="utf-8")
        paths[1].write_text(row + row, encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate permission_id"):
            validate_runtime_memory_permissions(*paths)

    def test_current_repository_permission_chain_passes(self):
        root = Path(__file__).resolve().parent
        paths = (
            root / "human_approvals.jsonl",
            root / "runtime_memory_permissions.jsonl",
            root / "approved_runtime_source_memory_data.js",
        )
        self.assertTrue(all(path.is_file() for path in paths))
        report = validate_runtime_memory_permissions(*paths)
        self.assertEqual(report["status"], "validated")
        self.assertEqual(report["runtime_retrieval_permissions"], 19)
        self.assertEqual(report["runtime_registry_records"], 19)
        self.assertEqual(report["license_counts"], {"CC-BY": 4, "CC-BY-SA": 14, "Public Domain": 1})


if __name__ == "__main__":
    unittest.main(verbosity=2)
