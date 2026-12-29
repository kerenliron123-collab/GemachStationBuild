from __future__ import annotations
import copy
import unittest
from project_training_authorization import validate_project_training_authorization

def authorization():
    return {
        "schema_version": "torah-project-training-execution-authorization-v1",
        "approval_id": "user-project-training-execution-authorization-2026-12-29",
        "approval_evidence": "On 2026-12-29 the user explicitly answered כן to the direct question.",
        "project_training_execution_authorized": True,
        "authorization_scope": "research_branch_only",
        "approved_training_method": ["SFT", "LoRA"],
        "weight_update_scope": "LoRA adapter weights only; the selected DictaLM base model remains frozen by the current trainer.",
        "start_training_immediately": False,
        "permitted_source_allowlist": [{
            "provider": "Tanach.us Inc.", "source_version": "UXLC 2.6", "source_build": "27.7",
            "source_archive": "Tanach.xml.zip",
            "source_archive_sha256": "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3",
            "exact_verse_index_sha256": "572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e",
            "authorized_source_scope": "39 canonical unmarked Biblical Hebrew XML book files from this exact direct official snapshot only; exclude DH-marked files, third-party fonts, website design/site files, and historical Sefaria snapshots.",
            "publisher_permission": "Written confirmation for SFT, LoRA, model-weight updates, commercial model use and model-weight distribution, with attribution.",
            "required_attribution": "Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), Tanach.us Inc., West Redding, CT, USA, Oct 2026.",
            "source_book_xml_files": 39, "source_chapters": 929, "source_verses": 23213,
            "train_examples": 37190, "validation_examples": 4774, "test_examples": 4462,
            "total_examples": 46426,
            "source_training_eligibility": "eligible_after_project_quality_and_GPU_gates_pass",
            "dataset_build_result": "success; train/validation-only artifact uploaded",
            "verified_dataset_counts": {
                "source_book_xml_files": 39, "chapters": 929, "verses": 23213,
                "total_examples": 46426, "train_examples": 37190,
                "validation_examples": 4774, "test_examples": 4462,
            },
        }],
        "other_sources_policy": {"status": "not_authorized_for_training",
                                 "private_blind_scope": "private_blind_evaluation_only",
                                 "current_private_blind_permissions": 17},
        "execution_gates": {
            "minimum_blind_paired_sources": 20,
            "blind_evaluation_must_be_private_and_source_authorized": True,
            "blind_scorecard_evidence_status": "positive_quality_signal",
            "paired_quality_score_gain_must_be_greater_than_zero": True,
            "bootstrap_95_ci_lower_bound_must_be_greater_than_zero": True,
            "GPU_CUDA_preflight_required": True, "minimum_free_GPU_VRAM_GiB": 8,
            "immutable_base_model_commit_SHA_required": True,
            "train_validation_provenance_and_file_hashes_must_validate": True,
            "blind_test_partition_must_not_be_opened_loaded_or_used_for_training": True,
            "only_train_and_validation_partitions_may_be_loaded_for_training": True,
        },
        "non_authorized_operations": {
            "training_on_sources_with_pending_or_conflicted_rights": True,
            "use_of_private_blind_only_sources_for_training": True,
            "reading_or_training_on_blind_test_content": True,
            "base_model_full_finetuning_outside_the_current_LoRA_adapter_path": True,
            "changes_to_main_or_production": True,
            "merging_or_deploying_without_separate_explicit_approval": True,
        },
    }

def manifest():
    return {
        "dataset_mode": "tanakh_only_publisher_authorized",
        "source_provider": "Tanach.us Inc.", "source_version": "UXLC 2.6", "source_build": "27.7",
        "source_archive_sha256": "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3",
        "source_index_sha256": "572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e",
        "source_book_xml_files": 39, "source_chapters": 929, "source_verses": 23213,
        "publisher_training_permission_verified": True, "publisher_sft_permission": True,
        "publisher_lora_permission": True, "publisher_model_weight_updates_permission": True,
        "publisher_commercial_use_permission": True, "publisher_model_weight_distribution_permission": True,
        "dataset_preparation_authorized_by_user": True, "dataset_prepared": True, "dataset_created": True,
        "required_attribution": "Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), Tanach.us Inc., West Redding, CT, USA, Oct 2026.",
        "test_split_reserved_for_final_evaluation": True, "test_split_loaded_for_training": False,
        "test_split_read_for_training": False, "source_groups_are_disjoint": True,
        "split_examples": {"train": 37190, "validation": 4774, "test": 4462},
        "project_training_run_authorized": False,
    }

class ProjectTrainingAuthorizationTests(unittest.TestCase):
    def test_exact_tanach_us_allowlist_matches_dataset(self):
        report = validate_project_training_authorization(manifest(), authorization())
        self.assertEqual(report["authorized_source_count"], 1)
        self.assertEqual(report["authorized_source_book_xml_files"], 39)
        self.assertFalse(report["other_sources_authorized"])
        self.assertTrue(report["quality_and_gpu_gates_still_required"])

    def test_missing_project_permission_is_rejected(self):
        doc = authorization()
        doc["project_training_execution_authorized"] = False
        with self.assertRaisesRegex(ValueError, "explicit_project_training_approval_missing"):
            validate_project_training_authorization(manifest(), doc)

    def test_extra_source_cannot_be_added_to_allowlist(self):
        doc = authorization()
        doc["permitted_source_allowlist"].append(copy.deepcopy(doc["permitted_source_allowlist"][0]))
        with self.assertRaisesRegex(ValueError, "source_allowlist_must_contain_exactly_one_entry"):
            validate_project_training_authorization(manifest(), doc)

    def test_private_blind_sources_do_not_become_training_sources(self):
        doc = authorization()
        doc["other_sources_policy"]["status"] = "authorized"
        with self.assertRaisesRegex(ValueError, "other_sources_must_remain_unauthorized"):
            validate_project_training_authorization(manifest(), doc)

    def test_changed_archive_or_index_hash_is_rejected(self):
        doc = authorization()
        doc["permitted_source_allowlist"][0]["source_archive_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "source_allowlist_source_archive_sha256_mismatch"):
            validate_project_training_authorization(manifest(), doc)
        doc = authorization()
        doc["permitted_source_allowlist"][0]["exact_verse_index_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "source_allowlist_exact_verse_index_sha256_mismatch"):
            validate_project_training_authorization(manifest(), doc)

    def test_manifest_must_match_exact_provider_version_and_counts(self):
        data = manifest()
        data["source_version"] = "different"
        with self.assertRaisesRegex(ValueError, "dataset_manifest_source_version_mismatch"):
            validate_project_training_authorization(data, authorization())
        data = manifest()
        data["split_examples"]["train"] -= 1
        with self.assertRaisesRegex(ValueError, "dataset_manifest_train_count_mismatch"):
            validate_project_training_authorization(data, authorization())

    def test_blind_test_and_production_boundaries_are_mandatory(self):
        doc = authorization()
        doc["non_authorized_operations"]["changes_to_main_or_production"] = False
        with self.assertRaisesRegex(ValueError, "prohibited_operation_not_locked_changes_to_main_or_production"):
            validate_project_training_authorization(manifest(), doc)
        data = manifest()
        data["test_split_read_for_training"] = True
        with self.assertRaisesRegex(ValueError, "dataset_manifest_test_split_read_for_training_mismatch"):
            validate_project_training_authorization(data, authorization())

if __name__ == "__main__":
    unittest.main(verbosity=2)
