#!/usr/bin/env python3
"""Independently audit a public Train/Validation-only Stage C artifact."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import html
import json
import unicodedata
from pathlib import Path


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
    return " ".join("".join(chars).split())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--holdout-manifest", type=Path, required=True)
    parser.add_argument("--pending-quarantine-manifest", type=Path, required=True)
    args = parser.parse_args()

    output = args.output_dir
    expected_files = {
        "train.jsonl.gz",
        "validation.jsonl.gz",
        "public-splits-manifest.json",
    }
    actual_files = {path.name for path in output.iterdir()}
    if actual_files != expected_files:
        raise ValueError(f"Unexpected public-only output files: {sorted(actual_files)}")

    manifest = json.loads((output / "public-splits-manifest.json").read_text(encoding="utf-8"))
    holdout = json.loads(args.holdout_manifest.read_text(encoding="utf-8"))
    pending_doc = json.loads(args.pending_quarantine_manifest.read_text(encoding="utf-8"))
    if pending_doc.get("schema_version") != "pending-source-quarantine-v1" or pending_doc.get("status") != "pending_only_not_permissioned":
        raise ValueError("Pending quarantine manifest is not a pending-only quarantine record.")
    if pending_doc.get("policy", {}).get("blind_evaluation_permission") is not False or pending_doc.get("policy", {}).get("metric_eligible") is not False:
        raise ValueError("Pending quarantine source has an invalid permission scope.")
    pending_sources = pending_doc.get("sources", [])
    if len(pending_sources) != 2:
        raise ValueError("Expected two pending source records.")
    if manifest.get("schema_version") != "stagec-public-train-validation-only-v1":
        raise ValueError("Unexpected public split manifest schema.")
    if manifest.get("mode") != "public_splits_only":
        raise ValueError("Output manifest is not public_splits_only.")

    forbidden = manifest.get("forbidden_outputs") or {}
    required_false = (
        "test_split_written", "blind_questions_created", "answer_key_created",
        "answer_key_opened", "blind_packet_created", "reviewer_bundle_created",
        "reserved_holdout_text_written", "inference_run", "scoring_run",
        "training_started", "trainer_or_optimizer_created", "adapter_created",
        "checkpoint_written", "model_weights_changed",
    )
    if any(forbidden.get(key) is not False for key in required_false):
        raise ValueError(f"Forbidden output or action flag is not false: {forbidden}")

    protected_rows = holdout.get("sources", []) + holdout.get("out_of_scope_sources", [])
    if len(protected_rows) != 20:
        raise ValueError(f"Expected exactly 20 independently metric-eligible protected sources, found {len(protected_rows)}.")
    source_hashes = {row["source_text_sha256"] for row in protected_rows}
    pending_hashes = {row["source_text_sha256"] for row in pending_sources}
    pending_grams = {gram for row in pending_sources for gram in row["normalized_24gram_sha256s"]}
    source_grams = {
        gram
        for row in protected_rows
        for gram in row["normalized_24gram_sha256s"]
    }
    excerpt_hashes = {
        row["normalized_text_sha256"]
        for row in holdout.get("legacy_public_excerpt_reservations", [])
    }
    if len(excerpt_hashes) != 8:
        raise ValueError("Expected exactly eight legacy public excerpt reservations.")

    split_hashes: dict[str, set[str]] = {}
    split_raw_hashes: dict[str, set[str]] = {}
    split_ids: dict[str, set[str]] = {}
    counts: dict[str, int] = {}
    output_details: dict[str, dict[str, str | int]] = {}

    for split in ("train", "validation"):
        path = output / f"{split}.jsonl.gz"
        normalized_hashes: set[str] = set()
        ids: set[str] = set()
        raw_hashes: set[str] = set()
        count = 0
        uncompressed = hashlib.sha256()
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                uncompressed.update(line.encode("utf-8"))
                row = json.loads(line)
                if row.get("split") != split:
                    raise ValueError(f"Incorrect split label in {split}:{line_number}.")
                record_id = str(row.get("record_id", "")).strip()
                if not record_id or record_id in ids:
                    raise ValueError(f"Missing or duplicate record_id in {split}:{line_number}.")
                ids.add(record_id)
                text = row.get("text")
                if not isinstance(text, str) or not text.strip():
                    raise ValueError(f"Empty text in {split}:{line_number}.")
                source_sha = row.get("source_text_sha256")
                if source_sha in source_hashes:
                    raise ValueError(f"Exact protected-source SHA leakage in {split}:{record_id}.")
                if source_sha in pending_hashes:
                    raise ValueError(f"Unchecked pending-source exact SHA leakage in {split}:{record_id}.")
                normalized = normalize(text)
                digest = sha256(normalized)
                if digest in excerpt_hashes:
                    raise ValueError(f"Legacy excerpt leakage in {split}:{record_id}.")
                if len(normalized) >= 24:
                    for index in range(len(normalized) - 23):
                        gram = sha256(normalized[index:index + 24])
                        if gram in source_grams:
                            raise ValueError(f"Protected-source normalized 24-gram leakage in {split}:{record_id}.")
                        if gram in pending_grams:
                            raise ValueError(f"Unchecked pending-source normalized 24-gram leakage in {split}:{record_id}.")
                normalized_hashes.add(digest)
                raw_hashes.add(sha256(text))
                count += 1

        split_hashes[split] = normalized_hashes
        split_raw_hashes[split] = raw_hashes
        split_ids[split] = ids
        counts[split] = count
        output_details[split] = {
            "records": count,
            "uncompressed_jsonl_sha256": uncompressed.hexdigest(),
            "unique_normalized_text_hashes": len(normalized_hashes),
            "unique_record_ids": len(ids),
        }

    normalized_collisions = len(split_hashes["train"] & split_hashes["validation"])
    id_collisions = len(split_ids["train"] & split_ids["validation"])
    raw_collisions = len(split_raw_hashes["train"] & split_raw_hashes["validation"])
    if normalized_collisions or id_collisions or raw_collisions:
        raise ValueError(
            f"Train/Validation collisions: normalized={normalized_collisions}, ids={id_collisions}, raw={raw_collisions}"
        )

    reserved = manifest.get("reserved_holdout") or {}
    pending = manifest.get("pending_source_quarantine") or {}
    removed = pending.get("public_records_removed_by_split") or {}
    if set(removed) != {"train", "validation", "test"}:
        raise ValueError(f"Pending source removal counts are incomplete: {removed}")
    expected = {
        "train": 100931 - int(removed["train"]),
        "validation": 12254 - int(removed["validation"]),
    }
    if counts != expected:
        raise ValueError(f"Public split record counts differ from the reviewed plan: expected {expected}, found {counts}")

    if reserved.get("source_count") != 20 or reserved.get("record_count") != 1157 or reserved.get("component_count") != 41:
        raise ValueError(f"Reserved holdout counts differ from reviewed plan: {reserved}")
    if pending.get("source_count") != 2 or pending.get("source_group_record_count") != 119:
        raise ValueError(f"Pending-source quarantine source/group record counts differ from reviewed plan: {pending}")
    if len(pending.get("source_group_keys", [])) != 6:
        raise ValueError(f"Pending-source quarantine must contain six source groups: {pending}")
    group_counts = pending.get("source_group_record_counts") or {}
    if len(group_counts) != 6 or sum(group_counts.values()) != 119:
        raise ValueError(f"Pending-source quarantine group-record counts differ from reviewed plan: {pending}")
    if pending.get("component_count", 0) < 1 or pending.get("component_record_count", 0) < 119:
        raise ValueError(f"Pending-source quarantine component counts are invalid: {pending}")
    if sum(removed.values()) != pending.get("component_record_count"):
        raise ValueError(f"Pending-source quarantine removal counts do not equal removed components: {pending}")
    if pending.get("metric_eligible") is not False or pending.get("private_blind_permission") is not False:
        raise ValueError("Pending records were incorrectly marked Blind-authorized or metric-eligible.")

    if manifest.get("train_validation_normalized_content_collisions") != 0:
        raise ValueError("Manifest normalized leakage count is not zero.")
    if manifest.get("train_validation_record_id_collisions") != 0:
        raise ValueError("Manifest record-ID leakage count is not zero.")
    if manifest.get("source_texts_in_manifest") is not False:
        raise ValueError("Output manifest must not contain protected source text.")

    result = {
        "status": "public_splits_only_passed",
        "files": sorted(actual_files),
        "train": output_details["train"],
        "validation": output_details["validation"],
        "reserved_sources": reserved["source_count"],
        "reserved_records": reserved["record_count"],
        "reserved_components": reserved["component_count"],
        "legacy_excerpts_reserved": len(excerpt_hashes),
        "pending_quarantine_sources": pending["source_count"],
        "pending_quarantine_records": pending["record_count"],
        "pending_quarantine_components": pending["component_count"],
        "pending_quarantine_source_text_or_quote_leakage": 0,
        "train_validation_normalized_collisions": normalized_collisions,
        "train_validation_record_id_collisions": id_collisions,
        "protected_source_exact_or_24gram_leakage": 0,
        "legacy_excerpt_leakage": 0,
        "test_written": False,
        "blind_questions_created": False,
        "answer_key_created": False,
        "blind_packet_created": False,
        "training_started": False,
        "model_weights_changed": False,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
