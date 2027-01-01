#!/usr/bin/env python3
"""Build a separate, fail-closed Tanach.us + one-item NLI Slavuta SFT dataset."""
# Keep artifact acquisition on the dedicated Actions workflow; never mutate the parent bundle.
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path
from typing import Any

LAB_DIR = Path(__file__).resolve().parents[1]
SENTENCE_LAB = LAB_DIR / "sentence_learning"
if str(SENTENCE_LAB) not in sys.path:
    sys.path.insert(0, str(SENTENCE_LAB))

from train_dictalm_lora import (  # noqa: E402
    _validate_tanach_train_validation_provenance,
    validate_additional_project_source_scopes,
)

CANONICAL_ARTIFACT_ID = "18328721142"
CANONICAL_ARTIFACT_SHA256 = "2f19fa17ccd60c5ae517ba664a318aeb06c53da7e3187f6464c74e95dd693cc1"
CANONICAL_MANIFEST_SHA256 = "70b474651e953a17c350d8b5462508fb242bfb24462740823ba4c9359cfe50f5"
CANONICAL_FILES = {
    "train.jsonl": "f0f1024f6dac78e57e95787e46189447d956fe046a07e444856452a97beab091",
    "validation.jsonl": "97116316fe8a507465463777f45f8160a2a04296215f8498979209000443d70c",
    "test.jsonl": "d4509df8bd777c7c40a43de17a7222cfa7f42908123ca7ac3d08a732ad1bb4ed",
    "provenance/train_validation_provenance.jsonl.gz": "bb29b8943b4b5a15f3bd96a619c2aa47fb47ba8430be85650b79420042538a9a",
    "provenance/test_provenance.jsonl.gz": "cfc8fe36419b14fa3cf3f2fc938f8c23a0a8c66c65d200887830b99b15175233",
    "ATTRIBUTION.txt": "f68c7d18faab15494537e2dceb31c18605a6adbfadbd1d2c6b0992e55ed8801e",
}
NLI_SOURCE_ID = "nli-slavuta-bava-metzia-27a1-1808-1813"
NLI_APPROVAL_ID = "source-training-approval-nli-slavuta-bm27a1-20270101"
NLI_IMAGE_SHA256 = "8b0d97d557950ebd124ef0e184cbf1948b72d6f3c73f4b9f2286e836a2f5dc2d"
NLI_TRANSCRIPTION_SHA256 = "0031c9654057152989fe4da037c006011e86653daa9c0f0374f022e7a050bdfb"
NLI_COMPARISON_SHA256 = "86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766"
NLI_CATALOG_ID = "NNL_ALEPH990012632140205171"
NLI_CANVAS_ID = "FL128443865"
NLI_ATTRIBUTION = "מאוסף הספרייה הלאומית"
MIXED_DATASET_MODE = "tanakh_plus_nli_slavuta_bm27a1_authorized"
NLI_PROVENANCE_PATH = "provenance/additional_authorized_source_provenance.jsonl"

SYSTEM_PROMPT = (
    "Return only the exact Hebrew passage transcribed from the named printed Talmud source. "
    "Preserve the printed wording and punctuation exactly. Do not normalize, paraphrase, "
    "annotate, infer missing text, or add commentary."
)
USER_PROMPT = (
    "Return the exact printed passage: Bava Metzia 27a:1 "
    "(Slavuta printing, 1808–1813; National Library of Israel item "
    "NNL_ALEPH990012632140205171)."
)


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fingerprint(rows: list[dict[str, Any]]) -> str:
    payload = json.dumps(rows, ensure_ascii=False, sort_keys=True)
    return sha256_bytes(payload.encode("utf-8"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path.name}:{line_number}: invalid JSONL row") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{path.name}:{line_number}: row must be an object")
        rows.append(row)
    return rows


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def validate_canonical_parent(root: Path) -> dict[str, Any]:
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        raise ValueError("Canonical parent manifest is missing.")
    if sha256_file(manifest_path) != CANONICAL_MANIFEST_SHA256:
        raise ValueError("Canonical parent manifest SHA-256 mismatch.")
    manifest = load_json(manifest_path)
    if manifest.get("dataset_mode") != "tanakh_only_publisher_authorized":
        raise ValueError("Parent artifact is not the pinned Tanach.us-only dataset.")
    if manifest.get("split_examples") != {"train": 33144, "validation": 6630, "test": 5300}:
        raise ValueError("Canonical parent split counts differ from the pinned artifact.")
    if manifest.get("project_training_run_authorized") is not False:
        raise ValueError("Canonical parent must keep project training execution locked.")
    if manifest.get("blind_quality_gate_passed") is not False:
        raise ValueError("Canonical parent blind quality gate must remain closed.")
    if manifest.get("training_started") is not False or manifest.get("model_weights_changed") is not False:
        raise ValueError("Canonical parent must remain a pre-training artifact.")

    for relative_path, expected_sha in CANONICAL_FILES.items():
        path = root / relative_path
        if not path.is_file() or sha256_file(path) != expected_sha:
            raise ValueError(f"Canonical parent file mismatch: {relative_path}")

    # Only Train and Validation are parsed. Public Test is checked by raw hash alone.
    train_rows = read_jsonl(root / "train.jsonl")
    validation_rows = read_jsonl(root / "validation.jsonl")
    if len(train_rows) != 33144 or len(validation_rows) != 6630:
        raise ValueError("Canonical Train/Validation row counts do not match the pinned artifact.")
    if fingerprint(train_rows) != manifest.get("dataset_fingerprints", {}).get("train"):
        raise ValueError("Canonical Train semantic fingerprint mismatch.")
    if fingerprint(validation_rows) != manifest.get("dataset_fingerprints", {}).get("validation"):
        raise ValueError("Canonical Validation semantic fingerprint mismatch.")
    return manifest


def build_nli_example(approval: dict[str, Any]) -> dict[str, Any]:
    source = approval.get("source_identity") or {}
    text_provenance = approval.get("text_provenance") or {}
    text = text_provenance.get("transcription_text")
    if (
        approval.get("approval_record_id") != NLI_APPROVAL_ID
        or approval.get("source_id") != NLI_SOURCE_ID
        or approval.get("decision") != "approved"
        or approval.get("training_authorized") is not True
        or source.get("catalog_record_id") != NLI_CATALOG_ID
        or source.get("passage_canvas") != NLI_CANVAS_ID
        or text_provenance.get("source_image_sha256") != NLI_IMAGE_SHA256
        or text_provenance.get("transcription_sha256") != NLI_TRANSCRIPTION_SHA256
        or text_provenance.get("comparison_text_sha256") != NLI_COMPARISON_SHA256
        or not isinstance(text, str)
        or len(text) != 125
        or sha256_bytes(text.encode("utf-8")) != NLI_TRANSCRIPTION_SHA256
        or text.replace("״", '"') != text_provenance.get("quote_normalized_comparison_text")
        or sha256_bytes(
            str(text_provenance.get("quote_normalized_comparison_text", "")).encode("utf-8")
        ) != NLI_COMPARISON_SHA256
    ):
        raise ValueError("The exact NLI Slavuta source approval or transcription failed validation.")

    return {
        "prompt": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": USER_PROMPT},
        ],
        "completion": [{"role": "assistant", "content": text}],
    }


def source_group_sha256() -> str:
    identity = f"{NLI_SOURCE_ID}|{NLI_CATALOG_ID}|{NLI_CANVAS_ID}"
    return sha256_bytes(identity.encode("utf-8"))


def build_provenance(
    approval: dict[str, Any], example: dict[str, Any], group_sha: str
) -> dict[str, Any]:
    source = approval["source_identity"]
    text_provenance = approval["text_provenance"]
    rights = approval["rights_basis"]
    return {
        "schema_version": "torah-sft-additional-source-provenance-v1",
        "example_id": f"{NLI_SOURCE_ID}:train:1",
        "source_id": NLI_SOURCE_ID,
        "domain": "gemara_bavli",
        "work": source["work"],
        "reference": source["reference"],
        "edition": source["edition"],
        "source_provider": source["provider"],
        "catalog_record_id": source["catalog_record_id"],
        "iiif_document_id": source["iiif_document_id"],
        "title_page_canvas_id": source["title_page_canvas"],
        "passage_canvas_id": source["passage_canvas"],
        "printed_daf_marker": source["printed_daf_marker"],
        "folio_mapping": source["folio_mapping"],
        "source_image_sha256": text_provenance["source_image_sha256"],
        "transcription_method": text_provenance["transcription_method"],
        "transcription_text": text_provenance["transcription_text"],
        "transcription_character_count": text_provenance["transcription_character_count"],
        "transcription_sha256": text_provenance["transcription_sha256"],
        "comparison_reference": text_provenance["comparison_reference"],
        "comparison_url": text_provenance["comparison_url"],
        "comparison_text_sha256": text_provenance["comparison_text_sha256"],
        "lexical_sequence_match": text_provenance["lexical_sequence_match"],
        "exact_match_after_quote_glyph_normalization": text_provenance[
            "exact_match_after_quote_glyph_normalization"
        ],
        "strict_unicode_equality": text_provenance["strict_unicode_equality"],
        "normalization_rule": text_provenance["normalization_rule"],
        "rights_classification": rights["classification"],
        "rights_basis": rights["rights_assessment"],
        "rights_terms_url": rights["nli_terms_url"],
        "required_attribution": rights["required_attribution"],
        "source_attribution": NLI_ATTRIBUTION,
        "approval_record_id": approval["approval_record_id"],
        "approval_record_path": (
            "lab/training_data/NLI_SLAVUTA_BAVA_METZIA_27A1_TRAINING_AUTHORIZATION_2027-01-01.json"
        ),
        "approval_basis": approval["authorization_basis"]["type"],
        "dataset_import_authorized_after_dataset_controls": True,
        "training_execution_authorized": False,
        "blind_quality_gate_passed": False,
        "split": "train",
        "source_group_sha256": group_sha,
        "prompt_sha256": sha256_bytes(
            json.dumps(example["prompt"], ensure_ascii=False, sort_keys=True).encode("utf-8")
        ),
        "completion_sha256": sha256_bytes(
            example["completion"][0]["content"].encode("utf-8")
        ),
    }


def build_dataset(
    canonical_dir: Path,
    approval_path: Path,
    project_authorization_path: Path,
    output_dir: Path,
) -> dict[str, Any]:
    canonical_dir = canonical_dir.resolve()
    approval_path = approval_path.resolve()
    project_authorization_path = project_authorization_path.resolve()
    output_dir = output_dir.resolve()

    canonical_manifest = validate_canonical_parent(canonical_dir)
    project_authorization = load_json(project_authorization_path)
    authorized_sources = validate_additional_project_source_scopes(project_authorization)
    if authorized_sources != [NLI_SOURCE_ID]:
        raise ValueError("Project authorization does not permit exactly the single NLI source.")
    approval = load_json(approval_path)
    example = build_nli_example(approval)
    group_sha = source_group_sha256()

    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)
    (output_dir / "provenance").mkdir()

    copied_paths = [
        "train.jsonl",
        "validation.jsonl",
        "test.jsonl",
        "provenance/train_validation_provenance.jsonl.gz",
        "provenance/test_provenance.jsonl.gz",
        "ATTRIBUTION.txt",
    ]
    for relative_path in copied_paths:
        source_path = canonical_dir / relative_path
        target_path = output_dir / relative_path
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source_path, target_path)

    # Append one approved Bavli row. Existing Tanach rows remain byte-for-byte unchanged.
    train_path = output_dir / "train.jsonl"
    original_train_bytes = train_path.read_bytes()
    row_bytes = (json.dumps(example, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
    with train_path.open("ab") as handle:
        if original_train_bytes and not original_train_bytes.endswith(b"\n"):
            handle.write(b"\n")
        handle.write(row_bytes)

    attribution_path = output_dir / "ATTRIBUTION.txt"
    attribution = attribution_path.read_text(encoding="utf-8")
    if NLI_ATTRIBUTION not in attribution.splitlines():
        attribution_path.write_text(attribution.rstrip("\n") + "\n" + NLI_ATTRIBUTION + "\n", encoding="utf-8")

    provenance = build_provenance(approval, example, group_sha)
    nli_provenance_path = output_dir / NLI_PROVENANCE_PATH
    nli_provenance_path.write_text(
        json.dumps(provenance, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    manifest = dict(canonical_manifest)
    manifest["dataset_mode"] = MIXED_DATASET_MODE
    manifest["parent_canonical_artifact_id"] = CANONICAL_ARTIFACT_ID
    manifest["parent_canonical_artifact_sha256"] = CANONICAL_ARTIFACT_SHA256
    manifest["parent_canonical_manifest_sha256"] = CANONICAL_MANIFEST_SHA256
    manifest["additional_authorized_source_scopes"] = [{
        "source_id": NLI_SOURCE_ID,
        "approval_record_id": NLI_APPROVAL_ID,
        "catalog_record_id": NLI_CATALOG_ID,
        "passage_canvas_id": NLI_CANVAS_ID,
        "source_image_sha256": NLI_IMAGE_SHA256,
        "transcription_sha256": NLI_TRANSCRIPTION_SHA256,
        "comparison_text_sha256": NLI_COMPARISON_SHA256,
        "domain": "gemara_bavli",
        "split": "train",
        "example_count": 1,
        "source_group_sha256": group_sha,
        "required_attribution": NLI_ATTRIBUTION,
        "execution_eligible_now": False,
    }]
    manifest["additional_source_example_count"] = 1
    manifest["additional_source_provenance_file"] = NLI_PROVENANCE_PATH
    manifest["additional_required_attributions"] = [NLI_ATTRIBUTION]
    manifest["required_attribution_file"] = "ATTRIBUTION.txt"
    manifest["domains_by_split"] = {
        "train": ["gemara_bavli", "tanakh"],
        "validation": ["tanakh"],
        "test": ["tanakh"],
    }

    source_groups = {
        split: list(entries)
        for split, entries in canonical_manifest["source_groups_by_split"].items()
    }
    for split in ("train", "validation", "test"):
        if any(item.get("source_group_sha256") == group_sha for item in source_groups[split]):
            raise ValueError(f"NLI source group already exists in {split}.")
    source_groups["train"].append({
        "source_group_sha256": group_sha,
        "domain": "gemara_bavli",
        "work": "Bava Metzia",
        "reference": "Bava Metzia 27a:1",
        "source_id": NLI_SOURCE_ID,
    })
    manifest["source_groups_by_split"] = source_groups
    manifest["split_source_groups"] = {
        split: len(groups) for split, groups in source_groups.items()
    }
    manifest["split_examples"] = dict(canonical_manifest["split_examples"])
    manifest["split_examples"]["train"] += 1
    manifest["total_examples"] = sum(manifest["split_examples"].values())
    manifest["dataset_fingerprints"] = dict(canonical_manifest["dataset_fingerprints"])
    train_rows = read_jsonl(train_path)
    validation_rows = read_jsonl(output_dir / "validation.jsonl")
    if len(train_rows) != 33145 or len(validation_rows) != 6630:
        raise ValueError("Mixed dataset split counts do not match the expected one-row expansion.")
    if train_rows[-1] != example:
        raise ValueError("The NLI example is not the final appended Train row.")
    manifest["dataset_fingerprints"]["train"] = fingerprint(train_rows)
    manifest["dataset_fingerprints"]["validation"] = fingerprint(validation_rows)

    file_hashes = dict(canonical_manifest["dataset_file_sha256"])
    file_hashes["train.jsonl"] = sha256_file(train_path)
    file_hashes["ATTRIBUTION.txt"] = sha256_file(attribution_path)
    file_hashes[NLI_PROVENANCE_PATH] = sha256_file(nli_provenance_path)
    manifest["dataset_file_sha256"] = file_hashes

    # The public Test and its provenance are byte-for-byte copies, checked only by SHA.
    if sha256_file(output_dir / "test.jsonl") != CANONICAL_FILES["test.jsonl"]:
        raise ValueError("Public Test must remain byte-for-byte identical to the canonical parent.")
    if sha256_file(output_dir / "provenance/test_provenance.jsonl.gz") != CANONICAL_FILES[
        "provenance/test_provenance.jsonl.gz"
    ]:
        raise ValueError("Public Test provenance must remain byte-for-byte identical to the canonical parent.")

    # Verify the old Tanach-only provenance independently, excluding the one NLI row.
    tanach_provenance = _validate_tanach_train_validation_provenance(
        output_dir,
        {"train": train_rows[:-1], "validation": validation_rows},
        manifest,
    )
    if not tanach_provenance.get("provenance_records_match_train_validation_rows"):
        raise ValueError("The original Tanach provenance no longer matches its rows.")

    # Verify the NLI item provenance against the exact appended example.
    saved_provenance = json.loads(nli_provenance_path.read_text(encoding="utf-8"))
    if (
        saved_provenance.get("source_id") != NLI_SOURCE_ID
        or saved_provenance.get("source_group_sha256") != group_sha
        or saved_provenance.get("completion_sha256")
        != sha256_bytes(example["completion"][0]["content"].encode("utf-8"))
        or saved_provenance.get("training_execution_authorized") is not False
        or saved_provenance.get("split") != "train"
    ):
        raise ValueError("NLI source provenance does not match the appended Train example.")

    manifest.update({
        "source_groups_are_disjoint": True,
        "project_training_run_authorized": False,
        "blind_quality_gate_passed": False,
        "training_execution_eligible_now": False,
        "execution_blocker": (
            "Independent blind quality gate has not passed. This mixed dataset is prepared "
            "for validation only; no SFT/LoRA execution or model-weight update is authorized."
        ),
        "training_started": False,
        "model_weights_changed": False,
        "test_split_loaded_for_training": False,
        "test_split_read_for_training": False,
        "test_split_content_parsed": False,
        "additional_source_training_started": False,
        "additional_source_model_weights_changed": False,
    })

    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    return {
        "status": "nli_mixed_dataset_built_and_validated",
        "dataset_mode": MIXED_DATASET_MODE,
        "parent_artifact_id": CANONICAL_ARTIFACT_ID,
        "parent_artifact_sha256": CANONICAL_ARTIFACT_SHA256,
        "parent_manifest_sha256": CANONICAL_MANIFEST_SHA256,
        "manifest_sha256": sha256_file(manifest_path),
        "split_examples": manifest["split_examples"],
        "split_source_groups": manifest["split_source_groups"],
        "additional_source_id": NLI_SOURCE_ID,
        "additional_source_examples": 1,
        "additional_source_split": "train",
        "additional_source_text_characters": 125,
        "nli_source_provenance_verified": True,
        "tanach_provenance_verified": True,
        "validation_split_unchanged": (
            sha256_file(output_dir / "validation.jsonl") == CANONICAL_FILES["validation.jsonl"]
        ),
        "public_test_raw_sha256_verified": True,
        "public_test_content_parsed": False,
        "public_test_unchanged": True,
        "private_blind_accessed": False,
        "blind_quality_gate_passed": False,
        "training_started": False,
        "model_weights_changed": False,
        "execution_eligible_now": False,
        "dataset_file_sha256": manifest["dataset_file_sha256"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canonical-dir", type=Path, required=True)
    parser.add_argument("--source-approval", type=Path, required=True)
    parser.add_argument("--project-authorization", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    report = build_dataset(
        args.canonical_dir,
        args.source_approval,
        args.project_authorization,
        args.output_dir,
    )
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
