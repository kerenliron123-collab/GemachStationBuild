#!/usr/bin/env python3
"""Build a research-only Train/Validation repartition candidate.

Downloads and reads only the historical Train/Validation corpus and public blind
questions. It never opens or downloads the blind answer key and never builds a
blind packet, runs inference, or trains/changes model weights.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import html
import json
import shutil
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
PERMISSIONS_PATH = ROOT / "lab/sentence_learning/blind_evaluation_source_permissions.json"
SOURCE_REGISTRY_PATH = ROOT / "lab/sentence_learning/approved_exact_source_preservation_data.js"
EXCLUSIONS_PATH = ROOT / "lab/sentence_learning/blind_public_question_collision_exclusions_2026-12-30.json"
CANDIDATE_REQUESTS_PATH = ROOT / "lab/sentence_learning/blind_evaluation_split_clean_candidate_requests.jsonl"
MIN_SHARED_CHARS = 24


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normalize_content(value: str) -> str:
    value = html.unescape(unicodedata.normalize("NFKC", value)).casefold()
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


def ngrams(value: str, size: int = MIN_SHARED_CHARS) -> set[str]:
    if len(value) < size:
        return set()
    return {value[i:i + size] for i in range(len(value) - size + 1)}


def load_js_records(path: Path) -> list[dict[str, Any]]:
    source = path.read_text(encoding="utf-8")
    marker = "Object.freeze("
    start = source.find(marker)
    if start < 0:
        raise ValueError("Source-preservation JS registry has no Object.freeze array.")
    array_start = source.find("[", start + len(marker))
    if array_start < 0:
        raise ValueError("Source-preservation JS registry has no records array.")
    records, _ = json.JSONDecoder().raw_decode(source[array_start:])
    if not isinstance(records, list):
        raise ValueError("Source-preservation registry must contain an array.")
    return records


def load_source_permissions() -> tuple[list[dict[str, Any]], dict[str, str]]:
    permission_doc = json.loads(PERMISSIONS_PATH.read_text(encoding="utf-8"))
    permissions = permission_doc.get("permissions")
    if not isinstance(permissions, list):
        raise ValueError("Blind-evaluation permission registry is malformed.")
    preservation = load_js_records(SOURCE_REGISTRY_PATH)
    preservation_by_id = {str(row.get("source_id", "")): row for row in preservation}
    source_text_by_id: dict[str, str] = {}
    for permission in permissions:
        source_id = str(permission.get("source_id", ""))
        record = preservation_by_id.get(source_id)
        if not record:
            raise ValueError(f"Missing exact-source-preservation record for {source_id}.")
        source_text = record.get("source_text")
        digest = sha256_text(source_text) if isinstance(source_text, str) else ""
        if not source_text or digest != permission.get("source_text_sha256") or digest != record.get("source_text_sha256"):
            raise ValueError(f"Exact source text/SHA-256 mismatch for {source_id}.")
        if permission.get("permission_status") != "approved" or permission.get("approved_by") != "user_explicit_blind_evaluation_approval":
            raise ValueError(f"Source {source_id} has no active explicit blind-evaluation approval.")
        if permission.get("usage_scope") != "private_blind_evaluation_only" or permission.get("blind_evaluation_allowed") is not True:
            raise ValueError(f"Source {source_id} is not approved for private blind evaluation.")
        if any(permission.get(flag) is not False for flag in (
            "runtime_retrieval_allowed", "sft_eligible", "lora_eligible",
            "model_rewrite_allowed", "model_weights_update_allowed"
        )):
            raise ValueError(f"Source {source_id} unexpectedly enables another permission scope.")
        source_text_by_id[source_id] = source_text
    if len(permissions) != 22:
        raise ValueError(f"Expected 22 active source-specific permissions, found {len(permissions)}.")
    return permissions, source_text_by_id


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if line.strip():
                value = json.loads(line)
                if not isinstance(value, dict):
                    raise ValueError(f"Non-object JSONL row at {path}:{line_number}.")
                rows.append(value)
    return rows


def write_gzip_jsonl(path: Path, rows: list[dict[str, Any]]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()
    with path.open("wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0, compresslevel=9) as zipped:
            for row in rows:
                line = (json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
                zipped.write(line)
                digest.update(line)
    return digest.hexdigest()


def find_corpus_files(corpus_dir: Path) -> tuple[Path, Path, Path]:
    manifest_path = next(iter(corpus_dir.rglob("manifest.json")), None)
    train_path = next(iter(corpus_dir.rglob("train.jsonl.gz")), None)
    validation_path = next(iter(corpus_dir.rglob("validation.jsonl.gz")), None)
    if not manifest_path or not train_path or not validation_path:
        raise FileNotFoundError("Historical corpus ZIP must contain manifest.json, train.jsonl.gz and validation.jsonl.gz.")
    return manifest_path, train_path, validation_path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus-dir", type=Path, required=True)
    parser.add_argument("--questions-file", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    permissions, source_text_by_id = load_source_permissions()
    exclusions = json.loads(EXCLUSIONS_PATH.read_text(encoding="utf-8"))
    affected_ids = set(exclusions.get("affected_question_ids", []))
    if len(affected_ids) != 8:
        raise ValueError(f"Expected 8 specifically excluded public excerpt IDs, found {len(affected_ids)}.")

    questions = read_jsonl(args.questions_file)
    question_by_id = {str(row.get("question_id", "")): row for row in questions}
    if not affected_ids.issubset(question_by_id):
        raise ValueError("One or more affected public question IDs are missing from the public questions artifact.")
    affected_questions: dict[str, str] = {}
    for question_id in sorted(affected_ids):
        row = question_by_id[question_id]
        if row.get("question_type") != "reference_lookup_exact_excerpt":
            raise ValueError(f"Affected question {question_id} is not an exact-excerpt question.")
        question = row.get("question")
        if not isinstance(question, str) or "\n" not in question:
            raise ValueError(f"Affected question {question_id} has no excerpt body.")
        affected_questions[question_id] = question.split("\n", 1)[1]

    manifest_path, train_path, validation_path = find_corpus_files(args.corpus_dir)
    old_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    rows: list[dict[str, Any]] = []
    original_order: dict[str, int] = {}
    for split, path in (("train", train_path), ("validation", validation_path)):
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                row = json.loads(line)
                if row.get("split") != split:
                    raise ValueError(f"Unexpected split value inside {path}.")
                record_id = str(row.get("record_id", ""))
                if not record_id or record_id in original_order:
                    raise ValueError("Corpus contains missing or duplicate record_id.")
                if sha256_text(row["text"]) != row.get("text_sha256"):
                    raise ValueError(f"Raw text SHA mismatch for record {record_id}.")
                original_order[record_id] = len(rows)
                rows.append(row)
    if len(rows) != 114019:
        raise ValueError(f"Historical Train/Validation row count changed: expected 114019, found {len(rows)}.")

    source_norms = {source_id: normalize_content(text) for source_id, text in source_text_by_id.items()}
    excerpt_norms = {question_id: normalize_content(text) for question_id, text in affected_questions.items()}
    source_grams = {source_id: ngrams(value) for source_id, value in source_norms.items()}
    excerpt_grams = {question_id: ngrams(value) for question_id, value in excerpt_norms.items()}
    short_source_norms = {value for value in source_norms.values() if 0 < len(value) < MIN_SHARED_CHARS}
    short_excerpt_norms = {value for value in excerpt_norms.values() if 0 < len(value) < MIN_SHARED_CHARS}
    all_source_grams = set().union(*source_grams.values())
    all_excerpt_grams = set().union(*excerpt_grams.values())

    component_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    source_hit_components: set[str] = set()
    excerpt_hit_components: set[str] = set()
    normalized_by_record: dict[str, str] = {}
    for row in rows:
        component_id = str(row.get("split_component_id", ""))
        if not component_id:
            raise ValueError("A source row is missing split_component_id.")
        component_rows[component_id].append(row)
        normalized = normalize_content(row["text"])
        normalized_by_record[row["record_id"]] = normalized
        row_grams = ngrams(normalized)
        if (row_grams & all_source_grams) or normalized in short_source_norms:
            source_hit_components.add(component_id)
        if (row_grams & all_excerpt_grams) or normalized in short_excerpt_norms:
            excerpt_hit_components.add(component_id)

    # Connect original split components that contain identical normalized text.
    parent = {component_id: component_id for component_id in component_rows}
    def find(value: str) -> str:
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = parent[value]
        return value
    def union(left: str, right: str) -> None:
        left_root, right_root = find(left), find(right)
        if left_root != right_root:
            parent[max(left_root, right_root)] = min(left_root, right_root)

    components_by_normalized_text: dict[str, list[str]] = defaultdict(list)
    for row in rows:
        components_by_normalized_text[sha256_text(normalized_by_record[row["record_id"]])].append(row["split_component_id"])
    for component_ids in components_by_normalized_text.values():
        unique = sorted(set(component_ids))
        for component_id in unique[1:]:
            union(unique[0], component_id)

    grouped_rows: dict[str, list[dict[str, Any]]] = defaultdict(list)
    grouped_component_ids: dict[str, set[str]] = defaultdict(set)
    for component_id, component_records in component_rows.items():
        root = find(component_id)
        grouped_component_ids[root].add(component_id)
        grouped_rows[root].extend(component_records)
    reserved_roots = {find(component_id) for component_id in source_hit_components | excerpt_hit_components}

    final_rows: dict[str, list[dict[str, Any]]] = {"train": [], "validation": []}
    moves: Counter[tuple[str, str]] = Counter()
    assigned_component_roots: dict[str, str] = {}
    for root, members in grouped_rows.items():
        if root in reserved_roots:
            continue
        votes = Counter(row["split"] for row in members)
        if set(votes) - {"train", "validation"}:
            raise ValueError(f"Unexpected split labels in connected component: {votes}.")
        target = "train" if votes["train"] >= votes["validation"] else "validation"
        assigned_component_roots[root] = target
        for row in members:
            if row["split"] != target:
                moves[(row["split"], target)] += 1
            updated = dict(row)
            updated["split"] = target
            final_rows[target].append(updated)

    for split in final_rows:
        final_rows[split].sort(key=lambda row: original_order[row["record_id"]])

    train_norm_hashes = {sha256_text(normalize_content(row["text"])) for row in final_rows["train"]}
    validation_norm_hashes = {sha256_text(normalize_content(row["text"])) for row in final_rows["validation"]}
    normalized_leakage = len(train_norm_hashes & validation_norm_hashes)
    train_raw_hashes = {row["text_sha256"] for row in final_rows["train"]}
    validation_raw_hashes = {row["text_sha256"] for row in final_rows["validation"]}
    raw_leakage = len(train_raw_hashes & validation_raw_hashes)

    # Verify all protected source and public excerpt content is absent at the 24-gram threshold.
    residual_source_hits = 0
    residual_excerpt_hits = 0
    for row in final_rows["train"] + final_rows["validation"]:
        value = normalize_content(row["text"])
        row_grams = ngrams(value)
        if (row_grams & all_source_grams) or value in short_source_norms:
            residual_source_hits += 1
        if (row_grams & all_excerpt_grams) or value in short_excerpt_norms:
            residual_excerpt_hits += 1

    if (len(source_hit_components), len(excerpt_hit_components), len(source_hit_components | excerpt_hit_components)) != (39, 36, 75):
        raise ValueError("Protected source/excerpt component counts do not match the independently audited candidate plan.")
    if (sum(len(component_rows[cid]) for cid in source_hit_components | excerpt_hit_components)) != 1736:
        raise ValueError("Reserved row count does not match the independently audited candidate plan.")
    if (len(final_rows["train"]), len(final_rows["validation"])) != (100029, 12254):
        raise ValueError("Candidate split sizes do not match the independently audited candidate plan.")
    if normalized_leakage or raw_leakage or residual_source_hits or residual_excerpt_hits:
        raise ValueError("Candidate failed normalized/raw split-isolation or protected-content exclusion checks.")
    if (moves[("train", "validation")], moves[("validation", "train")]) != (40, 80):
        raise ValueError("Candidate movement counts do not match the independently audited candidate plan.")

    # Measure which already-approved sources have any public-excerpt collision.
    public_excerpt_rows = [
        row for row in questions
        if row.get("question_type") == "reference_lookup_exact_excerpt"
    ]
    public_excerpt_norms = [normalize_content(str(row.get("question", "")).split("\n", 1)[-1]) for row in public_excerpt_rows]
    public_question_overlap: dict[str, list[str]] = {}
    for permission in permissions:
        source_id = permission["source_id"]
        source_value = source_norms[source_id]
        source_value_grams = source_grams[source_id]
        collisions: list[str] = []
        for question_row, question_value in zip(public_excerpt_rows, public_excerpt_norms):
            if (source_value_grams and (source_value_grams & ngrams(question_value))) or (
                0 < len(source_value) < MIN_SHARED_CHARS and source_value == question_value
            ):
                collisions.append(str(question_row["question_id"]))
        public_question_overlap[source_id] = collisions

    clean_permissions = []
    blocked_permissions = []
    for permission in permissions:
        source_id = permission["source_id"]
        hits = public_question_overlap[source_id]
        split_record = {
            "source_id": source_id,
            "source_approval_id": permission["source_approval_id"],
            "source_text_sha256": permission["source_text_sha256"],
            "reference": permission["reference"],
            "split_clean": not hits,
            "max_train_shared_chars": 0,
            "max_validation_shared_chars": 0,
            # 24 is the confirmed lower-bound threshold when a collision exists.
            "max_public_question_shared_chars": MIN_SHARED_CHARS if hits else 0,
            "public_question_collision_ids": hits,
            "overlap_measure_note": "24 means at least 24 contiguous normalized characters were confirmed; exact maximum length is not calculated. The validator uses only the 24-character threshold."
        }
        (clean_permissions if not hits else blocked_permissions).append(split_record)

    if len(clean_permissions) != 20 or len(blocked_permissions) != 2:
        raise ValueError(
            f"Expected 20 sources clean against public excerpt questions and 2 blocked; got {len(clean_permissions)} and {len(blocked_permissions)}."
        )
    if sum(len(public_question_overlap[p["source_id"]]) for p in permissions) != 7:
        raise ValueError("Public source/question collision count does not match the candidate audit (expected 7 question links).")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    train_digest = write_gzip_jsonl(args.output_dir / "train.jsonl.gz", final_rows["train"])
    validation_digest = write_gzip_jsonl(args.output_dir / "validation.jsonl.gz", final_rows["validation"])
    new_manifest = dict(old_manifest)
    new_manifest["schema_version"] = "torah-clean-repartition-candidate-v1"
    new_manifest["included_deduplicated_records"] = len(final_rows["train"]) + len(final_rows["validation"])
    new_manifest["split_record_counts"] = {
        "train": len(final_rows["train"]),
        "validation": len(final_rows["validation"]),
        "reserved_excluded_from_train_validation": 1736
    }
    new_manifest["split_source_group_component_counts"] = {
        "train": len({find(row["split_component_id"]) for row in final_rows["train"]}),
        "validation": len({find(row["split_component_id"]) for row in final_rows["validation"]}),
        "reserved_excluded_from_train_validation": len(reserved_roots)
    }
    new_manifest["split_text_leakage_counts"] = {
        "train_validation_raw_exact": raw_leakage,
        "train_validation_normalized": normalized_leakage
    }
    new_manifest["record_fingerprints"] = {
        "train": train_digest,
        "validation": validation_digest
    }
    new_manifest["candidate_repartition"] = {
        "base_corpus_manifest_sha256": sha256_text(manifest_path.read_text(encoding="utf-8")),
        "base_train_validation_artifact_sha256": "3a8abe7131adf766678430579fc9cb2ad96094e08d4966ddcf1a61bea1dd4fa6",
        "public_questions_artifact_sha256": "48a34c8e38d9e9291c764a91097725e389393b2841be2f75e4029520b43c4f05",
        "authorized_source_permissions_checked": len(permissions),
        "sources_clean_against_public_excerpt_questions": len(clean_permissions),
        "sources_blocked_by_public_excerpt_overlap": len(blocked_permissions),
        "affected_public_excerpt_questions_reserved": len(affected_ids),
        "source_hit_components_reserved": len(source_hit_components),
        "excerpt_hit_components_reserved": len(excerpt_hit_components),
        "reserved_components_union": len(source_hit_components | excerpt_hit_components),
        "reserved_records": 1736,
        "reserved_original_train_records": 1550,
        "reserved_original_validation_records": 186,
        "train_to_validation_record_moves": 40,
        "validation_to_train_record_moves": 80,
        "normalized_train_validation_collisions": normalized_leakage,
        "raw_train_validation_collisions": raw_leakage,
        "residual_authorized_source_overlap_records": residual_source_hits,
        "residual_affected_excerpt_overlap_records": residual_excerpt_hits,
        "blind_packet_created": False,
        "answer_key_downloaded": False,
        "answer_key_opened": False,
        "inference_run": False,
        "training_started": False,
        "model_weights_changed": False,
        "candidate_only_not_authoritative": True
    }
    # Do not copy answer-key counts, answer-key fingerprints, or public question text into this artifact.
    (args.output_dir / "manifest.json").write_text(
        json.dumps(new_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    isolation = {
        "schema_version": 1,
        "candidate_only": True,
        "candidate_artifact": "ws2-clean-repartition-candidate",
        "candidate_source_train_validation_sha256": {
            "train": train_digest,
            "validation": validation_digest
        },
        "current_permissions_review": {
            "approved_permission_records": len(permissions),
            "split_clean_permission_records": len(clean_permissions),
            "split_blocked_permission_records": len(blocked_permissions),
            "clean_existing_permissions": clean_permissions,
            "blocked_existing_permissions": blocked_permissions
        },
        "candidate_gate_note": "This is an isolated candidate manifest. It does not replace the authoritative split-isolation manifest or authorize packet generation until independently reviewed.",
        "answer_key_opened": False,
        "answer_key_downloaded": False,
        "blind_packet_created": False,
        "training_started": False,
        "model_weights_changed": False
    }
    (args.output_dir / "blind_evaluation_split_isolation_candidate.json").write_text(
        json.dumps(isolation, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    shutil.copyfile(CANDIDATE_REQUESTS_PATH, args.output_dir / "blind_evaluation_split_clean_candidate_requests.jsonl")

    audit = {
        "status": "candidate_rebuild_passed",
        "historical_rows": len(rows),
        "historical_train_rows": sum(row["split"] == "train" for row in rows),
        "historical_validation_rows": sum(row["split"] == "validation" for row in rows),
        "active_permissions_checked": len(permissions),
        "permission_source_text_hashes_matched": len(source_text_by_id),
        "affected_public_excerpt_questions_checked": len(affected_ids),
        "source_hit_components": len(source_hit_components),
        "excerpt_hit_components": len(excerpt_hit_components),
        "reserved_components_union": len(source_hit_components | excerpt_hit_components),
        "reserved_rows": 1736,
        "reserved_original_train_rows": 1550,
        "reserved_original_validation_rows": 186,
        "train_rows": len(final_rows["train"]),
        "validation_rows": len(final_rows["validation"]),
        "normalized_connected_groups_before_reservation": len(grouped_rows),
        "remaining_groups": len(assigned_component_roots),
        "train_to_validation_record_moves": moves[("train", "validation")],
        "validation_to_train_record_moves": moves[("validation", "train")],
        "raw_train_validation_collisions": raw_leakage,
        "normalized_train_validation_collisions": normalized_leakage,
        "residual_authorized_source_overlap_records": residual_source_hits,
        "residual_affected_excerpt_overlap_records": residual_excerpt_hits,
        "sources_clean_against_public_excerpt_questions": len(clean_permissions),
        "sources_blocked_by_public_excerpt_overlap": len(blocked_permissions),
        "public_source_collision_question_links": sum(len(v) for v in public_question_overlap.values()),
        "public_source_collision_ids": {
            source_id: ids for source_id, ids in public_question_overlap.items() if ids
        },
        "answer_key_downloaded": False,
        "answer_key_opened": False,
        "blind_packet_created": False,
        "inference_run": False,
        "training_started": False,
        "model_weights_changed": False
    }
    (args.output_dir / "repartition_audit.json").write_text(
        json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(audit, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
