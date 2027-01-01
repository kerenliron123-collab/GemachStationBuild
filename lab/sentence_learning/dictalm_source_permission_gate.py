"""Source-bound, fail-closed permission check for the DictaLM study.

This validator reads the per-source inference permission record and a separately
computed gate-state provider. It does not activate permissions or update files.
All positive gates must come from the trusted research workflow; missing fields
or provider errors deny inference.
"""
from __future__ import annotations

from typing import Any, Callable, Mapping

INFERENCE_SCOPE = "inference_for_new_blind_study_only"
PINNED_MODEL_ID = "dicta-il/DictaLM-3.0-1.7B-Instruct"
PINNED_MODEL_REVISION = "5add44d6941d6ffb9eb6cc6b516f9fb4fd472494"

REQUIRED_EXTERNAL_GATES = (
    "source_authority_approved",
    "private_blind_scope_active",
    "final_split_locked",
    "runtime_preflight_passed",
    "sampling_policy_pinned",
)


class DictaLMSourcePermissionGate:
    """Authorize exactly one source text for inference, never by prompt contents.

    gate_state_provider(source_id, source_text_sha256) must return an attested
    mapping derived from the trusted source-authority, private-Blind, split and
    runtime gate registries. The provider is not supplied by this module; the
    integration must wire it to the canonical project registries.
    """

    def __init__(
        self,
        permission_document: Mapping[str, Any],
        gate_state_provider: Callable[[str, str], Mapping[str, Any]] | None,
    ) -> None:
        self.permission_document = permission_document
        self.gate_state_provider = gate_state_provider

    def authorize(
        self,
        source_id: str,
        source_text_sha256: str,
        scope: str = INFERENCE_SCOPE,
    ) -> bool:
        if not isinstance(source_id, str) or not source_id.strip():
            return False
        if (
            not isinstance(source_text_sha256, str)
            or len(source_text_sha256) != 64
            or any(char not in "0123456789abcdef" for char in source_text_sha256)
        ):
            return False
        if scope != INFERENCE_SCOPE:
            return False

        document = self.permission_document
        if not isinstance(document, Mapping):
            return False
        if document.get("scope") != INFERENCE_SCOPE:
            return False
        if document.get("status") != "active":
            return False
        if document.get("model_id") != PINNED_MODEL_ID:
            return False
        if document.get("model_revision") != PINNED_MODEL_REVISION:
            return False
        declared_active_count = document.get("execution_allowed_count")
        if type(declared_active_count) is not int or declared_active_count < 1:
            return False
        if document.get("training_authorized") is not False:
            return False
        if document.get("sft_eligible") is not False:
            return False
        if document.get("lora_eligible") is not False:
            return False
        if document.get("model_weights_update_allowed") is not False:
            return False

        rows = document.get("permissions")
        if not isinstance(rows, list):
            return False
        active_rows = [
            row for row in rows
            if isinstance(row, Mapping) and row.get("inference_execution_allowed") is True
        ]
        if len(active_rows) != declared_active_count:
            return False

        matches = [
            row for row in rows
            if isinstance(row, Mapping)
            and row.get("source_id") == source_id
            and row.get("scope") == INFERENCE_SCOPE
        ]
        if len(matches) != 1:
            return False
        row = matches[0]
        if row.get("source_text_sha256") != source_text_sha256:
            return False
        if row.get("user_approval_status") != "approved":
            return False
        if row.get("intended_model") != PINNED_MODEL_ID:
            return False
        if row.get("model_revision") != PINNED_MODEL_REVISION:
            return False
        if row.get("model_revision_pinned") is not True:
            return False
        if row.get("inference_execution_allowed") is not True:
            return False
        if row.get("activation_status") != "active":
            return False
        if row.get("blocking_reasons") != []:
            return False
        for key in (
            "training_authorized",
            "sft_eligible",
            "lora_eligible",
            "model_weights_update_allowed",
        ):
            if row.get(key) is not False:
                return False

        if self.gate_state_provider is None:
            return False
        try:
            gate_state = self.gate_state_provider(source_id, source_text_sha256)
        except Exception:
            return False
        if not isinstance(gate_state, Mapping):
            return False
        if gate_state.get("source_id") != source_id:
            return False
        if gate_state.get("source_text_sha256") != source_text_sha256:
            return False
        return all(gate_state.get(name) is True for name in REQUIRED_EXTERNAL_GATES)
