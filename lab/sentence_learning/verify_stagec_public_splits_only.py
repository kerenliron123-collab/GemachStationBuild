#!/usr/bin/env python3
"""Independent hash/count-only audit of the public Stage C Train/Validation artifact."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import html
import json
import unicodedata
from pathlib import Path
from typing import Any


EXPECTED_SOURCE_SHA256 = "2dbb392e25fe39fc50c4afd64106f318eabbaf83fe0325529c0d184b964f1a45"
EXPECTED_FILES = {"train.jsonl.gz", "validation.jsonl.gz", "public-splits-manifest.json"}


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normalize(value: str) -> str:
    value = html.unescape(unicodedata.normalize("NFKC", value)).lower()
    chars: list[str] = []
    for char in value:
        category = unicodedata.category(char)
        if category.startswith("M"):
            continue
        if category.startswith("P") or category.startswith("S"):
            chars.append(" ")
        else:
            chars.append(char)
    result = " ".join("".join(chars).split())
    if not result:
        raise ValueError("A public split row normalized to empty text.")
    return result


def verify(output: Path, holdout_path: Path, pending_path: Path) -> dict[str, Any]:
    actual_files = {p.name for p in output.iterdir() if p.is_file()}
    if actual_files != EXPECTED_FILES:
        raise ValueError(f"Unexpected public-only output files: {sorted(actual_files)}")
    if any(p.is_dir() for p in output.iterdir()):
        raise ValueError("Unexpected directory exists inside the public split artifact.")

    manifest = json.loads((output / "public-splits-manifest.json").read_text(encoding="utf-8"))
    holdout = json.loads(holdout_path.read_text(encoding="utf-8"))
    pending_doc = json.loads(pending_path.read_text(encoding="utf-8"))

    if manifest.get("schema_version") != "stagec-public-train-validation-only-v1" or manifest.get("mode") != "public_splits_only":
        raise ValueError("Public split manifest schema/mode is incorrect.")
    if manifest.get("source_input_sha256") != EXPECTED_SOURCE_SHA256:
        raise ValueError("Public split manifest is not linked to the pinned licensed source input.")
    if manifest.get("source_texts_in_manifest") is not False:
        raise ValueError("Public split manifest must not contain source text.")
    if manifest.get("only_data_files") != ["train.jsonl.gz", "validation.jsonl.gz"]:
        raise ValueError("Manifest does not declare exactly the two public data files.")

    forbidden = manifest.get("forbidden_outputs") or {}
    required_false = (
        "test_split_written", "blind_questions_created", "answer_key_created",
        "answer_key_opened", "blind_packet_created", "reviewer_bundle_created",
        "reserved_holdout_text_written", "inference_run", "scoring_run",
        "training_started", "trainer_or_optimizer_created", "adapter_created",
        "checkpoint_written", "model_weights_changed",
    )
    if any(forbidden.get(key) is not False for key in required_false):
        raise ValueError(f"Forbidden output/action flag is not false: {forbidden}")

    protected_rows = holdout.get("sources", []) + holdout.get("out_of_scope_sources", [])
    if len(protected_rows) != 20 or len(holdout.get("sources", [])) != 13 or len(holdout.get("out_of_scope_sources", [])) != 7:
        raise ValueError("The current holdout manifest must contain 13 Stage C + 7 out-of-scope protected sources.")
    excerpts = holdout.get("legacy_public_excerpt_reservations", [])
    if len(excerpts) != 15:
        raise ValueError(f"Expected 15 public excerpt reservations, found {len(excerpts)}.")

    pending_sources = pending_doc.get("sources", [])
    if (
        pending_doc.get("schema_version") != "pending-source-quarantine-v2"
        or pending_doc.get("status") != "pending_only_not_permissioned"
        or len(pending_sources) != 2
        or pending_doc.get("source_count") != 2
        or pending_doc.get("source_records_found_by_exact_sha256_in_input_jsonl") != 0
    ):
        raise ValueError("Pending-source quarantine manifest must describe two builder-embedded, non-permissioned pages absent from the raw input.")
    pending_policy = pending_doc.get("policy") or {}
    for key in (
        "source_text_in_manifest", "blind_evaluation_permission",
        "metric_eligible", "train_or_validation_allowed",
        "runtime_retrieval_allowed", "sft_allowed", "lora_allowed",
        "model_weights_update_allowed",
    ):
        if pending_policy.get(key) is not False:
            raise ValueError(f"Pending-source policy incorrectly enables {key}.")
    if pending_policy.get("related_groups_are_withheld_whole") is not True:
        raise ValueError("Pending-source policy must quarantine complete related groups.")
    if pending_policy.get("prior_24gram_matches_recomputed_in_this_run") is not True:
        raise ValueError("Pending-source related-group 24-gram matches were not recomputed.")
    expected_pending_refs = {
        "Shulchan Arukh, Choshen Mishpat 312:14",
        "Shulchan Arukh, Choshen Mishpat 34:34",
    }
    if {row.get("reference") for row in pending_sources} != expected_pending_refs:
        raise ValueError("Pending-source quarantine does not match the two unchecked Choshen Mishpat pages.")
    pending_source_hashes = set()
    pending_source_grams = set()
    expected_variants = {
        "Shulchan Arukh, Choshen Mishpat 312:14": {},
        "Shulchan Arukh, Choshen Mishpat 34:34": {
            "Gemara|Kiddushin|78": 5,
            "Gemara|Sanhedrin|48": 17,
        },
    }
    for row in pending_sources:
        source_hash = str(row.get("source_text_sha256", "")).lower()
        if len(source_hash) != 64 or any(ch not in "0123456789abcdef" for ch in source_hash):
            raise ValueError("Pending-source quarantine contains an invalid exact source hash.")
        if source_hash in pending_source_hashes:
            raise ValueError("Pending-source quarantine has duplicate exact source hashes.")
        pending_source_hashes.add(source_hash)
        grams = row.get("normalized_24gram_sha256s")
        if not isinstance(grams, list) or not grams:
            raise ValueError("Pending-source quarantine is missing normalized 24-gram hashes.")
        for gram in grams:
            if not isinstance(gram, str) or len(gram) != 64:
                raise ValueError("Pending-source quarantine has a malformed normalized 24-gram hash.")
            pending_source_grams.add(gram)
        if (
            row.get("source_record_present_in_pinned_builder") is not True
            or row.get("source_record_present_in_pinned_input_jsonl") is not False
            or row.get("source_text_present_in_manifest") is not False
            or row.get("source_page_status") != "unchecked"
            or row.get("canonical_ref_verified") is not False
            or row.get("permission_status") != "pending"
            or row.get("private_blind_permission") is not False
            or row.get("metric_eligible") is not False
            or row.get("sft_eligible") is not False
            or row.get("lora_eligible") is not False
        ):
            raise ValueError("Pending source lost its unchecked/no-permission status.")
        variants = {
            item.get("source_group_key"): item.get("matched_24gram_count")
            for item in row.get("expected_variant_groups", [])
        }
        if variants != expected_variants[row["reference"]]:
            raise ValueError("Pending-source related-group match set differs from the current audit.")
    related_groups = {
        item.get("source_group_key"): item
        for item in pending_doc.get("related_source_groups", [])
    }
    if set(related_groups) != {"Gemara|Kiddushin|78", "Gemara|Sanhedrin|48"}:
        raise ValueError("Pending-source quarantine must include both previously identified related source groups.")
    if (
        related_groups["Gemara|Kiddushin|78"].get("prior_and_current_24gram_match_count") != 5
        or related_groups["Gemara|Sanhedrin|48"].get("prior_and_current_24gram_match_count") != 17
        or related_groups["Gemara|Kiddushin|78"].get("pinned_input_record_count") != 21
        or related_groups["Gemara|Sanhedrin|48"].get("pinned_input_record_count") != 19
    ):
        raise ValueError("Pending-source related-group counts changed from the validated pinned input.")

    reserved_source_hashes = {str(row["source_text_sha256"]) for row in protected_rows}
    reserved_source_grams = {
        str(gram)
        for row in protected_rows
        for gram in row.get("normalized_24gram_sha256s", [])
    }
    pending_source_hashes = {str(row["source_text_sha256"]) for row in pending_sources}
    pending_source_grams = {
        str(gram)
        for row in pending_sources
        for gram in row.get("normalized_24gram_sha256s", [])
    }
    excerpt_hashes = {str(row["normalized_text_sha256"]) for row in excerpts}
    excerpt_ids = {str(row["question_id"]) for row in excerpts}
    if len(reserved_source_hashes) != 20 or len(excerpt_hashes) != 15 or len(excerpt_ids) != 15:
        raise ValueError("The protected source and public-excerpt hash/ID sets are incomplete.")

    reserved = manifest.get("reserved_holdout") or {}
    if (
        reserved.get("source_count") != 20
        or reserved.get("stagec_source_count") != 13
        or reserved.get("out_of_scope_rambam_source_count") != 7
        or reserved.get("record_count") != 1201
        or reserved.get("component_count") != 44
    ):
        raise ValueError(f"Reserved-holdout count mismatch: {reserved}")
    if set(reserved.get("reserved_source_hashes", [])) != reserved_source_hashes:
        raise ValueError("Manifest reserved-source hashes do not match the current 20-source reservation manifest.")
    if set(reserved.get("reserved_public_excerpt_hashes", [])) != excerpt_hashes:
        raise ValueError("Manifest public-excerpt hashes do not match all 15 exclusions.")
    if set(reserved.get("reserved_public_excerpt_question_ids", [])) != excerpt_ids:
        raise ValueError("Manifest public-excerpt question IDs do not match all 15 exclusions.")
    reserved_component_ids = set(reserved.get("reserved_component_ids", []))
    if len(reserved_component_ids) != 44:
        raise ValueError("Manifest must contain 44 distinct hashed reserved component IDs.")

    pending = manifest.get("pending_source_quarantine") or {}
    pending_component_ids = set(pending.get("component_ids", []))
    pending_removed = pending.get("public_records_removed_by_split") or {}
    matched_group_keys = set(pending.get("matched_source_group_keys", []))
    expected_known_group_keys = {"Gemara|Kiddushin|78", "Gemara|Sanhedrin|48"}
    if (
        pending.get("source_count") != 2
        or pending.get("source_records_found_in_pinned_input_jsonl") != 0
        or pending.get("source_records_found_in_pinned_builder") != 2
        or not isinstance(pending.get("record_count"), int)
        or pending.get("record_count") <= 0
        or not isinstance(pending.get("component_count"), int)
        or pending.get("component_count") <= 0
        or len(pending_component_ids) != pending.get("component_count")
        or pending.get("minimum_matched_source_group_key_count") != 4
        or pending.get("matched_source_group_key_count") < pending.get("minimum_matched_source_group_key_count")
        or len(matched_group_keys) != pending.get("matched_source_group_key_count")
        or not expected_known_group_keys.issubset(matched_group_keys)
        or pending.get("related_source_groups") != pending_doc.get("related_source_groups")
        or pending.get("prior_24gram_matches_recomputed_in_this_run") is not True
        or set(pending_removed) != {"train", "validation", "test"}
        or any(not isinstance(value, int) or value < 0 for value in pending_removed.values())
        or sum(pending_removed.values()) > pending.get("record_count")
        or pending.get("metric_eligible") is not False
        or pending.get("private_blind_permission") is not False
        or pending.get("sft_eligible") is not False
        or pending.get("lora_eligible") is not False
    ):
        raise ValueError(f"Pending-source quarantine result mismatch: {pending}")
    actual_related_group_report = {
        item.get("source_group_key"): item.get("prior_and_current_24gram_match_count")
        for item in pending_doc.get("related_source_groups", [])
    }
    if actual_related_group_report != {
        "Gemara|Kiddushin|78": 5,
        "Gemara|Sanhedrin|48": 17,
    }:
        raise ValueError("Pending-source known 24-gram match report differs from its reviewed baseline.")
    pending_page_group_report = {
        row.get("reference"): set(row.get("matched_source_group_keys", []))
        for row in pending.get("source_match_report", [])
    }
    if (
        not {
            "Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|312"
        }.issubset(
            pending_page_group_report.get("Shulchan Arukh, Choshen Mishpat 312:14", set())
        )
        or not {
            "Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|34"
        }.issubset(
            pending_page_group_report.get("Shulchan Arukh, Choshen Mishpat 34:34", set())
        )
        or not expected_known_group_keys.issubset(
            pending_page_group_report.get("Shulchan Arukh, Choshen Mishpat 34:34", set())
        )
    ):
        raise ValueError("Pending-source component linkage report is incomplete or omits additional related groups.")

    if manifest.get("train_validation_normalized_content_collisions") != 0:
        raise ValueError("Manifest normalized Train/Validation collision count is not zero.")
    if manifest.get("train_validation_record_id_collisions") != 0:
        raise ValueError("Manifest Train/Validation record-ID collision count is not zero.")

    split_hashes: dict[str, set[str]] = {}
    split_raw_hashes: dict[str, set[str]] = {}
    split_ids: dict[str, set[str]] = {}
    split_components: dict[str, set[str]] = {}
    counts: dict[str, int] = {}
    details: dict[str, dict[str, str | int]] = {}
    exact_source_leakage = 0
    source_24gram_leakage = 0
    pending_exact_leakage = 0
    pending_24gram_leakage = 0
    excerpt_leakage = 0
    reserved_component_leakage = 0
    pending_component_leakage = 0

    for split in ("train", "validation"):
        file_path = output / f"{split}.jsonl.gz"
        compressed_digest = hashlib.sha256(file_path.read_bytes()).hexdigest()
        normalized_hashes: set[str] = set()
        raw_hashes: set[str] = set()
        ids: set[str] = set()
        components: set[str] = set()
        count = 0
        uncompressed = hashlib.sha256()
        with gzip.open(file_path, "rt", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                uncompressed.update(line.encode("utf-8"))
                row = json.loads(line)
                if not isinstance(row, dict):
                    raise ValueError(f"Non-object row in {split}:{line_number}.")
                if row.get("split") != split:
                    raise ValueError(f"Incorrect split label in {split}:{line_number}.")
                record_id = str(row.get("record_id", "")).strip()
                component_id = str(row.get("split_component_id", "")).strip()
                source_hash = str(row.get("source_text_sha256", "")).lower()
                text = row.get("text")
                if not record_id or record_id in ids:
                    raise ValueError(f"Missing/duplicate record_id in {split}:{line_number}.")
                if not component_id:
                    raise ValueError(f"Missing split_component_id in {split}:{line_number}.")
                if len(source_hash) != 64:
                    raise ValueError(f"Missing/malformed source_text_sha256 in {split}:{line_number}.")
                if not isinstance(text, str) or not text.strip():
                    raise ValueError(f"Empty text in {split}:{line_number}.")
                if not row.get("reference") or not row.get("license") or not row.get("version_title"):
                    raise ValueError(f"Missing reference/license/edition provenance in {split}:{line_number}.")

                normalized = normalize(text)
                digest = sha256(normalized)
                if source_hash in reserved_source_hashes:
                    exact_source_leakage += 1
                if source_hash in pending_source_hashes:
                    pending_exact_leakage += 1
                if digest in excerpt_hashes:
                    excerpt_leakage += 1
                if component_id in reserved_component_ids:
                    reserved_component_leakage += 1
                if component_id in pending_component_ids:
                    pending_component_leakage += 1

                if len(normalized) >= 24:
                    for index in range(len(normalized) - 23):
                        gram = sha256(normalized[index:index + 24])
                        if gram in reserved_source_grams:
                            source_24gram_leakage += 1
                        if gram in pending_source_grams:
                            pending_24gram_leakage += 1

                ids.add(record_id)
                components.add(component_id)
                normalized_hashes.add(digest)
                raw_hashes.add(sha256(text))
                count += 1

        counts[split] = count
        split_hashes[split] = normalized_hashes
        split_raw_hashes[split] = raw_hashes
        split_ids[split] = ids
        split_components[split] = components
        file_meta = manifest.get(split) or {}
        if (
            file_meta.get("records") != count
            or file_meta.get("compressed_gzip_sha256") != compressed_digest
            or file_meta.get("uncompressed_jsonl_sha256") != uncompressed.hexdigest()
        ):
            raise ValueError(f"{split} file digest/record count does not match the public split manifest.")
        details[split] = {
            "records": count,
            "bytes": file_path.stat().st_size,
            "compressed_gzip_sha256": compressed_digest,
            "uncompressed_jsonl_sha256": uncompressed.hexdigest(),
            "unique_normalized_text_hashes": len(normalized_hashes),
            "unique_record_ids": len(ids),
            "unique_split_components": len(components),
        }

    normalized_collisions = len(split_hashes["train"] & split_hashes["validation"])
    raw_collisions = len(split_raw_hashes["train"] & split_raw_hashes["validation"])
    id_collisions = len(split_ids["train"] & split_ids["validation"])
    component_collisions = len(split_components["train"] & split_components["validation"])
    if any((normalized_collisions, raw_collisions, id_collisions, component_collisions)):
        raise ValueError(
            "Train/Validation collision counts are non-zero: "
            f"normalized={normalized_collisions}, raw={raw_collisions}, "
            f"record_ids={id_collisions}, components={component_collisions}"
        )
    if any((exact_source_leakage, source_24gram_leakage, pending_exact_leakage, pending_24gram_leakage, excerpt_leakage, reserved_component_leakage, pending_component_leakage)):
        raise ValueError(
            "Protected content/component leakage detected: "
            f"source_exact={exact_source_leakage}, source_24gram={source_24gram_leakage}, "
            f"pending_exact={pending_exact_leakage}, pending_24gram={pending_24gram_leakage}, "
            f"excerpt={excerpt_leakage}, reserved_components={reserved_component_leakage}, "
            f"pending_components={pending_component_leakage}"
        )

    if counts["train"] <= 0 or counts["validation"] <= 0:
        raise ValueError(f"Train/Validation outputs must both be non-empty: {counts}")
    if counts["train"] != manifest.get("train", {}).get("records") or counts["validation"] != manifest.get("validation", {}).get("records"):
        raise ValueError(f"Train/Validation counts differ from public split manifest: {counts}")

    result = {
        "status": "public_splits_only_independently_verified",
        "source_input_sha256": manifest.get("source_input_sha256"),
        "files": sorted(actual_files),
        "train": details["train"],
        "validation": details["validation"],
        "protected_sources_reserved": 20,
        "stagec_sources_reserved": 13,
        "out_of_scope_rambam_sources_reserved": 7,
        "public_excerpt_ids_reserved": 15,
        "reserved_holdout_records": 1201,
        "reserved_holdout_components": len(reserved_component_ids),
        "pending_source_quarantine_sources": 2,
        "pending_source_quarantine_records": pending.get("record_count"),
        "pending_source_quarantine_components": len(pending_component_ids),
        "leakage_counts": {
            "normalized_train_validation": normalized_collisions,
            "raw_train_validation": raw_collisions,
            "record_id_train_validation": id_collisions,
            "component_train_validation": component_collisions,
            "reserved_source_exact_sha": exact_source_leakage,
            "reserved_source_normalized_24gram": source_24gram_leakage,
            "pending_source_exact_sha": pending_exact_leakage,
            "pending_source_normalized_24gram": pending_24gram_leakage,
            "public_excerpt_full_normalized_hash": excerpt_leakage,
            "reserved_component_ids": reserved_component_leakage,
            "pending_component_ids": pending_component_leakage,
        },
        "test_written": False,
        "blind_questions_created": False,
        "answer_key_created": False,
        "answer_key_opened": False,
        "packet_created": False,
        "inference_run": False,
        "scoring_run": False,
        "training_started": False,
        "model_weights_changed": False,
    }
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--holdout-manifest", type=Path, required=True)
    parser.add_argument("--pending-quarantine-manifest", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.output_dir, args.holdout_manifest, args.pending_quarantine_manifest)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
