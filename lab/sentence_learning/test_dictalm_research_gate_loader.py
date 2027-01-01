"""Read-only loader tests against real, current research registry files."""
from __future__ import annotations

import hashlib
from pathlib import Path
import tempfile
import unittest

from dictalm_research_gate_loader import (
    DictaLMRegistryLoadError,
    load_dictalm_research_permission_gate,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


class DictaLMResearchGateLoaderTests(unittest.TestCase):
    def test_current_registry_loads_and_denies_every_user_approved_rambam_row(self):
        gate = load_dictalm_research_permission_gate(REPOSITORY_ROOT)
        rows = gate.permission_document["permissions"]
        self.assertEqual(len(rows), 13)
        self.assertEqual(gate.permission_document["status"], "user_approved_activation_blocked")
        self.assertEqual(gate.permission_document["execution_allowed_count"], 0)
        for row in rows:
            self.assertEqual(row["user_approval_status"], "approved")
            self.assertFalse(gate.authorize(row["source_id"], row["source_text_sha256"]))

    def test_current_provider_reports_all_five_gates_closed(self):
        gate = load_dictalm_research_permission_gate(REPOSITORY_ROOT)
        row = gate.permission_document["permissions"][0]
        state = gate.gate_state_provider(row["source_id"], row["source_text_sha256"])
        self.assertEqual(
            [state[name] for name in (
                "source_authority_approved",
                "private_blind_scope_active",
                "final_split_locked",
                "runtime_preflight_passed",
                "sampling_policy_pinned",
            )],
            [False, False, False, False, False],
        )

    def test_absent_final_split_manifest_is_not_replaced_by_old_candidate_snapshot(self):
        gate = load_dictalm_research_permission_gate(REPOSITORY_ROOT)
        self.assertIsNone(gate.gate_state_provider.final_split_manifest)

    def test_missing_required_registry_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaises(DictaLMRegistryLoadError):
                load_dictalm_research_permission_gate(root)

    def test_loader_rejects_permission_source_hash_disagreement(self):
        import shutil
        source_base = REPOSITORY_ROOT / "lab" / "sentence_learning"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "lab" / "sentence_learning"
            target.mkdir(parents=True)
            for name in (
                "rambam_13_inference_permissions.json",
                "rambam_13_source_permission_request_matrix_2026-12-31.json",
                "dictalm_inprocess_runtime_contract_2027-01-01.json",
            ):
                shutil.copy2(source_base / name, target / name)
            permission_path = target / "rambam_13_inference_permissions.json"
            import json
            data = json.loads(permission_path.read_text(encoding="utf-8"))
            data["permissions"][0]["source_text_sha256"] = hashlib.sha256(b"not the source").hexdigest()
            permission_path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(DictaLMRegistryLoadError, "SHA-256 mismatch"):
                load_dictalm_research_permission_gate(root)

    def test_loader_rejects_symlink_escape_for_optional_split_manifest(self):
        import shutil
        source_base = REPOSITORY_ROOT / "lab" / "sentence_learning"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            target = root / "lab" / "sentence_learning"
            target.mkdir(parents=True)
            for name in (
                "rambam_13_inference_permissions.json",
                "rambam_13_source_permission_request_matrix_2026-12-31.json",
                "dictalm_inprocess_runtime_contract_2027-01-01.json",
            ):
                shutil.copy2(source_base / name, target / name)
            outside = Path(temp) / "outside.json"
            outside.write_text("{}", encoding="utf-8")
            (target / "blind_evaluation_final_split_manifest.json").symlink_to(outside)
            with self.assertRaisesRegex(DictaLMRegistryLoadError, "outside the supplied research root"):
                load_dictalm_research_permission_gate(root)

    def test_loader_rejects_mismatched_study_identity(self):
        import shutil
        import json
        source_base = REPOSITORY_ROOT / "lab" / "sentence_learning"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "lab" / "sentence_learning"
            target.mkdir(parents=True)
            for name in (
                "rambam_13_inference_permissions.json",
                "rambam_13_source_permission_request_matrix_2026-12-31.json",
                "dictalm_inprocess_runtime_contract_2027-01-01.json",
            ):
                shutil.copy2(source_base / name, target / name)
            runtime_path = target / "dictalm_inprocess_runtime_contract_2027-01-01.json"
            runtime = json.loads(runtime_path.read_text(encoding="utf-8"))
            runtime["study_id"] = "different-study"
            runtime_path.write_text(json.dumps(runtime), encoding="utf-8")
            with self.assertRaisesRegex(DictaLMRegistryLoadError, "study_id differ"):
                load_dictalm_research_permission_gate(root)


if __name__ == "__main__":
    unittest.main(verbosity=2)
