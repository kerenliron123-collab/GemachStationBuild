"""Tests for read-only aggregation of current DictaLM project gates."""
from __future__ import annotations

import unittest

from dictalm_registry_gate_state import DictaLMRegistryGateStateProvider


SOURCE_ID = "rambam-blind-candidate-provider-test"
SOURCE_SHA = "d" * 64


def passing_documents():
    source = {
        "source_id": SOURCE_ID,
        "source_text_sha256": SOURCE_SHA,
        "source_authority_review_status": "approved",
        "transcription_proofread": True,
        "print_scan_verified": True,
        "inference_execution_allowed": True,
    }
    blind = {
        "source_id": SOURCE_ID,
        "source_text_sha256": SOURCE_SHA,
        "scope": "private_blind_evaluation_only",
        "decision": "approved_by_user",
        "activated": True,
        "activation_status": "active",
        "training_authorized": False,
        "sft_eligible": False,
        "lora_eligible": False,
        "model_weights_update_allowed": False,
    }
    source_matrix = {
        "sources": [source],
        "scope_decisions": [blind],
        "active_new_blind_evaluation_permissions": 1,
    }
    runtime_contract = {
        "status": "validated",
        "runtime": {
            "engine": "transformers",
            "engine_version": "5.27.1",
            "device": "cuda:0",
        },
        "runtime_preflight": {
            "status": "passed",
            "model_id": "dicta-il/DictaLM-3.0-1.7B-Instruct",
            "model_revision": "5add44d6941d6ffb9eb6cc6b516f9fb4fd472494",
            "inference_performed": False,
            "loaded_dtype": "float16",
        },
        "generation_config": {
            "effective_values_verified": True,
            "effective_values": {
                "do_sample": True,
                "temperature": 0.45,
                "top_p": 0.95,
                "top_k": 20,
                "seed": 42,
                "max_new_tokens": 1800,
                "eos_token_id": [151645, 151643],
            },
        },
    }
    split_manifest = {
        "status": "locked",
        "immutable": True,
        "blind_key_opened": False,
        "sources": [{
            "source_id": SOURCE_ID,
            "source_text_sha256": SOURCE_SHA,
            "partition": "blind",
        }],
    }
    return source_matrix, runtime_contract, split_manifest


class DictaLMRegistryGateStateProviderTests(unittest.TestCase):
    def setUp(self):
        self.matrix, self.runtime, self.split = passing_documents()
        self.provider = DictaLMRegistryGateStateProvider(
            source_matrix=self.matrix,
            runtime_contract=self.runtime,
            final_split_manifest=self.split,
        )

    def test_all_five_canonical_gates_pass_only_when_all_documents_match(self):
        result = self.provider(SOURCE_ID, SOURCE_SHA)
        self.assertEqual(result["source_id"], SOURCE_ID)
        self.assertEqual(result["source_text_sha256"], SOURCE_SHA)
        self.assertTrue(result["source_authority_approved"])
        self.assertTrue(result["private_blind_scope_active"])
        self.assertTrue(result["final_split_locked"])
        self.assertTrue(result["runtime_preflight_passed"])
        self.assertTrue(result["sampling_policy_pinned"])

    def test_source_authority_requires_proofreading_and_scan_verification(self):
        self.matrix["sources"][0]["transcription_proofread"] = False
        result = self.provider(SOURCE_ID, SOURCE_SHA)
        self.assertFalse(result["source_authority_approved"])

    def test_source_hash_mismatch_blocks_authority(self):
        result = self.provider(SOURCE_ID, "e" * 64)
        self.assertFalse(result["source_authority_approved"])

    def test_private_blind_requires_activated_scope(self):
        self.matrix["scope_decisions"][0]["activated"] = False
        result = self.provider(SOURCE_ID, SOURCE_SHA)
        self.assertFalse(result["private_blind_scope_active"])

    def test_private_blind_global_count_must_match_rows(self):
        self.matrix["active_new_blind_evaluation_permissions"] = 2
        result = self.provider(SOURCE_ID, SOURCE_SHA)
        self.assertFalse(result["private_blind_scope_active"])

    def test_missing_split_manifest_blocks(self):
        self.provider = DictaLMRegistryGateStateProvider(
            source_matrix=self.matrix,
            runtime_contract=self.runtime,
            final_split_manifest=None,
        )
        self.assertFalse(self.provider(SOURCE_ID, SOURCE_SHA)["final_split_locked"])

    def test_split_must_be_immutable_and_closed(self):
        self.split["immutable"] = False
        result = self.provider(SOURCE_ID, SOURCE_SHA)
        self.assertFalse(result["final_split_locked"])
        self.split["immutable"] = True
        self.split["blind_key_opened"] = True
        result = self.provider(SOURCE_ID, SOURCE_SHA)
        self.assertFalse(result["final_split_locked"])

    def test_split_must_contain_exact_source_once_in_blind_partition(self):
        self.split["sources"][0]["partition"] = "train"
        result = self.provider(SOURCE_ID, SOURCE_SHA)
        self.assertFalse(result["final_split_locked"])

    def test_runtime_preflight_must_be_passed_and_inference_free(self):
        self.runtime["runtime_preflight"]["status"] = "pending"
        result = self.provider(SOURCE_ID, SOURCE_SHA)
        self.assertFalse(result["runtime_preflight_passed"])
        self.runtime["runtime_preflight"]["status"] = "passed"
        self.runtime["runtime_preflight"]["inference_performed"] = True
        result = self.provider(SOURCE_ID, SOURCE_SHA)
        self.assertFalse(result["runtime_preflight_passed"])

    def test_sampling_parameters_must_be_exactly_verified(self):
        self.runtime["generation_config"]["effective_values_verified"] = False
        result = self.provider(SOURCE_ID, SOURCE_SHA)
        self.assertFalse(result["sampling_policy_pinned"])
        self.runtime["generation_config"]["effective_values_verified"] = True
        self.runtime["generation_config"]["effective_values"]["seed"] = 123
        result = self.provider(SOURCE_ID, SOURCE_SHA)
        self.assertFalse(result["sampling_policy_pinned"])

    def test_current_recorded_project_state_is_fully_blocked(self):
        self.matrix["sources"][0]["source_authority_review_status"] = "pending_unreviewed_source_page"
        self.matrix["sources"][0]["transcription_proofread"] = False
        self.matrix["sources"][0]["print_scan_verified"] = False
        self.matrix["sources"][0]["inference_execution_allowed"] = False
        self.matrix["scope_decisions"][0]["activated"] = False
        self.matrix["scope_decisions"][0]["activation_status"] = "approved_by_user_activation_blocked"
        self.matrix["active_new_blind_evaluation_permissions"] = 0
        self.runtime["status"] = "prepared_not_activated"
        self.runtime["runtime_preflight"]["status"] = "pending"
        self.runtime["generation_config"]["effective_values_verified"] = False
        self.split["status"] = "candidate_only"
        result = self.provider(SOURCE_ID, SOURCE_SHA)
        self.assertEqual(
            [result[k] for k in (
                "source_authority_approved",
                "private_blind_scope_active",
                "final_split_locked",
                "runtime_preflight_passed",
                "sampling_policy_pinned",
            )],
            [False, False, False, False, False],
        )

    def test_missing_or_malformed_documents_fail_closed(self):
        provider = DictaLMRegistryGateStateProvider(
            source_matrix={},
            runtime_contract={},
            final_split_manifest=[],
        )
        result = provider(SOURCE_ID, SOURCE_SHA)
        self.assertEqual(
            [result[k] for k in (
                "source_authority_approved",
                "private_blind_scope_active",
                "final_split_locked",
                "runtime_preflight_passed",
                "sampling_policy_pinned",
            )],
            [False, False, False, False, False],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
