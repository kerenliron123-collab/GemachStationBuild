"""Read-only loader for the canonical DictaLM research permission records.

This loader never activates a permission, creates a split, reads a Blind key,
loads a model, or performs inference. A missing final split manifest is passed
as None to the provider, which keeps final_split_locked=False.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from dictalm_source_permission_gate import DictaLMSourcePermissionGate
from dictalm_registry_gate_state import DictaLMRegistryGateStateProvider


RESEARCH_RELATIVE_DIR = Path("lab") / "sentence_learning"
PERMISSION_DOCUMENT = "rambam_13_inference_permissions.json"
SOURCE_MATRIX_DOCUMENT = "rambam_13_source_permission_request_matrix_2026-12-31.json"
RUNTIME_CONTRACT_DOCUMENT = "dictalm_inprocess_runtime_contract_2027-01-01.json"
# Deliberately NOT blind_evaluation_split_clean_candidates.json: that file is
# only an old candidate snapshot, not a final locked split manifest.
FINAL_SPLIT_MANIFEST_DOCUMENT = "blind_evaluation_final_split_manifest.json"


class DictaLMRegistryLoadError(PermissionError):
    """The canonical research registry could not be safely loaded."""


def _resolve_inside_root(root: Path, relative_path: Path) -> Path:
    root_resolved = root.resolve(strict=True)
    target = (root_resolved / relative_path).resolve(strict=False)
    if target != root_resolved and root_resolved not in target.parents:
        raise DictaLMRegistryLoadError("Registry path resolves outside the supplied research root.")
    return target


def _read_json_object(root: Path, relative_path: Path, *, required: bool) -> dict[str, Any] | None:
    target = _resolve_inside_root(root, relative_path)
    if not target.is_file():
        if required:
            raise DictaLMRegistryLoadError(f"Required research registry is missing: {relative_path}")
        return None
    try:
        with target.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise DictaLMRegistryLoadError(f"Could not read research registry: {relative_path}") from exc
    if not isinstance(data, dict):
        raise DictaLMRegistryLoadError(f"Research registry root must be a JSON object: {relative_path}")
    return data


def _validate_source_join(permission_doc: dict[str, Any], source_matrix: dict[str, Any]) -> None:
    permissions = permission_doc.get("permissions")
    sources = source_matrix.get("sources")
    if not isinstance(permissions, list) or not isinstance(sources, list):
        raise DictaLMRegistryLoadError("Permission rows and source rows must both be lists.")

    permission_index: dict[str, str] = {}
    for row in permissions:
        if not isinstance(row, dict):
            raise DictaLMRegistryLoadError("Malformed inference permission row.")
        source_id = row.get("source_id")
        source_sha = row.get("source_text_sha256")
        if not isinstance(source_id, str) or not source_id or not isinstance(source_sha, str):
            raise DictaLMRegistryLoadError("Inference permission row is missing source identity.")
        if source_id in permission_index:
            raise DictaLMRegistryLoadError(f"Duplicate inference permission source_id: {source_id}")
        permission_index[source_id] = source_sha

    matrix_index: dict[str, str] = {}
    for row in sources:
        if not isinstance(row, dict):
            raise DictaLMRegistryLoadError("Malformed canonical source row.")
        source_id = row.get("source_id")
        source_sha = row.get("source_text_sha256")
        if not isinstance(source_id, str) or not source_id or not isinstance(source_sha, str):
            raise DictaLMRegistryLoadError("Canonical source row is missing source identity.")
        if source_id in matrix_index:
            raise DictaLMRegistryLoadError(f"Duplicate canonical source_id: {source_id}")
        matrix_index[source_id] = source_sha

    if set(permission_index) != set(matrix_index):
        raise DictaLMRegistryLoadError("Inference permission and source-matrix source_id sets differ.")
    mismatches = [source_id for source_id in permission_index if permission_index[source_id] != matrix_index[source_id]]
    if mismatches:
        raise DictaLMRegistryLoadError("Source SHA-256 mismatch between permission and source matrix.")

    declared = permission_doc.get("source_count")
    if type(declared) is not int or declared != len(permission_index):
        raise DictaLMRegistryLoadError("Permission source_count does not match permission rows.")
    matrix_declared = source_matrix.get("source_count")
    if type(matrix_declared) is not int or matrix_declared != len(matrix_index):
        raise DictaLMRegistryLoadError("Source matrix source_count does not match canonical source rows.")


def load_dictalm_research_permission_gate(repository_root: str | Path) -> DictaLMSourcePermissionGate:
    """Build the source-bound gate from canonical files under a repository root.

    Required files: inference permissions, source approval matrix, and runtime
    contract. The final split file is optional in this loader, but is not
    replaced with historical candidate lists. Its absence keeps the Blind gate
    closed.
    """
    root = Path(repository_root)
    if not root.exists() or not root.is_dir():
        raise DictaLMRegistryLoadError("Repository root does not exist or is not a directory.")

    base = RESEARCH_RELATIVE_DIR
    permission_doc = _read_json_object(root, base / PERMISSION_DOCUMENT, required=True)
    source_matrix = _read_json_object(root, base / SOURCE_MATRIX_DOCUMENT, required=True)
    runtime_contract = _read_json_object(root, base / RUNTIME_CONTRACT_DOCUMENT, required=True)
    final_split_manifest = _read_json_object(
        root, base / FINAL_SPLIT_MANIFEST_DOCUMENT, required=False
    )
    if permission_doc is None or source_matrix is None or runtime_contract is None:
        raise DictaLMRegistryLoadError("A mandatory research registry resolved to an empty value.")

    if permission_doc.get("study_id") != runtime_contract.get("study_id"):
        raise DictaLMRegistryLoadError("Permission document and runtime contract study_id differ.")
    _validate_source_join(permission_doc, source_matrix)

    provider = DictaLMRegistryGateStateProvider(
        source_matrix=source_matrix,
        runtime_contract=runtime_contract,
        final_split_manifest=final_split_manifest,
    )
    return DictaLMSourcePermissionGate(permission_doc, provider)
