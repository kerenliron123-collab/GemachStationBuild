#!/usr/bin/env python3
"""Independent hash/count-only validator for the Stage C Train/Validation-only artifact."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import html
import json
import unicodedata
from pathlib import Path
from typing import Any


EXPECTED_FILES = {
    "train.jsonl.gz",
    "validation.jsonl.gz",
    "reserved_component_audit.json",
    "manifest.json",
}
EXPECTED_SOURCE_SHA256 = "2dbb392e25fe39fc50c4afd64106f318eabbaf83fe0325529c0d184b964f1a45"


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def normalize_for_split(text: str) -> str:
    value = html.unescape(unicodedata.normalize("NFKC", str(text))).lower()
    chars: list[str] = []
    for char in value:
        category = unicodedata.category(char)
        if category.startswith("M"):
            continue
        if category.startswith("P") or category.startswith("S"):
            chars.append(" ")
        else:
            chars.append(char)
    normalized = " ".join("".join(chars).split())
    if not normalized:
        raise ValueError("Encountered text that is empty after normalized split cleaning.")
    return normalized


def hash_24grams(normalized: str) -> set[str]:
    if len(normalized) < 24:
        return set()
    return {
        hashlib.sha256(normalized[i:i + 24].encode("utf-8")).hexdigest()
        for i in range(len(normalized) - 23)
    }


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} must contain a JSON object.")
    return value


def verify(artifact_dir: Path, holdout_manifest_path: Path, expected_source_sha256: str) -> dict[str, Any]:
    actual_files = {p.name for p in artifact_dir.iterdir() if p.is_file()}
    if actual_files != EXPECTED_FILES:
        raise ValueError(f"Artifact file set mismatch: {sorted(actual_files)}")
    forbidden_dirs = {
        "test", "test.jsonl", "test.jsonl.gz", "blind_test_questions",
        "blind_test_answer_key", "blind_questions", "answer_key", "packet",
    }
    unexpected_dirs = {p.name for p in artifact_dir.iterdir() if p.is_dir()} & forbidden_dirs
    if unexpected_dirs:
        raise ValueError(f"Forbidden output directories exist: {sorted(unexpected_dirs)}")

    manifest = load_json(artifact_dir / "manifest.json")
    audit = load_json(artifact_dir / "reserved_component_audit.json")
    holdout = load_json(holdout_manifest_path)

    if manifest.get("output_scope") != "train_validation_only":
        raise ValueError("Output manifest does not declare train_validation_only scope.")
    if manifest.get("manifest_id") != holdout.get("manifest_id"):
        raise ValueError("Artifact and regenerated holdout manifest IDs differ.")
    if manifest.get("source_input_sha256") != expected_source_sha256:
        raise ValueError("Artifact source-input SHA-256 does not match the pinned licensed corpus.")
    if expected_source_sha256 != EXPECTED_SOURCE_SHA256:
        raise ValueError("The validator was not given the pinned licensed source SHA-256.")
    if manifest.get("test_partition_reserved") is not True or manifest.get("test_partition_emitted") is not False:
        raise ValueError("Test partition must be reserved and not emitted.")
    for key in (
        "blind_questions_created", "answer_key_created", "answer_key_opened",
        "answer_key_downloaded", "packet_created", "inference_run", "scoring_run",
        "training_started", "model_weights_changed", "runtime_retrieval_allowed",
        "model_rewrite_allowed", "sft_eligible", "lora_eligible",
        "source_texts_in_manifest", "reserved_texts_emitted",
    ):
        if manifest.get(key) is not False:
            raise ValueError(f"Unsafe output flag is not false: {key}")

    sources = holdout.get("sources")
    out_of_scope = holdout.get("out_of_scope_sources")
    excerpts = holdout.get("legacy_public_excerpt_reservations")
    if not isinstance(sources, list) or len(sources) != 13:
        raise ValueError("Expected 13 in-scope reserved sources.")
    if not isinstance(out_of_scope, list) or len(out_of_scope) != 7:
        raise ValueError("Expected 7 out-of-scope Rambam reservations.")
    if not isinstance(excerpts, list) or len(excerpts) != 15:
        raise ValueError("Expected 15 public excerpt reservations.")
    all_sources = sources + out_of_scope
    reserved_source_hashes = {str(row["source_text_sha256"]) for row in all_sources}
    reserved_source_grams = {
        str(digest)
        for row in all_sources
        for digest in row.get("normalized_24gram_sha256s", [])
    }
    reserved_excerpt_hashes = {
        str(row["normalized_text_sha256"]) for row in excerpts
    }
    if len(reserved_source_hashes) != 20 or len(reserved_excerpt_hashes) != 15:
        raise ValueError("Reserved source or excerpt hashes are missing or duplicated.")

    if audit.get("schema_version") != "stagec-reserved-component-audit-v1":
        raise ValueError("Reserved-component audit schema is invalid.")
    if audit.get("manifest_id") != holdout.get("manifest_id"):
        raise ValueError("Reserved-component audit manifest ID mismatch.")
    if len(audit.get("reserved_source_ids", [])) != 20:
        raise ValueError("Reserved-component audit does not include all 20 protected sources.")
    if len(audit.get("stagec_reserved_source_ids", [])) != 13:
        raise ValueError("Reserved-component audit does not include all 13 Stage C sources.")
    if len(audit.get("out_of_scope_rambam_source_ids", [])) != 7:
        raise ValueError("Reserved-component audit does not include all 7 out-of-scope sources.")
    if len(audit.get("reserved_public_excerpt_question_ids", [])) != 15:
        raise ValueError("Reserved-component audit does not include all 15 public excerpt IDs.")
    if audit.get("source_texts_in_audit") is not False or audit.get("excerpt_texts_in_audit") is not False:
        raise ValueError("Reserved-component audit must contain hashes/IDs only, not source/excerpt text.")
    if audit.get("answer_key_opened") is not False or audit.get("answer_key_downloaded") is not False:
        raise ValueError("Reserved-component audit must explicitly confirm no answer-key access.")
    if set(audit.get("source_text_hashes", [])) != reserved_source_hashes:
        raise ValueError("Reserved-component audit source hashes do not match the approved 20-source manifest.")
    if set(audit.get("normalized_excerpt_hashes", [])) != reserved_excerpt_hashes:
        raise ValueError("Reserved-component audit excerpt hashes do not match all 15 exclusions.")

    reserved_component_ids = set(audit.get("reserved_component_ids", []))
    if len(reserved_component_ids) != audit.get("reserved_component_count"):
        raise ValueError("Reserved component IDs do not match their declared count.")

    output_file_manifest = manifest.get("output_files")
    if not isinstance(output_file_manifest, dict):
        raise ValueError("Output file integrity manifest is missing.")
    for filename in ("train.jsonl.gz", "validation.jsonl.gz", "reserved_component_audit.json"):
        file_path = artifact_dir / filename
        meta = output_file_manifest.get(filename)
        if not isinstance(meta, dict):
            raise ValueError(f"Output hash metadata missing for {filename}.")
        payload = file_path.read_bytes()
        if meta.get("sha256") != sha256_bytes(payload) or meta.get("bytes") != len(payload):
            raise ValueError(f"Output file hash/size mismatch: {filename}")

    records_by_split: dict[str, int] = {}
    components_by_split: dict[str, set[str]] = {}
    normalized_hashes_by_split: dict[str, set[str]] = {}
    record_ids: set[str] = set()
    source_hash_leakage = 0
    reserved_component_leakage = 0
    reserved_excerpt_leakage = 0
    reserved_24gram_leakage = 0
    missing_provenance_rows = 0

    for split in ("train", "validation"):
        file_path = artifact_dir / f"{split}.jsonl.gz"
        try:
            with gzip.open(file_path, "rt", encoding="utf-8") as handle:
                rows = (json.loads(line) for line in handle if line.strip())
                count = 0
                components: set[str] = set()
                normalized_hashes: set[str] = set()
                for row in rows:
                    count += 1
                    if not isinstance(row, dict):
                        raise ValueError(f"{split} contains a non-object row.")
                    text_value = row.get("text")
                    record_id = str(row.get("record_id", ""))
                    component_id = str(row.get("split_component_id", ""))
                    source_hash = str(row.get("source_text_sha256", ""))
                    text_hash = str(row.get("text_sha256", ""))
                    if not isinstance(text_value, str) or not text_value:
                        raise ValueError(f"{split} contains an empty/missing text field.")
                    if not record_id or record_id in record_ids:
                        raise ValueError(f"Duplicate or missing record_id in {split}.")
                    if not component_id or not source_hash or len(source_hash) != 64:
                        raise ValueError(f"Missing source-component provenance in {split}.")
                    if len(text_hash) != 64 or text_hash != hashlib.sha256(text_value.encode("utf-8")).hexdigest():
                        raise ValueError(f"Exact text hash mismatch for a {split} record.")
                    if row.get("split") != split:
                        raise ValueError(f"A {split} record declares split={row.get('split')!r}.")
                    if not row.get("reference") or not row.get("license") or not row.get("version_title"):
                        missing_provenance_rows += 1
                    record_ids.add(record_id)
                    components.add(component_id)
                    normalized = normalize_for_split(text_value)
                    normalized_digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
                    normalized_hashes.add(normalized_digest)
                    if source_hash in reserved_source_hashes:
                        source_hash_leakage += 1
                    if component_id in reserved_component_ids:
                        reserved_component_leakage += 1
                    if normalized_digest in reserved_excerpt_hashes:
                        reserved_excerpt_leakage += 1
                    if reserved_24gram_hashes := (hash_24grams(normalized) & reserved_source_grams):
                        reserved_24gram_leakage += len(reserved_24gram_hashes)
            records_by_split[split] = count
            components_by_split[split] = components
            normalized_hashes_by_split[split] = normalized_hashes
        except (OSError, EOFError, json.JSONDecodeError) as exc:
            raise ValueError(f"Unable to read/validate {split}.jsonl.gz: {exc}") from exc

    if records_by_split["train"] != manifest.get("train_records"):
        raise ValueError("Train record count differs from the output manifest.")
    if records_by_split["validation"] != manifest.get("validation_records"):
        raise ValueError("Validation record count differs from the output manifest.")
    if records_by_split["train"] != output_file_manifest["train.jsonl.gz"].get("records"):
        raise ValueError("Train record count differs from the file manifest.")
    if records_by_split["validation"] != output_file_manifest["validation.jsonl.gz"].get("records"):
        raise ValueError("Validation record count differs from the file manifest.")
    if components_by_split["train"] & components_by_split["validation"]:
        raise ValueError("A connected source component was split between Train and Validation.")
    normalized_collisions = len(normalized_hashes_by_split["train"] & normalized_hashes_by_split["validation"])
    if normalized_collisions:
        raise ValueError("Normalized full-text content collisions remain between Train and Validation.")
    if source_hash_leakage or reserved_component_leakage or reserved_excerpt_leakage or reserved_24gram_leakage:
        raise ValueError(
            "Reserved-content leakage detected: "
            f"source_hash={source_hash_leakage}, component={reserved_component_leakage}, "
            f"excerpt={reserved_excerpt_leakage}, 24gram={reserved_24gram_leakage}"
        )
    if missing_provenance_rows:
        raise ValueError(f"{missing_provenance_rows} rows are missing reference/license/edition provenance.")
    if manifest.get("private_source_hash_leakage_counts") != {"train": 0, "validation": 0, "test": 0}:
        raise ValueError("Builder-reported private source hash leakage counts are not all zero.")
    if manifest.get("private_source_component_leakage_counts") != {"train": 0, "validation": 0, "test": 0}:
        raise ValueError("Builder-reported private source component leakage counts are not all zero.")
    if manifest.get("reserved_excerpt_hash_leakage_counts") != {"train": 0, "validation": 0, "test": 0}:
        raise ValueError("Builder-reported excerpt leakage counts are not all zero.")
    if manifest.get("split_text_leakage_counts") != {
        "train_validation": 0, "train_test": 0, "validation_test": 0,
    }:
        raise ValueError("Builder-reported normalized split collision counts are not all zero.")
    if manifest.get("private_source_count") != 20 or manifest.get("stagec_private_source_count") != 13:
        raise ValueError("Train/Validation manifest private source counts are incorrect.")
    if manifest.get("out_of_scope_rambam_private_source_count") != 7:
        raise ValueError("Train/Validation manifest must retain seven out-of-scope Rambam reservations.")
    if manifest.get("reserved_public_excerpt_question_count") != 15:
        raise ValueError("Train/Validation manifest must retain all 15 public excerpt reservations.")
    if audit.get("reserved_component_count") != manifest.get("reserved_holdout_components_withheld"):
        raise ValueError("Reserved component count differs between audit and manifest.")

    return {
        "status": "independently_verified",
        "output_scope": "train_validation_only",
        "source_input_sha256": manifest["source_input_sha256"],
        "record_counts": records_by_split,
        "component_counts": {split: len(values) for split, values in components_by_split.items()},
        "normalized_train_validation_collisions": normalized_collisions,
        "private_sources_reserved": 20,
        "stagec_private_sources_reserved": 13,
        "out_of_scope_rambam_sources_reserved": 7,
        "public_excerpt_ids_reserved": 15,
        "reserved_component_count": len(reserved_component_ids),
        "reserved_holdout_records_withheld": manifest.get("reserved_holdout_records_withheld"),
        "reserved_test_records_not_emitted": manifest.get("test_records_withheld"),
        "reserved_content_leakage": {
            "raw_source_hash": source_hash_leakage,
            "source_component": reserved_component_leakage,
            "public_excerpt_full_text_hash": reserved_excerpt_leakage,
            "source_normalized_24gram": reserved_24gram_leakage,
        },
        "source_text_hash_mismatch_counts": manifest.get("source_text_hash_mismatch_counts", {}),
        "artifact_files": sorted(actual_files),
        "blind_questions_created": False,
        "answer_key_created": False,
        "answer_key_opened": False,
        "packet_created": False,
        "inference_run": False,
        "scoring_run": False,
        "training_started": False,
        "model_weights_changed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--holdout-manifest", type=Path, required=True)
    parser.add_argument("--expected-source-sha256", default=EXPECTED_SOURCE_SHA256)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.artifact_dir, args.holdout_manifest, args.expected_source_sha256)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
