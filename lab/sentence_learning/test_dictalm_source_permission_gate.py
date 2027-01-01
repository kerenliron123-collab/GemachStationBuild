"""Unit tests for source-bound fail-closed permissions; all records are synthetic."""
from __future__ import annotations

import copy
import unittest

from dictalm_source_permission_gate import (
    DictaLMSourcePermissionGate,
    INFERENCE_SCOPE,
    PINNED_MODEL_ID,
    PINNED_MODEL_REVISION,
    REQUIRED_EXTERNAL_GATES,
)


SOURCE_ID = "rambam-blind-candidate-test-001"
SOURCE_SHA = "a" * 64


def synthetic_permission_document():
    row = {
        "source_id": SOURCE_ID,
        "source_text_sha256": SOURCE_SHA,
        "scope": INFERENCE_SCOPE,
        "user_approval_status": "approved",
        "intended_model": PINNED_MODEL_ID,
        "model_revision": PINNED_MODEL_REVISION,
        "model_revision_pinned": True,
        "inference_execution_allowed": True,
        "activation_status": "active",
        "blocking_reasons": [],
        "training_authorized": False,
        "sft_eligible": False,
        "lora_eligible": False,
        "model_weights_update_allowed": False,
    }
    return {
        "scope": INFERENCE_SCOPE,
        "status": "active",
        "model_id": PINNED_MODEL_ID,
        "model_revision": PINNED_MODEL_REVISION,
        "execution_allowed_count": 1,
        "training_authorized": False,
        "sft_eligible": False,
        "lora_eligible": False,
        "model_weights_update_allowed": False,
        "permissions": [row],
    }


def passed_gate_state(source_id=SOURCE_ID, source_sha=SOURCE_SHA):
    return {
        "source_id": source_id,
        "source_text_sha256": source_sha,
        **{name: True for name in REQUIRED_EXTERNAL_GATES},
    }


class DictaLMSourcePermissionGateTests(unittest.TestCase):
    def test_all_exact_gates_allow_matching_source(self):
        gate = DictaLMSourcePermissionGate(
            synthetic_permission_document(),
            lambda source_id, source_sha: passed_gate_state(source_id, source_sha),
        )
        self.assertTrue(gate.authorize(SOURCE_ID, SOURCE_SHA))

    def test_actual_current_project_status_is_denied(self):
        # Current project state: user approved the requested scope, but the
        # registry says activation_blocked and execution_allowed_count=0.
        document = {
            **synthetic_permission_document(),
            "status": "user_approved_activation_blocked",
            "execution_allowed_count": 0,
        }
        document["permissions"][0]["inference_execution_allowed"] = False
        document["permissions"][0]["activation_status"] = "approved_by_user_activation_blocked"
        gate = DictaLMSourcePermissionGate(
            document,
            lambda source_id, source_sha: passed_gate_state(source_id, source_sha),
        )
        self.assertFalse(gate.authorize(SOURCE_ID, SOURCE_SHA))

    def test_wrong_source_id_is_denied(self):
        gate = DictaLMSourcePermissionGate(
            synthetic_permission_document(),
            lambda source_id, source_sha: passed_gate_state(source_id, source_sha),
        )
        self.assertFalse(gate.authorize("another-source", SOURCE_SHA))

    def test_wrong_source_text_hash_is_denied(self):
        gate = DictaLMSourcePermissionGate(
            synthetic_permission_document(),
            lambda source_id, source_sha: passed_gate_state(source_id, source_sha),
        )
        self.assertFalse(gate.authorize(SOURCE_ID, "b" * 64))

    def test_missing_blind_permission_blocks_even_when_inference_row_active(self):
        def missing_blind(_source_id, _source_sha):
            state = passed_gate_state()
            state["private_blind_scope_active"] = False
            return state
        gate = DictaLMSourcePermissionGate(synthetic_permission_document(), missing_blind)
        self.assertFalse(gate.authorize(SOURCE_ID, SOURCE_SHA))

    def test_unlocked_split_blocks(self):
        def not_locked(_source_id, _source_sha):
            state = passed_gate_state()
            state["final_split_locked"] = False
            return state
        gate = DictaLMSourcePermissionGate(
            synthetic_permission_document(), not_locked
        )
        self.assertFalse(gate.authorize(SOURCE_ID, SOURCE_SHA))

    def test_duplicate_source_permission_rows_are_denied(self):
        document = synthetic_permission_document()
        document["permissions"].append(copy.deepcopy(document["permissions"][0]))
        document["execution_allowed_count"] = 2
        gate = DictaLMSourcePermissionGate(
            document, lambda source_id, source_sha: passed_gate_state(source_id, source_sha)
        )
        self.assertFalse(gate.authorize(SOURCE_ID, SOURCE_SHA))

    def test_inconsistent_global_active_count_is_denied(self):
        document = synthetic_permission_document()
        document["execution_allowed_count"] = 2
        gate = DictaLMSourcePermissionGate(
            document, lambda source_id, source_sha: passed_gate_state(source_id, source_sha)
        )
        self.assertFalse(gate.authorize(SOURCE_ID, SOURCE_SHA))

    def test_gate_provider_must_attest_the_same_source_hash(self):
        gate = DictaLMSourcePermissionGate(
            synthetic_permission_document(),
            lambda source_id, source_sha: passed_gate_state(source_id, "c" * 64),
        )
        self.assertFalse(gate.authorize(SOURCE_ID, SOURCE_SHA))

    def test_malformed_source_hash_is_denied(self):
        gate = DictaLMSourcePermissionGate(
            synthetic_permission_document(),
            lambda source_id, source_sha: passed_gate_state(source_id, source_sha),
        )
        self.assertFalse(gate.authorize(SOURCE_ID, "not-a-sha256"))

    def test_model_or_training_scope_mismatch_is_denied(self):
        document = synthetic_permission_document()
        document["permissions"][0]["model_revision"] = "wrong"
        gate = DictaLMSourcePermissionGate(
            document, lambda source_id, source_sha: passed_gate_state(source_id, source_sha)
        )
        self.assertFalse(gate.authorize(SOURCE_ID, SOURCE_SHA))
        document = synthetic_permission_document()
        document["permissions"][0]["lora_eligible"] = True
        gate = DictaLMSourcePermissionGate(
            document, lambda source_id, source_sha: passed_gate_state(source_id, source_sha)
        )
        self.assertFalse(gate.authorize(SOURCE_ID, SOURCE_SHA))

    def test_missing_or_failing_external_provider_is_denied(self):
        gate = DictaLMSourcePermissionGate(synthetic_permission_document(), None)
        self.assertFalse(gate.authorize(SOURCE_ID, SOURCE_SHA))
        gate = DictaLMSourcePermissionGate(
            synthetic_permission_document(),
            lambda _source_id, _source_sha: (_ for _ in ()).throw(RuntimeError("offline")),
        )
        self.assertFalse(gate.authorize(SOURCE_ID, SOURCE_SHA))

    def test_non_inference_scope_is_denied(self):
        gate = DictaLMSourcePermissionGate(
            synthetic_permission_document(),
            lambda source_id, source_sha: passed_gate_state(source_id, source_sha),
        )
        self.assertFalse(gate.authorize(SOURCE_ID, SOURCE_SHA, scope="private_blind_evaluation_only"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
