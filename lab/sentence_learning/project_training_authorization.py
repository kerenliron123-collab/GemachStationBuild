#!/usr/bin/env python3
"""Fail-closed bridge from the explicit project authorization to the exact Tanach.us dataset."""
from __future__ import annotations
from typing import Any

EXPECTED_SOURCE = {
    "provider": "Tanach.us Inc.",
    "source_version": "UXLC 2.6",
    "source_build": "27.7",
    "source_archive": "Tanach.xml.zip",
    "source_archive_sha256": "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3",
    "exact_verse_index_sha256": "572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e",
    "required_attribution": (
        "Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), "
        "Tanach.us Inc., West Redding, CT, USA, Oct 2026."
    ),
    "source_book_xml_files": 39,
    "source_chapters": 929,
    "source_verses": 23213,
    "train_examples": 37190,
    "validation_examples": 4774,
    "test_examples": 4462,
    "total_examples": 46426,
}
EXPECTED_SCOPE = (
    "39 canonical unmarked Biblical Hebrew XML book files from this exact direct official "
    "snapshot only; exclude DH-marked files, third-party fonts, website design/site files, "
    "and historical Sefaria snapshots."
)
EXPECTED_PUBLISHER_PERMISSION = (
    "Written confirmation for SFT, LoRA, model-weight updates, commercial model use and "
    "model-weight distribution, with attribution."
)
EXPECTED_WEIGHT_SCOPE = (
    "LoRA adapter weights only; the selected DictaLM base model remains frozen by the current trainer."
)

def _require(condition: bool, code: str) -> None:
    if not condition:
        raise ValueError(f"Project training authorization rejected: {code}.")

def validate_project_training_authorization(
    dataset_manifest: dict[str, Any], authorization: dict[str, Any]
) -> dict[str, Any]:
    """Verify that user authorization applies to this exact source and no other source."""
    _require(isinstance(dataset_manifest, dict), "dataset_manifest_invalid")
    _require(isinstance(authorization, dict), "authorization_document_missing_or_invalid")
    _require(
        authorization.get("schema_version") == "torah-project-training-execution-authorization-v1",
        "unsupported_authorization_schema",
    )
    _require(authorization.get("project_training_execution_authorized") is True,
             "explicit_project_training_approval_missing")
    _require(authorization.get("authorization_scope") == "research_branch_only",
             "authorization_scope_must_be_research_branch_only")
    _require(
        authorization.get("approval_id") == "user-project-training-execution-authorization-2026-12-29",
        "unexpected_project_approval_id",
    )
    evidence = authorization.get("approval_evidence")
    _require(isinstance(evidence, str) and "user explicitly answered כן" in evidence,
             "explicit_user_approval_evidence_missing")
    _require(set(authorization.get("approved_training_method") or []) == {"SFT", "LoRA"},
             "approved_training_methods_mismatch")
    _require(authorization.get("weight_update_scope") == EXPECTED_WEIGHT_SCOPE,
             "weight_update_scope_mismatch")
    _require(authorization.get("start_training_immediately") is False,
             "authorization_must_not_bypass_separate_execution_gates")

    allowlist = authorization.get("permitted_source_allowlist")
    _require(isinstance(allowlist, list) and len(allowlist) == 1,
             "source_allowlist_must_contain_exactly_one_entry")
    source = allowlist[0]
    _require(isinstance(source, dict), "source_allowlist_entry_invalid")
    for key, expected in EXPECTED_SOURCE.items():
        _require(source.get(key) == expected, f"source_allowlist_{key}_mismatch")
    _require(source.get("authorized_source_scope") == EXPECTED_SCOPE, "source_scope_mismatch")
    _require(source.get("publisher_permission") == EXPECTED_PUBLISHER_PERMISSION,
             "publisher_permission_scope_mismatch")
    _require(
        source.get("source_training_eligibility") == "eligible_after_project_quality_and_GPU_gates_pass",
        "source_not_conditionally_eligible",
    )
    build_result = source.get("dataset_build_result")
    _require(isinstance(build_result, str) and
             build_result.startswith("success; train/validation-only artifact uploaded"),
             "verified_train_validation_dataset_not_recorded")
    expected_counts = {
        "source_book_xml_files": 39, "chapters": 929, "verses": 23213,
        "total_examples": 46426, "train_examples": 37190,
        "validation_examples": 4774, "test_examples": 4462,
    }
    _require(source.get("verified_dataset_counts") == expected_counts,
             "authorized_dataset_counts_mismatch")

    other = authorization.get("other_sources_policy") or {}
    _require(other.get("status") == "not_authorized_for_training",
             "other_sources_must_remain_unauthorized")
    _require(other.get("private_blind_scope") == "private_blind_evaluation_only",
             "blind_only_scope_mismatch")
    _require(other.get("current_private_blind_permissions") == 17,
             "private_blind_permission_count_mismatch")

    gates = authorization.get("execution_gates") or {}
    required_gates = {
        "minimum_blind_paired_sources": 20,
        "blind_evaluation_must_be_private_and_source_authorized": True,
        "blind_scorecard_evidence_status": "positive_quality_signal",
        "paired_quality_score_gain_must_be_greater_than_zero": True,
        "bootstrap_95_ci_lower_bound_must_be_greater_than_zero": True,
        "GPU_CUDA_preflight_required": True,
        "minimum_free_GPU_VRAM_GiB": 8,
        "immutable_base_model_commit_SHA_required": True,
        "train_validation_provenance_and_file_hashes_must_validate": True,
        "blind_test_partition_must_not_be_opened_loaded_or_used_for_training": True,
        "only_train_and_validation_partitions_may_be_loaded_for_training": True,
    }
    for key, expected in required_gates.items():
        _require(gates.get(key) == expected, f"execution_gate_{key}_mismatch")

    prohibited = authorization.get("non_authorized_operations") or {}
    for key in (
        "training_on_sources_with_pending_or_conflicted_rights",
        "use_of_private_blind_only_sources_for_training",
        "reading_or_training_on_blind_test_content",
        "base_model_full_finetuning_outside_the_current_LoRA_adapter_path",
        "changes_to_main_or_production",
        "merging_or_deploying_without_separate_explicit_approval",
    ):
        _require(prohibited.get(key) is True, f"prohibited_operation_not_locked_{key}")

    manifest_expected = {
        "dataset_mode": "tanakh_only_publisher_authorized",
        "source_provider": EXPECTED_SOURCE["provider"],
        "source_version": EXPECTED_SOURCE["source_version"],
        "source_build": EXPECTED_SOURCE["source_build"],
        "source_archive_sha256": EXPECTED_SOURCE["source_archive_sha256"],
        "source_index_sha256": EXPECTED_SOURCE["exact_verse_index_sha256"],
        "source_book_xml_files": 39,
        "source_chapters": 929,
        "source_verses": 23213,
        "publisher_training_permission_verified": True,
        "publisher_sft_permission": True,
        "publisher_lora_permission": True,
        "publisher_model_weight_updates_permission": True,
        "publisher_commercial_use_permission": True,
        "publisher_model_weight_distribution_permission": True,
        "dataset_preparation_authorized_by_user": True,
        "dataset_prepared": True,
        "dataset_created": True,
        "required_attribution": EXPECTED_SOURCE["required_attribution"],
        "test_split_reserved_for_final_evaluation": True,
        "test_split_loaded_for_training": False,
        "test_split_read_for_training": False,
        "source_groups_are_disjoint": True,
    }
    for key, expected in manifest_expected.items():
        _require(dataset_manifest.get(key) == expected, f"dataset_manifest_{key}_mismatch")
    split_examples = dataset_manifest.get("split_examples") or {}
    for split, expected in (("train", 37190), ("validation", 4774), ("test", 4462)):
        _require(split_examples.get(split) == expected, f"dataset_manifest_{split}_count_mismatch")

    return {
        "status": "project_training_authorization_verified_for_exact_source_allowlist",
        "approval_id": authorization["approval_id"],
        "authorization_scope": "research_branch_only",
        "approved_training_method": ["SFT", "LoRA"],
        "weight_update_scope": EXPECTED_WEIGHT_SCOPE,
        "authorized_source_count": 1,
        "authorized_source_provider": "Tanach.us Inc.",
        "authorized_source_version": "UXLC 2.6",
        "authorized_source_build": "27.7",
        "authorized_source_book_xml_files": 39,
        "authorized_source_verses": 23213,
        "other_sources_authorized": False,
        "private_blind_sources_authorized_for_training": False,
        "blind_test_read_for_training": False,
        "main_or_production_changes_authorized": False,
        "merge_or_deployment_authorized": False,
        "quality_and_gpu_gates_still_required": True,
    }
