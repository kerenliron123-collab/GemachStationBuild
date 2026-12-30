#!/usr/bin/env python3
"""Patch the isolated Stage-C public-only builder with fail-closed pending quotation quarantine."""
from __future__ import annotations

import argparse
from pathlib import Path


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise ValueError(f"{label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)


def apply_builder(source: str) -> str:
    old_signature = '''    reserved_holdout_manifest: Path | None = None,
    plan_only: bool = False,
    public_splits_only: bool = False,
) -> dict[str, Any]:'''
    new_signature = '''    reserved_holdout_manifest: Path | None = None,
    plan_only: bool = False,
    public_splits_only: bool = False,
    pending_quarantine_manifest: Path | None = None,
) -> dict[str, Any]:'''
    source = replace_once(source, old_signature, new_signature, "pending quarantine build argument")

    old_branch = '''    if public_splits_only:
        if out.exists() and any(out.iterdir()):
'''
    new_branch = '''    if public_splits_only:
        if pending_quarantine_manifest is None:
            raise ValueError("A separate pending-source quotation quarantine manifest is required.")
        pending_doc = json.loads(pending_quarantine_manifest.read_text(encoding="utf-8"))
        if (
            pending_doc.get("schema_version") != "pending-source-quarantine-v1"
            or pending_doc.get("status") != "pending_only_not_permissioned"
            or pending_doc.get("source_count") != 2
            or pending_doc.get("policy", {}).get("blind_evaluation_permission") is not False
            or pending_doc.get("policy", {}).get("metric_eligible") is not False
            or pending_doc.get("policy", {}).get("source_text_in_manifest") is not False
        ):
            raise ValueError("Pending-source quarantine manifest is malformed or grants an invalid permission scope.")

        from collections import Counter, defaultdict
        pending_sources = pending_doc.get("sources")
        expected_pending = pending_doc.get("expected_quarantine_result") or {}
        if not isinstance(pending_sources, list) or len(pending_sources) != 2:
            raise ValueError("Expected exactly two pending source records.")
        expected_group_keys = set(expected_pending.get("matched_source_group_keys", []))
        expected_group_record_counts = expected_pending.get("group_record_counts")
        expected_total_source_group_records = int(expected_pending.get("expected_pending_quarantine_records", -1))
        expected_source_group_count = int(expected_pending.get("expected_pending_quarantine_source_groups", -1))
        if (
            len(expected_group_keys) != 6
            or expected_source_group_count != 6
            or expected_total_source_group_records != 119
            or not isinstance(expected_group_record_counts, dict)
            or set(expected_group_record_counts) != expected_group_keys
            or sum(expected_group_record_counts.values()) != expected_total_source_group_records
        ):
            raise ValueError("Pending quarantine must describe six verified source groups and 119 canonical records.")

        pending_source_gram_hash_to_ids = defaultdict(set)
        pending_source_hashes = set()
        pending_sources_by_id = {}
        pending_expected_match_counts = {}
        pending_expected_segment_counts = {}
        pending_expected_group_keys_by_id = {}
        for item in pending_sources:
            pending_id = str(item.get("quarantine_id", "")).strip()
            source_hash = str(item.get("source_text_sha256", "")).lower()
            if not pending_id or pending_id in pending_sources_by_id:
                raise ValueError("Pending quarantine IDs are missing or duplicated.")
            if len(source_hash) != 64 or any(ch not in "0123456789abcdef" for ch in source_hash):
                raise ValueError(f"Invalid pending-source SHA-256 for {pending_id}.")
            if (
                item.get("permission_status") != "pending"
                or item.get("source_page_status") != "unchecked"
                or item.get("canonical_ref_verified") is not False
                or item.get("private_blind_permission") is not False
                or item.get("metric_eligible") is not False
                or item.get("exact_source_record_present_in_current_corpus") is not False
            ):
                raise ValueError(f"Pending source {pending_id} must remain unchecked and unpermissioned.")
            gram_hashes = item.get("normalized_24gram_sha256s")
            if not isinstance(gram_hashes, list) or not gram_hashes:
                raise ValueError(f"Pending source {pending_id} has no normalized 24-gram hashes.")
            if any(
                not isinstance(value, str) or len(value) != 64
                or any(ch not in "0123456789abcdef" for ch in value)
                for value in gram_hashes
            ):
                raise ValueError(f"Pending source {pending_id} has malformed normalized 24-gram hashes.")
            pending_sources_by_id[pending_id] = item
            pending_source_hashes.add(source_hash)
            pending_expected_match_counts[pending_id] = int(item.get("normalized_24gram_match_count", -1))
            pending_expected_segment_counts[pending_id] = int(item.get("matched_segment_count", -1))
            pending_expected_group_keys_by_id[pending_id] = set(item.get("matched_source_group_keys", []))
            if pending_expected_match_counts[pending_id] <= 0 or pending_expected_segment_counts[pending_id] <= 0:
                raise ValueError(f"Pending source {pending_id} has no verified canonical quotation matches.")
            for gram_hash in gram_hashes:
                pending_source_gram_hash_to_ids[gram_hash].add(pending_id)

        pending_matches_by_id = {pending_id: set() for pending_id in pending_sources_by_id}
        pending_segments_by_id = {pending_id: set() for pending_id in pending_sources_by_id}
        pending_group_keys_by_id = {pending_id: set() for pending_id in pending_sources_by_id}
        pending_groups = set()
        for row in included:
            if row["source_text_sha256"] in pending_source_hashes:
                raise ValueError("An unchecked pending page unexpectedly appears as an exact row in the pinned canonical input.")
            normalized_text = normalized_content_for_split(row["text"])
            if len(normalized_text) < 24:
                continue
            matched_ids = set()
            for index in range(len(normalized_text) - 23):
                gram_hash = sha256(normalized_text[index:index + 24])
                matches = pending_source_gram_hash_to_ids.get(gram_hash, ())
                if matches:
                    matched_ids.update(matches)
                    for pending_id in matches:
                        pending_matches_by_id[pending_id].add(gram_hash)
            if matched_ids:
                group_key = row["source_group_key"]
                pending_groups.add(group_key)
                for pending_id in matched_ids:
                    pending_group_keys_by_id[pending_id].add(group_key)
                    pending_segments_by_id[pending_id].add(str(row.get("segment_id") or row["text_sha256"]))

        if pending_groups != expected_group_keys:
            raise ValueError(
                f"Pending quotation source groups changed: expected {sorted(expected_group_keys)}, "
                f"found {sorted(pending_groups)}."
            )
        for pending_id, item in pending_sources_by_id.items():
            if len(pending_matches_by_id[pending_id]) != pending_expected_match_counts[pending_id]:
                raise ValueError(
                    f"Pending source 24-gram matches changed for {pending_id}: "
                    f"expected {pending_expected_match_counts[pending_id]}, "
                    f"found {len(pending_matches_by_id[pending_id])}."
                )
            if len(pending_segments_by_id[pending_id]) != pending_expected_segment_counts[pending_id]:
                raise ValueError(
                    f"Pending source matched-segment count changed for {pending_id}: "
                    f"expected {pending_expected_segment_counts[pending_id]}, "
                    f"found {len(pending_segments_by_id[pending_id])}."
                )
            if pending_group_keys_by_id[pending_id] != set(item.get("matched_source_group_keys", [])):
                raise ValueError(f"Pending source group coverage changed for {pending_id}.")

        actual_group_record_counts = {
            group_key: sum(1 for row in included if row["source_group_key"] == group_key)
            for group_key in sorted(pending_groups)
        }
        if actual_group_record_counts != expected_group_record_counts:
            raise ValueError(
                f"Pending quotation group record counts changed: expected {expected_group_record_counts}, "
                f"found {actual_group_record_counts}."
            )

        unknown_groups = pending_groups - set(components)
        if unknown_groups:
            raise ValueError(f"Pending quotation groups are missing from split components: {sorted(unknown_groups)}.")
        pending_component_values = {components[group_key] for group_key in pending_groups}
        pending_component_ids = {sha256(components[group_key])[:20] for group_key in pending_groups}
        pending_component_count = len(pending_component_values)
        pending_component_record_count = sum(
            1 for row in deduped if row["split_component_id"] in pending_component_ids
        )
        if pending_component_record_count < expected_total_source_group_records:
            raise ValueError("Pending quotation components contain fewer records than the six verified source groups.")

        pending_removed_by_split = {}
        for split in ("train", "validation", "test"):
            before = len(partitions[split])
            partitions[split] = [
                row for row in partitions[split]
                if row["split_component_id"] not in pending_component_ids
            ]
            pending_removed_by_split[split] = before - len(partitions[split])
        if sum(pending_removed_by_split.values()) != pending_component_record_count:
            raise ValueError("Pending quarantine did not remove every record in its linked source components.")

        pending_group_report = []
        for pending_id, item in pending_sources_by_id.items():
            pending_group_report.append({
                "quarantine_id": pending_id,
                "reference": item["reference"],
                "exact_source_record_present_in_current_corpus": False,
                "normalized_24gram_match_count": len(pending_matches_by_id[pending_id]),
                "matched_segment_count": len(pending_segments_by_id[pending_id]),
                "matched_source_group_keys": sorted(pending_group_keys_by_id[pending_id]),
            })

        if out.exists() and any(out.iterdir()):
'''
    source = replace_once(source, old_branch, new_branch, "pending quotation quarantine insertion")

    old_leakage = '''                    if row.get("source_text_sha256") in holdout["sources_by_hash"]:
                        raise RuntimeError(f"Protected source exact hash leaked into {name} output.")
                    normalized_hash = sha256(normalized_content_for_split(row["text"]))
'''
    new_leakage = '''                    if row.get("source_text_sha256") in holdout["sources_by_hash"]:
                        raise RuntimeError(f"Protected source exact hash leaked into {name} output.")
                    if row.get("source_text_sha256") in pending_source_hashes:
                        raise RuntimeError(f"Unchecked pending source exact hash leaked into {name} output.")
                    normalized_text = normalized_content_for_split(row["text"])
                    if len(normalized_text) >= 24:
                        for index in range(len(normalized_text) - 23):
                            if sha256(normalized_text[index:index + 24]) in pending_source_gram_hash_to_ids:
                                raise RuntimeError(f"Unchecked pending source quotation leaked into {name} output.")
                    normalized_hash = sha256(normalized_text)
'''
    source = replace_once(source, old_leakage, new_leakage, "pending-source public-output leakage guard")

    old_manifest = '''            "forbidden_outputs": {
                "test_split_written": False,
'''
    new_manifest = '''            "pending_source_quarantine": {
                "source_count": len(pending_sources_by_id),
                "source_references": sorted(item["reference"] for item in pending_sources_by_id.values()),
                "source_group_keys": sorted(pending_groups),
                "source_group_record_counts": actual_group_record_counts,
                "source_group_record_count": sum(actual_group_record_counts.values()),
                "component_count": pending_component_count,
                "component_record_count": pending_component_record_count,
                "public_records_removed_by_split": pending_removed_by_split,
                "source_match_report": pending_group_report,
                "metric_eligible": False,
                "private_blind_permission": False,
                "sft_eligible": False,
                "lora_eligible": False,
            },
            "forbidden_outputs": {
                "test_split_written": False,
'''
    source = replace_once(source, old_manifest, new_manifest, "pending quarantine manifest field")

    old_cli = '''    mode.add_argument("--public-splits-only", action="store_true")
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
    new_cli = '''    mode.add_argument("--public-splits-only", action="store_true")
    p.add_argument("--pending-quarantine-manifest", type=Path)
    args = p.parse_args()
    manifest = build(
        args.input,
        args.output,
        args.seed,
        reserved_holdout_manifest=args.reserved_holdout_manifest,
        plan_only=args.plan_only,
        public_splits_only=args.public_splits_only,
        pending_quarantine_manifest=args.pending_quarantine_manifest,
    )
'''
    source = replace_once(source, old_cli, new_cli, "pending quarantine CLI argument")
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
    print("STAGEC_PENDING_SOURCE_QUOTATION_QUARANTINE_PATCH_APPLIED")
    print(f"builder_lines={len(patched.splitlines())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
