from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from validate_tanach_training_permission import validate_authorization

AUTHORIZATION = Path(__file__).with_name("tanach_us_uxlc_authorization_2026-12-28.json")


class TanachTrainingPermissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.original = json.loads(AUTHORIZATION.read_text(encoding="utf-8"))

    def valid_copy(self):
        return copy.deepcopy(self.original)

    def test_written_permission_and_exact_snapshot_are_recognized(self):
        report = validate_authorization(self.valid_copy())
        self.assertTrue(report["publisher_training_permission_verified"])
        self.assertTrue(report["exact_authorized_snapshot_verified"])
        self.assertFalse(report["project_training_run_authorized"])
        self.assertFalse(report["dataset_created"])
        self.assertFalse(report["training_started"])
        self.assertFalse(report["model_weights_changed"])

    def test_changed_snapshot_hash_is_rejected(self):
        doc = self.valid_copy()
        doc["authorized_source_snapshot"]["archive_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "authorized_snapshot_sha256_mismatch"):
            validate_authorization(doc)

    def test_missing_written_confirmation_is_rejected(self):
        doc = self.valid_copy()
        doc["authorization_evidence"]["exact_reply"] = "Thanks for your note."
        with self.assertRaisesRegex(ValueError, "email_reply_does_not_confirm"):
            validate_authorization(doc)

    def test_unmatched_historical_sefaria_scope_is_rejected(self):
        doc = self.valid_copy()
        doc["authorized_source_snapshot"]["historical_sefaria_snapshot_match_verified"] = True
        with self.assertRaisesRegex(ValueError, "unverified_historical_sefaria_text"):
            validate_authorization(doc)

    def test_third_party_fonts_cannot_be_included(self):
        doc = self.valid_copy()
        doc["scope_limits"]["third_party_fonts_included"] = True
        with self.assertRaisesRegex(ValueError, "third_party_fonts_must_remain_excluded"):
            validate_authorization(doc)

    def test_missing_attribution_requirement_is_rejected(self):
        doc = self.valid_copy()
        doc["authorized_scopes"]["attribution_required"] = False
        with self.assertRaisesRegex(ValueError, "publisher_permission_attribution_required"):
            validate_authorization(doc)

    def test_project_run_cannot_be_authorized_by_publisher_email(self):
        doc = self.valid_copy()
        doc["project_quality_and_execution"]["project_training_run_authorized"] = True
        with self.assertRaisesRegex(ValueError, "project_execution_flag_must_remain_false"):
            validate_authorization(doc)

    def test_model_weights_must_remain_unchanged_in_preflight(self):
        doc = self.valid_copy()
        doc["project_quality_and_execution"]["model_weights_changed"] = True
        with self.assertRaisesRegex(ValueError, "project_execution_flag_must_remain_false"):
            validate_authorization(doc)

    def test_index_fingerprint_mismatch_is_rejected(self):
        doc = self.valid_copy()
        doc["project_training_rights_status"]["exact_verse_index_sha256"] = "f" * 64
        with self.assertRaisesRegex(ValueError, "exact_verse_index_sha256_mismatch"):
            validate_authorization(doc)


    def test_report_keeps_publisher_scope_and_source_exclusions_explicit(self):
        report = validate_authorization(self.valid_copy())
        self.assertIn("SFT training data", report["publisher_confirmed_uses"])
        self.assertIn("LoRA training data", report["publisher_confirmed_uses"])
        self.assertIn("model-weight updates", report["publisher_confirmed_uses"])
        self.assertTrue(report["attribution_required"])
        self.assertIn(
            "historical Sefaria text versions not matched to this UXLC snapshot",
            report["excluded_material"],
        )
        self.assertIn("third-party fonts", report["excluded_material"])


if __name__ == "__main__":
    unittest.main()
