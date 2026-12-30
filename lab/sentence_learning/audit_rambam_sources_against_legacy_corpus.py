#!/usr/bin/env python3
"""Audit approved Rambam private holdout sources against an immutable legacy text corpus."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterator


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


def iter_jsonl(path: Path) -> Iterator[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSONL line {line_no}: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"JSONL line {line_no} is not an object.")
            yield row


def audit(input_path: Path, manifest_path: Path, output_path: Path) -> dict[str, Any]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("schema_version") != 1 or manifest.get("scope") != "stage_c_builder_plan_only":
        raise ValueError("The reserved source manifest has an unexpected schema or scope.")
    rows = manifest.get("out_of_scope_sources")
    expected = manifest.get("counts", {}).get("out_of_scope_rambam_independent_sources")
    if not isinstance(rows, list) or expected != len(rows) or len(rows) != 7:
        raise ValueError("Expected exactly seven independent Rambam sources for legacy-corpus review.")

    source_by_id: dict[str, dict[str, Any]] = {}
    gram_to_sources: dict[str, set[str]] = defaultdict(set)
    raw_hash_to_sources: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        source_id = str(row.get("source_id", "")).strip()
        digest = str(row.get("source_text_sha256", "")).lower()
        if not source_id or source_id in source_by_id:
            raise ValueError("Rambam holdout source IDs are missing or duplicated.")
        if row.get("domain") != "rambam" or row.get("permission_status") != "approved":
            raise ValueError(f"Source {source_id} is not a separately approved Rambam source.")
        if row.get("usage_scope") != "private_blind_evaluation_only" or row.get("private_blind_holdout_eligible") is not True:
            raise ValueError(f"Source {source_id} lacks private blind holdout permission.")
        for key in ("runtime_retrieval_allowed", "sft_eligible", "lora_eligible", "model_rewrite_allowed", "model_weights_update_allowed"):
            if row.get(key) is not False:
                raise ValueError(f"Source {source_id} has an expanded permission: {key}.")
        if len(digest) != 64:
            raise ValueError(f"Source {source_id} has an invalid raw SHA-256.")
        grams = row.get("normalized_24gram_sha256s")
        if not isinstance(grams, list) or not grams:
            raise ValueError(f"Source {source_id} lacks normalized 24-gram hashes.")
        source_by_id[source_id] = {
            "reference": row.get("reference"),
            "source_text_sha256": digest,
            "exact_match_records": set(),
            "matched_24gram_hashes": set(),
            "matched_records": set(),
            "matched_work_versions": defaultdict(set),
        }
        raw_hash_to_sources[digest].add(source_id)
        for gram in grams:
            gram = str(gram).lower()
            if len(gram) != 64:
                raise ValueError(f"Source {source_id} has an invalid 24-gram hash.")
            gram_to_sources[gram].add(source_id)

    record_count = 0
    domain_counts: dict[str, int] = defaultdict(int)
    rambam_record_count = 0
    rambam_versions: dict[str, int] = defaultdict(int)
    for index, row in enumerate(iter_jsonl(input_path), 1):
        record_count += 1
        domain = str(row.get("source_type") or row.get("domain") or "unknown")
        domain_counts[domain] += 1
        work = str(row.get("work") or "unknown")
        version = str(row.get("version") or row.get("version_title") or "unknown")
        segment_index = row.get("segment_index", index)
        record_fingerprint = sha256(
            json.dumps(
                [domain, work, version, segment_index, row.get("text_sha256") or ""],
                ensure_ascii=False,
                separators=(",", ":"),
            )
        )
        text = row.get("text")
        if not isinstance(text, str) or not text.strip():
            continue
        raw_digest = sha256(text)
        normalized = normalize(text)
        if domain in {"MishnehTorah", "Rambam"}:
            rambam_record_count += 1
            rambam_versions[version] += 1
        exact_ids = raw_hash_to_sources.get(raw_digest, set())
        for source_id in exact_ids:
            source_by_id[source_id]["exact_match_records"].add(record_fingerprint)
            source_by_id[source_id]["matched_records"].add(record_fingerprint)
            source_by_id[source_id]["matched_work_versions"][(work, version)].add(record_fingerprint)
        if len(normalized) >= 24:
            matched_grams_in_record: dict[str, set[str]] = defaultdict(set)
            for start in range(len(normalized) - 23):
                gram_digest = sha256(normalized[start:start + 24])
                for source_id in gram_to_sources.get(gram_digest, ()):
                    matched_grams_in_record[source_id].add(gram_digest)
            for source_id, digests in matched_grams_in_record.items():
                source_by_id[source_id]["matched_24gram_hashes"].update(digests)
                source_by_id[source_id]["matched_records"].add(record_fingerprint)
                source_by_id[source_id]["matched_work_versions"][(work, version)].add(record_fingerprint)

    results = []
    for source_id in sorted(source_by_id):
        row = source_by_id[source_id]
        matched = sorted(row["matched_work_versions"].items(), key=lambda item: item[0])
        results.append({
            "source_id": source_id,
            "reference": row["reference"],
            "exact_sha256_match_record_count": len(row["exact_match_records"]),
            "normalized_24gram_hash_match_count": len(row["matched_24gram_hashes"]),
            "matched_legacy_record_count": len(row["matched_records"]),
            "matched_legacy_record_fingerprints": sorted(row["matched_records"]),
            "matched_24gram_sha256s": sorted(row["matched_24gram_hashes"]),
            "matched_work_versions": [
                {"work": work, "version": version, "record_count": len(fingerprints)}
                for (work, version), fingerprints in matched
            ],
            "match_basis": (
                "exact_sha256_and_normalized_24gram"
                if row["exact_match_records"] and row["matched_24gram_hashes"]
                else "exact_sha256"
                if row["exact_match_records"]
                else "normalized_24gram_only"
                if row["matched_24gram_hashes"]
                else "no_match_in_legacy_primary_text_corpus"
            ),
        })

    result = {
        "schema_version": 1,
        "audit_id": "rambam-legacy-primary-corpus-overlap-2026-12-30",
        "status": "completed",
        "legacy_corpus": {
            "source_artifact_run_id": 51168395142,
            "source_artifact_id": 17593469248,
            "record_count": record_count,
            "domain_record_counts": dict(sorted(domain_counts.items())),
            "rambam_record_count": rambam_record_count,
            "rambam_record_counts_by_version": dict(sorted(rambam_versions.items())),
        },
        "approved_private_rambam_holdout_sources": len(results),
        "sources": results,
        "summary": {
            "sources_with_exact_match": sum(bool(r["exact_sha256_match_record_count"]) for r in results),
            "sources_with_normalized_24gram_match": sum(bool(r["normalized_24gram_hash_match_count"]) for r in results),
            "sources_with_any_legacy_corpus_match": sum(bool(r["matched_legacy_record_count"]) for r in results),
            "sources_with_no_legacy_corpus_match": sum(not r["matched_legacy_record_count"] for r in results),
        },
        "privacy": {
            "source_texts_in_report": False,
            "legacy_corpus_texts_in_report": False,
            "blind_questions_opened": False,
            "answer_key_opened": False,
            "answer_key_downloaded": False,
        },
        "safety": {
            "blind_packet_created": False,
            "model_inference_run": False,
            "scoring_run": False,
            "training_started": False,
            "model_weights_changed": False,
        },
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.input, args.manifest, args.output)
    print(json.dumps({
        "status": result["status"],
        "legacy_records": result["legacy_corpus"]["record_count"],
        "legacy_rambam_records": result["legacy_corpus"]["rambam_record_count"],
        "approved_rambam_sources": result["approved_private_rambam_holdout_sources"],
        "sources_with_any_match": result["summary"]["sources_with_any_legacy_corpus_match"],
        "sources_without_match": result["summary"]["sources_with_no_legacy_corpus_match"],
        "source_texts_written": result["privacy"]["source_texts_in_report"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
