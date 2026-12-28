from __future__ import annotations

import copy
import json
import os
import tempfile
import unittest
from pathlib import Path

from build_tanach_us_uxlc_training_rights_register import build_register

ROOT = Path(__file__).resolve().parent
SNAPSHOT = Path(os.environ.get("TANACH_SNAPSHOT_DIR", ROOT / "fixture_snapshot"))
AUTH = Path(os.environ.get("TANACH_AUTHORIZATION_PATH", ROOT / "tanach_us_uxlc_authorization_fixture.json"))


class TanachTrainingRightsRegisterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.auth = json.loads(AUTH.read_text(encoding="utf-8"))

    def test_register_includes_39_exact_books_but_keeps_project_gate_closed(self):
        records, summary = build_register(SNAPSHOT, AUTH)
        self.assertEqual(len(records), 39)
        self.assertEqual(summary["source_chapters"], 929)
        self.assertEqual(summary["source_verses"], 23213)
        self.assertTrue(summary["publisher_rights_allow_training"])
        self.assertFalse(summary["project_training_run_authorized"])
        self.assertFalse(summary["eligible_for_dataset_creation"])
        self.assertTrue(all(row["publisher_written_permission_verified"] for row in records))
        self.assertTrue(all(row["publisher_rights_allow_training"] for row in records))
        self.assertTrue(all(row["permission_grant_id"] == summary["permission_grant_id"] for row in records))
        self.assertTrue(all(row["permission_evidence_document"] == "tanach_us_uxlc_authorization_2026-12-28.json" for row in records))
        self.assertTrue(all(row["project_training_run_authorized"] is False for row in records))
        self.assertTrue(all(row["dataset_created"] is False for row in records))

    def test_sefaria_historical_versions_cannot_be_included(self):
        auth = copy.deepcopy(self.auth)
        auth["authorized_source_snapshot"]["historical_sefaria_snapshot_match_verified"] = True
        with tempfile.TemporaryDirectory() as temp:
            auth_path = Path(temp) / "auth.json"
            auth_path.write_text(json.dumps(auth), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "historical_sefaria_scope_must_remain_unverified"):
                build_register(SNAPSHOT, auth_path)

    def test_publisher_permission_cannot_open_project_training_gate(self):
        auth = copy.deepcopy(self.auth)
        auth["project_quality_and_execution"]["project_training_run_authorized"] = True
        with tempfile.TemporaryDirectory() as temp:
            auth_path = Path(temp) / "auth.json"
            auth_path.write_text(json.dumps(auth), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "project_execution_must_remain_locked"):
                build_register(SNAPSHOT, auth_path)

    def test_missing_model_weight_permission_is_rejected(self):
        auth = copy.deepcopy(self.auth)
        auth["authorized_scopes"]["model_weight_updates"] = False
        with tempfile.TemporaryDirectory() as temp:
            auth_path = Path(temp) / "auth.json"
            auth_path.write_text(json.dumps(auth), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "publisher_permission_missing:model_weight_updates"):
                build_register(SNAPSHOT, auth_path)

    def test_all_dh_books_remain_outside_the_39_book_register(self):
        records, summary = build_register(SNAPSHOT, AUTH)
        self.assertEqual(summary["dh_files_excluded"], 5)
        self.assertEqual(len(records), 39)
        self.assertFalse(any("DH" in row["source_book_file"] for row in records))


if __name__ == "__main__":
    unittest.main()
