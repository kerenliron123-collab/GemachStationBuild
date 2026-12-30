#!/usr/bin/env python3
"""Add a public Train/Validation-only writer to an already isolated Stage C plan builder.

The patched builder permits exactly one mode at a time:
- --plan-only: writes only a hash-only reservation plan.
- --public-splits-only: writes only Train and Validation JSONL.gz plus a safe manifest.

The default full build, public Test, Blind questions, answer keys and packet generation
remain disabled in this research candidate.
"""
from __future__ import annotations

import argparse
from pathlib import Path


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise ValueError(f"{label}: expected exactly one patch anchor, found {count}")
    return source.replace(old, new, 1)


def apply_builder(source: str) -> str:
    source = replace_once(
        source,
        "import hashlib\n",
        "import hashlib\nimport gzip\n",
        "gzip import",
    )

    old_signature = '''    reserved_holdout_manifest: Path | None = None,
    plan_only: bool = False,
) -> dict[str, Any]:
    if not plan_only:
        raise ValueError("This WS2 candidate is plan-only. Full build, blind questions, and answer-key creation are disabled.")
'''
    new_signature = '''    reserved_holdout_manifest: Path | None = None,
    plan_only: bool = False,
    public_splits_only: bool = False,
) -> dict[str, Any]:
    if plan_only == public_splits_only:
        raise ValueError("Select exactly one safe mode: --plan-only or --public-splits-only.")
'''
    source = replace_once(source, old_signature, new_signature, "safe build modes")

    old_output = '''    if out.exists() and any(out.iterdir()):
        raise ValueError("Plan-only output directory became non-empty before writing.")
    out.mkdir(parents=True, exist_ok=True)
    (out / "reserved-holdout-plan.json").write_text(
        json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return plan

    # Provenance-preserving text corpus. The text and source location stay paired.
'''
    new_output = '''    if plan_only:
        if out.exists() and any(out.iterdir()):
            raise ValueError("Plan-only output directory became non-empty before writing.")
        out.mkdir(parents=True, exist_ok=True)
        (out / "reserved-holdout-plan.json").write_text(
            json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return plan

    if public_splits_only:
        if out.exists() and any(out.iterdir()):
            raise ValueError("Public-splits-only output directory must be absent or empty; refusing to overwrite.")
        out.mkdir(parents=True, exist_ok=True)

        def write_public_split(name: str) -> dict[str, Any]:
            path = out / f"{name}.jsonl.gz"
            uncompressed_hash = hashlib.sha256()
            record_count = 0
            with path.open("wb") as raw_file:
                with gzip.GzipFile(
                    fileobj=raw_file,
                    mode="wb",
                    filename="",
                    mtime=0,
                    compresslevel=9,
                ) as gz:
                    for original_row in partitions[name]:
                        row = dict(original_row)
                        row["split"] = name
                        line = (json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\\n").encode("utf-8")
                        gz.write(line)
                        uncompressed_hash.update(line)
                        record_count += 1
            compressed_hash = hashlib.sha256(path.read_bytes()).hexdigest()
            return {
                "file": path.name,
                "records": record_count,
                "uncompressed_jsonl_sha256": uncompressed_hash.hexdigest(),
                "compressed_gzip_sha256": compressed_hash,
                "bytes": path.stat().st_size,
            }

        train_output = write_public_split("train")
        validation_output = write_public_split("validation")

        # Verify the two public outputs contain unique IDs and no protected source text/hash.
        output_id_sets: dict[str, set[str]] = {"train": set(), "validation": set()}
        for name in ("train", "validation"):
            with gzip.open(out / f"{name}.jsonl.gz", "rt", encoding="utf-8") as handle:
                for line_number, line in enumerate(handle, 1):
                    row = json.loads(line)
                    record_id = str(row.get("record_id", "")).strip()
                    if not record_id or record_id in output_id_sets[name]:
                        raise RuntimeError(f"Missing or duplicate record_id in {name} output at line {line_number}.")
                    output_id_sets[name].add(record_id)
                    if row.get("source_text_sha256") in holdout["sources_by_hash"]:
                        raise RuntimeError(f"Protected source exact hash leaked into {name} output.")
                    normalized_hash = sha256(normalized_content_for_split(row["text"]))
                    if normalized_hash in holdout["excerpt_hashes"]:
                        raise RuntimeError(f"Legacy public excerpt leaked into {name} output.")

        if output_id_sets["train"] & output_id_sets["validation"]:
            raise RuntimeError("Record IDs overlap between Train and Validation output.")

        expected_files = {"train.jsonl.gz", "validation.jsonl.gz"}
        actual_files = {item.name for item in out.iterdir()}
        if actual_files != expected_files:
            raise RuntimeError(f"Public-splits-only writer created unexpected files: {sorted(actual_files)}")

        public_manifest = {
            "schema_version": "stagec-public-train-validation-only-v1",
            "mode": "public_splits_only",
            "seed": seed,
            "source_record_count": len(deduped),
            "source_input_file": input_jsonl.name,
            "source_input_sha256": hashlib.sha256(input_jsonl.read_bytes()).hexdigest(),
            "train": train_output,
            "validation": validation_output,
            "train_validation_normalized_content_collisions": 0,
            "train_validation_record_id_collisions": 0,
            "reserved_holdout": {
                "source_count": len(holdout["source_ids"]),
                "stagec_source_count": len(holdout["stagec_source_ids"]),
                "out_of_scope_rambam_source_count": len(holdout["out_of_scope_source_ids"]),
                "record_count": len(partitions["reserved_holdout"]),
                "component_count": len(reserved_components),
                "reserved_component_ids": sorted(sha256(components[root])[:20] for root in reserved_components),
                "reserved_source_hashes": sorted(holdout["sources_by_hash"]),
                "reserved_public_excerpt_question_ids": sorted(holdout["excerpt_hashes"].values()),
                "reserved_public_excerpt_hashes": sorted(holdout["excerpt_hashes"]),
                "public_source_hash_leakage": {"train": 0, "validation": 0},
                "public_source_component_leakage": {"train": 0, "validation": 0},
                "legacy_excerpt_hash_leakage": {"train": 0, "validation": 0},
            },
            "forbidden_outputs": {
                "test_split_written": False,
                "blind_questions_created": False,
                "answer_key_created": False,
                "answer_key_opened": False,
                "blind_packet_created": False,
                "reviewer_bundle_created": False,
                "reserved_holdout_text_written": False,
                "inference_run": False,
                "scoring_run": False,
                "training_started": False,
                "trainer_or_optimizer_created": False,
                "adapter_created": False,
                "checkpoint_written": False,
                "model_weights_changed": False,
            },
            "source_texts_in_manifest": False,
            "only_data_files": ["train.jsonl.gz", "validation.jsonl.gz"],
        }
        (out / "public-splits-manifest.json").write_text(
            json.dumps(public_manifest, ensure_ascii=False, indent=2) + "\\n",
            encoding="utf-8",
        )
        actual_files = {item.name for item in out.iterdir()}
        if actual_files != expected_files | {"public-splits-manifest.json"}:
            raise RuntimeError(f"Public-splits-only output contract failed: {sorted(actual_files)}")
        return public_manifest

    raise AssertionError("Unreachable: exactly one safe mode must be selected.")

    # Provenance-preserving text corpus. The text and source location stay paired.
'''
    source = replace_once(source, old_output, new_output, "safe output branch")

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
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan-only", action="store_true")
    mode.add_argument("--public-splits-only", action="store_true")
    args = p.parse_args()
    manifest = build(
        args.input,
        args.output,
        args.seed,
        reserved_holdout_manifest=args.reserved_holdout_manifest,
        plan_only=args.plan_only,
        public_splits_only=args.public_splits_only,
    )
'''
    source = replace_once(source, old_cli, new_cli, "safe CLI modes")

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
    new_summary = '''    if args.plan_only:
        summary = {
            "status": "plan_only",
            "plan_path": str(args.output / "reserved-holdout-plan.json"),
            "split_record_counts": manifest["split_record_counts"],
            "reserved_holdout_source_count": manifest["reserved_holdout_source_count"],
            "reserved_holdout_record_count": manifest["reserved_holdout_record_count"],
            "public_blind_questions_created": False,
            "answer_key_created": False,
            "training_started": False,
        }
    else:
        summary = {
            "status": "public_splits_only",
            "train_records": manifest["train"]["records"],
            "validation_records": manifest["validation"]["records"],
            "reserved_holdout_records": manifest["reserved_holdout"]["record_count"],
            "test_split_written": False,
            "blind_questions_created": False,
            "answer_key_created": False,
            "training_started": False,
            "model_weights_changed": False,
        }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
'''
    count = source.count(old_summary)
    if count != 1:
        raise ValueError(f"safe CLI summary: expected exactly one anchor, found {count}")
    source = source.replace(old_summary, new_summary, 1)
    return source


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--builder", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    original = args.builder.read_text(encoding="utf-8")
    patched = apply_builder(original)
    compile(patched, str(args.output), "exec")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(patched, encoding="utf-8")
    print("STAGEC_PUBLIC_SPLITS_ONLY_PATCH_APPLIED")
    print(f"builder_lines={len(patched.splitlines())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
