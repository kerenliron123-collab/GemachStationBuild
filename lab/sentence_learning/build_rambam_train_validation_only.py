#!/usr/bin/env python3
"""Build only Train/Validation records from the pinned Rambam main-text corpus.

All nine separately approved private passages are reserved at connected-chapter
component level. The two public-overlap passages are reserved for hygiene but
are not counted as independent evaluation evidence. No Test, Blind, answer-key,
inference, scoring, or training artifacts are emitted.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import gzip
import hashlib
import html
import json
import unicodedata
import urllib.parse
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import build_rambam_separate_holdout_plan as plan


def flatten_with_paths(node: Any, path: tuple[int, ...] = ()):
    """Yield exact non-empty string leaves and their zero-based nested array path."""
    if isinstance(node, str):
        if node.strip():
            yield path, node
    elif isinstance(node, list):
        for index, value in enumerate(node):
            yield from flatten_with_paths(value, path + (index,))


def normalize_public_excerpt(value: str) -> str:
    """Match the Stage C public-excerpt normalization exactly."""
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


def source_url(path: str) -> str:
    encoded = urllib.parse.quote(path, safe="/")
    return f"https://huggingface.co/{plan.REPO_ID}/blob/{plan.REVISION}/{encoded}"


def make_record(
    *,
    file_entry: dict[str, Any],
    work: str,
    sefer: str,
    chapter_index: int,
    nested_path: tuple[int, ...],
    text: str,
    split: str,
    component_chapters: list[str],
    segment_index: int,
) -> dict[str, Any]:
    source_path = str(file_entry["path"])
    chapter_id = f"{source_path}#chapter={chapter_index}"
    text_hash = plan.sha256(text)
    path_part = "/".join(str(i) for i in nested_path)
    locator = f"{source_path}#text/{chapter_index - 1}"
    if path_part:
        locator += f"/{path_part}"
    segment_id = plan.sha256(locator)
    record_id = plan.sha256(f"{segment_id}|{text_hash}")
    component_id = plan.sha256("\n".join(sorted(component_chapters)))[:20]
    url = source_url(source_path)
    return {
        "record_id": record_id,
        "segment_id": segment_id,
        "domain": "Rambam",
        "work": work,
        "reference": locator,
        "reference_status": "source_json_path_locator_unverified",
        "formal_reference_available": False,
        "canonical_ref_candidate": None,
        "canonical_ref_method": "none; exact source JSON file/chapter/nested-array locator only",
        "canonical_ref_verified": False,
        "locator_type": "source_json_nested_path",
        "text": text,
        "text_sha256": text_hash,
        "source_text_sha256": text_hash,
        "version_title": plan.VERSION_TITLE,
        "version_source": url,
        "source_url": url,
        "license": plan.LICENSE,
        "license_raw": plan.LICENSE,
        "source_note": "Exact locator in the pinned Hebrew source JSON; not an independently verified formal citation.",
        "alternate_provenance": [],
        "source_structure": {
            "schema_status": "pinned_source_json_nested_array_locator",
            "source_repository": plan.REPO_ID,
            "source_revision": plan.REVISION,
            "source_file": source_path,
            "source_git_blob_sha1": str(file_entry["oid"]),
            "source_file_bytes": int(file_entry["size"]),
            "chapter_index_1based": chapter_index,
            "nested_text_index_path_zero_based": list(nested_path),
            "depth": len(nested_path) + 1,
        },
        "segment_path": [chapter_index - 1, *nested_path],
        "segment_index": segment_index,
        "source_group_key": chapter_id,
        "duplicate_source_group_keys": sorted(component_chapters),
        "deduplicated_source_count": len(component_chapters),
        "split_component_id": component_id,
        "split": split,
    }


def load_public_excerpt_reservations(path: Path) -> list[dict[str, str]]:
    doc = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or doc.get("schema_version") != 1:
        raise ValueError("Public excerpt reservation file must use schema_version=1.")
    if doc.get("answer_key_opened") is not False or doc.get("answer_key_downloaded") is not False:
        raise ValueError("Public excerpt reservation metadata indicates answer-key access.")
    rows = doc.get("questions")
    if not isinstance(rows, list) or len(rows) != 15:
        raise ValueError("Expected exactly the 15 approved hash-only public excerpt reservations.")
    seen_ids: set[str] = set()
    seen_hashes: set[str] = set()
    for row in rows:
        qid = str(row.get("question_id", "")).strip()
        digest = str(row.get("normalized_text_sha256", "")).lower()
        if not qid or qid in seen_ids or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("Public excerpt reservations contain a missing/duplicate ID or invalid SHA-256.")
        if digest in seen_hashes:
            raise ValueError("Public excerpt reservations contain duplicate normalized hashes.")
        seen_ids.add(qid)
        seen_hashes.add(digest)
    return sorted(rows, key=lambda row: row["question_id"])


def load_stagec_split_hashes(path: Path) -> dict[str, set[str]]:
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        doc = json.load(handle)
    if not isinstance(doc, dict) or doc.get("schema_version") != "cross-corpus-normalized-split-hashes-v1":
        raise ValueError("Stage C cross-corpus hash manifest schema is invalid.")
    expected_splits = {"train", "validation", "test", "reserved_holdout"}
    rows = doc.get("split_hashes")
    if not isinstance(rows, dict) or set(rows) != expected_splits:
        raise ValueError("Stage C hash manifest must contain exactly four split hash lists.")
    if doc.get("source_texts_included") is not False or doc.get("blind_questions_included") is not False:
        raise ValueError("Stage C cross-corpus manifest must be hash-only and contain no Blind material.")
    if doc.get("answer_key_included") is not False or doc.get("answer_key_opened") is not False:
        raise ValueError("Stage C cross-corpus manifest reports answer-key access.")
    expected_algorithm = "NFKC; HTML entity decode; lowercase; remove Unicode Mark; punctuation/symbols to spaces; collapse whitespace; SHA-256"
    if doc.get("normalization_algorithm") != expected_algorithm:
        raise ValueError("Stage C and Rambam normalization algorithms differ.")
    result: dict[str, set[str]] = {}
    owner: dict[str, str] = {}
    for split in sorted(expected_splits):
        values = rows[split]
        if not isinstance(values, list):
            raise ValueError(f"Stage C {split} hashes must be a list.")
        hashes: set[str] = set()
        for digest in values:
            digest = str(digest).lower()
            if len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
                raise ValueError(f"Invalid Stage C normalized hash in {split}.")
            if digest in owner and owner[digest] != split:
                raise ValueError(f"Stage C normalized hash appears in both {owner[digest]} and {split}.")
            hashes.add(digest)
            owner[digest] = split
        result[split] = hashes
    declared_counts = doc.get("split_hash_counts") or {}
    if declared_counts != {split: len(values) for split, values in result.items()}:
        raise ValueError("Stage C hash counts do not match the hash lists.")
    return result


def align_public_groups_to_stagec(
    groups: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, int]]:
    """Force matching components into the Stage C split, or reserve conflicts."""
    public: list[dict[str, Any]] = []
    reserved: list[dict[str, Any]] = []
    counts = {
        "forced_train_groups": 0,
        "forced_validation_groups": 0,
        "reserved_stagec_test_or_holdout_groups": 0,
        "reserved_cross_train_validation_conflict_groups": 0,
        "unmatched_groups_kept_original_assignment": 0,
    }
    for group in groups:
        labels = set(group.get("stagec_split_labels", set()))
        if labels & {"test", "reserved_holdout"}:
            group["split"] = "reserved_holdout"
            group["stagec_alignment_reason"] = "matches_stagec_test_or_reserved_holdout"
            reserved.append(group)
            counts["reserved_stagec_test_or_holdout_groups"] += 1
        elif {"train", "validation"}.issubset(labels):
            group["split"] = "reserved_holdout"
            group["stagec_alignment_reason"] = "conflicting_stagec_train_and_validation_matches"
            reserved.append(group)
            counts["reserved_cross_train_validation_conflict_groups"] += 1
        elif "train" in labels:
            group["split"] = "train"
            group["stagec_alignment_reason"] = "matched_stagec_train"
            public.append(group)
            counts["forced_train_groups"] += 1
        elif "validation" in labels:
            group["split"] = "validation"
            group["stagec_alignment_reason"] = "matched_stagec_validation"
            public.append(group)
            counts["forced_validation_groups"] += 1
        else:
            public.append(group)
            counts["unmatched_groups_kept_original_assignment"] += 1
    return public, reserved, counts


def summarize_public_groups(groups: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    totals = {
        split: {"records": 0, "chapters": 0, "groups": 0}
        for split in ("train", "validation", "test")
    }
    for group in groups:
        split = group.get("split")
        if split not in totals:
            raise ValueError(f"Public Rambam group has an invalid destination: {split}")
        totals[split]["records"] += int(group["records"])
        totals[split]["chapters"] += len(group["chapters"])
        totals[split]["groups"] += 1
    return totals


def write_train_validation_artifact(
    *,
    output_dir: Path,
    rows_by_split: dict[str, list[dict[str, Any]]],
    source: dict[str, Any],
    split_counts: dict[str, Any],
    reserved_groups: list[dict[str, Any]],
    source_report: list[dict[str, Any]],
    protected_sources: list[dict[str, Any]],
    public_excerpt_reservations: list[dict[str, str]],
    public_excerpt_matches: dict[str, list[str]],
    cross_corpus_alignment: dict[str, Any],
    leakage: dict[str, Any],
) -> dict[str, Any]:
    expected = {"train", "validation"}
    if set(rows_by_split) != expected:
        raise ValueError("Only Train and Validation rows may be passed to the artifact writer.")
    if output_dir.exists() and any(output_dir.iterdir()):
        raise ValueError("Output directory must be absent or empty; refusing to overwrite.")

    output_dir.mkdir(parents=True, exist_ok=True)
    output_hashes: dict[str, dict[str, Any]] = {}
    for split in ("train", "validation"):
        rows = sorted(rows_by_split[split], key=lambda r: (r["work"], r["reference"], r["record_id"]))
        seen: set[str] = set()
        chunks: list[bytes] = []
        for row in rows:
            if row.get("split") != split:
                raise ValueError(f"{split} contains a row assigned to a different split.")
            if row["record_id"] in seen:
                raise ValueError(f"{split} contains duplicate record IDs.")
            seen.add(row["record_id"])
            if plan.sha256(row["text"]) != row["text_sha256"]:
                raise ValueError(f"{split} contains an invalid text SHA-256.")
            if row["source_text_sha256"] != row["text_sha256"]:
                raise ValueError(f"{split} source provenance hash differs from the exact preserved segment.")
            chunks.append((json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))
        payload = b"".join(chunks)
        compressed = gzip.compress(payload, mtime=0)
        filename = f"{split}.jsonl.gz"
        (output_dir / filename).write_bytes(compressed)
        output_hashes[filename] = {
            "sha256": hashlib.sha256(compressed).hexdigest(),
            "bytes": len(compressed),
            "records": len(rows),
        }

    reserved_chapters = sorted({
        chapter
        for group in reserved_groups
        for chapter in group["chapters"]
    })
    reserved_component_ids = sorted(
        plan.sha256("\n".join(sorted(group["chapters"])))[:20]
        for group in reserved_groups
    )
    reserved_audit = {
        "schema_version": "rambam-reserved-component-audit-v1",
        "source_repository": plan.REPO_ID,
        "source_revision": plan.REVISION,
        "source_version_title": plan.VERSION_TITLE,
        "source_license": plan.LICENSE,
        "reserved_source_ids": sorted(source["source_id"] for source in protected_sources),
        "reserved_source_references": [
            {"source_id": row["source_id"], "reference": row["reference"],
             "metric_eligible": row["metric_eligible"],
             "public_overlap_excluded": row["public_overlap_excluded"]}
            for row in source_report
        ],
        "reserved_source_text_hashes": sorted(row["source_text_sha256"] for row in protected_sources),
        "public_excerpt_question_reservations": [
            {
                "question_id": row["question_id"],
                "normalized_text_sha256": row["normalized_text_sha256"],
                "matched_chapters": public_excerpt_matches.get(row["question_id"], []),
                "matched_chapter_count": len(public_excerpt_matches.get(row["question_id"], [])),
            }
            for row in public_excerpt_reservations
        ],
        "reserved_public_excerpt_question_ids": sorted(
            row["question_id"] for row in public_excerpt_reservations
        ),
        "matched_public_excerpt_question_ids": sorted(
            qid for qid, chapters in public_excerpt_matches.items() if chapters
        ),
        "reserved_chapter_ids": reserved_chapters,
        "reserved_component_ids": reserved_component_ids,
        "reserved_component_count": len(reserved_groups),
        "reserved_chapter_count": len(reserved_chapters),
        "reserved_record_count": sum(int(group["records"]) for group in reserved_groups),
        "source_texts_in_audit": False,
        "answer_key_opened": False,
        "answer_key_downloaded": False,
    }
    audit_bytes = (json.dumps(reserved_audit, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (output_dir / "reserved_component_audit.json").write_bytes(audit_bytes)

    manifest = {
        "schema_version": "rambam-train-validation-only-v1",
        "output_scope": "train_validation_only",
        "source": source,
        "split_record_counts": split_counts,
        "train_records": output_hashes["train.jsonl.gz"]["records"],
        "validation_records": output_hashes["validation.jsonl.gz"]["records"],
        "test_partition_reserved": True,
        "test_partition_emitted": False,
        "test_records_withheld": int(split_counts["test"]["records"]),
        "reserved_holdout_records_withheld": reserved_audit["reserved_record_count"],
        "reserved_holdout_chapters_withheld": len(reserved_chapters),
        "reserved_holdout_components_withheld": len(reserved_groups),
        "private_source_count": 9,
        "metric_eligible_private_source_count": 7,
        "public_overlap_excluded_private_source_count": 2,
        "source_coverage": "9/9",
        "public_excerpt_question_reservations_total": len(public_excerpt_reservations),
        "public_excerpt_question_matches_found": sum(bool(chapters) for chapters in public_excerpt_matches.values()),
        "matched_public_excerpt_question_ids": sorted(
            qid for qid, chapters in public_excerpt_matches.items() if chapters
        ),
        "protected_source_chapters_in_public_splits": leakage["protected_source_chapters_in_public_splits"],
        "normalized_segment_collisions_across_public_splits": leakage["normalized_segment_collisions_across_public_splits"],
        "public_excerpt_hash_leakage_counts": leakage["public_excerpt_hash_leakage_counts"],
        "cross_corpus_public_split_leakage_counts": leakage["cross_corpus_public_split_leakage_counts"],
        "cross_corpus_alignment": cross_corpus_alignment,
        "output_hashes": output_hashes,
        "reserved_component_audit_sha256": hashlib.sha256(audit_bytes).hexdigest(),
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
    manifest_bytes = (json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    (output_dir / "manifest.json").write_bytes(manifest_bytes)
    expected_files = {"train.jsonl.gz", "validation.jsonl.gz", "reserved_component_audit.json", "manifest.json"}
    actual_files = {p.name for p in output_dir.iterdir() if p.is_file()}
    if actual_files != expected_files:
        raise RuntimeError(f"Train/Validation-only output contract failed: {sorted(actual_files)}")
    return manifest


def build(
    *,
    file_manifest_path: Path,
    source_registry_path: Path,
    permissions_path: Path,
    public_excerpt_reservations_path: Path,
    stagec_split_hashes_path: Path,
    cache_dir: Path,
    output_dir: Path,
) -> dict[str, Any]:
    file_manifest = json.loads(file_manifest_path.read_text(encoding="utf-8"))
    if file_manifest.get("repository") != plan.REPO_ID or file_manifest.get("revision") != plan.REVISION:
        raise ValueError("Pinned Rambam source repository/revision mismatch.")
    if file_manifest.get("version_title") != plan.VERSION_TITLE or file_manifest.get("license") != plan.LICENSE:
        raise ValueError("Pinned Rambam edition/license mismatch.")
    files = file_manifest.get("files") or []
    if len(files) != 84 or file_manifest.get("total_bytes") != 7_131_808:
        raise ValueError("Pinned Rambam file count/bytes changed; refusing to proceed.")

    protected_sources = plan.load_sources(source_registry_path, permissions_path)
    public_excerpt_reservations = load_public_excerpt_reservations(public_excerpt_reservations_path)
    stagec_split_hashes = load_stagec_split_hashes(stagec_split_hashes_path)
    stagec_hash_to_splits: dict[str, set[str]] = defaultdict(set)
    for stagec_split, digests in stagec_split_hashes.items():
        for digest in digests:
            stagec_hash_to_splits[digest].add(stagec_split)
    stagec_segment_match_counts: Counter[str] = Counter()
    excerpt_hash_to_ids: dict[str, set[str]] = defaultdict(set)
    for row in public_excerpt_reservations:
        excerpt_hash_to_ids[row["normalized_text_sha256"]].add(row["question_id"])
    gram_to_sources: dict[str, set[str]] = defaultdict(set)
    for source in protected_sources:
        for gram_hash in source["normalized_24gram_sha256s"]:
            gram_to_sources[gram_hash].add(source["source_id"])

    downloaded: list[tuple[dict[str, Any], dict[str, Any]]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(plan.download_one, item, cache_dir) for item in files]
        for future in concurrent.futures.as_completed(futures):
            downloaded.append(future.result())
    downloaded.sort(key=lambda item: item[0]["path"])

    chapter_stats: dict[str, dict[str, Any]] = {}
    source_chapters: dict[str, set[str]] = {source["source_id"]: set() for source in protected_sources}
    source_exact_counts: Counter[str] = Counter()
    source_gram_segment_counts: Counter[str] = Counter()
    hash_owner: dict[str, str] = {}
    union_find = plan.UnionFind()
    total_records = 0
    total_normalized_hashes = 0
    sefer_file_counts: Counter[str] = Counter()

    for file_entry, document in downloaded:
        path = str(file_entry["path"])
        path_parts = Path(path).parts
        try:
            sefer = path_parts[path_parts.index("Mishneh Torah") + 1]
        except (ValueError, IndexError):
            sefer = "unknown"
        sefer_file_counts[sefer] += 1
        for chapter_index, chapter_node in enumerate(document["text"], 1):
            chapter_id = f"{path}#chapter={chapter_index}"
            union_find.add(chapter_id)
            segments = plan.flatten_strings(chapter_node)
            segment_hashes: set[str] = set()
            matched_ids: set[str] = set()
            matched_question_ids: set[str] = set()
            stagec_split_labels: set[str] = set()
            cross_corpus_normalized_hashes: set[str] = set()
            exact_ids: set[str] = set()
            for segment in segments:
                total_records += 1
                raw_hash = plan.sha256(segment)
                normalized = plan.normalize(segment)
                cross_normalized = normalize_public_excerpt(segment)
                if cross_normalized:
                    cross_digest = plan.sha256(cross_normalized)
                    cross_corpus_normalized_hashes.add(cross_digest)
                    matched_labels = stagec_hash_to_splits.get(cross_digest, set())
                    stagec_split_labels.update(matched_labels)
                    for label in matched_labels:
                        stagec_segment_match_counts[label] += 1
                    matched_question_ids.update(excerpt_hash_to_ids.get(cross_digest, ()))
                if normalized:
                    normalized_hash = plan.sha256(normalized)
                    if len(normalized) >= plan.MIN_GRAM:
                        segment_hashes.add(normalized_hash)
                        total_normalized_hashes += 1
                        previous_chapter = hash_owner.get(normalized_hash)
                        if previous_chapter:
                            union_find.union(previous_chapter, chapter_id)
                        else:
                            hash_owner[normalized_hash] = chapter_id
                if raw_hash:
                    for source in protected_sources:
                        if raw_hash == source["source_text_sha256"]:
                            exact_ids.add(source["source_id"])
                            matched_ids.add(source["source_id"])
                            source_exact_counts[source["source_id"]] += 1
                if len(normalized) >= plan.MIN_GRAM:
                    hit_ids: set[str] = set()
                    for gram_hash in plan.normalized_grams(normalized):
                        hit_ids.update(gram_to_sources.get(gram_hash, ()))
                    for source_id in hit_ids:
                        matched_ids.add(source_id)
                        source_gram_segment_counts[source_id] += 1
            for source_id in matched_ids:
                source_chapters[source_id].add(chapter_id)
            chapter_stats[chapter_id] = {
                "path": path,
                "chapter": chapter_index,
                "sefer": sefer,
                "records": len(segments),
                "normalized_segment_hashes": segment_hashes,
                "matched_source_ids": matched_ids,
                "matched_public_excerpt_question_ids": matched_question_ids,
                "stagec_split_labels": stagec_split_labels,
                "cross_corpus_normalized_hashes": cross_corpus_normalized_hashes,
                "exact_source_ids": exact_ids,
            }

    groups_by_root: dict[str, dict[str, Any]] = {}
    for chapter_id, stats in chapter_stats.items():
        root = union_find.find(chapter_id)
        group = groups_by_root.setdefault(root, {
            "root": root,
            "chapters": [],
            "records": 0,
            "sefarim": set(),
            "source_ids": set(),
            "public_excerpt_question_ids": set(),
            "stagec_split_labels": set(),
            "cross_corpus_normalized_hashes": set(),
        })
        group["chapters"].append(chapter_id)
        group["records"] += stats["records"]
        group["sefarim"].add(stats["sefer"])
        group["source_ids"].update(stats["matched_source_ids"])
        group["public_excerpt_question_ids"].update(stats["matched_public_excerpt_question_ids"])
        group["stagec_split_labels"].update(stats["stagec_split_labels"])
        group["cross_corpus_normalized_hashes"].update(stats["cross_corpus_normalized_hashes"])

    public_groups: list[dict[str, Any]] = []
    reserved_groups: list[dict[str, Any]] = []
    for group in groups_by_root.values():
        group["chapters"].sort()
        group["sefarim"] = sorted(group["sefarim"])
        group["source_ids"] = sorted(group["source_ids"])
        group["public_excerpt_question_ids"] = sorted(group["public_excerpt_question_ids"])
        group["stagec_split_labels"] = set(group["stagec_split_labels"])
        group["metric_eligible_source_ids"] = [sid for sid in group["source_ids"] if sid in plan.INDEPENDENT_IDS]
        group["public_overlap_excluded_source_ids"] = [sid for sid in group["source_ids"] if sid in plan.PUBLIC_OVERLAP_IDS]
        if group["source_ids"] or group["public_excerpt_question_ids"]:
            group["split"] = "reserved_holdout"
            reserved_groups.append(group)
        else:
            public_groups.append(group)

    # First allocate unmatched components using the Rambam-specific stratified plan.
    plan.allocate_splits(public_groups)
    public_groups, stagec_alignment_reserved_groups, stagec_alignment_counts = align_public_groups_to_stagec(public_groups)
    reserved_groups.extend(stagec_alignment_reserved_groups)
    public_totals = summarize_public_groups(public_groups)
    reserved_source_ids_found = set().union(*(set(g["source_ids"]) for g in reserved_groups)) if reserved_groups else set()
    missing = sorted(plan.EXPECTED_IDS - reserved_source_ids_found)
    if missing:
        raise ValueError("Protected Rambam sources missing from pinned corpus: " + ", ".join(missing))
    if len(reserved_source_ids_found & plan.INDEPENDENT_IDS) != 7 or len(reserved_source_ids_found & plan.PUBLIC_OVERLAP_IDS) != 2:
        raise ValueError("Expected exact coverage of seven independent and two public-overlap passages.")

    source_report = []
    for source in protected_sources:
        source_id = source["source_id"]
        chapter_ids = sorted(source_chapters[source_id])
        source_report.append({
            "source_id": source_id,
            "reference": source["reference"],
            "metric_eligible": source["metric_eligible"],
            "public_overlap_excluded": source["public_overlap_excluded"],
            "exact_sha256_matched_segment_count": source_exact_counts[source_id],
            "normalized_24gram_matched_segment_count": source_gram_segment_counts[source_id],
            "matched_chapter_count": len(chapter_ids),
            "matched_chapters": chapter_ids,
        })

    public_excerpt_matches: dict[str, list[str]] = {
        row["question_id"]: [] for row in public_excerpt_reservations
    }
    for chapter_id, stats in chapter_stats.items():
        for qid in stats["matched_public_excerpt_question_ids"]:
            public_excerpt_matches[qid].append(chapter_id)
    for qid in public_excerpt_matches:
        public_excerpt_matches[qid] = sorted(set(public_excerpt_matches[qid]))

    # Check split-level normalized uniqueness and protected-source isolation.
    split_hash_sets = {"train": set(), "validation": set(), "test": set()}
    split_record_counts = {"train": 0, "validation": 0, "test": 0}
    split_chapter_counts = {"train": 0, "validation": 0, "test": 0}
    chapter_to_group: dict[str, dict[str, Any]] = {}
    for group in groups_by_root.values():
        for chapter_id in group["chapters"]:
            chapter_to_group[chapter_id] = group
    cross_corpus_hashes_by_rambam_split = {
        split: set() for split in ("train", "validation", "test", "reserved_holdout")
    }
    for chapter_id, stats in chapter_stats.items():
        group = chapter_to_group[chapter_id]
        split = group["split"]
        if split in split_hash_sets:
            split_hash_sets[split].update(stats["normalized_segment_hashes"])
            split_record_counts[split] += stats["records"]
            split_chapter_counts[split] += 1
            if stats["matched_source_ids"]:
                raise ValueError(f"Protected source chapter leaked into public split: {chapter_id}")
        if split in cross_corpus_hashes_by_rambam_split:
            cross_corpus_hashes_by_rambam_split[split].update(stats["cross_corpus_normalized_hashes"])
    split_collisions = {
        "train_validation": len(split_hash_sets["train"] & split_hash_sets["validation"]),
        "train_test": len(split_hash_sets["train"] & split_hash_sets["test"]),
        "validation_test": len(split_hash_sets["validation"] & split_hash_sets["test"]),
    }
    excerpt_hashes = {row["normalized_text_sha256"] for row in public_excerpt_reservations}
    excerpt_hash_leakage = {"train": 0, "validation": 0, "test": 0}
    for file_entry, document in downloaded:
        source_path = str(file_entry["path"])
        for chapter_index, chapter_node in enumerate(document["text"], 1):
            chapter_id = f"{source_path}#chapter={chapter_index}"
            split = chapter_to_group[chapter_id]["split"]
            if split not in excerpt_hash_leakage:
                continue
            for segment in plan.flatten_strings(chapter_node):
                normalized = normalize_public_excerpt(segment)
                if normalized and plan.sha256(normalized) in excerpt_hashes:
                    excerpt_hash_leakage[split] += 1
    if any(excerpt_hash_leakage.values()):
        raise ValueError(f"Public excerpt hash leakage into Train/Validation: {excerpt_hash_leakage}")
    if any(split_collisions.values()):
        raise ValueError(f"Normalized segments cross Rambam public splits: {split_collisions}")

    cross_corpus_leakage = {
        "rambam_train_vs_stagec_validation": len(cross_corpus_hashes_by_rambam_split["train"] & stagec_split_hashes["validation"]),
        "rambam_train_vs_stagec_test": len(cross_corpus_hashes_by_rambam_split["train"] & stagec_split_hashes["test"]),
        "rambam_train_vs_stagec_reserved_holdout": len(cross_corpus_hashes_by_rambam_split["train"] & stagec_split_hashes["reserved_holdout"]),
        "rambam_validation_vs_stagec_train": len(cross_corpus_hashes_by_rambam_split["validation"] & stagec_split_hashes["train"]),
        "rambam_validation_vs_stagec_test": len(cross_corpus_hashes_by_rambam_split["validation"] & stagec_split_hashes["test"]),
        "rambam_validation_vs_stagec_reserved_holdout": len(cross_corpus_hashes_by_rambam_split["validation"] & stagec_split_hashes["reserved_holdout"]),
        "rambam_test_vs_stagec_train": len(cross_corpus_hashes_by_rambam_split["test"] & stagec_split_hashes["train"]),
        "rambam_test_vs_stagec_validation": len(cross_corpus_hashes_by_rambam_split["test"] & stagec_split_hashes["validation"]),
    }
    if any(cross_corpus_leakage.values()):
        raise ValueError(f"Cross-corpus Stage C/Rambam split leakage: {cross_corpus_leakage}")
    cross_corpus_alignment = {
        "stagec_manifest_sha256": hashlib.sha256(stagec_split_hashes_path.read_bytes()).hexdigest(),
        "stagec_split_hash_counts": {split: len(hashes) for split, hashes in stagec_split_hashes.items()},
        "rambam_segment_match_counts_to_stagec_splits": dict(stagec_segment_match_counts),
        "rambam_groups_forced_or_reserved_by_stagec": stagec_alignment_counts,
        "same_split_cross_corpus_duplicate_hash_counts": {
            "train": len(cross_corpus_hashes_by_rambam_split["train"] & stagec_split_hashes["train"]),
            "validation": len(cross_corpus_hashes_by_rambam_split["validation"] & stagec_split_hashes["validation"]),
        },
        "cross_corpus_public_split_leakage_counts": cross_corpus_leakage,
    }

    rows_by_split: dict[str, list[dict[str, Any]]] = {"train": [], "validation": []}
    segment_index = 0
    for file_entry, document in downloaded:
        path = str(file_entry["path"])
        path_parts = Path(path).parts
        work = path_parts[-3] if len(path_parts) >= 3 else Path(path).stem
        sefer = chapter_stats[f"{path}#chapter=1"]["sefer"] if f"{path}#chapter=1" in chapter_stats else "unknown"
        for chapter_index, chapter_node in enumerate(document["text"], 1):
            chapter_id = f"{path}#chapter={chapter_index}"
            group = chapter_to_group[chapter_id]
            split = group["split"]
            if split not in rows_by_split:
                continue
            component_chapters = sorted(group["chapters"])
            for nested_path, text in flatten_with_paths(chapter_node):
                segment_index += 1
                record = make_record(
                    file_entry=file_entry,
                    work=work,
                    sefer=sefer,
                    chapter_index=chapter_index,
                    nested_path=nested_path,
                    text=text,
                    split=split,
                    component_chapters=component_chapters,
                    segment_index=segment_index,
                )
                rows_by_split[split].append(record)

    if len(rows_by_split["train"]) != public_totals["train"]["records"]:
        raise ValueError("Train record count differs from the chapter-group plan.")
    if len(rows_by_split["validation"]) != public_totals["validation"]["records"]:
        raise ValueError("Validation record count differs from the chapter-group plan.")

    protected_leakage = {"train": 0, "validation": 0, "test": 0}
    reserved_component_ids = {
        plan.sha256("\n".join(sorted(group["chapters"])))[:20]
        for group in reserved_groups
    }
    for split in ("train", "validation"):
        for row in rows_by_split[split]:
            if row["source_text_sha256"] in {s["source_text_sha256"] for s in protected_sources}:
                protected_leakage[split] += 1
            if row["split_component_id"] in reserved_component_ids:
                protected_leakage[split] += 1
    if any(protected_leakage.values()):
        raise ValueError(f"Protected source hash/component leakage in Train/Validation: {protected_leakage}")

    source_summary = {
        "repository": plan.REPO_ID,
        "revision": plan.REVISION,
        "version_title": plan.VERSION_TITLE,
        "license": plan.LICENSE,
        "language": plan.LANGUAGE,
        "main_text_file_count": len(downloaded),
        "main_text_total_bytes": sum(int(entry.get("size", 0)) for entry, _ in downloaded),
        "main_text_chapter_count": len(chapter_stats),
        "main_text_segment_count": total_records,
        "normalized_segment_hash_count": total_normalized_hashes,
        "unique_normalized_segment_count": len(hash_owner),
        "connected_chapter_group_count": len(groups_by_root),
        "cross_chapter_duplicate_link_count": len(chapter_stats) - len(groups_by_root),
        "per_sefer_file_counts": dict(sefer_file_counts),
    }
    return write_train_validation_artifact(
        output_dir=output_dir,
        rows_by_split=rows_by_split,
        source=source_summary,
        split_counts={
            split: {"records": public_totals[split]["records"],
                    "chapters": public_totals[split]["chapters"],
                    "groups": public_totals[split]["groups"]}
            for split in ("train", "validation", "test")
        },
        reserved_groups=reserved_groups,
        source_report=source_report,
        protected_sources=protected_sources,
        public_excerpt_reservations=public_excerpt_reservations,
        public_excerpt_matches=public_excerpt_matches,
        cross_corpus_alignment=cross_corpus_alignment,
        leakage={
            "protected_source_chapters_in_public_splits": {
                "train": 0, "validation": 0, "test": 0
            },
            "normalized_segment_collisions_across_public_splits": split_collisions,
            "public_excerpt_hash_leakage_counts": excerpt_hash_leakage,
            "cross_corpus_public_split_leakage_counts": cross_corpus_leakage,
        },
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file-manifest", type=Path, required=True)
    parser.add_argument("--source-registry", type=Path, required=True)
    parser.add_argument("--permissions", type=Path, required=True)
    parser.add_argument("--public-excerpt-reservations", type=Path, required=True)
    parser.add_argument("--stagec-split-hashes", type=Path, required=True)
    parser.add_argument("--cache-dir", type=Path, default=Path("build/rambam-source-cache"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    manifest = build(
        file_manifest_path=args.file_manifest,
        source_registry_path=args.source_registry,
        permissions_path=args.permissions,
        public_excerpt_reservations_path=args.public_excerpt_reservations,
        stagec_split_hashes_path=args.stagec_split_hashes,
        cache_dir=args.cache_dir,
        output_dir=args.output,
    )
    print(json.dumps({
        "status": "train_validation_only_built",
        "train_records": manifest["train_records"],
        "validation_records": manifest["validation_records"],
        "test_records_withheld": manifest["test_records_withheld"],
        "reserved_holdout_records_withheld": manifest["reserved_holdout_records_withheld"],
        "reserved_holdout_chapters_withheld": manifest["reserved_holdout_chapters_withheld"],
        "reserved_holdout_components_withheld": manifest["reserved_holdout_components_withheld"],
        "protected_sources": manifest["private_source_count"],
        "metric_eligible_private_sources": manifest["metric_eligible_private_source_count"],
        "public_overlap_exclusions": manifest["public_overlap_excluded_private_source_count"],
        "public_excerpt_reservations": manifest["public_excerpt_question_reservations_total"],
        "public_excerpt_matches_found": manifest["public_excerpt_question_matches_found"],
        "cross_corpus_alignment": manifest["cross_corpus_alignment"],
        "blind_questions_created": False,
        "answer_key_created": False,
        "training_started": False,
        "model_weights_changed": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
