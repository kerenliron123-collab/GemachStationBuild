import json
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from staging_editor_workbench import StagingWorkbench, make_handler
from http.server import ThreadingHTTPServer


REGISTRY = Path(__file__).with_name("human_approvals.jsonl")


class StagingEditorWorkbenchTests(unittest.TestCase):
    def setUp(self):
        self.workbench = StagingWorkbench(REGISTRY)
        self.catalog = self.workbench.catalog()
        self.record = self.workbench.records[self.catalog["eligible"][0]["approval_id"]]
        self.approval_id = self.record["approval_id"]
        self.source_text = self.record["source_text"]

    def tearDown(self):
        self.workbench.close()

    def test_real_registry_has_twenty_eligible_and_one_legacy_blocked(self):
        self.assertEqual(len(self.catalog["eligible"]), 20)
        self.assertEqual(len(self.catalog["blocked"]), 1)
        self.assertEqual(
            self.catalog["blocked"][0]["reason"],
            "approval_scope_missing_or_too_broad",
        )

    def test_exact_copy_is_valid_for_review_but_not_auto_approved(self):
        result = self.workbench.validate(self.approval_id, self.source_text)
        self.assertEqual(result["status"], "eligible_for_human_review")
        self.assertFalse(result["auto_approved"])
        self.assertFalse(result["persisted"])

    def test_any_text_change_is_blocked(self):
        changed = self.source_text + " "
        result = self.workbench.validate(self.approval_id, changed)
        self.assertEqual(result["status"], "blocked_candidate_not_exact")

    def test_legacy_record_is_not_listed_as_eligible(self):
        legacy = self.catalog["blocked"][0]["approval_id"]
        result = self.workbench.validate(legacy, self.workbench.records[legacy]["source_text"])
        self.assertEqual(result["status"], "blocked_source_approval")

    def test_save_requires_explicit_staging_confirmation(self):
        with self.assertRaisesRegex(ValueError, "explicit_staging_confirmation_required"):
            self.workbench.save(self.approval_id, self.source_text, "operator-test", False)
        self.assertEqual(self.workbench.export_jsonl(), "")

    def test_save_requires_reviewer_identifier(self):
        with self.assertRaisesRegex(ValueError, "reviewer_id_required"):
            self.workbench.save(self.approval_id, self.source_text, " ", True)
        self.assertEqual(self.workbench.export_jsonl(), "")

    def test_modified_candidate_never_saves(self):
        with self.assertRaisesRegex(ValueError, "candidate_blocked"):
            self.workbench.save(self.approval_id, self.source_text + "x", "operator-test", True)
        self.assertEqual(self.workbench.export_jsonl(), "")

    def test_explicit_staging_acceptance_saves_only_to_ephemeral_export(self):
        result = self.workbench.save(
            self.approval_id, self.source_text, "operator-test", True
        )
        self.assertEqual(result["stage_decision"], "accepted_for_staging_only")
        self.assertFalse(result["persisted_to_canonical_registry"])
        self.assertFalse(result["persisted_to_approved_memory"])
        row = json.loads(self.workbench.export_jsonl())
        self.assertEqual(row["source_text"], self.source_text)
        self.assertEqual(row["stage_decision"], "accepted_for_staging_only")
        self.assertNotEqual(row.get("status"), "approved")

    def test_staging_export_does_not_modify_canonical_registry(self):
        before = REGISTRY.read_bytes()
        self.workbench.save(self.approval_id, self.source_text, "operator-test", True)
        after = REGISTRY.read_bytes()
        self.assertEqual(before, after)

    def test_pending_source_cannot_be_saved(self):
        pending = dict(self.record)
        pending["status"] = "pending"
        self.workbench.records["synthetic-pending"] = pending
        with self.assertRaisesRegex(ValueError, "candidate_blocked"):
            self.workbench.save("synthetic-pending", self.source_text, "operator-test", True)

    def test_http_ui_and_api_complete_preview_cycle(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.workbench))
        server.daemon_threads = True
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with urlopen(base + "/") as response:
                html = response.read().decode("utf-8")
                self.assertEqual(response.status, 200)
                self.assertIn("סביבת בדיקת שילוב", html)
                self.assertIn("אישור ושמירה זמנית לבדיקה", html)

            with urlopen(base + "/api/sources") as response:
                sources = json.loads(response.read().decode("utf-8"))
                self.assertEqual(len(sources["eligible"]), 20)

            body = json.dumps({
                "approval_id": self.approval_id,
                "candidate_text": self.source_text,
            }).encode("utf-8")
            request = Request(base + "/api/validate", data=body, headers={"Content-Type":"application/json"})
            with urlopen(request) as response:
                decision = json.loads(response.read().decode("utf-8"))
                self.assertEqual(decision["status"], "eligible_for_human_review")

            body = json.dumps({
                "approval_id": self.approval_id,
                "candidate_text": self.source_text,
                "reviewer_id": "operator-test",
                "confirm_staging_only": True,
            }).encode("utf-8")
            request = Request(base + "/api/save", data=body, headers={"Content-Type":"application/json"})
            with urlopen(request) as response:
                saved = json.loads(response.read().decode("utf-8"))
                self.assertEqual(saved["stage_decision"], "accepted_for_staging_only")

            with urlopen(base + "/api/export") as response:
                export = response.read().decode("utf-8")
                self.assertIn("accepted_for_staging_only", export)
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_http_save_without_confirm_is_rejected(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.workbench))
        server.daemon_threads = True
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            body = json.dumps({
                "approval_id": self.approval_id,
                "candidate_text": self.source_text,
                "reviewer_id": "operator-test",
                "confirm_staging_only": False,
            }).encode("utf-8")
            request = Request(base + "/api/save", data=body, headers={"Content-Type":"application/json"})
            with self.assertRaises(HTTPError) as error:
                urlopen(request)
            self.assertEqual(error.exception.code, 400)
            self.assertEqual(self.workbench.export_jsonl(), "")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
