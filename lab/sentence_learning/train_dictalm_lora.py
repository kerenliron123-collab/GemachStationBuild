#!/usr/bin/env python3
"""Guarded LoRA SFT for DictaLM. Default mode only checks readiness."""
from __future__ import annotations
import argparse
import gzip
import hashlib
import json
import os
import re
from pathlib import Path
from typing import Any
from collections import Counter
import math

from dictalm_environment_preflight import run_environment_preflight, resolve_model_revision

MODEL_ID = "dicta-il/DictaLM-3.0-1.7B-Instruct"
DOMAINS = {"tanakh", "gemara_bavli", "gemara_yerushalmi", "shulchan_aruch"}
SPLITS = ("train", "validation", "test")
PROJECT_AUTH_SCHEMA = "torah-sft-project-execution-authorization-v1"
AUTHORIZED_RESEARCH_BRANCH = "torah-ws1-sft-format-20261231"
AUTHORIZED_DATASET_ARTIFACT_ID = "18328721142"
AUTHORIZED_DATASET_ARTIFACT_SHA256 = "2f19fa17ccd60c5ae517ba664a318aeb06c53da7e3187f6464c74e95dd693cc1"
AUTHORIZED_DATASET_MANIFEST_SHA256 = "70b474651e953a17c350d8b5462508fb242bfb24462740823ba4c9359cfe50f5"
AUTHORIZED_SOURCE_ARCHIVE_SHA256 = "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3"
AUTHORIZED_SOURCE_INDEX_SHA256 = "572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e"
PROJECT_AUTHORIZATION_PATH = (
    Path(__file__).resolve().parents[1]
    / "training_data"
    / "SFT_PROJECT_EXECUTION_AUTHORIZATION_2026-12-31.json"
)

NLI_SLAVUTA_SOURCE_AUTHORIZATION_PATH = (
    Path(__file__).resolve().parents[1]
    / "training_data"
    / "NLI_SLAVUTA_BAVA_METZIA_27A1_TRAINING_AUTHORIZATION_2027-01-01.json"
)
AUTHORIZED_NLI_SLAVUTA_SOURCE_ID = "nli-slavuta-bava-metzia-27a1-1808-1813"
AUTHORIZED_NLI_SLAVUTA_IMAGE_SHA256 = "8b0d97d557950ebd124ef0e184cbf1948b72d6f3c73f4b9f2286e836a2f5dc2d"
AUTHORIZED_NLI_SLAVUTA_TRANSCRIPTION_SHA256 = "0031c9654057152989fe4da037c006011e86653daa9c0f0374f022e7a050bdfb"
AUTHORIZED_NLI_SLAVUTA_DIGITAL_TEXT_SHA256 = "86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766"

NLI_MIXED_DATASET_REGISTRATION_PATH = (
    Path(__file__).resolve().parents[1]
    / "training_data"
    / "NLI_MIXED_SFT_DATASET_ARTIFACT_REGISTRATION_2027-01-01.json"
)
AUTHORIZED_NLI_MIXED_DATASET_MODE = "tanakh_plus_nli_slavuta_bm27a1_authorized"
AUTHORIZED_NLI_MIXED_ARTIFACT_ID = "18398241759"
AUTHORIZED_NLI_MIXED_ARTIFACT_SHA256 = "9cd7123ddb13632066eb1e5bca434a25a16e1e8946da2f4e23060a8351b8ceab"
AUTHORIZED_NLI_MIXED_MANIFEST_SHA256 = "4d4ac55ad7ea6659e5f6494cb4d53ff600916f1f10b835555d59a0166aeaf46f"
AUTHORIZED_NLI_MIXED_SOURCE_GROUP_SHA256 = "b1a953632b89bcfd119b63c44388281dbd85f1c004dcccce768815a710b34218"
AUTHORIZED_NLI_MIXED_PROVENANCE_PATH = (
    "provenance/additional_authorized_source_provenance.jsonl"
)
AUTHORIZED_NLI_MIXED_SYSTEM_PROMPT = (
    "Return only the exact Hebrew passage transcribed from the named printed Talmud source. "
    "Preserve the printed wording and punctuation exactly. Do not normalize, paraphrase, "
    "annotate, infer missing text, or add commentary."
)
AUTHORIZED_NLI_MIXED_USER_PROMPT = (
    "Return the exact printed passage: Bava Metzia 27a:1 "
    "(Slavuta printing, 1808–1813; National Library of Israel item "
    "NNL_ALEPH990012632140205171)."
)
TRACK1_AUTHORIZED_RESEARCH_BRANCH = "torah-track1-sft-rights-20270101"
MIXED_PROJECT_AUTH_SCHEMA = "torah-sft-mixed-track-authorization-v1"
MIXED_PROJECT_AUTHORIZATION_PATH = (
    Path(__file__).resolve().parents[1]
    / "training_data"
    / "TRACK1_MIXED_SFT_PREPARATION_AUTHORIZATION_2027-01-01.json"
)




def _extract_validation_loss(metrics: dict[str, Any], prefix: str) -> float:
    key = f"{prefix}_loss"
    value = metrics.get(key)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        raise RuntimeError(f"Validation metrics are missing a finite {key} value.")
    return float(value)


def _fingerprint(rows: list[dict[str, Any]]) -> str:
    body = json.dumps(rows, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def _write_json_atomic(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(value, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    os.replace(temporary, path)


def _read_split(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path.name}:{line_no}: invalid JSON: {exc}") from exc
        prompt = row.get("prompt") if isinstance(row, dict) else None
        completion = row.get("completion") if isinstance(row, dict) else None
        if not isinstance(prompt, list) or len(prompt) != 2:
            raise ValueError(f"{path.name}:{line_no}: expected system/user prompt messages.")
        if not isinstance(completion, list) or len(completion) != 1:
            raise ValueError(f"{path.name}:{line_no}: expected one assistant completion.")
        if [message.get("role") for message in prompt] != ["system", "user"]:
            raise ValueError(f"{path.name}:{line_no}: invalid prompt roles.")
        if completion[0].get("role") != "assistant":
            raise ValueError(f"{path.name}:{line_no}: completion must be an assistant message.")
        if any(not isinstance(message.get("content"), str) or not message["content"].strip()
               for message in [*prompt, *completion]):
            raise ValueError(f"{path.name}:{line_no}: empty prompt/completion content.")
        rows.append(row)
    if not rows:
        raise ValueError(f"{path.name}: split is empty.")
    return rows


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_tanach_train_validation_provenance(
    root: Path,
    rows_by_split: dict[str, list[dict[str, Any]]],
    manifest: dict[str, Any],
) -> dict[str, Any]:
    """Cross-check every training row against its permission and source provenance record."""
    attribution = manifest.get("required_attribution")
    attribution_path = root / "ATTRIBUTION.txt"
    if not attribution_path.is_file():
        raise ValueError("Tanach.us ATTRIBUTION.txt is missing.")
    attribution_text = attribution_path.read_text(encoding="utf-8")
    if attribution not in attribution_text:
        raise ValueError("Tanach.us source attribution is missing from ATTRIBUTION.txt.")

    expected_rows: Counter[tuple[str, str, str]] = Counter()
    for rows in rows_by_split.values():
        for row in rows:
            user_text = row["prompt"][1]["content"]
            target_hash = hashlib.sha256(
                row["completion"][0]["content"].encode("utf-8")
            ).hexdigest()
            if user_text.startswith("Return the exact original XML verse fragment for reference: "):
                expected_rows[("en", user_text, target_hash)] += 1
            elif user_text.startswith("החזר את מקטע ה-XML המקורי והמדויק של הפסוק עבור מראה המקום: "):
                expected_rows[("he", user_text, target_hash)] += 1
            else:
                raise ValueError("Tanach.us SFT prompt is outside the approved bilingual exact-reference template.")

    provenance_path = root / "provenance" / "train_validation_provenance.jsonl.gz"
    if not provenance_path.is_file():
        raise ValueError("Tanach.us train/validation provenance file is missing.")
    file_hashes = manifest.get("dataset_file_sha256") or {}
    declared_sha = file_hashes.get("provenance/train_validation_provenance.jsonl.gz") or file_hashes.get(
        "train_validation_provenance.jsonl.gz"
    )
    if not isinstance(declared_sha, str) or _sha256_file(provenance_path) != declared_sha:
        raise ValueError("Tanach.us train/validation provenance SHA-256 mismatch.")

    actual_rows: Counter[tuple[str, str, str]] = Counter()
    provenance_count = 0
    with gzip.open(provenance_path, "rt", encoding="utf-8") as handle:
        for line_no, raw in enumerate(handle, 1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Tanach.us provenance line {line_no}: invalid JSON.") from exc
            if not isinstance(record, dict):
                raise ValueError(f"Tanach.us provenance line {line_no}: expected an object.")
            if record.get("source_archive_sha256") != "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3":
                raise ValueError(f"Tanach.us provenance line {line_no}: source archive mismatch.")
            if record.get("publisher_training_permission") is not True:
                raise ValueError(f"Tanach.us provenance line {line_no}: publisher permission missing.")
            if record.get("user_dataset_preparation_authorized") is not True:
                raise ValueError(f"Tanach.us provenance line {line_no}: user preparation approval missing.")
            if record.get("training_execution_authorized") is not False:
                raise ValueError(f"Tanach.us provenance line {line_no}: training execution must remain locked.")
            if record.get("source_attribution") != attribution:
                raise ValueError(f"Tanach.us provenance line {line_no}: attribution mismatch.")
            language = record.get("language")
            if language == "en":
                reference = record.get("reference_en")
                expected_prompt = (
                    "Return the exact original XML verse fragment for reference: "
                    + str(reference) + "."
                )
            elif language == "he":
                reference = record.get("reference_he")
                expected_prompt = (
                    "החזר את מקטע ה-XML המקורי והמדויק של הפסוק עבור מראה המקום: "
                    + str(reference) + "."
                )
            else:
                raise ValueError(f"Tanach.us provenance line {line_no}: unsupported language.")
            target_hash = record.get("verse_xml_sha256")
            source_book_hash = record.get("source_book_sha256")
            if not isinstance(target_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", target_hash):
                raise ValueError(f"Tanach.us provenance line {line_no}: invalid verse XML SHA-256.")
            if not isinstance(source_book_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", source_book_hash):
                raise ValueError(f"Tanach.us provenance line {line_no}: invalid source-book SHA-256.")
            if not isinstance(record.get("prompt_id"), str) or not isinstance(record.get("record_id"), str):
                raise ValueError(f"Tanach.us provenance line {line_no}: missing stable record identifiers.")
            actual_rows[(language, expected_prompt, target_hash)] += 1
            provenance_count += 1

    if actual_rows != expected_rows:
        missing = sum((expected_rows - actual_rows).values())
        extra = sum((actual_rows - expected_rows).values())
        raise ValueError(
            f"Tanach.us provenance does not match train/validation rows: missing={missing}, extra={extra}."
        )
    return {
        "provenance_records_verified": provenance_count,
        "provenance_records_match_train_validation_rows": True,
        "attribution_verified": True,
        "publisher_permission_flags_verified": True,
        "training_execution_permission_remains_false": True,
    }


# The public non-blind Test split is checked by raw digest and file presence only;
# its examples are never parsed into the optimization rows. The independent private
# blind holdout is not part of this artifact and is never opened by this trainer.
def _validate_nli_mixed_train_validation_provenance(
    root: Path,
    rows_by_split: dict[str, list[dict[str, Any]]],
    manifest: dict[str, Any],
) -> dict[str, Any]:
    """Validate the one explicitly approved NLI item and its independent artifact registration."""
    manifest_path = root / "manifest.json"
    manifest_sha = _sha256_file(manifest_path)
    if manifest_sha != AUTHORIZED_NLI_MIXED_MANIFEST_SHA256:
        raise ValueError("NLI mixed dataset manifest SHA-256 does not match its immutable registration.")

    if not NLI_MIXED_DATASET_REGISTRATION_PATH.is_file():
        raise ValueError("NLI mixed dataset artifact registration is missing.")
    registration = json.loads(
        NLI_MIXED_DATASET_REGISTRATION_PATH.read_text(encoding="utf-8")
    )
    artifact = registration.get("artifact") or {}
    build = registration.get("build_workflow") or {}
    registered_dataset = registration.get("dataset") or {}
    registered_execution = registered_dataset.get("execution") or {}
    if (
        registration.get("schema_version") != "torah-sft-dataset-artifact-registration-v1"
        or registration.get("registration_id") != "nli-mixed-sft-artifact-registration-20270101"
        or registration.get("branch") != AUTHORIZED_RESEARCH_BRANCH
        or build.get("run_id") != 53130275781
        or build.get("conclusion") != "success"
        or artifact.get("id") != int(AUTHORIZED_NLI_MIXED_ARTIFACT_ID)
        or artifact.get("name") != "tanach-plus-nli-slavuta-bm27a1-sft-preflight-20270101"
        or artifact.get("sha256") != AUTHORIZED_NLI_MIXED_ARTIFACT_SHA256
        or registered_dataset.get("mode") != AUTHORIZED_NLI_MIXED_DATASET_MODE
        or registered_dataset.get("manifest_sha256") != AUTHORIZED_NLI_MIXED_MANIFEST_SHA256
        or registered_dataset.get("parent_canonical_artifact_id") != AUTHORIZED_DATASET_ARTIFACT_ID
        or registered_dataset.get("parent_canonical_artifact_sha256") != AUTHORIZED_DATASET_ARTIFACT_SHA256
        or registered_dataset.get("parent_canonical_manifest_sha256") != AUTHORIZED_DATASET_MANIFEST_SHA256
        or registered_dataset.get("split_examples") != {
            "train": 33145, "validation": 6630, "test": 5300
        }
        or registered_dataset.get("split_source_groups") != {
            "train": 655, "validation": 135, "test": 116
        }
        or registered_dataset.get("dataset_file_sha256") != manifest.get("dataset_file_sha256")
        or registered_execution.get("project_training_run_authorized") is not False
        or registered_execution.get("blind_quality_gate_passed") is not False
        or registered_execution.get("execution_eligible_now") is not False
        or registered_execution.get("training_started") is not False
        or registered_execution.get("model_weights_changed") is not False
    ):
        raise ValueError("NLI mixed dataset registration does not match the pinned source/artifact scope.")

    expected_domains = {
        "train": ["gemara_bavli", "tanakh"],
        "validation": ["tanakh"],
        "test": ["tanakh"],
    }
    if manifest.get("domains_by_split") != expected_domains:
        raise ValueError("NLI mixed dataset domain allocation is invalid.")
    if manifest.get("parent_canonical_artifact_id") != AUTHORIZED_DATASET_ARTIFACT_ID:
        raise ValueError("NLI mixed dataset parent artifact ID mismatch.")
    if manifest.get("parent_canonical_artifact_sha256") != AUTHORIZED_DATASET_ARTIFACT_SHA256:
        raise ValueError("NLI mixed dataset parent artifact SHA-256 mismatch.")
    if manifest.get("parent_canonical_manifest_sha256") != AUTHORIZED_DATASET_MANIFEST_SHA256:
        raise ValueError("NLI mixed dataset parent manifest SHA-256 mismatch.")
    if manifest.get("split_examples") != {"train": 33145, "validation": 6630, "test": 5300}:
        raise ValueError("NLI mixed dataset split counts are invalid.")
    if manifest.get("additional_source_example_count") != 1:
        raise ValueError("Exactly one additional NLI example is permitted.")
    if manifest.get("additional_source_provenance_file") != AUTHORIZED_NLI_MIXED_PROVENANCE_PATH:
        raise ValueError("NLI mixed dataset provenance path is invalid.")
    if manifest.get("additional_required_attributions") != ["מאוסף הספרייה הלאומית"]:
        raise ValueError("NLI mixed dataset attribution scope is invalid.")

    expected_scope = {
        "source_id": AUTHORIZED_NLI_SLAVUTA_SOURCE_ID,
        "approval_record_id": "source-training-approval-nli-slavuta-bm27a1-20270101",
        "catalog_record_id": "NNL_ALEPH990012632140205171",
        "passage_canvas_id": "FL128443865",
        "source_image_sha256": AUTHORIZED_NLI_SLAVUTA_IMAGE_SHA256,
        "transcription_sha256": AUTHORIZED_NLI_SLAVUTA_TRANSCRIPTION_SHA256,
        "comparison_text_sha256": AUTHORIZED_NLI_SLAVUTA_DIGITAL_TEXT_SHA256,
        "domain": "gemara_bavli",
        "split": "train",
        "example_count": 1,
        "source_group_sha256": AUTHORIZED_NLI_MIXED_SOURCE_GROUP_SHA256,
        "required_attribution": "מאוסף הספרייה הלאומית",
        "execution_eligible_now": False,
    }
    if manifest.get("additional_authorized_source_scopes") != [expected_scope]:
        raise ValueError("NLI mixed dataset includes an unapproved or modified source scope.")

    project_authorization = json.loads(
        MIXED_PROJECT_AUTHORIZATION_PATH.read_text(encoding="utf-8")
    )
    _validate_mixed_project_authorization(
        project_authorization,
        {
            "manifest": manifest,
            "manifest_sha256": manifest_sha,
            "dataset_integrity_verified": True,
        },
        research_branch=None,
        require_execution=False,
    )
    authorized_sources = validate_additional_project_source_scopes(project_authorization)
    if authorized_sources != [AUTHORIZED_NLI_SLAVUTA_SOURCE_ID]:
        raise ValueError("NLI mixed dataset authorization is not the exact separately approved source.")

    attribution_path = root / "ATTRIBUTION.txt"
    if not attribution_path.is_file():
        raise ValueError("NLI mixed dataset ATTRIBUTION.txt is missing.")
    attribution_text = attribution_path.read_text(encoding="utf-8")
    if "מאוסף הספרייה הלאומית" not in attribution_text:
        raise ValueError("NLI source attribution is missing from ATTRIBUTION.txt.")

    provenance_path = root / AUTHORIZED_NLI_MIXED_PROVENANCE_PATH
    declared_hash = (manifest.get("dataset_file_sha256") or {}).get(
        AUTHORIZED_NLI_MIXED_PROVENANCE_PATH
    )
    if (
        not provenance_path.is_file()
        or not isinstance(declared_hash, str)
        or _sha256_file(provenance_path) != declared_hash
    ):
        raise ValueError("NLI additional-source provenance SHA-256 mismatch.")

    provenance_rows = []
    for line_number, raw in enumerate(
        provenance_path.read_text(encoding="utf-8").splitlines(), 1
    ):
        if not raw.strip():
            continue
        try:
            record = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"NLI provenance line {line_number}: invalid JSON.") from exc
        if not isinstance(record, dict):
            raise ValueError(f"NLI provenance line {line_number}: expected an object.")
        provenance_rows.append(record)
    if len(provenance_rows) != 1:
        raise ValueError("Exactly one NLI additional-source provenance record is required.")
    record = provenance_rows[0]

    nli_approval = json.loads(
        NLI_SLAVUTA_SOURCE_AUTHORIZATION_PATH.read_text(encoding="utf-8")
    )
    approved_text = (nli_approval.get("text_provenance") or {}).get("transcription_text")
    if (
        not isinstance(approved_text, str)
        or len(approved_text) != 125
        or hashlib.sha256(approved_text.encode("utf-8")).hexdigest()
        != AUTHORIZED_NLI_SLAVUTA_TRANSCRIPTION_SHA256
    ):
        raise ValueError("NLI source approval transcription is not the exact pinned 125-character passage.")

    expected_prompt = [
        {"role": "system", "content": AUTHORIZED_NLI_MIXED_SYSTEM_PROMPT},
        {"role": "user", "content": AUTHORIZED_NLI_MIXED_USER_PROMPT},
    ]
    train_rows = rows_by_split.get("train", [])
    matching_indices = [
        index for index, row in enumerate(train_rows)
        if row.get("prompt") == expected_prompt
        and row.get("completion") == [{"role": "assistant", "content": approved_text}]
    ]
    if len(matching_indices) != 1:
        raise ValueError("The NLI passage must occur exactly once in Train with the approved prompt.")
    nli_index = matching_indices[0]
    nli_row = train_rows[nli_index]
    prompt_sha = hashlib.sha256(
        json.dumps(nli_row["prompt"], ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    completion_sha = hashlib.sha256(approved_text.encode("utf-8")).hexdigest()

    expected_record_values = {
        "source_id": AUTHORIZED_NLI_SLAVUTA_SOURCE_ID,
        "domain": "gemara_bavli",
        "reference": "Bava Metzia 27a:1",
        "edition": "Slavuta printing, 1808–1813",
        "catalog_record_id": "NNL_ALEPH990012632140205171",
        "passage_canvas_id": "FL128443865",
        "source_image_sha256": AUTHORIZED_NLI_SLAVUTA_IMAGE_SHA256,
        "transcription_sha256": AUTHORIZED_NLI_SLAVUTA_TRANSCRIPTION_SHA256,
        "comparison_text_sha256": AUTHORIZED_NLI_SLAVUTA_DIGITAL_TEXT_SHA256,
        "transcription_character_count": 125,
        "required_attribution": "מאוסף הספרייה הלאומית",
        "source_attribution": "מאוסף הספרייה הלאומית",
        "approval_record_id": "source-training-approval-nli-slavuta-bm27a1-20270101",
        "split": "train",
        "source_group_sha256": AUTHORIZED_NLI_MIXED_SOURCE_GROUP_SHA256,
        "prompt_sha256": prompt_sha,
        "completion_sha256": completion_sha,
        "training_execution_authorized": False,
        "blind_quality_gate_passed": False,
        "dataset_import_authorized_after_dataset_controls": True,
    }
    for key, value in expected_record_values.items():
        if record.get(key) != value:
            raise ValueError(f"NLI source provenance mismatch: {key}.")
    if record.get("transcription_text") != approved_text:
        raise ValueError("NLI provenance transcription does not match the approved scan text.")
    if matching_indices[0] != len(train_rows) - 1:
        raise ValueError("The single NLI row must be isolated as the final appended Train example.")

    for row in rows_by_split.get("validation", []):
        if row.get("prompt") == expected_prompt or row.get("completion") == nli_row.get("completion"):
            raise ValueError("NLI training example leaked into Validation.")

    group_matches = {
        split: [
            item for item in (manifest.get("source_groups_by_split") or {}).get(split, [])
            if isinstance(item, dict)
            and item.get("source_group_sha256") == AUTHORIZED_NLI_MIXED_SOURCE_GROUP_SHA256
        ]
        for split in SPLITS
    }
    if len(group_matches["train"]) != 1 or group_matches["validation"] or group_matches["test"]:
        raise ValueError("NLI source group must occur only once in Train.")
    nli_group = group_matches["train"][0]
    if (
        nli_group.get("domain") != "gemara_bavli"
        or nli_group.get("source_id") != AUTHORIZED_NLI_SLAVUTA_SOURCE_ID
    ):
        raise ValueError("NLI source group metadata is invalid.")

    tanach_rows = list(train_rows)
    tanach_rows.pop(nli_index)
    tanach_provenance = _validate_tanach_train_validation_provenance(
        root,
        {"train": tanach_rows, "validation": rows_by_split.get("validation", [])},
        manifest,
    )
    return {
        "additional_source_ids_verified": [AUTHORIZED_NLI_SLAVUTA_SOURCE_ID],
        "additional_source_count_verified": 1,
        "additional_source_example_count_verified": 1,
        "additional_source_split": "train",
        "additional_source_provenance_verified": True,
        "additional_source_attribution_verified": True,
        "tanach_provenance": tanach_provenance,
        "artifact_registration_verified": True,
        "artifact_id": AUTHORIZED_NLI_MIXED_ARTIFACT_ID,
        "artifact_sha256": AUTHORIZED_NLI_MIXED_ARTIFACT_SHA256,
        "manifest_sha256": manifest_sha,
        "public_test_content_parsed": False,
        "blind_holdout_accessed": False,
        "execution_eligible_now": False,
    }


def validate_dataset_bundle(
    dataset_dir: Path | str,
    min_train_examples: int = 10,
    min_validation_examples: int = 5,
    min_test_examples: int = 5,
) -> dict[str, Any]:
    root = Path(dataset_dir)
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        raise ValueError("manifest.json is missing; prepare the dataset first.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != "torah-sft-preflight-v1":
        raise ValueError("Unsupported SFT dataset schema.")
    if manifest.get("model_target") != MODEL_ID:
        raise ValueError("Dataset model_target does not match DictaLM.")
    if manifest.get("training_started") is not False:
        raise ValueError("Expected a pre-training dataset manifest.")
    if manifest.get("test_split_reserved_for_final_evaluation") is not True:
        raise ValueError("The test split must be reserved for final evaluation.")
    if manifest.get("source_groups_are_disjoint") is not True:
        raise ValueError("Manifest does not certify source-group separation.")

    dataset_mode = manifest.get("dataset_mode")
    tanakh_mode = dataset_mode == "tanakh_only_publisher_authorized"
    mixed_nli_mode = dataset_mode == AUTHORIZED_NLI_MIXED_DATASET_MODE
    if tanakh_mode or mixed_nli_mode:
        required_tanach_fields = {
            "source_provider": "Tanach.us Inc.",
            "source_version": "UXLC 2.6",
            "source_build": "27.7",
            "source_archive_sha256": AUTHORIZED_SOURCE_ARCHIVE_SHA256,
            "source_index_sha256": AUTHORIZED_SOURCE_INDEX_SHA256,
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
            "test_split_reserved_for_final_blind_evaluation": False,
            "test_split_kind": "public_nonblind",
            "test_split_is_blind": False,
            "test_split_public": True,
            "test_split_content_used_for_training": False,
            "test_split_used_for_blind_quality_gate": False,
            "test_split_loaded_for_training": False,
            "test_split_read_for_training": False,
            "blind_quality_gate_passed": False,
            "project_training_run_authorized": False,
            "training_started": False,
            "model_weights_changed": False,
            "required_attribution": (
                "Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), "
                "Tanach.us Inc., West Redding, CT, USA, Oct 2026."
            ),
        }
        for key, expected in required_tanach_fields.items():
            if manifest.get(key) != expected:
                raise ValueError(f"Tanach.us dataset authorization/provenance mismatch: {key}.")
        if tanakh_mode:
            expected_domains_by_split = {split: {"tanakh"} for split in SPLITS}
        else:
            if manifest.get("parent_canonical_artifact_id") != AUTHORIZED_DATASET_ARTIFACT_ID:
                raise ValueError("NLI mixed dataset parent canonical artifact ID mismatch.")
            expected_domains_by_split = {
                "train": {"tanakh", "gemara_bavli"},
                "validation": {"tanakh"},
                "test": {"tanakh"},
            }
    else:
        expected_domains_by_split = {split: DOMAINS for split in SPLITS}

    source_groups = manifest.get("source_groups_by_split")
    if not isinstance(source_groups, dict) or set(source_groups) != set(SPLITS):
        raise ValueError("Manifest must list source_groups_by_split for all splits.")
    group_sets = {}
    for split in SPLITS:
        entries = source_groups[split]
        if not isinstance(entries, list) or not entries:
            raise ValueError(f"No source groups are recorded for {split}.")
        hashes, domains = set(), set()
        for entry in entries:
            digest = entry.get("source_group_sha256") if isinstance(entry, dict) else None
            domain = entry.get("domain") if isinstance(entry, dict) else None
            if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
                raise ValueError(f"Invalid source-group fingerprint in {split}.")
            if digest in hashes:
                raise ValueError(f"Duplicate source-group fingerprint in {split}.")
            hashes.add(digest)
            domains.add(domain)
        if domains != expected_domains_by_split[split]:
            raise ValueError(
                f"{split} must contain the approved domain set: "
                f"{sorted(expected_domains_by_split[split])}."
            )
        if manifest.get("split_source_groups", {}).get(split) != len(hashes):
            raise ValueError(f"Source-group count mismatch for {split}.")
        group_sets[split] = hashes

    for left, right in (("train", "validation"), ("train", "test"), ("validation", "test")):
        if group_sets[left] & group_sets[right]:
            raise ValueError(f"Source-group leakage detected between {left} and {right}.")

    minimums = {
        "train": min_train_examples,
        "validation": min_validation_examples,
        "test": min_test_examples,
    }
    data = {}
    split_examples = manifest.get("split_examples")
    if not isinstance(split_examples, dict):
        raise ValueError("Manifest split_examples is missing or invalid.")

    hashes = manifest.get("dataset_file_sha256") or {}
    for split in SPLITS:
        split_path = root / f"{split}.jsonl"
        if split == "test":
            # Public non-blind Test is verified by raw digest only; its examples are never parsed.
            if not split_path.is_file():
                raise ValueError("test.jsonl is missing; final evaluation data must be present but isolated.")
            test_count = split_examples.get("test")
            if isinstance(test_count, bool) or not isinstance(test_count, int) or test_count < minimums["test"]:
                raise ValueError(
                    f"Invalid or insufficient manifest test example count: {test_count!r}."
                )
            if tanakh_mode or mixed_nli_mode:
                if manifest.get("test_split_kind") != "public_nonblind":
                    raise ValueError("Public Test must be explicitly labelled public_nonblind.")
                if manifest.get("test_split_is_blind") is not False or manifest.get("test_split_public") is not True:
                    raise ValueError("Public Test visibility classification is invalid.")
                if manifest.get("test_split_content_used_for_training") is not False:
                    raise ValueError("Public Test must remain outside training data.")
                if manifest.get("test_split_used_for_blind_quality_gate") is not False:
                    raise ValueError("Public Test cannot substitute for the separate blind quality gate.")
                expected_test_sha = hashes.get("test.jsonl")
                if not isinstance(expected_test_sha, str) or _sha256_file(split_path) != expected_test_sha:
                    raise ValueError("Raw public Test file SHA-256 mismatch.")
                test_provenance = root / "provenance" / "test_provenance.jsonl.gz"
                expected_provenance_sha = hashes.get("provenance/test_provenance.jsonl.gz")
                if not test_provenance.is_file() or not isinstance(expected_provenance_sha, str):
                    raise ValueError("Public Test provenance artifact is missing from the manifest.")
                if _sha256_file(test_provenance) != expected_provenance_sha:
                    raise ValueError("Public Test provenance SHA-256 mismatch.")
            continue

        rows = _read_split(split_path)
        if len(rows) != split_examples.get(split):
            raise ValueError(f"Example count mismatch for {split}.")
        if len(rows) < minimums[split]:
            raise ValueError(f"{split} has too few examples: {len(rows)} < {minimums[split]}.")
        if _fingerprint(rows) != manifest.get("dataset_fingerprints", {}).get(split):
            raise ValueError(f"Dataset fingerprint mismatch for {split}.")
        if tanakh_mode or mixed_nli_mode:
            expected_file_hash = hashes.get(f"{split}.jsonl")
            if not isinstance(expected_file_hash, str) or _sha256_file(split_path) != expected_file_hash:
                raise ValueError(f"Raw dataset file SHA-256 mismatch for {split}.")
        data[split] = rows

    tanach_provenance = None
    additional_source_provenance = None
    additional_sources_in_dataset = []
    dataset_file_hashes_verified = tanakh_mode or mixed_nli_mode
    if tanakh_mode:
        tanach_provenance = _validate_tanach_train_validation_provenance(
            root, data, manifest
        )
    elif mixed_nli_mode:
        mixed_provenance = _validate_nli_mixed_train_validation_provenance(
            root, data, manifest
        )
        tanach_provenance = mixed_provenance.get("tanach_provenance")
        additional_source_provenance = mixed_provenance
        additional_sources_in_dataset = mixed_provenance.get("additional_source_ids_verified", [])

    if mixed_nli_mode:
        expected_manifest_sha = AUTHORIZED_NLI_MIXED_MANIFEST_SHA256
        if _sha256_file(manifest_path) != expected_manifest_sha:
            raise ValueError("NLI mixed manifest was changed after the artifact registration.")
        if hashes != (
            json.loads(NLI_MIXED_DATASET_REGISTRATION_PATH.read_text(encoding="utf-8"))
            .get("dataset", {}).get("dataset_file_sha256")
        ):
            raise ValueError("NLI mixed dataset file hashes differ from the immutable artifact registration.")

    return {
        "dataset_dir": str(root.resolve()),
        "manifest": manifest,
        "train_rows": data["train"],
        "validation_rows": data["validation"],
        "test_example_count": test_count,
        "test_split_loaded_for_training": False,
        "test_split_read_for_training": False,
        "test_split_content_parsed": False,
        "test_split_kind": manifest.get("test_split_kind"),
        "project_training_run_authorized": manifest.get("project_training_run_authorized") is True,
        "tanach_provenance": tanach_provenance,
        "additional_source_provenance": additional_source_provenance,
        "additional_sources_in_current_dataset": additional_sources_in_dataset,
        "dataset_file_sha256_verified": dataset_file_hashes_verified,
        "manifest_sha256": _sha256_file(manifest_path),
        "dataset_integrity_verified": True,
    }


def validate_additional_project_source_scopes(
    authorization: dict[str, Any] | None,
) -> list[str]:
    """Validate the exact separately authorized NLI source; do not broaden other source scopes."""
    if not isinstance(authorization, dict):
        raise ValueError("Training blocked: project authorization record is missing.")
    expected_scope = {
        "approval_record_path": "lab/training_data/NLI_SLAVUTA_BAVA_METZIA_27A1_TRAINING_AUTHORIZATION_2027-01-01.json",
        "approval_record_id": "source-training-approval-nli-slavuta-bm27a1-20270101",
        "source_id": AUTHORIZED_NLI_SLAVUTA_SOURCE_ID,
        "source_provider": "The National Library of Israel",
        "catalog_record_id": "NNL_ALEPH990012632140205171",
        "edition": "Slavuta printing, 1808–1813",
        "reference": "Bava Metzia 27a:1",
        "iiif_canvas_id": "FL128443865",
        "source_image_sha256": AUTHORIZED_NLI_SLAVUTA_IMAGE_SHA256,
        "transcription_sha256": AUTHORIZED_NLI_SLAVUTA_TRANSCRIPTION_SHA256,
        "comparison_text_sha256": AUTHORIZED_NLI_SLAVUTA_DIGITAL_TEXT_SHA256,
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
    }
    actual_scopes = authorization.get("additional_authorized_source_scopes")
    expected_scope_without_reason = {
        key: value for key, value in expected_scope.items()
        if key != "reason_blocked_now"
    }
    actual_scope = actual_scopes[0] if isinstance(actual_scopes, list) and len(actual_scopes) == 1 else None
    actual_scope_without_reason = (
        {key: value for key, value in actual_scope.items() if key != "reason_blocked_now"}
        if isinstance(actual_scope, dict) else None
    )
    if (
        actual_scope_without_reason != expected_scope_without_reason
        or not isinstance(actual_scope.get("reason_blocked_now"), str)
        or not actual_scope.get("reason_blocked_now").strip()
    ):
        raise ValueError("Training blocked: additional NLI source scope is missing, broadened, or mismatched.")

    if not NLI_SLAVUTA_SOURCE_AUTHORIZATION_PATH.is_file():
        raise ValueError("Training blocked: exact NLI Slavuta source approval record is missing.")
    nli_approval = json.loads(
        NLI_SLAVUTA_SOURCE_AUTHORIZATION_PATH.read_text(encoding="utf-8")
    )
    source_identity = nli_approval.get("source_identity") or {}
    text_provenance = nli_approval.get("text_provenance") or {}
    rights_basis = nli_approval.get("rights_basis") or {}
    approved_scope = nli_approval.get("authorized_project_scope") or {}
    execution = nli_approval.get("execution_gates") or {}
    scan_transcription = text_provenance.get("transcription_text")
    normalized_comparison = text_provenance.get("quote_normalized_comparison_text")
    normalized_from_scan = (
        scan_transcription.replace("״", '"')
        if isinstance(scan_transcription, str) else None
    )
    transcription_matches_hashes = (
        isinstance(scan_transcription, str)
        and len(scan_transcription) == 125
        and hashlib.sha256(scan_transcription.encode("utf-8")).hexdigest()
        == AUTHORIZED_NLI_SLAVUTA_TRANSCRIPTION_SHA256
        and isinstance(normalized_comparison, str)
        and normalized_from_scan == normalized_comparison
        and hashlib.sha256(normalized_comparison.encode("utf-8")).hexdigest()
        == AUTHORIZED_NLI_SLAVUTA_DIGITAL_TEXT_SHA256
    )
    if (
        nli_approval.get("approval_record_id") != expected_scope["approval_record_id"]
        or nli_approval.get("source_id") != AUTHORIZED_NLI_SLAVUTA_SOURCE_ID
        or nli_approval.get("decision") != "approved"
        or nli_approval.get("training_authorized") is not True
        or source_identity.get("catalog_record_id") != "NNL_ALEPH990012632140205171"
        or source_identity.get("passage_canvas") != "FL128443865"
        or text_provenance.get("source_image_sha256") != AUTHORIZED_NLI_SLAVUTA_IMAGE_SHA256
        or text_provenance.get("transcription_sha256") != AUTHORIZED_NLI_SLAVUTA_TRANSCRIPTION_SHA256
        or text_provenance.get("comparison_text_sha256") != AUTHORIZED_NLI_SLAVUTA_DIGITAL_TEXT_SHA256
        or not transcription_matches_hashes
        or rights_basis.get("classification") != "Public Domain – Free Use"
        or rights_basis.get("required_attribution") != "מאוסף הספרייה הלאומית"
        or any(approved_scope.get(key) is not True for key in (
            "sft", "lora", "model_weight_updates", "commercial_use", "model_weight_distribution"
        ))
        or approved_scope.get("source_limited_to_exact_catalog_item_canvas_and_125_character_passage") is not True
        or approved_scope.get("no_other_slavuta_or_bavli_sources_authorized") is not True
        or execution.get("training_execution_eligible_now") is not False
        or execution.get("blind_quality_gate_passed") is not False
        or execution.get("dataset_imported") is not False
        or execution.get("training_started") is not False
        or execution.get("model_weights_changed") is not False
    ):
        raise ValueError("Training blocked: NLI Slavuta source approval record failed exact-scope validation.")
    return [AUTHORIZED_NLI_SLAVUTA_SOURCE_ID]


def _validate_mixed_project_authorization(
    authorization: dict[str, Any] | None,
    bundle: dict[str, Any],
    research_branch: str | None,
    *,
    require_execution: bool,
) -> dict[str, Any]:
    """Validate Track 1's exact mixed dataset contract; preflight never grants execution."""
    if not isinstance(authorization, dict):
        raise ValueError("Training blocked: Track 1 mixed-project authorization is missing.")
    if authorization.get("schema_version") != MIXED_PROJECT_AUTH_SCHEMA:
        raise ValueError("Training blocked: unsupported Track 1 mixed-project authorization schema.")
    if authorization.get("authorization_id") != "track1-mixed-sft-preflight-authorization-20270101":
        raise ValueError("Training blocked: Track 1 mixed-project authorization ID mismatch.")

    expected_basis = {
        "type": "explicit_user_request_for_isolated_dataset_and_trainer_preparation",
        "branch": TRACK1_AUTHORIZED_RESEARCH_BRANCH,
        "scope": "dataset validation and guarded trainer preflight only",
        "note": (
            "This record does not authorize SFT/LoRA execution, optimizer steps, "
            "adapter creation or model-weight updates. Existing Tanach.us and NLI "
            "source permissions remain separately scoped and unchanged."
        ),
    }
    if authorization.get("authorization_basis") != expected_basis:
        raise ValueError("Training blocked: Track 1 authorization basis is missing or broadened.")

    current_state = authorization.get("current_state")
    expected_current_state = {
        "dataset_preparation_authorized": True,
        "trainer_preflight_authorized": True,
        "training_started": False,
        "model_weights_changed": False,
        "main_or_production_modified": False,
        "branch_merged": False,
    }
    if current_state != expected_current_state:
        raise ValueError("Training blocked: Track 1 recorded current state is missing or unsafe.")

    project = authorization.get("project_authorization")
    if not isinstance(project, dict):
        raise ValueError("Training blocked: Track 1 project authorization section is missing.")
    if project.get("authorized_branch") != TRACK1_AUTHORIZED_RESEARCH_BRANCH:
        raise ValueError("Training blocked: mixed project authorization is not pinned to Track 1.")
    if research_branch is not None and research_branch != TRACK1_AUTHORIZED_RESEARCH_BRANCH:
        raise ValueError("Training blocked: current research branch does not match Track 1 authorization.")
    if project.get("dataset_preparation_authorized") is not True:
        raise ValueError("Training blocked: mixed dataset preparation is not authorized.")
    if project.get("trainer_preflight_authorized") is not True:
        raise ValueError("Training blocked: mixed trainer preflight is not authorized.")
    if any(project.get(key) is not False for key in (
        "main_branch_changes_authorized",
        "production_changes_authorized",
        "merge_authorized",
    )):
        raise ValueError("Training blocked: Track 1 authorization exceeds the isolated research branch.")

    pending = authorization.get("additional_source_rights")
    if (
        not isinstance(pending, dict)
        or pending.get("active_pending_records") != 15
        or pending.get("training_authorized_records") != 0
        or pending.get("pending_records_authorized_by_this_record") is not False
        or pending.get("separately_authorized_source_scopes") != 1
    ):
        raise ValueError("Training blocked: the 15 pending sources or separate NLI scope were broadened.")

    source_scopes = authorization.get("source_scopes")
    tanach_scope = source_scopes.get("tanach_us") if isinstance(source_scopes, dict) else None
    expected_tanach_scope = {
        "provider": "Tanach.us Inc.",
        "version": "UXLC 2.6",
        "build": "27.7",
        "source_archive_sha256": AUTHORIZED_SOURCE_ARCHIVE_SHA256,
        "included_material": "39 canonical unmarked biblical Hebrew XML book files only",
        "required_attribution": (
            "Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), "
            "Tanach.us Inc., West Redding, CT, USA, Oct 2026."
        ),
        "sft_source_permission": True,
        "lora_source_permission": True,
        "model_weight_update_source_permission": True,
        "scope_inherited_from_existing_publisher_confirmation": True,
    }
    if tanach_scope != expected_tanach_scope:
        raise ValueError("Training blocked: Track 1 Tanach.us source scope is missing or broadened.")
    if source_scopes.get("separately_authorized_additional_source_ids") != [
        AUTHORIZED_NLI_SLAVUTA_SOURCE_ID
    ]:
        raise ValueError("Training blocked: Track 1 additional source list is not the one approved NLI item.")

    additional_sources = validate_additional_project_source_scopes(authorization)
    if additional_sources != [AUTHORIZED_NLI_SLAVUTA_SOURCE_ID]:
        raise ValueError("Training blocked: mixed project contains an unauthorized additional source.")

    dataset_auth = authorization.get("dataset")
    if not isinstance(dataset_auth, dict):
        raise ValueError("Training blocked: exact mixed dataset authorization is missing.")
    expected_dataset_fields = {
        "mode": AUTHORIZED_NLI_MIXED_DATASET_MODE,
        "artifact_id": AUTHORIZED_NLI_MIXED_ARTIFACT_ID,
        "artifact_name": "tanach-plus-nli-slavuta-bm27a1-sft-preflight-20270101",
        "artifact_sha256": AUTHORIZED_NLI_MIXED_ARTIFACT_SHA256,
        "manifest_sha256": AUTHORIZED_NLI_MIXED_MANIFEST_SHA256,
        "parent_canonical_artifact_id": AUTHORIZED_DATASET_ARTIFACT_ID,
        "parent_canonical_artifact_sha256": AUTHORIZED_DATASET_ARTIFACT_SHA256,
        "parent_canonical_manifest_sha256": AUTHORIZED_DATASET_MANIFEST_SHA256,
        "split_examples": {"train": 33145, "validation": 6630, "test": 5300},
        "split_source_groups": {"train": 655, "validation": 135, "test": 116},
        "dataset_file_sha256": {
            "train.jsonl": "82738331e0371bed7cd5dbf5f3c80a1b0b0e2247d11eaf8e60418ffb3f9d1ed3",
            "validation.jsonl": "97116316fe8a507465463777f45f8160a2a04296215f8498979209000443d70c",
            "test.jsonl": "d4509df8bd777c7c40a43de17a7222cfa7f42908123ca7ac3d08a732ad1bb4ed",
            "provenance/train_validation_provenance.jsonl.gz": "bb29b8943b4b5a15f3bd96a619c2aa47fb47ba8430be85650b79420042538a9a",
            "provenance/test_provenance.jsonl.gz": "cfc8fe36419b14fa3cf3f2fc938f8c23a0a8c66c65d200887830b99b15175233",
            "ATTRIBUTION.txt": "5395e9835ca9d8cd1f549f57f5a655b0b4b3d76b0872f90233670a9fc05d9a56",
            AUTHORIZED_NLI_MIXED_PROVENANCE_PATH: "2edf7cd8afc5b93b3d864eeff3a76809d0386e85c2102d34edf75f19d326814f",
        },
        "additional_source": {
            "source_id": AUTHORIZED_NLI_SLAVUTA_SOURCE_ID,
            "approval_record_id": "source-training-approval-nli-slavuta-bm27a1-20270101",
            "catalog_record_id": "NNL_ALEPH990012632140205171",
            "passage_canvas_id": "FL128443865",
            "example_count": 1,
            "split": "train",
            "text_characters": 125,
            "source_image_sha256": AUTHORIZED_NLI_SLAVUTA_IMAGE_SHA256,
            "transcription_sha256": AUTHORIZED_NLI_SLAVUTA_TRANSCRIPTION_SHA256,
            "comparison_text_sha256": AUTHORIZED_NLI_SLAVUTA_DIGITAL_TEXT_SHA256,
            "source_group_sha256": AUTHORIZED_NLI_MIXED_SOURCE_GROUP_SHA256,
            "attribution": "מאוסף הספרייה הלאומית",
        },
        "domains_by_split": {
            "train": ["gemara_bavli", "tanakh"],
            "validation": ["tanakh"],
            "test": ["tanakh"],
        },
        "build_workflow": {
            "source_branch": AUTHORIZED_RESEARCH_BRANCH,
            "run_id": 53130275781,
            "head_sha": "a051d55e7fbbd7ed743d43675476cf708cea7574",
            "conclusion": "success",
        },
    }
    for key, expected in expected_dataset_fields.items():
        if dataset_auth.get(key) != expected:
            raise ValueError(f"Training blocked: Track 1 mixed dataset authorization mismatch: {key}.")
    if dataset_auth.get("additional_source") != {
        "source_id": AUTHORIZED_NLI_SLAVUTA_SOURCE_ID,
        "approval_record_id": "source-training-approval-nli-slavuta-bm27a1-20270101",
        "catalog_record_id": "NNL_ALEPH990012632140205171",
        "passage_canvas_id": "FL128443865",
        "example_count": 1,
        "split": "train",
        "text_characters": 125,
        "source_image_sha256": AUTHORIZED_NLI_SLAVUTA_IMAGE_SHA256,
        "transcription_sha256": AUTHORIZED_NLI_SLAVUTA_TRANSCRIPTION_SHA256,
        "comparison_text_sha256": AUTHORIZED_NLI_SLAVUTA_DIGITAL_TEXT_SHA256,
        "source_group_sha256": AUTHORIZED_NLI_MIXED_SOURCE_GROUP_SHA256,
        "attribution": "מאוסף הספרייה הלאומית",
    }:
        raise ValueError("Training blocked: exact NLI item/canvas/passage scope differs from Track 1 authorization.")

    manifest = bundle.get("manifest") if isinstance(bundle, dict) else None
    if not isinstance(manifest, dict) or bundle.get("dataset_integrity_verified") is not True:
        raise ValueError("Training blocked: a validated mixed dataset bundle is required.")
    if bundle.get("manifest_sha256") != AUTHORIZED_NLI_MIXED_MANIFEST_SHA256:
        raise ValueError("Training blocked: mixed dataset manifest SHA-256 does not match Track 1 authorization.")
    if manifest.get("dataset_mode") != AUTHORIZED_NLI_MIXED_DATASET_MODE:
        raise ValueError("Training blocked: dataset is not the exact authorized mixed mode.")
    if manifest.get("dataset_file_sha256") != expected_dataset_fields["dataset_file_sha256"]:
        raise ValueError("Training blocked: mixed dataset file/provenance hashes differ from authorization.")
    if manifest.get("split_examples") != expected_dataset_fields["split_examples"]:
        raise ValueError("Training blocked: mixed dataset split counts differ from authorization.")
    if manifest.get("split_source_groups") != expected_dataset_fields["split_source_groups"]:
        raise ValueError("Training blocked: mixed dataset source-group counts differ from authorization.")
    if manifest.get("domains_by_split") != expected_dataset_fields["domains_by_split"]:
        raise ValueError("Training blocked: mixed dataset domains by split differ from authorization.")
    if manifest.get("parent_canonical_artifact_id") != AUTHORIZED_DATASET_ARTIFACT_ID:
        raise ValueError("Training blocked: mixed dataset parent artifact ID mismatch.")
    if manifest.get("parent_canonical_artifact_sha256") != AUTHORIZED_DATASET_ARTIFACT_SHA256:
        raise ValueError("Training blocked: mixed dataset parent artifact SHA-256 mismatch.")
    if manifest.get("parent_canonical_manifest_sha256") != AUTHORIZED_DATASET_MANIFEST_SHA256:
        raise ValueError("Training blocked: mixed dataset parent manifest SHA-256 mismatch.")
    if manifest.get("project_training_run_authorized") is not False:
        raise ValueError("Training blocked: historical mixed manifest execution flag must remain false.")
    if manifest.get("blind_quality_gate_passed") is not False:
        raise ValueError("Training blocked: historical mixed manifest blind-gate flag must remain false.")

    execution = authorization.get("execution_authorization")
    if not isinstance(execution, dict):
        raise ValueError("Training blocked: separate Track 1 execution authorization is missing.")
    for key, expected in {
        "authorized_branch": TRACK1_AUTHORIZED_RESEARCH_BRANCH,
        "dataset_artifact_id": AUTHORIZED_NLI_MIXED_ARTIFACT_ID,
        "dataset_artifact_sha256": AUTHORIZED_NLI_MIXED_ARTIFACT_SHA256,
        "dataset_manifest_sha256": AUTHORIZED_NLI_MIXED_MANIFEST_SHA256,
    }.items():
        if execution.get(key) != expected:
            raise ValueError(f"Training blocked: execution authorization pin mismatch: {key}.")
    if execution.get("training_started") is not False or execution.get("model_weights_changed") is not False:
        raise ValueError("Training blocked: execution authorization records an unexpected training/weight state.")

    if not require_execution:
        if any(execution.get(key) is not False for key in (
            "explicit_user_execution_approval",
            "training_execution_authorized",
            "blind_quality_gate_passed",
            "execution_eligible_now",
        )):
            raise ValueError("Training blocked: preparation-only authorization unexpectedly enables execution.")
        if any(project.get(key) is not False for key in (
            "sft_execution_authorized",
            "lora_execution_authorized",
            "model_weight_updates_authorized",
        )):
            raise ValueError("Training blocked: preparation-only authorization must keep all execution permissions false.")
        return {
            "preflight_authorized": True,
            "authorized_branch": TRACK1_AUTHORIZED_RESEARCH_BRANCH,
            "authorized_additional_sources": additional_sources,
            "dataset_artifact_id": AUTHORIZED_NLI_MIXED_ARTIFACT_ID,
            "execution_eligible_now": False,
            "training_execution_authorized": False,
        }

    approval_basis = execution.get("approval_basis")
    approval_id = execution.get("execution_approval_id")
    if (
        any(project.get(key) is not True for key in (
            "sft_execution_authorized",
            "lora_execution_authorized",
            "model_weight_updates_authorized",
        ))
        or execution.get("explicit_user_execution_approval") is not True
        or execution.get("training_execution_authorized") is not True
        or execution.get("blind_quality_gate_passed") is not True
        or execution.get("execution_eligible_now") is not True
        or not isinstance(approval_basis, dict)
        or approval_basis.get("type") != "explicit_user_execution_approval"
        or approval_basis.get("authorized_branch") != TRACK1_AUTHORIZED_RESEARCH_BRANCH
        or approval_basis.get("dataset_artifact_id") != AUTHORIZED_NLI_MIXED_ARTIFACT_ID
        or approval_basis.get("dataset_artifact_sha256") != AUTHORIZED_NLI_MIXED_ARTIFACT_SHA256
        or approval_basis.get("dataset_manifest_sha256") != AUTHORIZED_NLI_MIXED_MANIFEST_SHA256
        or not isinstance(approval_id, str)
        or not approval_id.strip()
        or execution.get("blind_evaluation_integrity_verified") is not True
        or not isinstance(execution.get("blind_evaluation_report_sha256"), str)
        or not re.fullmatch(r"[0-9a-f]{64}", execution["blind_evaluation_report_sha256"])
    ):
        raise ValueError(
            "Training blocked: Track 1 requires separate explicit user execution approval "
            "and a verified independent blind quality gate for this exact artifact."
        )
    return {
        "project_authorization_valid": True,
        "authorized_branch": TRACK1_AUTHORIZED_RESEARCH_BRANCH,
        "authorized_source": "Tanach.us UXLC 2.6 build 27.7 plus one exact NLI Slavuta passage",
        "authorized_additional_sources": additional_sources,
        "authorized_additional_source_count": len(additional_sources),
        "dataset_artifact_id": AUTHORIZED_NLI_MIXED_ARTIFACT_ID,
        "blind_quality_gate_passed": True,
        "execution_eligible_now": True,
        "execution_approval_id": approval_id,
    }


def validate_project_training_authorization(
    authorization: dict[str, Any] | None,
    bundle: dict[str, Any],
    research_branch: str | None,
) -> dict[str, Any]:
    """Validate the separately versioned project decision without rewriting source provenance."""
    manifest = bundle.get("manifest") if isinstance(bundle, dict) else None
    if isinstance(manifest, dict) and manifest.get("dataset_mode") == AUTHORIZED_NLI_MIXED_DATASET_MODE:
        return _validate_mixed_project_authorization(
            authorization, bundle, research_branch, require_execution=True
        )
    if not isinstance(authorization, dict):
        raise ValueError("Training blocked: separate project authorization JSON is missing or invalid.")
    if authorization.get("schema_version") != PROJECT_AUTH_SCHEMA:
        raise ValueError("Training blocked: unsupported project authorization schema.")

    project = authorization.get("project_authorization")
    if not isinstance(project, dict):
        raise ValueError("Training blocked: project authorization section is missing.")
    if any(project.get(key) is not True for key in ("sft", "lora", "model_weight_updates")):
        raise ValueError("Training blocked: SFT/LoRA/weight-update project permission is incomplete.")
    if project.get("authorized_branch") != AUTHORIZED_RESEARCH_BRANCH:
        raise ValueError("Training blocked: project authorization is not pinned to the approved research branch.")
    if research_branch != AUTHORIZED_RESEARCH_BRANCH:
        raise ValueError("Training blocked: current research branch does not match the approved branch.")
    if any(project.get(key) is not False for key in (
        "main_branch_changes_authorized", "production_changes_authorized", "merge_authorized"
    )):
        raise ValueError("Training blocked: project authorization exceeds research-branch scope.")

    source = authorization.get("eligible_source_scope")
    if not isinstance(source, dict):
        raise ValueError("Training blocked: source-specific project scope is missing.")
    expected_source = {
        "source_provider": "Tanach.us Inc.",
        "source_version": "UXLC 2.6",
        "source_build": "27.7",
        "source_archive_sha256": AUTHORIZED_SOURCE_ARCHIVE_SHA256,
        "included_material": "39 canonical unmarked biblical Hebrew XML book files only",
        "source_publisher_permission_for_sft_lora_weight_updates_commercial_use_and_weight_distribution": True,
        "user_dataset_preparation_approval": True,
    }
    for key, expected in expected_source.items():
        if source.get(key) != expected:
            raise ValueError(f"Training blocked: unauthorized Tanach.us source scope: {key}.")
    if source.get("excluded_material") != [
        "DH-marked files",
        "third-party fonts",
        "website design and site files",
        "all sources without separate verified training authorization",
    ]:
        raise ValueError("Training blocked: source exclusions were changed.")

    pending = authorization.get("additional_source_rights")
    if not isinstance(pending, dict) or pending.get("active_pending_records") != 15:
        raise ValueError("Training blocked: current pending-source register does not match authorization.")
    if pending.get("training_authorized_records") != 0 or pending.get("pending_records_authorized_by_this_record") is not False:
        raise ValueError("Training blocked: project authorization cannot clear pending sources.")

    additional_sources = validate_additional_project_source_scopes(authorization)

    gates = authorization.get("execution_gates")
    if not isinstance(gates, dict):
        raise ValueError("Training blocked: execution gate record is missing.")
    if str(gates.get("dataset_artifact_id")) != AUTHORIZED_DATASET_ARTIFACT_ID:
        raise ValueError("Training blocked: canonical dataset artifact ID mismatch.")
    if gates.get("dataset_artifact_sha256") != AUTHORIZED_DATASET_ARTIFACT_SHA256:
        raise ValueError("Training blocked: canonical dataset artifact SHA-256 mismatch.")

    manifest = bundle.get("manifest") if isinstance(bundle, dict) else None
    if not isinstance(manifest, dict) or bundle.get("dataset_integrity_verified") is not True:
        raise ValueError("Training blocked: a validated dataset bundle is required.")
    if gates.get("dataset_manifest_sha256") != AUTHORIZED_DATASET_MANIFEST_SHA256:
        raise ValueError("Training blocked: authorization record does not pin the canonical dataset manifest.")
    if bundle.get("manifest_sha256") != AUTHORIZED_DATASET_MANIFEST_SHA256:
        raise ValueError("Training blocked: dataset manifest SHA-256 does not match the canonical approved artifact.")
    if manifest.get("dataset_mode") != "tanakh_only_publisher_authorized":
        raise ValueError("Training blocked: project permission is restricted to the approved Tanach.us dataset.")
    if manifest.get("source_provider") != "Tanach.us Inc." or manifest.get("source_version") != "UXLC 2.6":
        raise ValueError("Training blocked: dataset source provider/version mismatch.")
    if manifest.get("source_build") != "27.7":
        raise ValueError("Training blocked: dataset source build mismatch.")
    if manifest.get("source_archive_sha256") != AUTHORIZED_SOURCE_ARCHIVE_SHA256:
        raise ValueError("Training blocked: dataset source archive hash mismatch.")
    if manifest.get("source_index_sha256") != AUTHORIZED_SOURCE_INDEX_SHA256:
        raise ValueError("Training blocked: dataset source index hash mismatch.")
    if manifest.get("source_book_xml_files") != 39:
        raise ValueError("Training blocked: dataset contains an unexpected number of source XML files.")
    if manifest.get("dataset_file_sha256") != gates.get("dataset_file_sha256"):
        raise ValueError("Training blocked: dataset split/provenance file hashes do not match the authorization record.")
    if manifest.get("split_examples") != gates.get("dataset_split_examples"):
        raise ValueError("Training blocked: dataset split example counts do not match the authorization record.")
    if manifest.get("split_source_groups") != gates.get("dataset_split_source_groups"):
        raise ValueError("Training blocked: dataset source-group counts do not match the authorization record.")
    if manifest.get("dataset_fingerprints") != gates.get("dataset_fingerprints"):
        raise ValueError("Training blocked: dataset split fingerprints do not match the authorization record.")
    if manifest.get("project_training_run_authorized") is not False:
        raise ValueError("Training blocked: historical manifest authorization flags must remain unchanged.")
    if manifest.get("blind_quality_gate_passed") is not False:
        raise ValueError("Training blocked: historical manifest blind-gate flag must remain unchanged.")

    if gates.get("blind_quality_gate_passed") is not True:
        raise ValueError("Training blocked: the independent blind quality gate has not passed.")
    if gates.get("execution_eligible_now") is not True:
        raise ValueError("Training blocked: current execution eligibility is false.")
    if gates.get("project_authorization_record_integration_complete") is not True:
        raise ValueError("Training blocked: project authorization integration is not marked complete.")

    return {
        "project_authorization_valid": True,
        "authorized_branch": AUTHORIZED_RESEARCH_BRANCH,
        "authorized_source": "Tanach.us UXLC 2.6 build 27.7",
        "authorized_additional_sources": additional_sources,
        "authorized_additional_source_count": len(additional_sources),
        "dataset_artifact_id": AUTHORIZED_DATASET_ARTIFACT_ID,
        "blind_quality_gate_passed": True,
        "execution_eligible_now": True,
    }


def validate_quality_gate_report(report: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(report, dict):
        raise ValueError("Training blocked: a validated blind quality scorecard is required.")
    if report.get("evidence_status") != "positive_quality_signal":
        raise ValueError("Training blocked: blind scorecard is not positive_quality_signal.")
    paired = report.get("paired_source_count")
    if isinstance(paired, bool) or not isinstance(paired, int) or paired < 20:
        raise ValueError("Training blocked: at least 20 blind-rated paired sources are required.")
    comparison = report.get("paired_comparison")
    quality = comparison.get("quality_score") if isinstance(comparison, dict) else None
    ci = quality.get("bootstrap_95_ci") if isinstance(quality, dict) else None
    if not isinstance(quality, dict) or not isinstance(ci, dict):
        raise ValueError("Training blocked: paired quality score and 95% confidence interval are required.")

    gain = quality.get("memory_minus_baseline")
    lower = ci.get("lower_95")
    upper = ci.get("upper_95")
    numeric_values = {
        "quality-score gain": gain,
        "lower 95% confidence bound": lower,
        "upper 95% confidence bound": upper,
    }
    for label, value in numeric_values.items():
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(float(value))
        ):
            raise ValueError(f"Training blocked: {label} must be a finite numeric value.")

    if gain <= 0:
        raise ValueError("Training blocked: paired quality-score gain is not positive.")
    if lower <= 0:
        raise ValueError("Training blocked: lower 95% confidence bound is not above zero.")
    if upper < lower or not (lower <= gain <= upper):
        raise ValueError("Training blocked: 95% confidence interval is inverted or inconsistent with the measured gain.")

    return {
        "evidence_status": report["evidence_status"],
        "paired_source_count": paired,
        "quality_score_gain": gain,
        "quality_score_ci_lower_95": lower,
        "quality_score_ci_upper_95": upper,
    }


def validate_quality_gate(path: Path | str) -> dict[str, Any]:
    report = json.loads(Path(path).read_text(encoding="utf-8"))
    return validate_quality_gate_report(report)


def run_lora_training(
    bundle: dict[str, Any], output_dir: Path | str, min_vram_gb: float = 8.0,
    model_revision: str | None = None,
    quality_gate_report: dict[str, Any] | None = None,
    project_authorization_record: dict[str, Any] | None = None,
    research_branch: str | None = None,
):
    if not isinstance(model_revision, str) or not re.fullmatch(r"[0-9a-fA-F]{40}", model_revision):
        raise ValueError("Training requires an immutable 40-character model commit SHA.")
    model_revision = model_revision.lower()
    project_authorization = validate_project_training_authorization(
        project_authorization_record, bundle, research_branch
    )
    if bundle.get("dataset_integrity_verified") is not True:
        raise ValueError("Training blocked: dataset must pass validate_dataset_bundle before execution.")
    dataset_mode = bundle.get("manifest", {}).get("dataset_mode")
    if dataset_mode == AUTHORIZED_NLI_MIXED_DATASET_MODE:
        source_provenance = bundle.get("additional_source_provenance") or {}
        provenance = source_provenance.get("tanach_provenance") or {}
        if (
            source_provenance.get("additional_source_ids_verified") != [AUTHORIZED_NLI_SLAVUTA_SOURCE_ID]
            or source_provenance.get("additional_source_count_verified") != 1
            or source_provenance.get("additional_source_example_count_verified") != 1
            or source_provenance.get("additional_source_split") != "train"
            or source_provenance.get("additional_source_provenance_verified") is not True
            or source_provenance.get("additional_source_attribution_verified") is not True
        ):
            raise ValueError("Training blocked: exact NLI source provenance is not execution-eligible.")
    elif dataset_mode == "tanakh_only_publisher_authorized":
        provenance = bundle.get("tanach_provenance") or {}
    else:
        raise ValueError("Training blocked: unsupported or unauthorized SFT dataset mode.")
    for field in (
        "provenance_records_match_train_validation_rows",
        "attribution_verified",
        "publisher_permission_flags_verified",
        "training_execution_permission_remains_false",
    ):
        if provenance.get(field) is not True:
            raise ValueError(f"Training blocked: required Tanach provenance check is not verified: {field}.")
    validated_quality_gate = validate_quality_gate_report(quality_gate_report)
    output = Path(output_dir)
    if output.exists() and any(output.iterdir()):
        raise ValueError(f"Output directory is not empty: {output}")

    environment = run_environment_preflight(
        output,
        min_free_vram_gb=min_vram_gb,
        require_cuda=True,
        model_revision=model_revision,
        require_model_revision=True,
        inspect_model=True,
    )
    if not environment["ready_for_training"]:
        raise RuntimeError(
            "Environment preflight blocked training: "
            + "; ".join(environment["errors"])
        )

    try:
        import torch
        from datasets import Dataset
        from peft import LoraConfig, TaskType
        from transformers import AutoModelForCausalLM, AutoTokenizer
        from trl import SFTConfig, SFTTrainer
    except ImportError as exc:
        raise RuntimeError("Install the compatible DictaLM training dependencies first.") from exc

    device_index = int(torch.cuda.current_device())
    device = torch.cuda.get_device_properties(device_index)
    vram = device.total_memory / (1024 ** 3)
    free_vram = torch.cuda.mem_get_info(device_index)[0] / (1024 ** 3)
    if free_vram < min_vram_gb:
        raise RuntimeError(
            f"Free GPU memory changed after preflight: {free_vram:.2f} GiB "
            f"is below {min_vram_gb:.2f} GiB."
        )

    use_bf16 = bool(torch.cuda.is_bf16_supported())
    dtype = torch.bfloat16 if use_bf16 else torch.float16

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_ID, revision=model_revision, trust_remote_code=False
    )
    if not getattr(tokenizer, "chat_template", None):
        raise RuntimeError("The selected DictaLM tokenizer has no chat template.")
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID, revision=model_revision, torch_dtype=dtype,
        trust_remote_code=False, low_cpu_mem_usage=True
    )
    loaded_revision = getattr(model.config, "_commit_hash", None)
    if loaded_revision and loaded_revision.lower() != model_revision:
        raise RuntimeError(
            f"Loaded model revision {loaded_revision} differs from pinned revision {model_revision}."
        )
    model.config.use_cache = False
    model.gradient_checkpointing_enable()
    if hasattr(model, "enable_input_require_grads"):
        model.enable_input_require_grads()

    targets = ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
    modules = {name.rsplit(".", 1)[-1] for name, _ in model.named_modules()}
    missing = sorted(set(targets) - modules)
    if missing:
        raise RuntimeError("Unrecognized model modules; refusing guessed LoRA targets: " + ", ".join(missing))
    # Validate the architecture while the base model is still on CPU.
    model.to(f"cuda:{device_index}")

    lora = LoraConfig(
        task_type=TaskType.CAUSAL_LM, r=8, lora_alpha=16, lora_dropout=0.05,
        target_modules=targets, bias="none", init_lora_weights=True,
    )
    args = SFTConfig(
        output_dir=str(output / "trainer_checkpoints"),
        num_train_epochs=2,
        per_device_train_batch_size=1,
        per_device_eval_batch_size=1,
        gradient_accumulation_steps=8,
        learning_rate=1e-5,
        weight_decay=0.01,
        # TRL 1.20.0 treats fractional warmup_steps in [0, 1) as a ratio of total steps.
        warmup_steps=0.05,
        logging_steps=5,
        eval_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,
        bf16=use_bf16,
        fp16=not use_bf16,
        gradient_checkpointing=True,
        max_length=2048,
        packing=False,
        completion_only_loss=True,
        report_to="none",
        save_total_limit=2,
    )
    trainer = SFTTrainer(
        model=model,
        args=args,
        train_dataset=Dataset.from_list(bundle["train_rows"]),
        eval_dataset=Dataset.from_list(bundle["validation_rows"]),
        processing_class=tokenizer,
        peft_config=lora,
    )
    trainable = [
        name for name, parameter in trainer.model.named_parameters() if parameter.requires_grad
    ]
    if not trainable or any("lora_" not in name for name in trainable):
        raise RuntimeError("Base model parameters are unexpectedly trainable; aborting.")

    lora_b_parameters = [
        parameter.detach()
        for name, parameter in trainer.model.named_parameters()
        if "lora_B" in name
    ]
    if not lora_b_parameters or any(torch.count_nonzero(parameter).item() != 0 for parameter in lora_b_parameters):
        raise RuntimeError("LoRA initialization is not a zero-delta adapter; baseline would not represent the base model.")

    # Capture the frozen base model's validation loss before any optimizer step.
    # PEFT's default no-op initialization is verified above; no source/test split is read here.
    baseline_validation_metrics = trainer.evaluate(metric_key_prefix="baseline")
    baseline_validation_loss = _extract_validation_loss(
        baseline_validation_metrics, "baseline"
    )
    baseline_report = {
        "status": "base_model_validation_baseline_completed",
        "base_model": MODEL_ID,
        "model_revision": model_revision,
        "dataset_fingerprints": bundle["manifest"].get("dataset_fingerprints"),
        "validation_examples": len(bundle["validation_rows"]),
        "validation_metrics": baseline_validation_metrics,
        "validation_loss": baseline_validation_loss,
        "metric_scope": "validation_loss_only_not_blind_human_quality",
        "lora_adapter_initialization_is_zero_delta": True,
        "training_started": False,
        "model_weights_changed": False,
        "test_split_loaded": False,
        "test_split_read": False,
    }
    _write_json_atomic(output / "baseline-validation-report.json", baseline_report)

    state_path = output / "training-state.json"
    _write_json_atomic(state_path, {
        "status": "training_started",
        "base_model": MODEL_ID,
        "model_revision": model_revision,
        "environment_preflight": str(output / "environment-preflight.json"),
        "dataset_fingerprints": bundle["manifest"].get("dataset_fingerprints"),
        "quality_gate": validated_quality_gate,
        "project_authorization": project_authorization,
        "baseline_validation_loss": baseline_validation_loss,
        "baseline_report": str(output / "baseline-validation-report.json"),
        "base_model_frozen": True,
        "test_split_loaded_for_training": False,
        "test_split_read_for_training": False,
    })
    try:
        train_result = trainer.train()
    except Exception as exc:
        _write_json_atomic(state_path, {
            "status": "training_failed_after_start",
            "error": f"{type(exc).__name__}: {exc}",
            "model_weights_changed": "unknown_partial_adapter_state",
            "test_split_loaded_for_training": False,
            "test_split_read_for_training": False,
        })
        raise
    if trainer.state.global_step < 1:
        raise RuntimeError("Training produced no optimizer steps.")

    adapter_dir = output / "adapter"
    trainer.save_model(str(adapter_dir))
    tokenizer.save_pretrained(str(adapter_dir))
    trained_validation_metrics = trainer.evaluate(metric_key_prefix="trained")
    trained_validation_loss = _extract_validation_loss(
        trained_validation_metrics, "trained"
    )
    validation_loss_delta = trained_validation_loss - baseline_validation_loss
    adapter_files = [
        p for p in adapter_dir.rglob("*")
        if p.is_file() and p.name in {"adapter_model.safetensors", "adapter_model.bin"}
    ]
    if not adapter_files or not any(p.stat().st_size for p in adapter_files):
        raise RuntimeError("No non-empty LoRA adapter weights were saved.")

    report = {
        "status": "dictalm_lora_training_completed",
        "base_model": MODEL_ID,
        "model_revision": model_revision,
        "base_model_revision": getattr(model.config, "_commit_hash", None),
        "environment_preflight_path": str(output / "environment-preflight.json"),
        "dataset_fingerprints": bundle["manifest"].get("dataset_fingerprints"),
        "quality_gate": validated_quality_gate,
        "dataset_seed": bundle["manifest"].get("seed"),
        "training_method": "LoRA-SFT",
        "adapter_path": str(adapter_dir),
        "optimizer_steps": trainer.state.global_step,
        "train_examples": len(bundle["train_rows"]),
        "validation_examples": len(bundle["validation_rows"]),
        "test_examples_verified_but_not_trained": bundle["test_example_count"],
        "test_split_loaded_for_training": False,
        "test_split_read_for_training": False,
        "gpu_index": device_index,
        "gpu_name": device.name,
        "gpu_vram_gb": round(vram, 2),
        "gpu_free_vram_gb_before_model_load": round(free_vram, 2),
        "training_dtype": "bfloat16" if use_bf16 else "float16",
        "trainable_parameter_count": sum(
            p.numel() for p in trainer.model.parameters() if p.requires_grad
        ),
        "base_model_frozen": True,
        "train_metrics": train_result.metrics,
        "baseline_validation_metrics": baseline_validation_metrics,
        "trained_validation_metrics": trained_validation_metrics,
        "baseline_validation_loss": baseline_validation_loss,
        "trained_validation_loss": trained_validation_loss,
        "validation_loss_delta_trained_minus_baseline": validation_loss_delta,
        "validation_loss_improved": validation_loss_delta < 0,
        "validation_metric_scope": "validation_loss_only_not_blind_human_quality",
        "baseline_report_path": str(output / "baseline-validation-report.json"),
        "model_weights_changed": True,
        "change_scope": "LoRA adapter weights only; original DictaLM base weights remain unchanged.",
    }
    _write_json_atomic(output / "training-report.json", report)
    _write_json_atomic(state_path, {
        "status": "training_completed",
        "model_weights_changed": True,
        "adapter_path": str(adapter_dir),
        "model_revision": model_revision,
        "test_split_loaded_for_training": False,
        "test_split_read_for_training": False,
    })
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--quality-gate", type=Path)
    parser.add_argument(
        "--project-authorization", type=Path, default=None,
        help="Separate project authorization JSON; defaults to the dataset-mode-specific record.",
    )
    parser.add_argument(
        "--research-branch",
        help="Exact current research branch name; required with --execute.",
    )
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--min-vram-gb", type=float, default=8.0)
    parser.add_argument("--model-revision")
    parser.add_argument(
        "--resolve-model-revision", action="store_true",
        help="Resolve the current Hugging Face model commit before loading; record the SHA in the report.",
    )
    args = parser.parse_args()
    try:
        bundle = validate_dataset_bundle(args.dataset_dir)
        is_mixed_dataset = bundle["manifest"].get("dataset_mode") == AUTHORIZED_NLI_MIXED_DATASET_MODE
        project_authorization_path = args.project_authorization or (
            MIXED_PROJECT_AUTHORIZATION_PATH if is_mixed_dataset else PROJECT_AUTHORIZATION_PATH
        )
        project_authorization_record = None
        if project_authorization_path.is_file():
            project_authorization_record = json.loads(
                project_authorization_path.read_text(encoding="utf-8")
            )
        project_fields = (
            project_authorization_record.get("project_authorization", {})
            if isinstance(project_authorization_record, dict) else {}
        )
        if is_mixed_dataset:
            preparation_authorization = _validate_mixed_project_authorization(
                project_authorization_record,
                bundle,
                research_branch=args.research_branch,
                require_execution=False,
            )
            execution_gates = (
                project_authorization_record.get("execution_authorization", {})
                if isinstance(project_authorization_record, dict) else {}
            )
            project_preflight_authorized = preparation_authorization.get("preflight_authorized") is True
            project_scope_authorized = (
                all(project_fields.get(key) is True for key in (
                    "sft_execution_authorized", "lora_execution_authorized", "model_weight_updates_authorized"
                ))
                and execution_gates.get("explicit_user_execution_approval") is True
                and execution_gates.get("training_execution_authorized") is True
            )
        else:
            execution_gates = (
                project_authorization_record.get("execution_gates", {})
                if isinstance(project_authorization_record, dict) else {}
            )
            project_scope_authorized = all(
                project_fields.get(key) is True for key in ("sft", "lora", "model_weight_updates")
            ) and project_fields.get("authorized_branch") == AUTHORIZED_RESEARCH_BRANCH
            project_preflight_authorized = project_scope_authorized
        additional_sources = (
            validate_additional_project_source_scopes(project_authorization_record)
            if isinstance(project_authorization_record, dict) else []
        )
        report = {
            "status": "sft_training_preflight_passed",
            "base_model": MODEL_ID,
            "train_examples": len(bundle["train_rows"]),
            "validation_examples": len(bundle["validation_rows"]),
            "test_examples_verified_but_not_trained": bundle["test_example_count"],
            "test_split_loaded_for_training": False,
            "test_split_read_for_training": False,
            "test_split_content_parsed": False,
            "test_split_kind": bundle["manifest"].get("test_split_kind"),
            "model_weights_changed": False,
            "training_started": False,
            "project_training_run_authorized": project_scope_authorized,
            "project_preflight_authorized": project_preflight_authorized,
            "project_authorization_record_present": project_authorization_record is not None,
            "project_authorization_record_path": str(project_authorization_path),
            "authorized_additional_sources": additional_sources,
            "authorized_additional_source_count": len(additional_sources),
            "additional_sources_in_current_dataset": bundle.get("additional_sources_in_current_dataset", []),
            "additional_source_provenance": bundle.get("additional_source_provenance"),
            "current_dataset_mode": bundle["manifest"].get("dataset_mode"),
            "training_execution_blocked_pending_dataset_execution_approval": (
                bundle["manifest"].get("dataset_mode") != "tanakh_only_publisher_authorized"
                or execution_gates.get("execution_eligible_now") is not True
            ),
            "training_execution_blocked_pending_project_approval": not project_scope_authorized,
            "blind_quality_gate_passed": execution_gates.get("blind_quality_gate_passed") is True,
            "training_execution_blocked_pending_blind_quality_gate": (
                execution_gates.get("blind_quality_gate_passed") is not True
                or execution_gates.get("execution_eligible_now") is not True
            ),
            "historical_manifest_project_training_run_authorized": (
                bundle["manifest"].get("project_training_run_authorized") is True
            ),
            "dataset_file_sha256_verified": bundle.get("dataset_file_sha256_verified") is True,
            "manifest_sha256": bundle.get("manifest_sha256"),
            "tanach_provenance": bundle.get("tanach_provenance"),
            "dataset_integrity_verified": bundle.get("dataset_integrity_verified") is True,
        }
        if args.execute:
            if args.quality_gate is None:
                raise ValueError("--quality-gate is required with --execute.")
            if not project_authorization_path.is_file():
                raise ValueError("--project-authorization must point to the separate project authorization JSON.")
            if not args.research_branch:
                raise ValueError("--research-branch is required with --execute.")
            if args.model_revision and args.resolve_model_revision:
                raise ValueError("Choose --model-revision or --resolve-model-revision, not both.")
            model_revision = args.model_revision
            if args.resolve_model_revision:
                model_revision = resolve_model_revision(MODEL_ID)
            if not model_revision:
                raise ValueError(
                    "--execute requires an immutable --model-revision SHA or --resolve-model-revision."
                )
            quality_gate_report = json.loads(args.quality_gate.read_text(encoding="utf-8"))
            report["quality_gate"] = validate_quality_gate_report(quality_gate_report)
            report.update(run_lora_training(
                bundle, args.output_dir, args.min_vram_gb,
                model_revision=model_revision,
                quality_gate_report=quality_gate_report,
                project_authorization_record=project_authorization_record,
                research_branch=args.research_branch,
            ))
        else:
            report["note"] = (
                "Preflight only. Dataset integrity does not grant execution permission. Actual training "
                "remains blocked until the execution authorization matches this exact dataset mode, "
                "the blind quality scorecard has at least 20 paired sources with a positive lower "
                "95% confidence bound, and the independent blind process is authenticated."
            )
        print(json.dumps(report, ensure_ascii=False, indent=2, default=str))
        return 0
    except Exception as exc:
        state = None
        state_path = args.output_dir / "training-state.json"
        if state_path.is_file():
            try:
                state = json.loads(state_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                state = {"status": "training_state_unreadable"}
        print(json.dumps({
            "status": "blocked_or_training_failed",
            "error": f"{type(exc).__name__}: {exc}",
            "training_started": bool(state),
            "training_state": state,
            "model_weights_changed": (
                state.get("model_weights_changed", "unknown_partial_adapter_state")
                if state else False
            ),
        }, ensure_ascii=False, indent=2, default=str))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
