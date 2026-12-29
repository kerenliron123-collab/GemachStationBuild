import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from sentence_lab import GENERATION_SYSTEM
from run_multi_source_memory_experiment import (
    load_isolated_pair_permissions,
    run_multi_source_experiment,
    select_approved_records,
)


def approval(approval_id, source_text, domain, work, reference):
    return {
        "approval_id": approval_id,
        "source_id": approval_id + "-source",
        "source_text_sha256": hashlib.sha256(source_text.encode("utf-8")).hexdigest(),
        "approval_scope": "exact_source_preservation_only",
        "model_rewrite_approval": False,
        "status": "approved",
        "approval_type": "exact_source_preservation",
        "domain": domain,
        "work": work,
        "reference": reference,
        "source_text": source_text,
        "approved_text": source_text,
        "required_terms": [],
        "approved_by": "test-human",
        "approved_at": "2026-12-23",
        "decision_note": "Test fixture only.",
    }


class MultiSourceFakeClient:
    model = "fake-multi-source-model"

    def __init__(self, endpoint=None, model=None):
        self.model = model or self.model

    def complete(self, system, user, temperature=0.2):
        if system == GENERATION_SYSTEM:
            prompt = json.loads(user)
            source = prompt["source_text_to_rewrite"]
            memory = prompt.get("previous_human_approved_versions_of_this_exact_source", [])
            if memory:
                candidate = source
                style = "exact-source-memory-copy"
            else:
                candidate = source + " נוסח בסיס לניסוי"
                style = "baseline-test-candidate"
            return json.dumps({
                "candidates": [{"text": candidate, "style": style}],
                "cannot_rewrite": False,
            }, ensure_ascii=False)
        return json.dumps({
            "reviews": [{
                "index": 0, "meaning_preserved": False,
                "adds_information": True, "omits_information": False,
                "changes_key_terms": False, "risk": "uncertain", "notes": "test only"
            }]
        }, ensure_ascii=False)


class MultiSourceMemoryTests(unittest.TestCase):
    def rows(self):
        return [
            approval("approval-a", "מקור ראשון לצורך ניסוי רב מקורי.", "tanakh", "בראשית", "א׳:א׳"),
            approval("approval-b", "מקור שני לצורך ניסוי רב מקורי.", "gemara_bavli", "ברכות", "ב׳ ע״א"),
        ]

    def permissions(self, rows=None):
        selected = rows if rows is not None else self.rows()
        return [
            {
                "permission_id": "test-runtime-" + row["approval_id"],
                "permission_status": "approved",
                "approval_id": row["approval_id"],
                "source_id": row["source_id"],
                "source_text_sha256": row["source_text_sha256"],
                "runtime_retrieval_allowed": True,
                "usage_scope": "read_only_exact_source_retrieval",
                "sft_eligible": False,
                "lora_eligible": False,
                "model_rewrite_allowed": False,
                "model_weights_update_allowed": False,
                "permission_source_path": "test-fixture/runtime_memory_permissions.jsonl",
                "permission_source_git_blob_sha": "a" * 40,
            }
            for row in selected
        ]

    def isolated_fixture(self, root):
        source_ids = [
            "rambam-98766ba89f5e6384fad2",
            "rambam-12ba488370b34dfbb4e4",
            "rambam-9e06d101e394534c5d28",
        ]
        rows = []
        blind_rows = []
        grants = []
        for index, source_id in enumerate(source_ids, 1):
            approval_id = "human-source-preservation-" + source_id
            source_text = f"מקור רמב״ם {index} מדויק לצורך בדיקת הרשאה מבודדת."
            row = approval(
                approval_id, source_text, "rambam",
                "משנה תורה", f"הלכה {index}:1",
            )
            row["source_id"] = source_id
            rows.append(row)
            blind_rows.append({
                "evaluation_permission_id": "blind-evaluation-only-" + source_id,
                "source_approval_id": approval_id,
                "source_id": source_id,
                "source_text_sha256": row["source_text_sha256"],
                "work": row["work"],
                "reference": row["reference"],
                "permission_status": "approved",
                "usage_scope": "private_blind_evaluation_only",
                "blind_evaluation_allowed": True,
                "private_blind_holdout_eligible": True,
                "public_test_overlap": False,
            })
            grants.append({
                "permission_id": "isolated-blind-memory-" + source_id,
                "approval_id": approval_id,
                "source_id": source_id,
                "source_text_sha256": row["source_text_sha256"],
                "blind_evaluation_permission_id": blind_rows[-1]["evaluation_permission_id"],
                "user_blind_approval_id": "user-blind-" + str(index),
                "permission_status": "approved",
                "approved_by": "user_explicit_blind_memory_comparison_approval",
                "approved_at": "2026-12-29",
                "approval_evidence": "User explicitly approved isolated private blind pair generation.",
                "usage_scope": "private_blind_memory_comparison_only",
                "execution_context": "isolated_experiment_databases_only",
                "allowed_operations": [
                    "generate_baseline_memory_pair",
                    "inject_exact_approved_source_into_isolated_memory_arm",
                    "prepare_private_blind_evaluation_pair",
                ],
                "pair_generation_allowed": True,
                "memory_injection_allowed": True,
                "private_blind_evaluation_only": True,
                "editor_runtime_retrieval_allowed": False,
                "runtime_retrieval_allowed": False,
                "sft_eligible": False,
                "lora_eligible": False,
                "model_rewrite_allowed": False,
                "model_weights_update_allowed": False,
                "training_dataset_change_allowed": False,
            })
        path = root / "isolated-permissions.json"
        path.write_text(json.dumps({
            "schema_version": 1,
            "approval_scope": "private_blind_memory_comparison_only",
            "permissions": grants,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        return rows, blind_rows, load_isolated_pair_permissions(path), grants

    def test_preservation_approvals_without_runtime_permission_are_not_selected(self):
        with self.assertRaisesRegex(ValueError, "No exact-source approvals"):
            select_approved_records(self.rows(), [])

    def test_runtime_permission_hash_must_match_exact_approval_text(self):
        rows = self.rows()
        permissions = self.permissions(rows)
        permissions[0]["source_text_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            select_approved_records(rows, permissions, ["approval-a"])

    def test_runtime_permission_cannot_enable_training_or_weight_updates(self):
        rows = self.rows()
        permissions = self.permissions(rows)
        permissions[0]["model_weights_update_allowed"] = True
        with self.assertRaisesRegex(ValueError, "model_weights_update_allowed=false"):
            select_approved_records(rows, permissions, ["approval-a"])

    def test_selects_only_explicitly_approved_runtime_retrieval_records(self):
        rows = self.rows() + [{
            **self.rows()[0],
            "approval_id": "pending-candidate",
            "status": "pending_human_review",
        }]
        selected = select_approved_records(rows, self.permissions())
        self.assertEqual([row["approval_id"] for row in selected], ["approval-a", "approval-b"])

    def test_requested_unapproved_record_is_rejected(self):
        pending = self.rows()[0]
        pending["status"] = "pending_human_review"
        with self.assertRaises(ValueError):
            select_approved_records([pending], self.permissions([self.rows()[0]]), ["approval-a"])

    def test_isolated_private_blind_permission_authorizes_pair_generation_without_runtime_access(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows, blind_rows, grants, _ = self.isolated_fixture(Path(tmp))
            selected = select_approved_records(
                rows, [], blind_permissions=blind_rows,
                isolated_pair_permissions=grants,
            )
            self.assertEqual(len(selected), 3)
            self.assertTrue(all("_isolated_pair_permission" in row for row in selected))
            self.assertTrue(all("_runtime_retrieval_permission" not in row for row in selected))
            self.assertTrue(all(row["_pair_execution_permission"]["runtime_retrieval_allowed"] is False for row in selected))

    def test_isolated_private_blind_permission_supports_mixed_pair_report_without_runtime_grant(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows, blind_rows, grants, _ = self.isolated_fixture(Path(tmp))
            selected = select_approved_records(
                rows, [], blind_permissions=blind_rows,
                isolated_pair_permissions=grants,
            )
            report = run_multi_source_experiment(
                selected,
                Path(tmp) / "db",
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-multi-source-model",
                client_factory=MultiSourceFakeClient,
            )
        self.assertEqual(report["status"], "multi_source_memory_comparison_completed")
        self.assertEqual(report["source_count"], 3)
        self.assertEqual(report["runtime_retrieval_permissions"], [])
        self.assertEqual(len(report["isolated_blind_memory_comparison_permissions"]), 3)
        self.assertEqual(len(report["pair_execution_permissions"]), 3)
        self.assertTrue(all(not item["editor_runtime_retrieval_allowed"] for item in report["pair_execution_permissions"]))
        self.assertTrue(all(not item["model_weights_update_allowed"] for item in report["pair_execution_permissions"]))
        self.assertFalse(report["model_weights_changed"])

    def test_isolated_permission_rejects_duplicate_allowed_operations(self):
        with tempfile.TemporaryDirectory() as tmp:
            _, _, _, grants = self.isolated_fixture(Path(tmp))
            grants[0]["allowed_operations"].append(grants[0]["allowed_operations"][0])
            path = Path(tmp) / "duplicate-operations.json"
            path.write_text(json.dumps({
                "schema_version": 1,
                "approval_scope": "private_blind_memory_comparison_only",
                "permissions": grants,
            }), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unexpected isolated operation set"):
                load_isolated_pair_permissions(path)

    def test_isolated_permission_rejects_attempt_to_open_runtime_or_training(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows, blind_rows, _, grants = self.isolated_fixture(Path(tmp))
            grants[0]["runtime_retrieval_allowed"] = True
            path = Path(tmp) / "tampered.json"
            path.write_text(json.dumps({
                "schema_version": 1,
                "approval_scope": "private_blind_memory_comparison_only",
                "permissions": grants,
            }), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "improperly opens runtime retrieval or training"):
                load_isolated_pair_permissions(path)

    def test_isolated_permission_exact_source_hash_must_match_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows, blind_rows, _, grant_rows = self.isolated_fixture(Path(tmp))
            grant_rows[0]["source_text_sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "does not match the blind-approved exact source"):
                select_approved_records(
                    rows, [], blind_permissions=blind_rows,
                    isolated_pair_permissions={
                        row["approval_id"]: row for row in grant_rows
                    },
                )

    def test_isolated_permission_requires_separate_blind_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows, _, isolated_grants, _ = self.isolated_fixture(Path(tmp))
            with self.assertRaisesRegex(ValueError, "requires the separate blind-only registry"):
                select_approved_records(
                    rows, [], isolated_pair_permissions=isolated_grants,
                )

    def test_multi_source_run_keeps_each_source_in_separate_baseline_and_memory_arms(self):
        approvals = select_approved_records(self.rows(), self.permissions())
        with tempfile.TemporaryDirectory() as tmp:
            report = run_multi_source_experiment(
                approvals,
                Path(tmp),
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-multi-source-model",
                client_factory=MultiSourceFakeClient,
            )
        self.assertEqual(report["status"], "multi_source_memory_comparison_completed")
        self.assertEqual(report["source_count"], 2)
        self.assertEqual(report["attempted_source_count"], 2)
        self.assertEqual(report["failed_source_count"], 0)
        self.assertTrue(report["controls"]["same_model_prompt_and_temperature_across_sources"])
        self.assertEqual(
            {item["permission_id"] for item in report["runtime_retrieval_permissions"]},
            {"test-runtime-approval-a", "test-runtime-approval-b"},
        )
        self.assertTrue(all(not item["model_weights_update_allowed"] for item in report["runtime_retrieval_permissions"]))
        self.assertTrue(report["controls"]["each_source_has_separate_baseline_and_memory_databases"])
        self.assertTrue(report["all_new_candidates_pending"])
        self.assertFalse(report["human_blind_ratings_collected"])
        self.assertFalse(report["model_weights_changed"])
        self.assertEqual(
            {item["source"]["text"] for item in report["reports"]},
            {"מקור ראשון לצורך ניסוי רב מקורי.", "מקור שני לצורך ניסוי רב מקורי."},
        )
        self.assertEqual(
            {item["baseline"]["approved_memory_examples_in_prompt"] for item in report["reports"]},
            {0},
        )
        self.assertEqual(
            {item["memory"]["approved_memory_examples_in_prompt"] for item in report["reports"]},
            {1},
        )

    def test_malformed_json_gets_one_retry_and_both_attempts_are_retained(self):
        first_source = self.rows()[0]["source_text"]

        class FailOnceClient(MultiSourceFakeClient):
            failed_sources = set()

            def complete(self, system, user, temperature=0.2):
                if system == GENERATION_SYSTEM:
                    prompt = json.loads(user)
                    source = prompt["source_text_to_rewrite"]
                    memory = prompt.get("previous_human_approved_versions_of_this_exact_source", [])
                    if source == first_source and not memory and source not in self.failed_sources:
                        self.failed_sources.add(source)
                        return "The model returned a malformed response without a JSON object."
                return super().complete(system, user, temperature)

        FailOnceClient.failed_sources = set()
        approvals = select_approved_records(self.rows(), self.permissions())
        with tempfile.TemporaryDirectory() as tmp:
            report = run_multi_source_experiment(
                approvals,
                Path(tmp),
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-multi-source-model",
                client_factory=FailOnceClient,
            )
            first = report["reports"][0]
            self.assertEqual(first["approval_id"], "approval-a")
            self.assertEqual(len(first["runner_attempts"]), 2)
            self.assertEqual(first["runner_attempts"][0]["status"], "failed")
            self.assertTrue(first["runner_attempts"][0]["retryable_malformed_json"])
            self.assertEqual(first["runner_attempts"][1]["status"], "completed")
            self.assertTrue((Path(tmp) / "attempt-reports").exists())

        self.assertEqual(report["status"], "multi_source_memory_comparison_completed")
        self.assertEqual(report["completed_source_count"], 2)
        self.assertEqual(report["failed_source_count"], 0)


    def test_timeout_gets_one_retry_and_both_attempts_are_retained(self):
        first_source = self.rows()[0]["source_text"]

        class TimeoutOnceClient(MultiSourceFakeClient):
            timed_out_sources = set()

            def complete(self, system, user, temperature=0.2):
                if system == GENERATION_SYSTEM:
                    prompt = json.loads(user)
                    source = prompt["source_text_to_rewrite"]
                    memory = prompt.get("previous_human_approved_versions_of_this_exact_source", [])
                    if source == first_source and not memory and source not in self.timed_out_sources:
                        self.timed_out_sources.add(source)
                        raise TimeoutError("timed out")
                return super().complete(system, user, temperature)

        TimeoutOnceClient.timed_out_sources = set()
        approvals = select_approved_records(self.rows(), self.permissions())
        with tempfile.TemporaryDirectory() as tmp:
            report = run_multi_source_experiment(
                approvals,
                Path(tmp),
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-multi-source-model",
                client_factory=TimeoutOnceClient,
                max_json_retries=1,
            )
            first = report["reports"][0]
            self.assertEqual(first["approval_id"], "approval-a")
            self.assertEqual(len(first["runner_attempts"]), 2)
            self.assertEqual(first["runner_attempts"][0]["status"], "failed")
            self.assertTrue(first["runner_attempts"][0]["retryable_timeout"])
            self.assertTrue(first["runner_attempts"][0]["retryable_transient_failure"])
            self.assertFalse(first["runner_attempts"][0]["retryable_malformed_json"])
            self.assertEqual(first["runner_attempts"][1]["status"], "completed")

        self.assertEqual(report["status"], "multi_source_memory_comparison_completed")
        self.assertEqual(report["completed_source_count"], 2)
        self.assertEqual(report["failed_source_count"], 0)

    def test_failed_source_does_not_stop_later_sources_and_checkpoint_is_incremental(self):
        rows = self.rows()
        first_source = rows[0]["source_text"]
        second_source = rows[1]["source_text"]

        class ProgressCheckingClient(MultiSourceFakeClient):
            progress_path = None
            observed = []

            def complete(self, system, user, temperature=0.2):
                if system == GENERATION_SYSTEM:
                    prompt = json.loads(user)
                    source = prompt["source_text_to_rewrite"]
                    if source == second_source and self.progress_path is not None and not self.observed:
                        checkpoint = json.loads(self.progress_path.read_text(encoding="utf-8"))
                        self.observed.append(checkpoint)
                        assert checkpoint["attempted_source_count"] == 1
                        assert checkpoint["failed_source_count"] == 1
                        assert checkpoint["source_attempts"][0]["approval_id"] == "approval-a"
                if system == GENERATION_SYSTEM and json.loads(user)["source_text_to_rewrite"] == first_source:
                    return "permanently malformed response; no JSON object"
                return super().complete(system, user, temperature)

        ProgressCheckingClient.observed = []
        with tempfile.TemporaryDirectory() as tmp:
            progress = Path(tmp) / "checkpoint.json"

            def factory(endpoint=None, model=None):
                client = ProgressCheckingClient(endpoint, model)
                client.progress_path = progress
                return client

            report = run_multi_source_experiment(
                select_approved_records(rows, self.permissions(rows)),
                Path(tmp) / "db",
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-multi-source-model",
                client_factory=factory,
                progress_path=progress,
                max_json_retries=1,
            )
            self.assertTrue(progress.exists())
            checkpoint = json.loads(progress.read_text(encoding="utf-8"))
            self.assertEqual(checkpoint["attempted_source_count"], 2)
            self.assertEqual(checkpoint["failed_source_count"], 1)
            self.assertEqual(len(ProgressCheckingClient.observed), 1)
            self.assertEqual(report["status"], "multi_source_memory_comparison_partial")
            self.assertEqual(report["selected_source_count"], 2)
            self.assertEqual(report["attempted_source_count"], 2)
            self.assertEqual(report["completed_source_count"], 1)
            self.assertEqual(report["failed_source_count"], 1)
            self.assertEqual(report["reports"][0]["approval_id"], "approval-b")
            failed = report["failures"][0]
            self.assertEqual(failed["approval_id"], "approval-a")
            self.assertEqual(len(failed["attempts"]), 2)
            self.assertIn(
                "permanently malformed response",
                failed["attempts"][0]["diagnostic"]["model_generation_response_raw"],
            )
            self.assertTrue((Path(tmp) / "db" / "reports").exists())

    def test_duplicate_source_approvals_are_rejected(self):
        first = self.rows()[0]
        duplicate = dict(first, approval_id="approval-a-duplicate")
        with self.assertRaisesRegex(ValueError, "same source"):
            select_approved_records([first, duplicate], self.permissions([first, duplicate]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
