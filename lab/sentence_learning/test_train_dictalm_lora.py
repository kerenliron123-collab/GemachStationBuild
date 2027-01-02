import gzip
import hashlib
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from prepare_sft_dataset import prepare_dataset
from test_prepare_sft_dataset import make_rows
import train_dictalm_lora
from train_dictalm_lora import (
    _extract_validation_loss, _write_json_atomic, run_lora_training, validate_dataset_bundle,
    validate_project_training_authorization, validate_quality_gate,
    validate_quality_gate_report, _validate_mixed_project_authorization,
)


class TrainDictalmLoraTests(unittest.TestCase):
    def test_extracts_finite_prefixed_validation_loss(self):
        self.assertEqual(_extract_validation_loss({"baseline_loss": 2.5}, "baseline"), 2.5)
        self.assertEqual(_extract_validation_loss({"trained_loss": 1.9}, "trained"), 1.9)

    def test_rejects_missing_or_nonfinite_validation_loss(self):
        with self.assertRaisesRegex(RuntimeError, "baseline_loss"):
            _extract_validation_loss({}, "baseline")
        with self.assertRaisesRegex(RuntimeError, "finite baseline_loss"):
            _extract_validation_loss({"baseline_loss": float("nan")}, "baseline")
        with self.assertRaisesRegex(RuntimeError, "finite trained_loss"):
            _extract_validation_loss({"trained_loss": float("inf")}, "trained")

    def _write_bundle(self, root: Path):
        splits, manifest = prepare_dataset(
            make_rows(), seed=42, min_examples=20, min_source_groups=20
        )
        root.mkdir(parents=True, exist_ok=True)
        for split, rows in splits.items():
            (root / f"{split}.jsonl").write_text(
                "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
                encoding="utf-8",
            )
        (root / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def _write_tanach_bundle(self, root: Path):
        root.mkdir(parents=True, exist_ok=True)
        splits = {
            "train": ("train-source", 2),
            "validation": ("validation-source", 2),
            "test": ("test-source", 2),
        }
        split_rows = {}
        source_groups = {}
        fingerprints = {}
        provenance_rows = []
        attribution = (
            "Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), "
            "Tanach.us Inc., West Redding, CT, USA, Oct 2026."
        )
        for split, (group_id, count) in splits.items():
            rows = []
            for index in range(count):
                source = f"<v n=\"{index + 1}\"><w>פסוק {split} {index}</w></v>"
                rows.append({
                    "prompt": [
                        {"role": "system", "content": "העתק בדיוק."},
                        {"role": "user", "content": f"מראה מקום {split} {index}"},
                    ],
                    "completion": [{"role": "assistant", "content": source}],
                })
            if split != "test":
                for index, row in enumerate(rows):
                    language = "en" if index == 0 else "he"
                    reference_en = f"Genesis {split}:{index}"
                    reference_he = f"בראשית {split}:{index}"
                    row["prompt"][1]["content"] = (
                        f"Return the exact original XML verse fragment for reference: {reference_en}."
                        if language == "en"
                        else f"החזר את מקטע ה-XML המקורי והמדויק של הפסוק עבור מראה המקום: {reference_he}."
                    )
                    provenance_rows.append({
                        "prompt_id": f"uxlc-2.6-27.7:{split}:{index}:{language}",
                        "record_id": f"uxlc-2.6-27.7:{split}:{index}",
                        "language": language,
                        "reference_he": reference_he,
                        "reference_en": reference_en,
                        "source_book_file": "Books/Genesis.xml",
                        "source_book_sha256": "a" * 64,
                        "source_archive_sha256": "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3",
                        "verse_xml_sha256": hashlib.sha256(
                            row["completion"][0]["content"].encode("utf-8")
                        ).hexdigest(),
                        "source_attribution": attribution,
                        "publisher_training_permission": True,
                        "user_dataset_preparation_authorized": True,
                        "training_execution_authorized": False,
                    })
            split_rows[split] = rows
            source_groups[split] = [{
                "source_group_sha256": hashlib.sha256(group_id.encode("utf-8")).hexdigest(),
                "domain": "tanakh",
                "work": "Genesis",
                "reference": f"Genesis {split}",
            }]
            fingerprints[split] = hashlib.sha256(
                json.dumps(rows, ensure_ascii=False, sort_keys=True).encode("utf-8")
            ).hexdigest()
            (root / f"{split}.jsonl").write_text(
                "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
                encoding="utf-8",
            )
        (root / "ATTRIBUTION.txt").write_text(attribution + "\n", encoding="utf-8")
        (root / "provenance").mkdir(parents=True, exist_ok=True)
        provenance_path = root / "provenance" / "train_validation_provenance.jsonl.gz"
        with gzip.open(provenance_path, "wt", encoding="utf-8") as handle:
            for row in provenance_rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        test_provenance_path = root / "provenance" / "test_provenance.jsonl.gz"
        with gzip.open(test_provenance_path, "wt", encoding="utf-8") as handle:
            handle.write("")
        dataset_file_sha256 = {
            f"{split}.jsonl": hashlib.sha256(
                (root / f"{split}.jsonl").read_bytes()
            ).hexdigest()
            for split in ("train", "validation", "test")
        }
        dataset_file_sha256["provenance/train_validation_provenance.jsonl.gz"] = hashlib.sha256(
            provenance_path.read_bytes()
        ).hexdigest()
        dataset_file_sha256["provenance/test_provenance.jsonl.gz"] = hashlib.sha256(
            test_provenance_path.read_bytes()
        ).hexdigest()
        manifest = {
            "schema_version": "torah-sft-preflight-v1",
            "dataset_mode": "tanakh_only_publisher_authorized",
            "model_target": "dicta-il/DictaLM-3.0-1.7B-Instruct",
            "training_started": False,
            "test_split_reserved_for_final_evaluation": True,
            "test_split_reserved_for_final_blind_evaluation": False,
            "test_split_kind": "public_nonblind",
            "test_split_is_blind": False,
            "test_split_public": True,
            "test_split_content_used_for_training": False,
            "test_split_used_for_blind_quality_gate": False,
            "test_split_loaded_for_training": False,
            "test_split_read_for_training": False,
            "source_groups_are_disjoint": True,
            "identical_verse_xml_targets_are_disjoint": True,
            "source_groups_by_split": source_groups,
            "split_source_groups": {split: len(rows) for split, rows in source_groups.items()},
            "split_examples": {split: len(rows) for split, rows in split_rows.items()},
            "dataset_fingerprints": fingerprints,
            "dataset_file_sha256": dataset_file_sha256,
            "project_training_run_authorized": False,
            "blind_quality_gate_passed": False,
            "dataset_created": True,
            "training_started": False,
            "model_weights_changed": False,
            "source_provider": "Tanach.us Inc.",
            "source_version": "UXLC 2.6",
            "source_build": "27.7",
            "source_archive_sha256": "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3",
            "source_index_sha256": "572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e",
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
            "required_attribution": attribution,
            "required_attribution_file": "ATTRIBUTION.txt",
        }
        (root / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def _project_authorization_for_bundle(
        self, bundle, *, blind_gate_passed=False, execution_eligible=False
    ):
        return {
            "schema_version": "torah-sft-project-execution-authorization-v1",
            "project_authorization": {
                "sft": True,
                "lora": True,
                "model_weight_updates": True,
                "authorized_branch": "torah-ws1-sft-format-20261231",
                "main_branch_changes_authorized": False,
                "production_changes_authorized": False,
                "merge_authorized": False,
            },
            "eligible_source_scope": {
                "source_provider": "Tanach.us Inc.",
                "source_version": "UXLC 2.6",
                "source_build": "27.7",
                "source_archive_sha256": "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3",
                "included_material": "39 canonical unmarked biblical Hebrew XML book files only",
                "excluded_material": [
                    "DH-marked files",
                    "third-party fonts",
                    "website design and site files",
                    "all sources without separate verified training authorization",
                ],
                "source_publisher_permission_for_sft_lora_weight_updates_commercial_use_and_weight_distribution": True,
                "user_dataset_preparation_approval": True,
            },
            "additional_source_rights": {
                "active_pending_records": 15,
                "training_authorized_records": 0,
                "pending_records_authorized_by_this_record": False,
            },
            "additional_authorized_source_scopes": [{
                "approval_record_path": "lab/training_data/NLI_SLAVUTA_BAVA_METZIA_27A1_TRAINING_AUTHORIZATION_2027-01-01.json",
                "approval_record_id": "source-training-approval-nli-slavuta-bm27a1-20270101",
                "source_id": "nli-slavuta-bava-metzia-27a1-1808-1813",
                "source_provider": "The National Library of Israel",
                "catalog_record_id": "NNL_ALEPH990012632140205171",
                "edition": "Slavuta printing, 1808–1813",
                "reference": "Bava Metzia 27a:1",
                "iiif_canvas_id": "FL128443865",
                "source_image_sha256": "8b0d97d557950ebd124ef0e184cbf1948b72d6f3c73f4b9f2286e836a2f5dc2d",
                "transcription_sha256": "0031c9654057152989fe4da037c006011e86653daa9c0f0374f022e7a050bdfb",
                "comparison_text_sha256": "86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766",
                "rights_basis": "NLI Public Domain – Free Use; all lawful uses including commercial permitted subject to law; no separate NLI license required",
                "required_attribution": "מאוסף הספרייה הלאומית",
                "approval_basis": "explicit_user_approval_in_current_conversation",
                "scope": {
                    "sft": True,
                    "lora": True,
                    "model_weight_updates": True,
                    "commercial_use": True,
                    "model_weight_distribution": True,
                    "exact_item_and_passage_only": True,
                },
                "source_training_authorized": True,
                "dataset_import_authorized_after_dataset_controls": True,
                "execution_eligible_now": False,
                "reason_blocked_now": "Blind quality gate has not passed and the current canonical artifact/trainer remains Tanach.us-only. A separate immutable NLI-inclusive dataset and validated trainer mode are required before use.",
            }],
            "execution_gates": {
                "dataset_artifact_id": "18328721142",
                "dataset_artifact_sha256": "2f19fa17ccd60c5ae517ba664a318aeb06c53da7e3187f6464c74e95dd693cc1",
                "dataset_manifest_sha256": bundle["manifest_sha256"],
                "dataset_file_sha256": bundle["manifest"]["dataset_file_sha256"],
                "dataset_split_examples": bundle["manifest"]["split_examples"],
                "dataset_split_source_groups": bundle["manifest"]["split_source_groups"],
                "dataset_fingerprints": bundle["manifest"]["dataset_fingerprints"],
                "blind_quality_gate_passed": blind_gate_passed,
                "execution_eligible_now": execution_eligible,
                "project_authorization_record_integration_complete": True,
            },
        }

    def _validate_project_authorization(self, authorization, bundle, research_branch):
        with patch(
            "train_dictalm_lora.AUTHORIZED_DATASET_MANIFEST_SHA256",
            bundle["manifest_sha256"],
        ):
            return validate_project_training_authorization(
                authorization, bundle, research_branch
            )

    def test_tanach_only_publisher_authorized_bundle_passes_preflight_without_opening_test(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tanakh-data"
            self._write_tanach_bundle(root)
            test_path = root / "test.jsonl"
            original_read_text = Path.read_text

            def guarded_read_text(path, *args, **kwargs):
                if path.resolve() == test_path.resolve():
                    raise AssertionError("The trainer must not open the blind-test file.")
                return original_read_text(path, *args, **kwargs)

            with patch.object(Path, "read_text", guarded_read_text):
                bundle = validate_dataset_bundle(
                    root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
                )
            self.assertEqual(bundle["test_example_count"], 2)
            self.assertFalse(bundle["test_split_read_for_training"])
            self.assertFalse(bundle["test_split_content_parsed"])
            self.assertEqual(bundle["test_split_kind"], "public_nonblind")
            self.assertFalse(bundle["project_training_run_authorized"])

    def test_tanach_dataset_requires_exact_snapshot_and_publisher_permission(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tanakh-data"
            self._write_tanach_bundle(root)
            manifest_path = root / "manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["source_archive_sha256"] = "0" * 64
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "source_archive_sha256"):
                validate_dataset_bundle(
                    root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
                )

    def test_project_authorization_is_separate_and_fail_closed_until_blind_gate_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tanakh-data"
            self._write_tanach_bundle(root)
            bundle = validate_dataset_bundle(
                root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
            )
            authorization = self._project_authorization_for_bundle(bundle)
            with self.assertRaisesRegex(ValueError, "blind quality gate has not passed"):
                self._validate_project_authorization(
                    authorization, bundle, "torah-ws1-sft-format-20261231"
                )

            authorization["execution_gates"]["blind_quality_gate_passed"] = True
            authorization["execution_gates"]["execution_eligible_now"] = True
            validated = self._validate_project_authorization(
                authorization, bundle, "torah-ws1-sft-format-20261231"
            )
            self.assertTrue(validated["project_authorization_valid"])
            self.assertEqual(
                bundle["manifest"]["project_training_run_authorized"], False,
                "The separate project approval must not rewrite the historical dataset manifest.",
            )
            self.assertFalse(bundle["manifest"]["blind_quality_gate_passed"])

    def test_project_authorization_rejects_wrong_branch_and_pending_source_expansion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tanakh-data"
            self._write_tanach_bundle(root)
            bundle = validate_dataset_bundle(
                root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
            )
            authorization = self._project_authorization_for_bundle(
                bundle, blind_gate_passed=True, execution_eligible=True
            )
            with self.assertRaisesRegex(ValueError, "current research branch"):
                self._validate_project_authorization(
                    authorization, bundle, "main"
                )

            authorization["additional_source_rights"]["training_authorized_records"] = 1
            with self.assertRaisesRegex(ValueError, "cannot clear pending sources"):
                self._validate_project_authorization(
                    authorization, bundle, "torah-ws1-sft-format-20261231"
                )

    def test_additional_nli_source_scope_is_exact_and_separate_from_current_tanach_dataset(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tanakh-data"
            self._write_tanach_bundle(root)
            bundle = validate_dataset_bundle(
                root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
            )
            authorization = self._project_authorization_for_bundle(
                bundle, blind_gate_passed=True, execution_eligible=True
            )
            self.assertEqual(
                bundle["manifest"]["dataset_mode"],
                "tanakh_only_publisher_authorized",
                "The already-approved NLI source must not silently enter the immutable Tanach artifact.",
            )
            validated = self._validate_project_authorization(
                authorization, bundle, "torah-ws1-sft-format-20261231"
            )
            self.assertEqual(
                validated["authorized_additional_sources"],
                ["nli-slavuta-bava-metzia-27a1-1808-1813"],
            )
            self.assertEqual(validated["authorized_additional_source_count"], 1)

            authorization["additional_authorized_source_scopes"][0]["source_image_sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "additional NLI source scope is missing, broadened, or mismatched"):
                self._validate_project_authorization(
                    authorization, bundle, "torah-ws1-sft-format-20261231"
                )

    def test_nli_mixed_dataset_is_not_authorized_by_tanach_execution_pin(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tanakh-data"
            self._write_tanach_bundle(root)
            bundle = validate_dataset_bundle(
                root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
            )
            authorization = self._project_authorization_for_bundle(
                bundle, blind_gate_passed=True, execution_eligible=True
            )
            bundle["manifest"]["dataset_mode"] = "tanakh_plus_nli_slavuta_bm27a1_authorized"
            with patch(
                "train_dictalm_lora.AUTHORIZED_DATASET_MANIFEST_SHA256",
                bundle["manifest_sha256"],
            ):
                with self.assertRaisesRegex(ValueError, "unsupported Track 1 mixed-project authorization schema"):
                    validate_project_training_authorization(
                        authorization, bundle, "torah-ws1-sft-format-20261231"
                    )

    def test_project_authorization_rejects_dataset_or_source_hash_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tanakh-data"
            self._write_tanach_bundle(root)
            bundle = validate_dataset_bundle(
                root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
            )
            authorization = self._project_authorization_for_bundle(
                bundle, blind_gate_passed=True, execution_eligible=True
            )
            authorization["execution_gates"]["dataset_manifest_sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "canonical dataset manifest"):
                validate_project_training_authorization(
                    authorization, bundle, "torah-ws1-sft-format-20261231"
                )

    def test_tanach_preflight_checks_raw_file_sha_even_when_parsed_rows_are_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tanakh-data"
            self._write_tanach_bundle(root)
            train_path = root / "train.jsonl"
            train_path.write_bytes(train_path.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "Raw dataset file SHA-256 mismatch for train"):
                validate_dataset_bundle(
                    root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
                )

    def test_tanach_provenance_cannot_authorize_training_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tanakh-data"
            self._write_tanach_bundle(root)
            provenance_path = root / "provenance" / "train_validation_provenance.jsonl.gz"
            with gzip.open(provenance_path, "rt", encoding="utf-8") as handle:
                rows = [json.loads(line) for line in handle if line.strip()]
            rows[0]["training_execution_authorized"] = True
            with gzip.open(provenance_path, "wt", encoding="utf-8") as handle:
                for row in rows:
                    handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            manifest_path = root / "manifest.json"
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            manifest["dataset_file_sha256"]["provenance/train_validation_provenance.jsonl.gz"] = hashlib.sha256(
                provenance_path.read_bytes()
            ).hexdigest()
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "training execution must remain locked"):
                validate_dataset_bundle(
                    root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
                )

    def test_direct_lora_entrypoint_enforces_project_and_quality_gates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tanakh-data"
            self._write_tanach_bundle(root)
            bundle = validate_dataset_bundle(
                root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
            )
            output = Path(tmp) / "adapter-output"
            positive_gate = {
                "evidence_status": "positive_quality_signal",
                "paired_source_count": 20,
                "paired_comparison": {
                    "quality_score": {
                        "memory_minus_baseline": 0.4,
                        "bootstrap_95_ci": {"lower_95": 0.1, "upper_95": 0.8},
                    }
                },
            }
            authorization = self._project_authorization_for_bundle(
                bundle, blind_gate_passed=True, execution_eligible=True
            )
            with patch(
                "train_dictalm_lora.AUTHORIZED_DATASET_MANIFEST_SHA256",
                bundle["manifest_sha256"],
            ):
                with self.assertRaisesRegex(ValueError, "project authorization JSON is missing"):
                    run_lora_training(
                        bundle, output, model_revision="a" * 40,
                        quality_gate_report=positive_gate,
                        project_authorization_record=None,
                        research_branch="torah-ws1-sft-format-20261231",
                    )

                with self.assertRaisesRegex(ValueError, "blind quality scorecard is required"):
                    run_lora_training(
                        bundle, output, model_revision="a" * 40,
                        quality_gate_report=None,
                        project_authorization_record=authorization,
                        research_branch="torah-ws1-sft-format-20261231",
                    )

    def test_quality_gate_rejects_boolean_nonfinite_and_inconsistent_interval_values(self):
        base = {
            "evidence_status": "positive_quality_signal",
            "paired_source_count": 20,
            "paired_comparison": {
                "quality_score": {
                    "memory_minus_baseline": 0.4,
                    "bootstrap_95_ci": {"lower_95": 0.1, "upper_95": 0.8},
                }
            },
        }
        mutations = [
            ("gain bool", "memory_minus_baseline", True),
            ("gain NaN", "memory_minus_baseline", float("nan")),
            ("gain infinity", "memory_minus_baseline", float("inf")),
            ("lower bool", "lower_95", False),
            ("lower NaN", "lower_95", float("nan")),
            ("upper bool", "upper_95", True),
            ("upper infinity", "upper_95", float("inf")),
            ("inverted interval", "upper_95", 0.05),
            ("gain outside interval", "memory_minus_baseline", 0.9),
        ]
        for label, field, value in mutations:
            with self.subTest(case=label):
                report = json.loads(json.dumps(base))
                quality = report["paired_comparison"]["quality_score"]
                if field in ("lower_95", "upper_95"):
                    quality["bootstrap_95_ci"][field] = value
                else:
                    quality[field] = value
                with self.assertRaises(ValueError):
                    train_dictalm_lora.validate_quality_gate_report(report)

    def test_track1_mixed_contract_rejects_missing_or_broadened_preparation_basis_and_state(self):
        mutations = [
            ("missing basis", ("authorization_basis",), None),
            ("wrong basis type", ("authorization_basis", "type"), "explicit_training_execution_approval"),
            ("broadened basis scope", ("authorization_basis", "scope"), "SFT/LoRA execution"),
            ("missing state", ("current_state",), None),
            ("preflight not authorized", ("current_state", "trainer_preflight_authorized"), False),
            ("training already started", ("current_state", "training_started"), True),
            ("weights already changed", ("current_state", "model_weights_changed"), True),
            ("production changed", ("current_state", "main_or_production_modified"), True),
            ("branch merged", ("current_state", "branch_merged"), True),
        ]
        for label, path, value in mutations:
            with self.subTest(case=label):
                authorization, bundle = self._mixed_authorization_stub()
                if len(path) == 1:
                    authorization[path[0]] = value
                else:
                    target = authorization
                    for key in path[:-1]:
                        target = target[key]
                    target[path[-1]] = value
                with self.assertRaises(ValueError):
                    _validate_mixed_project_authorization(
                        authorization, bundle, research_branch=None, require_execution=False
                    )

    def test_track1_mixed_contract_rejects_execution_permission_even_in_preparation_record(self):
        mutations = [
            ("SFT execution", ("project_authorization", "sft_execution_authorized"), True),
            ("LoRA execution", ("project_authorization", "lora_execution_authorized"), True),
            ("weight updates", ("project_authorization", "model_weight_updates_authorized"), True),
            ("explicit execution approval", ("execution_authorization", "explicit_user_execution_approval"), True),
            ("execution authorized", ("execution_authorization", "training_execution_authorized"), True),
            ("blind gate passed", ("execution_authorization", "blind_quality_gate_passed"), True),
            ("eligible now", ("execution_authorization", "execution_eligible_now"), True),
        ]
        for label, path, value in mutations:
            with self.subTest(case=label):
                authorization, bundle = self._mixed_authorization_stub()
                target = authorization
                for key in path[:-1]:
                    target = target[key]
                target[path[-1]] = value
                with self.assertRaises(ValueError):
                    _validate_mixed_project_authorization(
                        authorization, bundle, research_branch=None, require_execution=False
                    )

    def test_training_state_json_is_written_atomically(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "training-state.json"
            _write_json_atomic(path, {"status": "preflight", "model_weights_changed": False})
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved["status"], "preflight")
            self.assertFalse(saved["model_weights_changed"])
            self.assertFalse(path.with_suffix(path.suffix + ".tmp").exists())

    def test_actual_training_requires_an_immutable_model_revision(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "adapter-output"
            with patch("train_dictalm_lora.run_environment_preflight") as preflight:
                with self.assertRaisesRegex(ValueError, "immutable 40-character model commit SHA"):
                    run_lora_training({}, output, model_revision="moving-main")
            preflight.assert_not_called()
            self.assertFalse(output.exists())

    def test_bundle_integrity_and_test_is_not_training_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            self._write_bundle(root)
            bundle = validate_dataset_bundle(
                root, min_train_examples=5, min_validation_examples=1, min_test_examples=1
            )
            self.assertEqual(len(bundle["train_rows"]), 12)
            self.assertEqual(len(bundle["validation_rows"]), 4)
            self.assertEqual(bundle["test_example_count"], 4)
            self.assertFalse(bundle["test_split_loaded_for_training"])
            sample = bundle["train_rows"][0]
            self.assertEqual([m["role"] for m in sample["prompt"]], ["system", "user"])
            self.assertEqual([m["role"] for m in sample["completion"]], ["assistant"])

    def test_training_preflight_never_reads_blind_test_split(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            self._write_bundle(root)
            test_path = root / "test.jsonl"
            original_read_text = Path.read_text

            def guarded_read_text(path, *args, **kwargs):
                if path.resolve() == test_path.resolve():
                    raise AssertionError("Training preflight must not read test.jsonl.")
                return original_read_text(path, *args, **kwargs)

            with patch.object(Path, "read_text", guarded_read_text):
                bundle = validate_dataset_bundle(
                    root, min_train_examples=5, min_validation_examples=1, min_test_examples=1
                )

            self.assertEqual(bundle["test_example_count"], 4)
            self.assertFalse(bundle["test_split_loaded_for_training"])
            self.assertFalse(bundle["test_split_read_for_training"])

    def test_missing_test_split_is_rejected_without_reading_test_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            self._write_bundle(root)
            (root / "test.jsonl").unlink()
            with self.assertRaisesRegex(ValueError, "test.jsonl is missing"):
                validate_dataset_bundle(
                    root, min_train_examples=5, min_validation_examples=1, min_test_examples=1
                )

    def test_rejects_tampered_split_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            self._write_bundle(root)
            path = root / "train.jsonl"
            first = path.read_text(encoding="utf-8").splitlines()[0]
            path.write_text(path.read_text(encoding="utf-8") + first + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Example count mismatch|fingerprint mismatch"):
                validate_dataset_bundle(
                    root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
                )

    def test_rejects_source_group_leakage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            self._write_bundle(root)
            path = root / "manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            leaked = manifest["source_groups_by_split"]["train"][0]
            manifest["source_groups_by_split"]["test"].append(leaked)
            manifest["split_source_groups"]["test"] += 1
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Source-group leakage"):
                validate_dataset_bundle(
                    root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
                )

    def test_rejects_test_split_not_reserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            self._write_bundle(root)
            path = root / "manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest["test_split_reserved_for_final_evaluation"] = False
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "reserved for final evaluation"):
                validate_dataset_bundle(
                    root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
                )

    def test_requires_positive_blind_scorecard_with_twenty_pairs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "score.json"
            report = {
                "evidence_status": "positive_quality_signal",
                "paired_source_count": 20,
                "paired_comparison": {
                    "quality_score": {
                        "memory_minus_baseline": 0.4,
                        "bootstrap_95_ci": {"lower_95": 0.1, "upper_95": 0.8},
                    }
                },
            }
            path.write_text(json.dumps(report), encoding="utf-8")
            gate = validate_quality_gate(path)
            self.assertEqual(gate["paired_source_count"], 20)
            self.assertEqual(gate["quality_score_ci_lower_95"], 0.1)
            report["evidence_status"] = "no_demonstrated_quality_improvement"
            path.write_text(json.dumps(report), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "not positive_quality_signal"):
                validate_quality_gate(path)

    def test_rejects_small_sample_and_nonpositive_confidence_bound(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "score.json"
            report = {
                "evidence_status": "positive_quality_signal",
                "paired_source_count": 19,
                "paired_comparison": {
                    "quality_score": {
                        "memory_minus_baseline": 0.4,
                        "bootstrap_95_ci": {"lower_95": 0.1, "upper_95": 0.8},
                    }
                },
            }
            path.write_text(json.dumps(report), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "at least 20"):
                validate_quality_gate(path)
            report["paired_source_count"] = 20
            report["paired_comparison"]["quality_score"]["bootstrap_95_ci"]["lower_95"] = -0.1
            path.write_text(json.dumps(report), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "lower 95% confidence bound"):
                validate_quality_gate(path)


    def _mixed_authorization_stub(self):
        authorization = json.loads(
            train_dictalm_lora.MIXED_PROJECT_AUTHORIZATION_PATH.read_text(encoding="utf-8")
        )
        dataset = authorization["dataset"]
        manifest = {
            "dataset_mode": dataset["mode"],
            "dataset_file_sha256": dataset["dataset_file_sha256"],
            "split_examples": dataset["split_examples"],
            "split_source_groups": dataset["split_source_groups"],
            "domains_by_split": dataset["domains_by_split"],
            "parent_canonical_artifact_id": dataset["parent_canonical_artifact_id"],
            "parent_canonical_artifact_sha256": dataset["parent_canonical_artifact_sha256"],
            "parent_canonical_manifest_sha256": dataset["parent_canonical_manifest_sha256"],
            "project_training_run_authorized": False,
            "blind_quality_gate_passed": False,
        }
        bundle = {
            "manifest": manifest,
            "manifest_sha256": dataset["manifest_sha256"],
            "dataset_integrity_verified": True,
        }
        return authorization, bundle

    def test_track1_mixed_contract_authorizes_preflight_but_not_execution(self):
        authorization, bundle = self._mixed_authorization_stub()
        result = _validate_mixed_project_authorization(
            authorization, bundle, research_branch=None, require_execution=False
        )
        self.assertTrue(result["preflight_authorized"])
        self.assertFalse(result["execution_eligible_now"])
        self.assertFalse(result["training_execution_authorized"])
        with self.assertRaisesRegex(ValueError, "explicit user execution approval"):
            _validate_mixed_project_authorization(
                authorization,
                bundle,
                research_branch="torah-track1-sft-rights-20270101",
                require_execution=True,
            )

    def test_track1_mixed_contract_rejects_wrong_branch(self):
        authorization, bundle = self._mixed_authorization_stub()
        with self.assertRaisesRegex(ValueError, "current research branch"):
            _validate_mixed_project_authorization(
                authorization,
                bundle,
                research_branch="torah-ws1-sft-format-20261231",
                require_execution=False,
            )

    def test_track1_mixed_contract_rejects_artifact_hash_mismatch(self):
        authorization, bundle = self._mixed_authorization_stub()
        authorization["dataset"]["artifact_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "artifact_sha256"):
            _validate_mixed_project_authorization(
                authorization, bundle, research_branch=None, require_execution=False
            )

    def test_track1_mixed_contract_rejects_additional_source_expansion(self):
        authorization, bundle = self._mixed_authorization_stub()
        authorization["additional_authorized_source_scopes"].append(
            dict(authorization["additional_authorized_source_scopes"][0])
        )
        with self.assertRaisesRegex(ValueError, "additional NLI source scope"):
            _validate_mixed_project_authorization(
                authorization, bundle, research_branch=None, require_execution=False
            )

    def test_mixed_execution_is_blocked_before_gpu_or_model_preflight(self):
        authorization, bundle = self._mixed_authorization_stub()
        positive_gate = {
            "evidence_status": "positive_quality_signal",
            "paired_source_count": 20,
            "paired_comparison": {
                "quality_score": {
                    "memory_minus_baseline": 0.4,
                    "bootstrap_95_ci": {"lower_95": 0.1, "upper_95": 0.8},
                }
            },
        }
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "adapter-output"
            with patch("train_dictalm_lora.run_environment_preflight") as preflight:
                with self.assertRaisesRegex(ValueError, "explicit user execution approval"):
                    run_lora_training(
                        bundle,
                        output,
                        model_revision="a" * 40,
                        quality_gate_report=positive_gate,
                        project_authorization_record=authorization,
                        research_branch="torah-track1-sft-rights-20270101",
                    )
            preflight.assert_not_called()
            self.assertFalse(output.exists())



if __name__ == "__main__":
    unittest.main(verbosity=2)
