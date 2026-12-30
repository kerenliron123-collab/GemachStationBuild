#!/usr/bin/env python3
"""Patch the isolated Stage-C public-only writer to quarantine unchecked source pages."""
from __future__ import annotations

import argparse
from pathlib import Path


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise ValueError(f"{label}: expected exactly one anchor, found {count}")
    return source.replace(old, new, 1)


def apply_builder(source: str) -> str:
    old_sig = '''    reserved_holdout_manifest: Path | None = None,
    plan_only: bool = False,
    public_splits_only: bool = False,
) -> dict[str, Any]:'''
    new_sig = '''    reserved_holdout_manifest: Path | None = None,
    plan_only: bool = False,
    public_splits_only: bool = False,
    pending_quarantine_manifest: Path | None = None,
) -> dict[str, Any]:'''
    source = replace_once(source, old_sig, new_sig, "pending-manifest build argument")

    old_start = '''    if public_splits_only:
        if out.exists() and any(out.iterdir()):
'''
    new_start = '''    if public_splits_only:
        if pending_quarantine_manifest is None:
            raise ValueError("A separate pending-source quarantine manifest is required for public Train/Validation output.")
        pending_doc = json.loads(pending_quarantine_manifest.read_text(encoding="utf-8"))
        if (
            pending_doc.get("schema_version") != "pending-source-quarantine-v2"
            or pending_doc.get("status") != "pending_only_not_permissioned"
            or pending_doc.get("source_count") != 2
            or pending_doc.get("policy", {}).get("blind_evaluation_permission") is not False
            or pending_doc.get("policy", {}).get("metric_eligible") is not False
            or pending_doc.get("policy", {}).get("source_text_in_manifest") is not False
            or pending_doc.get("policy", {}).get("train_or_validation_allowed") is not False
        ):
            raise ValueError("Pending-source quarantine manifest is malformed or grants an invalid permission scope.")
        pending_sources = pending_doc.get("sources")
        if not isinstance(pending_sources, list) or len(pending_sources) != 2:
            raise ValueError("Expected exactly two pending Choshen Mishpat source rows.")
        expected_quarantine = pending_doc.get("expected_quarantine_result")
        if not isinstance(expected_quarantine, dict):
            raise ValueError("Pending quarantine manifest is missing expected quarantine counts.")
        minimum_quarantine_groups = expected_quarantine.get("minimum_matched_group_key_count")
        if minimum_quarantine_groups != 4:
            raise ValueError(f"Expected a minimum of four known pending/source-quotation groups, found {minimum_quarantine_groups}.")
        expected_pending_refs = {
            "Shulchan Arukh, Choshen Mishpat 312:14",
            "Shulchan Arukh, Choshen Mishpat 34:34",
        }
        if {row.get("reference") for row in pending_sources} != expected_pending_refs:
            raise ValueError("Pending-source quarantine references do not match the two reviewed unchecked pages.")

        pending_source_hash_to_id = {}
        pending_source_gram_hash_to_ids = defaultdict(set)
        pending_source_ids = set()
        pending_sources_by_id = {}
        for item in pending_sources:
            pending_id = str(item.get("quarantine_id", "")).strip()
            source_hash = str(item.get("source_text_sha256", "")).lower()
            if not pending_id or pending_id in pending_source_ids:
                raise ValueError("Pending quarantine IDs are missing or duplicated.")
            if len(source_hash) != 64 or any(ch not in "0123456789abcdef" for ch in source_hash):
                raise ValueError(f"Invalid pending-source SHA-256 for {pending_id}.")
            if (
                item.get("permission_status") != "pending"
                or item.get("source_page_status") != "unchecked"
                or item.get("canonical_ref_verified") is not False
                or item.get("private_blind_permission") is not False
                or item.get("metric_eligible") is not False
                or item.get("sft_eligible") is not False
                or item.get("lora_eligible") is not False
                or item.get("license") != "CC-BY-SA-4.0"
                or item.get("version_title") != "Wikisource transcription (CC BY-SA 4.0; page marked unchecked)"
                or item.get("source_record_present_in_pinned_builder") is not True
                or item.get("source_record_present_in_pinned_input_jsonl") is not False
                or item.get("source_text_present_in_manifest") is not False
            ):
                raise ValueError(f"Pending source {pending_id} does not preserve its unchecked/non-permissioned status.")
            grams = item.get("normalized_24gram_sha256s")
            if not isinstance(grams, list) or not grams or any(
                not isinstance(value, str) or len(value) != 64
                or any(ch not in "0123456789abcdef" for ch in value)
                for value in grams
            ):
                raise ValueError(f"Pending source {pending_id} has invalid normalized 24-gram hashes.")
            pending_source_ids.add(pending_id)
            pending_source_hash_to_id[source_hash] = pending_id
            pending_sources_by_id[pending_id] = item
            for digest in grams:
                pending_source_gram_hash_to_ids[digest].add(pending_id)

        if pending_doc.get("source_records_found_by_exact_sha256_in_input_jsonl") != 0:
            raise ValueError("Unchecked pending source pages unexpectedly appear in the pinned raw input JSONL.")

        pending_group_keys_by_id = {pending_id: set() for pending_id in pending_source_ids}
        pending_exact_matched = set()
        pending_grams_by_group = defaultdict(set)
        pending_matches_by_id = defaultdict(set)
        for row in included:
            pending_id = pending_source_hash_to_id.get(row["source_text_sha256"])
            if pending_id:
                pending_group_keys_by_id[pending_id].add(row["source_group_key"])
                pending_exact_matched.add(pending_id)
            normalized_text = normalized_content_for_split(row["text"])
            if len(normalized_text) >= 24:
                for index in range(len(normalized_text) - 23):
                    gram_digest = sha256(normalized_text[index:index + 24])
                    for match_id in pending_source_gram_hash_to_ids.get(gram_digest, ()):
                        pending_group_keys_by_id[match_id].add(row["source_group_key"])
                        pending_grams_by_group[(match_id, row["source_group_key"])].add(gram_digest)
                        pending_matches_by_id[match_id].add(gram_digest)

        missing_pending = sorted(pending_source_ids - pending_exact_matched)
        if missing_pending:
            raise ValueError(f"Unchecked pending builder record(s) were not found by exact SHA-256: {missing_pending}.")
        pending_group_keys = set().union(*pending_group_keys_by_id.values())
        if len(pending_group_keys) < minimum_quarantine_groups:
            raise ValueError(
                f"Expected at least {minimum_quarantine_groups} pending source/quotation groups, found {len(pending_group_keys)}."
            )
        for pending_id, item in pending_sources_by_id.items():
            for expected_variant in item.get("expected_variant_groups", []):
                group_key = expected_variant.get("source_group_key")
                expected_count = expected_variant.get("matched_24gram_count")
                actual_count = len(pending_grams_by_group.get((pending_id, group_key), set()))
                if actual_count != expected_count:
                    raise ValueError(
                        f"Pending-source quotation matches changed for {pending_id}/{group_key}: "
                        f"expected {expected_count}, found {actual_count}."
                    )

        unknown_pending_groups = pending_group_keys - set(components)
        if unknown_pending_groups:
            raise ValueError(f"Pending quarantine source groups are missing from split components: {sorted(unknown_pending_groups)}.")
        pending_components = {components[key] for key in pending_group_keys}
        pending_component_ids = {sha256(components[key])[:20] for key in pending_group_keys}
        pending_component_record_count = sum(
            1 for row in deduped if row["split_component_id"] in pending_component_ids
        )
        if not pending_components or pending_component_record_count <= 0:
            raise ValueError("Pending quarantine resolved to no complete source components or records.")
        pending_removed_by_split = {}
        for split in ("train", "validation", "test"):
            before = len(partitions[split])
            partitions[split] = [
                row for row in partitions[split]
                if row["split_component_id"] not in pending_component_ids
            ]
            pending_removed_by_split[split] = before - len(partitions[split])
        pending_group_report = []
        for pending_id, item in pending_sources_by_id.items():
            pending_group_report.append({
                "quarantine_id": pending_id,
                "reference": item["reference"],
                "exact_sha256_matched_in_builder": pending_id in pending_exact_matched,
                "normalized_24gram_match_count_included_records": len(pending_matches_by_id[pending_id]),
                "matched_source_group_keys": sorted(pending_group_keys_by_id[pending_id]),
            })

        if out.exists() and any(out.iterdir()):
'''
    source = replace_once(source, old_start, new_start, "pending quarantine resolution")

    old_check = '''                    if row.get("source_text_sha256") in holdout["sources_by_hash"]:
                        raise RuntimeError(f"Protected source exact hash leaked into {name} output.")
                    normalized_hash = sha256(normalized_content_for_split(row["text"]))
'''
    new_check = '''                    if row.get("source_text_sha256") in holdout["sources_by_hash"]:
                        raise RuntimeError(f"Protected source exact hash leaked into {name} output.")
                    if row.get("source_text_sha256") in pending_source_hash_to_id:
                        raise RuntimeError(f"Unchecked pending source exact hash leaked into {name} output.")
                    normalized_text = normalized_content_for_split(row["text"])
                    if len(normalized_text) >= 24:
                        for index in range(len(normalized_text) - 23):
                            pending_digest = sha256(normalized_text[index:index + 24])
                            if pending_digest in pending_source_gram_hash_to_ids:
                                raise RuntimeError(f"Unchecked pending source normalized 24-gram leaked into {name} output.")
                    normalized_hash = sha256(normalized_text)
'''
    source = replace_once(source, old_check, new_check, "pending public-output leakage check")

    old_manifest = '''            "forbidden_outputs": {
                "test_split_written": False,
'''
    new_manifest = '''            "pending_source_quarantine": {
                "source_count": len(pending_source_ids),
                "source_references": sorted(item["reference"] for item in pending_sources_by_id.values()),
                "source_records_found_in_pinned_input_jsonl": pending_doc["source_records_found_by_exact_sha256_in_input_jsonl"],
                "source_records_found_in_pinned_builder": len(pending_exact_matched),
                "record_count": pending_component_record_count,
                "component_count": len(pending_components),
                "component_ids": sorted(pending_component_ids),
                "matched_source_group_key_count": len(pending_group_keys),
                "minimum_matched_source_group_key_count": minimum_quarantine_groups,
                "matched_source_group_keys": sorted(pending_group_keys),
                "related_source_groups": pending_doc["related_source_groups"],
                "prior_24gram_matches_recomputed_in_this_run": pending_doc["policy"]["prior_24gram_matches_recomputed_in_this_run"],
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
    source = replace_once(source, old_manifest, new_manifest, "pending quarantine public manifest field")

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
    print("STAGEC_PENDING_SOURCE_QUARANTINE_PATCH_APPLIED")
    print(f"builder_lines={len(patched.splitlines())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
