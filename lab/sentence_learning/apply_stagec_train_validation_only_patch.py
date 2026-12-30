#!/usr/bin/env python3
"""Enable a strictly Train/Validation-only output mode on the isolated Stage C plan builder."""
from __future__ import annotations

import argparse
from pathlib import Path


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise ValueError(f"{label}: expected exactly one patch anchor, found {count}")
    return source.replace(old, new, 1)


def apply_builder(source: str) -> str:
    if "import gzip\n" not in source:
        source = replace_once(source, "import hashlib\n", "import hashlib\nimport gzip\n", "gzip import")

    source = replace_once(
        source,
        """    plan_only: bool = False,
) -> dict[str, Any]:
    if not plan_only:
        raise ValueError("This WS2 candidate is plan-only. Full build, blind questions, and answer-key creation are disabled.")
""",
        """    plan_only: bool = False,
    train_validation_only: bool = False,
) -> dict[str, Any]:
    if plan_only == train_validation_only:
        raise ValueError("Select exactly one safe output mode: plan-only or train-validation-only.")
""",
        "safe output mode",
    )

    old_output = '''    if out.exists() and any(out.iterdir()):
        raise ValueError("Plan-only output directory became non-empty before writing.")
    out.mkdir(parents=True, exist_ok=True)
    (out / "reserved-holdout-plan.json").write_text(
        json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return plan
'''
    new_output = '''    if out.exists() and any(out.iterdir()):
        raise ValueError("Output directory must be absent or empty; refusing to overwrite existing artifacts.")

    if train_validation_only:
        # This mode writes only the two public development splits. Test and
        # reserved-holdout rows remain in memory for verification, then are dropped.
        out.mkdir(parents=True, exist_ok=True)
        data_hashes: dict[str, dict[str, Any]] = {}
        source_text_hash_mismatch_counts: dict[str, int] = {}
        for split in ("train", "validation"):
            rows_for_split = partitions[split]
            seen_record_ids: set[str] = set()
            encoded_lines: list[bytes] = []
            source_hash_mismatches = 0
            for row in rows_for_split:
                text_value = row.get("text")
                if not isinstance(text_value, str) or not text_value:
                    raise ValueError(f"{split} contains a missing/empty text field.")
                actual_text_hash = hashlib.sha256(text_value.encode("utf-8")).hexdigest()
                source_hash = row.get("source_text_sha256")
                if not isinstance(source_hash, str) or len(source_hash) != 64:
                    raise ValueError(f"{split} source_text_sha256 is missing or malformed for {row.get('record_id')}.")
                if source_hash != actual_text_hash:
                    source_hash_mismatches += 1
                # The output content hash is calculated from the exact serialized text.
                # source_text_sha256 is retained separately as source provenance and
                # is not assumed to be the same hash for every source adapter.
                row["text_sha256"] = actual_text_hash
                record_id = str(row.get("record_id", ""))
                if not record_id or record_id in seen_record_ids:
                    raise ValueError(f"{split} contains a missing or duplicate record_id.")
                seen_record_ids.add(record_id)
                if row.get("split") != split:
                    raise ValueError(f"{split} contains a row assigned to {row.get('split')!r}.")
                encoded_lines.append((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\\n").encode("utf-8"))
            payload = b"".join(encoded_lines)
            compressed = gzip.compress(payload, mtime=0)
            target = out / f"{split}.jsonl.gz"
            target.write_bytes(compressed)
            data_hashes[split] = {
                "sha256": hashlib.sha256(compressed).hexdigest(),
                "bytes": len(compressed),
                "records": len(rows_for_split),
            }
            source_text_hash_mismatch_counts[split] = source_hash_mismatches

        reserved_component_ids = sorted(sha256(components[root])[:20] for root in reserved_components)
        reserved_audit = {
            "schema_version": "stagec-reserved-component-audit-v1",
            "manifest_id": holdout["manifest_id"],
            "reserved_source_ids": holdout["source_ids"],
            "stagec_reserved_source_ids": holdout["stagec_source_ids"],
            "out_of_scope_rambam_source_ids": holdout["out_of_scope_source_ids"],
            "reserved_public_excerpt_question_ids": sorted(holdout["excerpt_hashes"].values()),
            "reserved_component_ids": reserved_component_ids,
            "reserved_component_count": len(reserved_component_ids),
            "reserved_record_count": len(partitions["reserved_holdout"]),
            "reserved_source_component_count": len({components[key] for key in reserved_source_group_keys}),
            "reserved_excerpt_component_count": len({components[key] for key in reserved_excerpt_group_keys}),
            "source_text_hashes": sorted(holdout["sources_by_hash"]),
            "normalized_excerpt_hashes": sorted(holdout["excerpt_hashes"]),
            "source_texts_in_audit": False,
            "excerpt_texts_in_audit": False,
            "answer_key_opened": False,
            "answer_key_downloaded": False,
        }
        audit_bytes = (json.dumps(reserved_audit, ensure_ascii=False, sort_keys=True, indent=2) + "\\n").encode("utf-8")
        (out / "reserved_component_audit.json").write_bytes(audit_bytes)

        # A hash-only split map lets the separately built Rambam corpus align
        # normalized duplicate segments to the same global Train/Validation
        # split without exposing text, Blind prompts, or answer material.
        cross_split_hashes = {
            split: sorted({
                hashlib.sha256(normalized_content_for_split(row["text"]).encode("utf-8")).hexdigest()
                for row in partitions[split]
            })
            for split in ("train", "validation", "test", "reserved_holdout")
        }
        cross_split_manifest = {
            "schema_version": "cross-corpus-normalized-split-hashes-v1",
            "manifest_id": holdout["manifest_id"],
            "normalization_algorithm": "NFKC; HTML entity decode; lowercase; remove Unicode Mark; punctuation/symbols to spaces; collapse whitespace; SHA-256",
            "hash_kind": "SHA-256 of complete normalized source segment; no source or question text included",
            "split_hash_counts": {split: len(values) for split, values in cross_split_hashes.items()},
            "split_hashes": cross_split_hashes,
            "source_texts_included": False,
            "blind_questions_included": False,
            "answer_key_included": False,
            "answer_key_opened": False,
            "training_started": False,
            "model_weights_changed": False,
        }
        cross_split_bytes = gzip.compress(
            (json.dumps(cross_split_manifest, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\\n").encode("utf-8"),
            mtime=0,
        )
        cross_split_path = out / "cross_corpus_split_hashes.json.gz"
        cross_split_path.write_bytes(cross_split_bytes)

        train_validation_manifest = {
            "schema_version": "stagec-train-validation-only-v1",
            "manifest_id": holdout["manifest_id"],
            "source_input_sha256": hashlib.sha256(input_jsonl.read_bytes()).hexdigest(),
            "source_input_file": input_jsonl.name,
            "output_scope": "train_validation_only",
            "split_record_counts": plan["split_record_counts"],
            "split_source_group_component_counts": plan["split_source_group_component_counts"],
            "train_records": len(partitions["train"]),
            "validation_records": len(partitions["validation"]),
            "test_partition_reserved": True,
            "test_partition_emitted": False,
            "test_records_withheld": len(partitions["test"]),
            "reserved_holdout_records_withheld": len(partitions["reserved_holdout"]),
            "reserved_holdout_components_withheld": len(reserved_components),
            "private_source_count": len(holdout["source_ids"]),
            "stagec_private_source_count": len(holdout["stagec_source_ids"]),
            "out_of_scope_rambam_private_source_count": len(holdout["out_of_scope_source_ids"]),
            "reserved_public_excerpt_question_count": len(holdout["excerpt_hashes"]),
            "matched_legacy_public_excerpt_question_ids": sorted(holdout["excerpt_hashes"].values()),
            "split_text_leakage_counts": plan["public_split_normalized_content_leakage"],
            "source_text_hash_mismatch_counts": source_text_hash_mismatch_counts,
            "private_source_hash_leakage_counts": plan["public_split_reserved_source_hash_leakage"],
            "private_source_component_leakage_counts": plan["public_split_reserved_source_component_leakage"],
            "reserved_excerpt_hash_leakage_counts": plan["public_split_legacy_excerpt_hash_leakage"],
            "output_files": {
                "train.jsonl.gz": data_hashes["train"],
                "validation.jsonl.gz": data_hashes["validation"],
                "reserved_component_audit.json": {
                    "sha256": hashlib.sha256(audit_bytes).hexdigest(),
                    "bytes": len(audit_bytes),
                },
                "cross_corpus_split_hashes.json.gz": {
                    "sha256": hashlib.sha256(cross_split_bytes).hexdigest(),
                    "bytes": len(cross_split_bytes),
                    "split_hash_counts": cross_split_manifest["split_hash_counts"],
                },
            },
            "cross_corpus_split_hash_manifest": {
                "file": "cross_corpus_split_hashes.json.gz",
                "hash_counts": cross_split_manifest["split_hash_counts"],
                "contains_text": False,
            },
            "blind_questions_created": False,
            "answer_key_created": False,
            "answer_key_opened": False,
            "answer_key_downloaded": False,
            "packet_created": False,
            "inference_run": False,
            "scoring_run": False,
            "training_started": False,
            "model_weights_changed": False,
            "runtime_retrieval_allowed": False,
            "model_rewrite_allowed": False,
            "sft_eligible": False,
            "lora_eligible": False,
            "source_texts_in_manifest": False,
            "reserved_texts_emitted": False,
        }
        manifest_bytes = (json.dumps(train_validation_manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\\n").encode("utf-8")
        (out / "manifest.json").write_bytes(manifest_bytes)
        expected_files = {"train.jsonl.gz", "validation.jsonl.gz", "reserved_component_audit.json", "cross_corpus_split_hashes.json.gz", "manifest.json"}
        actual_files = {item.name for item in out.iterdir() if item.is_file()}
        if actual_files != expected_files:
            raise RuntimeError(f"Train/Validation-only output contract failed: {sorted(actual_files)}")
        return train_validation_manifest

    out.mkdir(parents=True, exist_ok=True)
    (out / "reserved-holdout-plan.json").write_text(
        json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return plan
'''
    source = replace_once(source, old_output, new_output, "Train/Validation-only output")

    old_cli = '''    p.add_argument("--reserved-holdout-manifest", type=Path, required=True)
    p.add_argument("--plan-only", action="store_true")
    args = p.parse_args()
    if not args.plan_only:
        p.error("This research candidate only supports --plan-only; full builds and blind artifact creation are disabled.")
    manifest = build(
        args.input,
        args.output,
        args.seed,
        reserved_holdout_manifest=args.reserved_holdout_manifest,
        plan_only=args.plan_only,
    )
'''
    new_cli = '''    p.add_argument("--reserved-holdout-manifest", type=Path, required=True)
    modes = p.add_mutually_exclusive_group(required=True)
    modes.add_argument("--plan-only", action="store_true")
    modes.add_argument("--train-validation-only", action="store_true")
    args = p.parse_args()
    manifest = build(
        args.input,
        args.output,
        args.seed,
        reserved_holdout_manifest=args.reserved_holdout_manifest,
        plan_only=args.plan_only,
        train_validation_only=args.train_validation_only,
    )
'''
    source = replace_once(source, old_cli, new_cli, "safe mode CLI")

    old_summary = '''    print(json.dumps({
        "status": "plan_only",
        "plan_path": str(args.output / "reserved-holdout-plan.json"),
        "split_record_counts": manifest["split_record_counts"],
        "reserved_holdout_source_count": manifest["reserved_holdout_source_count"],
        "reserved_holdout_record_count": manifest["reserved_holdout_record_count"],
        "public_blind_questions_created": False,
        "answer_key_created": False,
        "training_started": False,
    }, ensure_ascii=False, indent=2))
'''
    new_summary = '''    print(json.dumps({
        "status": "train_validation_only" if args.train_validation_only else "plan_only",
        "output_files": sorted(item.name for item in args.output.iterdir()),
        "split_record_counts": manifest["split_record_counts"],
        "reserved_holdout_source_count": manifest.get("reserved_holdout_source_count", manifest.get("private_source_count")),
        "reserved_holdout_record_count": manifest.get("reserved_holdout_record_count", manifest.get("reserved_holdout_records_withheld")),
        "test_partition_emitted": manifest.get("test_partition_emitted", False),
        "blind_questions_created": manifest.get("blind_questions_created", manifest.get("public_blind_questions_created", False)),
        "public_blind_questions_created": manifest.get("public_blind_questions_created", manifest.get("blind_questions_created", False)),
        "answer_key_created": manifest.get("answer_key_created", False),
        "training_started": manifest.get("training_started", False),
    }, ensure_ascii=False, indent=2))
'''
    source = replace_once(source, old_summary, new_summary, "safe output summary")
    return source


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--builder", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    patched = apply_builder(args.builder.read_text(encoding="utf-8"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(patched, encoding="utf-8")
    print("STAGEC_TRAIN_VALIDATION_ONLY_PATCH_APPLIED")
    print(f"builder_lines={len(patched.splitlines())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
