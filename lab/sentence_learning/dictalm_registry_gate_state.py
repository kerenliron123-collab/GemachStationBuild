"""Read-only aggregation of canonical DictaLM source/runtime gates.

The provider never activates a permission. It only attests positive states when
all required canonical records agree; missing records or malformed data return
False. The final-split manifest contract is intentionally strict and immutable.
"""
from __future__ import annotations

from typing import Any, Mapping

INFERENCE_SCOPE = "inference_for_new_blind_study_only"
BLIND_SCOPE = "private_blind_evaluation_only"
PINNED_MODEL_ID = "dicta-il/DictaLM-3.0-1.7B-Instruct"
PINNED_MODEL_REVISION = "5add44d6941d6ffb9eb6cc6b516f9fb4fd472494"


class DictaLMRegistryGateStateProvider:
    """Aggregate source matrix, runtime contract, and final split manifest."""

    def __init__(
        self,
        *,
        source_matrix: Mapping[str, Any],
        runtime_contract: Mapping[str, Any],
        final_split_manifest: Mapping[str, Any] | None,
    ) -> None:
        self.source_matrix = source_matrix
        self.runtime_contract = runtime_contract
        self.final_split_manifest = final_split_manifest

    @staticmethod
    def _single_match(rows: Any, source_id: str, source_sha: str) -> Mapping[str, Any] | None:
        if not isinstance(rows, list):
            return None
        matches = [
            row for row in rows
            if isinstance(row, Mapping)
            and row.get("source_id") == source_id
            and row.get("source_text_sha256") == source_sha
        ]
        return matches[0] if len(matches) == 1 else None

    def _source_authority_approved(self, source_id: str, source_sha: str) -> bool:
        row = self._single_match(self.source_matrix.get("sources"), source_id, source_sha)
        if row is None:
            return False
        return (
            row.get("source_authority_review_status") == "approved"
            and row.get("transcription_proofread") is True
            and row.get("print_scan_verified") is True
            and row.get("inference_execution_allowed") is True
        )

    def _private_blind_active(self, source_id: str, source_sha: str) -> bool:
        matrix = self.source_matrix
        decision = self._single_match(matrix.get("scope_decisions"), source_id, source_sha)
        # _single_match is not sufficient by itself because we also bind scope.
        decisions = matrix.get("scope_decisions")
        if not isinstance(decisions, list):
            return False
        matches = [
            row for row in decisions
            if isinstance(row, Mapping)
            and row.get("source_id") == source_id
            and row.get("source_text_sha256") == source_sha
            and row.get("scope") == BLIND_SCOPE
        ]
        if len(matches) != 1:
            return False
        row = matches[0]
        active_rows = [
            item for item in decisions
            if isinstance(item, Mapping)
            and item.get("scope") == BLIND_SCOPE
            and item.get("activated") is True
            and item.get("activation_status") == "active"
        ]
        declared = matrix.get("active_new_blind_evaluation_permissions")
        if type(declared) is not int or declared != len(active_rows) or declared < 1:
            return False
        return (
            row.get("decision") == "approved_by_user"
            and row.get("activated") is True
            and row.get("activation_status") == "active"
            and row.get("training_authorized") is False
            and row.get("sft_eligible") is False
            and row.get("lora_eligible") is False
            and row.get("model_weights_update_allowed") is False
        )

    def _final_split_locked(self, source_id: str, source_sha: str) -> bool:
        manifest = self.final_split_manifest
        if not isinstance(manifest, Mapping):
            return False
        if manifest.get("status") != "locked" or manifest.get("immutable") is not True:
            return False
        if manifest.get("blind_key_opened") is not False:
            return False
        rows = manifest.get("sources")
        if not isinstance(rows, list):
            return False
        matches = [
            row for row in rows
            if isinstance(row, Mapping)
            and row.get("source_id") == source_id
            and row.get("source_text_sha256") == source_sha
            and row.get("partition") == "blind"
        ]
        return len(matches) == 1

    def _runtime_preflight_passed(self) -> bool:
        contract = self.runtime_contract
        runtime = contract.get("runtime")
        preflight = contract.get("runtime_preflight")
        if not isinstance(runtime, Mapping) or not isinstance(preflight, Mapping):
            return False
        return (
            contract.get("status") == "validated"
            and preflight.get("status") == "passed"
            and preflight.get("model_id") == PINNED_MODEL_ID
            and preflight.get("model_revision") == PINNED_MODEL_REVISION
            and preflight.get("inference_performed") is False
            and preflight.get("loaded_dtype") == "float16"
            and runtime.get("engine") == "transformers"
            and isinstance(runtime.get("engine_version"), str)
            and bool(runtime.get("engine_version"))
            and runtime.get("device") == "cuda:0"
        )

    def _sampling_policy_pinned(self) -> bool:
        contract = self.runtime_contract
        generation = contract.get("generation_config")
        if not isinstance(generation, Mapping):
            return False
        effective = generation.get("effective_values")
        if not isinstance(effective, Mapping):
            return False
        eos = effective.get("eos_token_id")
        return (
            generation.get("effective_values_verified") is True
            and effective.get("do_sample") is True
            and effective.get("temperature") == 0.45
            and effective.get("top_p") == 0.95
            and effective.get("top_k") == 20
            and effective.get("seed") == 42
            and effective.get("max_new_tokens") == 1800
            and eos == [151645, 151643]
        )

    def __call__(self, source_id: str, source_text_sha256: str) -> dict[str, Any]:
        return {
            "source_id": source_id,
            "source_text_sha256": source_text_sha256,
            "source_authority_approved": self._source_authority_approved(
                source_id, source_text_sha256
            ),
            "private_blind_scope_active": self._private_blind_active(
                source_id, source_text_sha256
            ),
            "final_split_locked": self._final_split_locked(
                source_id, source_text_sha256
            ),
            "runtime_preflight_passed": self._runtime_preflight_passed(),
            "sampling_policy_pinned": self._sampling_policy_pinned(),
        }
