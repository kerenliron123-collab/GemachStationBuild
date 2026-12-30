#!/usr/bin/env python3
"""Build a hash-only, plan-only split reservation for the complete Rambam corpus.

Downloads only the pinned public Hebrew Wikisource Mishneh Torah main-text
files. It never creates a dataset, Blind packet, answer key, inference result,
or training artifact. Each chapter is an atomic split unit; normalized
duplicate segments connect chapters before the holdout is applied.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

REPO_ID = "Sefaria/database_export"
REVISION = "bcae86630cee5a81feb9126d7e60142468188465"
VERSION_TITLE = "Wikisource Mishneh Torah"
LICENSE = "CC-BY-SA"
LANGUAGE = "he"

INDEPENDENT_IDS = {
    "rambam-3b2155fcce1a08a3bf5b",
    "rambam-e26d206d4963e10b2a84",
    "rambam-blind-candidate-a0d544e383d1e2b6",
    "rambam-blind-candidate-43e36d5e6f303e1f",
    "rambam-blind-candidate-083293f8be904467",
    "rambam-blind-candidate-6fb399c862a6ae40",
    "rambam-blind-candidate-fa9192b3ab190f5f",
}
PUBLIC_OVERLAP_IDS = {
    "rambam-cbd2cd997cb2aad9034c",
    "rambam-01d3a81648ce5276f727",
}
EXPECTED_IDS = INDEPENDENT_IDS | PUBLIC_OVERLAP_IDS
MIN_GRAM = 24


def sha256(value: bytes | str) -> str:
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def normalize(value: str) -> str:
    value = value.replace("\u05f3", "'").replace("\u05f4", '"')
    value = __import__("unicodedata").normalize("NFKC", value).casefold()
    value = re.sub(r"\p{M}", "", value) if False else value
    # Hebrew vowel/cantillation marks and Unicode punctuation/symbols.
    value = "".join(ch for ch in value if not __import__("unicodedata").category(ch).startswith("M"))
    value = "".join(" " if __import__("unicodedata").category(ch)[0] in ("P", "S") else ch for ch in value)
    return " ".join(value.split())


def normalized_grams(value: str) -> set[str]:
    if len(value) < MIN_GRAM:
        return set()
    return {sha256(value[i:i + MIN_GRAM]) for i in range(len(value) - MIN_GRAM + 1)}


def load_js_registry(path: Path) -> list[dict[str, Any]]:
    source = path.read_text(encoding="utf-8")
    start = source.find("Object.freeze(")
    if start < 0:
        raise ValueError("Source-preservation registry has no Object.freeze array.")
    array_start = source.find("[", start)
    rows, _ = json.JSONDecoder().raw_decode(source[array_start:])
    if not isinstance(rows, list):
        raise ValueError("Source-preservation registry does not contain an array.")
    return rows


def load_sources(registry_path: Path, permissions_path: Path) -> list[dict[str, Any]]:
    registry = load_js_registry(registry_path)
    by_id = {str(row.get("source_id", "")): row for row in registry}
    permissions = json.loads(permissions_path.read_text(encoding="utf-8")).get("permissions", [])
    permission_by_id = {str(row.get("source_id", "")): row for row in permissions}
    if not EXPECTED_IDS.issubset(by_id) or not EXPECTED_IDS.issubset(permission_by_id):
        raise ValueError("The exact nine Rambam permission/source IDs are not all present.")
    sources = []
    for source_id in sorted(EXPECTED_IDS):
        row = by_id[source_id]
        permission = permission_by_id[source_id]
        source_text = row.get("source_text")
        if not isinstance(source_text, str) or not source_text.strip():
            raise ValueError(f"Source text missing for {source_id}.")
        if sha256(source_text) != row.get("source_text_sha256"):
            raise ValueError(f"Preserved source SHA-256 mismatch for {source_id}.")
        if row.get("version_title") != VERSION_TITLE or row.get("license") != LICENSE:
            raise ValueError(f"Unexpected edition/license for {source_id}.")
        checks = row.get("source_checks") or {}
        if any(checks.get(key) is not True for key in (
            "reference_checked", "edition_checked", "source_text_checked",
            "license_checked", "attribution_checked"
        )):
            raise ValueError(f"Source metadata verification incomplete for {source_id}.")
        if permission.get("permission_status") != "approved":
            raise ValueError(f"Source permission is not approved for {source_id}.")
        if permission.get("usage_scope") != "private_blind_evaluation_only":
            raise ValueError(f"Unexpected permission scope for {source_id}.")
        for flag in ("runtime_retrieval_allowed", "sft_eligible", "lora_eligible",
                     "model_rewrite_allowed", "model_weights_update_allowed"):
            if permission.get(flag) is not False:
                raise ValueError(f"Permission flag {flag} must remain false for {source_id}.")
        sources.append({
            "source_id": source_id,
            "reference": row.get("reference"),
            "source_text": source_text,
            "source_text_sha256": row["source_text_sha256"],
            "normalized_text": normalize(source_text),
            "normalized_24gram_sha256s": normalized_grams(normalize(source_text)),
            "metric_eligible": source_id in INDEPENDENT_IDS,
            "public_overlap_excluded": source_id in PUBLIC_OVERLAP_IDS,
            "version_title": row.get("version_title"),
            "license": row.get("license"),
            "source_url": row.get("source_url"),
        })
    return sources


def download_one(entry: dict[str, Any], cache_dir: Path) -> tuple[dict[str, Any], dict[str, Any]]:
    path = str(entry["path"])
    encoded_path = urllib.parse.quote(path, safe="/")
    url = f"https://huggingface.co/{REPO_ID}/resolve/{REVISION}/{encoded_path}"
    target = cache_dir / (sha256(path) + ".json")
    if not target.exists():
        last_error: Exception | None = None
        for attempt in range(6):
            try:
                request = urllib.request.Request(
                    url,
                    headers={"User-Agent": "GemachStation-Rambam-Holdout-Plan/1.0"}
                )
                with urllib.request.urlopen(request, timeout=60) as response:
                    payload = response.read()
                break
            except Exception as exc:
                last_error = exc
                if isinstance(exc, urllib.error.HTTPError) and exc.code not in (429, 500, 502, 503, 504):
                    raise
                time.sleep(min(2 ** attempt, 20))
        else:
            raise RuntimeError(f"Unable to download pinned source file {path}: {last_error}")
        git_blob_sha1 = hashlib.sha1(b"blob " + str(len(payload)).encode("ascii") + b"\0" + payload).hexdigest()
        if git_blob_sha1 != entry.get("oid"):
            raise ValueError(f"Pinned Git blob SHA-1 mismatch for {path}.")
        if len(payload) != int(entry.get("size", -1)):
            raise ValueError(f"Pinned source size mismatch for {path}.")
        cache_dir.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
    else:
        payload = target.read_bytes()
        git_blob_sha1 = hashlib.sha1(b"blob " + str(len(payload)).encode("ascii") + b"\0" + payload).hexdigest()
        if git_blob_sha1 != entry.get("oid"):
            raise ValueError(f"Cached source Git blob SHA-1 mismatch for {path}.")
    document = json.loads(payload)
    if document.get("versionTitle") != VERSION_TITLE:
        raise ValueError(f"Version title mismatch in {path}.")
    if document.get("license") != LICENSE or document.get("language") != LANGUAGE:
        raise ValueError(f"License/language mismatch in {path}.")
    if not isinstance(document.get("text"), list):
        raise ValueError(f"Missing text structure in {path}.")
    return entry, document


def flatten_strings(node: Any) -> list[str]:
    if isinstance(node, str):
        return [node] if node.strip() else []
    if isinstance(node, list):
        result: list[str] = []
        for item in node:
            result.extend(flatten_strings(item))
        return result
    return []


class UnionFind:
    def __init__(self) -> None:
        self.parent: dict[str, str] = {}

    def add(self, value: str) -> None:
        self.parent.setdefault(value, value)

    def find(self, value: str) -> str:
        parent = self.parent[value]
        if parent != value:
            self.parent[value] = self.find(parent)
        return self.parent[value]

    def union(self, left: str, right: str) -> None:
        self.add(left)
        self.add(right)
        a, b = self.find(left), self.find(right)
        if a != b:
            low, high = sorted((a, b))
            self.parent[high] = low


def allocate_splits(groups: list[dict[str, Any]]) -> tuple[dict[str, dict[str, int]], dict[str, list[dict[str, Any]]]]:
    by_sefer: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for group in groups:
        if len(group["sefarim"]) == 1:
            stratum = group["sefarim"][0]
        else:
            stratum = "__cross_sefer__"
        by_sefer[stratum].append(group)

    totals = {
        split: {"records": 0, "chapters": 0, "groups": 0}
        for split in ("train", "validation", "test", "reserved_holdout")
    }
    by_sefer_summary: dict[str, dict[str, int]] = {}
    for sefer, members in sorted(by_sefer.items()):
        members.sort(key=lambda group: sha256(group["root"]))
        total_records = sum(group["records"] for group in members)
        cumulative = 0
        counts = {"train": 0, "validation": 0, "test": 0, "chapters": 0, "groups": len(members)}
        for group in members:
            midpoint_ratio = (cumulative + group["records"] / 2) / max(total_records, 1)
            split = "train" if midpoint_ratio < 0.80 else "validation" if midpoint_ratio < 0.90 else "test"
            group["split"] = split
            totals[split]["records"] += group["records"]
            totals[split]["chapters"] += len(group["chapters"])
            totals[split]["groups"] += 1
            counts[split] += group["records"]
            counts["chapters"] += len(group["chapters"])
            cumulative += group["records"]
        by_sefer_summary[sefer] = counts
    return totals, by_sefer_summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file-manifest", type=Path, required=True)
    parser.add_argument("--source-registry", type=Path, required=True)
    parser.add_argument("--permissions", type=Path, required=True)
    parser.add_argument("--cache-dir", type=Path, default=Path("build/rambam-source-cache"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    manifest = json.loads(args.file_manifest.read_text(encoding="utf-8"))
    if manifest.get("repository") != REPO_ID or manifest.get("revision") != REVISION:
        raise ValueError("Source file manifest repository/revision does not match the pinned target.")
    if manifest.get("version_title") != VERSION_TITLE or manifest.get("license") != LICENSE:
        raise ValueError("Source file manifest version/license is not the approved edition.")
    files = manifest.get("files") or []
    if len(files) != 84 or manifest.get("total_bytes") != 7_131_808:
        raise ValueError("Pinned main-text file manifest count/bytes changed; refusing to proceed.")

    sources = load_sources(args.source_registry, args.permissions)
    source_by_id = {row["source_id"]: row for row in sources}
    gram_to_sources: dict[str, set[str]] = defaultdict(set)
    for source in sources:
        for gram_hash in source["normalized_24gram_sha256s"]:
            gram_to_sources[gram_hash].add(source["source_id"])

    downloaded: list[tuple[dict[str, Any], dict[str, Any]]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(download_one, item, args.cache_dir) for item in files]
        for future in concurrent.futures.as_completed(futures):
            downloaded.append(future.result())
    downloaded.sort(key=lambda item: item[0]["path"])

    chapter_stats: dict[str, dict[str, Any]] = {}
    source_chapters: dict[str, set[str]] = {source["source_id"]: set() for source in sources}
    source_exact_counts: Counter[str] = Counter()
    source_gram_segment_counts: Counter[str] = Counter()
    hash_owner: dict[str, str] = {}
    union_find = UnionFind()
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
            segments = flatten_strings(chapter_node)
            segment_hashes: set[str] = set()
            matched_ids: set[str] = set()
            exact_ids: set[str] = set()
            for segment in segments:
                total_records += 1
                raw_hash = sha256(segment)
                normalized = normalize(segment)
                if normalized:
                    normalized_hash = sha256(normalized)
                    if len(normalized) >= MIN_GRAM:
                        segment_hashes.add(normalized_hash)
                        total_normalized_hashes += 1
                        previous_chapter = hash_owner.get(normalized_hash)
                        if previous_chapter:
                            union_find.union(previous_chapter, chapter_id)
                        else:
                            hash_owner[normalized_hash] = chapter_id
                for source in sources:
                    if raw_hash == source["source_text_sha256"]:
                        exact_ids.add(source["source_id"])
                        matched_ids.add(source["source_id"])
                        source_exact_counts[source["source_id"]] += 1
                if len(normalized) >= MIN_GRAM:
                    grams = normalized_grams(normalized)
                    hit_ids: set[str] = set()
                    for gram_hash in grams:
                        hit_ids.update(gram_to_sources.get(gram_hash, set()))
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
                "exact_source_ids": exact_ids,
            }

    # Rebuild connected chapter groups after all duplicate-segment unions.
    groups_by_root: dict[str, dict[str, Any]] = {}
    for chapter_id, stats in chapter_stats.items():
        root = union_find.find(chapter_id)
        group = groups_by_root.setdefault(root, {
            "root": root,
            "chapters": [],
            "records": 0,
            "sefarim": set(),
            "source_ids": set(),
        })
        group["chapters"].append(chapter_id)
        group["records"] += stats["records"]
        group["sefarim"].add(stats["sefer"])
        group["source_ids"].update(stats["matched_source_ids"])

    groups = []
    reserved_groups = []
    for group in groups_by_root.values():
        group["chapters"].sort()
        group["sefarim"] = sorted(group["sefarim"])
        group["source_ids"] = sorted(group["source_ids"])
        group["metric_eligible_source_ids"] = [sid for sid in group["source_ids"] if sid in INDEPENDENT_IDS]
        group["public_overlap_excluded_source_ids"] = [sid for sid in group["source_ids"] if sid in PUBLIC_OVERLAP_IDS]
        if group["source_ids"]:
            group["split"] = "reserved_holdout"
            reserved_groups.append(group)
        else:
            groups.append(group)

    # groups list above is intentionally only for public splits; reserved groups stay separate.
    public_totals, per_sefer = allocate_splits(groups)
    reserved_records = sum(group["records"] for group in reserved_groups)
    reserved_chapters = sum(len(group["chapters"]) for group in reserved_groups)
    reserved_source_ids_found = set().union(*(set(group["source_ids"]) for group in reserved_groups)) if reserved_groups else set()

    source_report = []
    for source in sources:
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

    missing = sorted(EXPECTED_IDS - reserved_source_ids_found)
    if missing:
        raise ValueError("One or more protected Rambam sources were not found in the full pinned corpus: " + ", ".join(missing))
    if len(reserved_source_ids_found & INDEPENDENT_IDS) != 7 or len(reserved_source_ids_found & PUBLIC_OVERLAP_IDS) != 2:
        raise ValueError("The 7 independent and 2 public-overlap source coverage checks did not pass.")

    # Validate no normalized duplicate segment group is split across public splits.
    split_hash_sets = {"train": set(), "validation": set(), "test": set()}
    split_chapter_sets = {"train": set(), "validation": set(), "test": set()}
    for chapter_id, stats in chapter_stats.items():
        root = union_find.find(chapter_id)
        group = groups_by_root[root]
        split = group.get("split")
        if split in split_hash_sets:
            split_hash_sets[split].update(stats["normalized_segment_hashes"])
            split_chapter_sets[split].add(chapter_id)
    split_collisions = {
        "train_validation": len(split_hash_sets["train"] & split_hash_sets["validation"]),
        "train_test": len(split_hash_sets["train"] & split_hash_sets["test"]),
        "validation_test": len(split_hash_sets["validation"] & split_hash_sets["test"]),
    }
    if any(split_collisions.values()):
        raise ValueError(f"Normalized segment duplicates cross public splits: {split_collisions}")
    protected_leakage = {
        split: 0 for split in ("train", "validation", "test")
    }
    for chapter_id, stats in chapter_stats.items():
        root = union_find.find(chapter_id)
        group = groups_by_root[root]
        split = group.get("split")
        if split in protected_leakage and stats["matched_source_ids"]:
            protected_leakage[split] += 1
    if any(protected_leakage.values()):
        raise ValueError(f"Protected Rambam source leakage into public splits: {protected_leakage}")

    output = {
        "schema_version": "rambam-separate-holdout-plan-v1",
        "status": "plan_only_passed",
        "source": {
            "repository": REPO_ID,
            "revision": REVISION,
            "version_title": VERSION_TITLE,
            "license": LICENSE,
            "language": LANGUAGE,
            "main_text_file_count": len(downloaded),
            "main_text_total_bytes": sum(int(f.get("size", 0)) for f, _ in downloaded),
            "main_text_chapter_count": len(chapter_stats),
            "main_text_segment_count": total_records,
            "normalized_segment_hash_count": total_normalized_hashes,
            "unique_normalized_segment_count": len(hash_owner),
            "connected_chapter_group_count": len(groups_by_root),
            "cross_chapter_duplicate_link_count": len(chapter_stats) - len(groups_by_root),
            "per_sefer_file_counts": dict(sefer_file_counts),
        },
        "protected_sources": {
            "total": 9,
            "independent_metric_sources": 7,
            "public_overlap_excluded_sources": 2,
            "all_nine_found_in_pinned_full_corpus": True,
            "source_report": source_report,
        },
        "split_plan": {
            "train": public_totals["train"],
            "validation": public_totals["validation"],
            "test": public_totals["test"],
            "reserved_holdout": {
                "groups": len(reserved_groups),
                "chapters": reserved_chapters,
                "records": reserved_records,
                "independent_source_ids": sorted(reserved_source_ids_found & INDEPENDENT_IDS),
                "public_overlap_excluded_source_ids": sorted(reserved_source_ids_found & PUBLIC_OVERLAP_IDS),
            },
            "per_sefer": per_sefer,
        },
        "isolation_checks": {
            "source_exact_sha256_or_normalized_24gram_coverage": "9/9",
            "whole_connected_chapter_groups_reserved": True,
            "protected_source_chapters_in_train_validation_test": protected_leakage,
            "normalized_segment_collisions_across_public_splits": split_collisions,
        },
        "policy": {
            "corpus_files_written": False,
            "blind_questions_created": False,
            "blind_packet_created": False,
            "answer_key_downloaded": False,
            "answer_key_opened": False,
            "inference_run": False,
            "scoring_run": False,
            "training_started": False,
            "trainer_or_optimizer_created": False,
            "adapter_created": False,
            "model_weights_changed": False,
            "source_texts_in_report": False,
        },
        "caveats": [
            "This is a chapter-level plan only; no Train/Validation/Test files were written.",
            "All chapters containing any of the nine protected passages, plus every chapter connected by an identical normalized segment, are reserved as one component.",
            "The two public-overlap exclusions are reserved for split hygiene but are not metric-eligible sources.",
            "This mechanical audit does not replace source owner approval or human semantic review.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": output["status"],
        "main_text_files": output["source"]["main_text_file_count"],
        "chapters": output["source"]["main_text_chapter_count"],
        "segments": output["source"]["main_text_segment_count"],
        "independent_sources_found": len(reserved_source_ids_found & INDEPENDENT_IDS),
        "public_overlap_sources_reserved": len(reserved_source_ids_found & PUBLIC_OVERLAP_IDS),
        "reserved_chapters": reserved_chapters,
        "reserved_records": reserved_records,
        "public_splits": {k: v["records"] for k, v in public_totals.items()},
        "normalized_split_collisions": split_collisions,
        "answer_key_opened": False,
        "blind_packet_created": False,
        "training_started": False,
        "model_weights_changed": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
