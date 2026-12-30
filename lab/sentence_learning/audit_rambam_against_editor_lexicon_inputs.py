#!/usr/bin/env python3
"""Hash-only audit of approved Rambam holdouts against the exact source inputs used by editor lexical layers."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import html
import json
import re
import time
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_text(value: str) -> str:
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


def flatten_text(value: Any, output: list[str]) -> None:
    if isinstance(value, str):
        text = html.unescape(re.sub(r"<[^>]+>", " ", value))
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            output.append(text)
    elif isinstance(value, list):
        for item in value:
            flatten_text(item, output)
    elif isinstance(value, dict):
        for key in ("text", "he", "contents"):
            if key in value:
                flatten_text(value[key], output)


def build_source_index(manifest_path: Path) -> tuple[dict[str, Any], dict[str, set[str]], dict[str, dict[str, Any]]]:
    doc = json.loads(manifest_path.read_text(encoding="utf-8"))
    if doc.get("schema_version") != 1:
        raise ValueError("Private holdout manifest schema is invalid.")
    source_rows = doc.get("out_of_scope_sources")
    expected = doc.get("counts", {}).get("out_of_scope_rambam_independent_sources")
    if not isinstance(source_rows, list) or len(source_rows) != 7 or expected != 7:
        raise ValueError("Exactly seven out-of-scope approved Rambam sources are required.")

    gram_to_sources: dict[str, set[str]] = defaultdict(set)
    source_index: dict[str, dict[str, Any]] = {}
    raw_to_sources: dict[str, set[str]] = defaultdict(set)
    for row in source_rows:
        source_id = str(row.get("source_id", "")).strip()
        digest = str(row.get("source_text_sha256", "")).lower()
        if not source_id or len(digest) != 64 or source_id in source_index:
            raise ValueError("Rambam source IDs or SHA-256 hashes are invalid.")
        if row.get("domain") != "rambam" or row.get("permission_status") != "approved":
            raise ValueError(f"Rambam source {source_id} is not approved.")
        if row.get("usage_scope") != "private_blind_evaluation_only" or row.get("private_blind_holdout_eligible") is not True:
            raise ValueError(f"Rambam source {source_id} lacks private Blind authorization.")
        for key in ("runtime_retrieval_allowed", "sft_eligible", "lora_eligible", "model_rewrite_allowed", "model_weights_update_allowed"):
            if row.get(key) is not False:
                raise ValueError(f"Rambam source {source_id} has expanded permission {key}.")
        grams = row.get("normalized_24gram_sha256s")
        if not isinstance(grams, list) or not grams:
            raise ValueError(f"Rambam source {source_id} lacks normalized 24-gram fingerprints.")
        for gram in grams:
            gram = str(gram).lower()
            if len(gram) != 64:
                raise ValueError(f"Rambam source {source_id} has an invalid 24-gram fingerprint.")
            gram_to_sources[gram].add(source_id)
        source_index[source_id] = {
            "reference": row.get("reference"),
            "raw_sha256": digest,
        }
        raw_to_sources[digest].add(source_id)
    return doc, gram_to_sources, source_index | {"__raw_map__": raw_to_sources}


def load_one_source(item: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    url = str(item.get("url") or "")
    expected_hash = str(item.get("sha256") or "").lower()
    if not url.startswith("https://") or len(expected_hash) != 64:
        raise ValueError(f"Source manifest entry has invalid URL or SHA-256: {item.get('title')}")
    last_error = None
    for attempt in range(3):
        try:
            response = requests.get(url, timeout=(25, 120), headers={"User-Agent": "GemachStation-Rambam-Holdout-Audit/1.0"})
            response.raise_for_status()
            raw = response.content
            observed_hash = sha256_bytes(raw)
            if observed_hash != expected_hash:
                raise ValueError(f"Payload SHA-256 mismatch for {item.get('title')}: expected {expected_hash}, got {observed_hash}")
            payload = json.loads(raw)
            return item, payload
        except Exception as exc:
            last_error = exc
            if attempt < 2:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Could not verify lexical source {item.get('title')}: {last_error}")


def audit(expanded_manifest: Path, holdout_manifest: Path, output_path: Path) -> dict[str, Any]:
    holdout_doc, gram_to_sources, source_data = build_source_index(holdout_manifest)
    raw_to_sources = source_data.pop("__raw_map__")

    lexicon = json.loads(expanded_manifest.read_text(encoding="utf-8"))
    layers = lexicon.get("layers")
    if not isinstance(layers, list) or len(layers) != 5:
        raise ValueError("Expected five lexical layers from the pinned build manifest.")
    source_rows = []
    for layer in layers:
        for item in layer.get("sourceList", []):
            source_rows.append({
                "layer": layer.get("layer"),
                "title": item.get("title"),
                "url": item.get("url"),
                "sha256": item.get("sha256"),
                "segments_expected": item.get("segments"),
            })
    if len(source_rows) != 102:
        raise ValueError(f"Expected 102 selected lexical source files; found {len(source_rows)}.")

    match_state: dict[str, dict[str, Any]] = {
        source_id: {
            "exact_sha256_file_segment_count": 0,
            "normalized_24gram_hashes": set(),
            "matched_source_files": {},
        }
        for source_id in source_data
    }
    total_records = 0
    total_segments = 0
    verified_files = 0
    errors = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        futures = [pool.submit(load_one_source, item) for item in source_rows]
        for future in concurrent.futures.as_completed(futures):
            item, payload = future.result()
            verified_files += 1
            segments: list[str] = []
            flatten_text(payload.get("text", payload.get("he")), segments)
            total_records += len(segments)
            file_matches: dict[str, dict[str, Any]] = defaultdict(lambda: {"exact_segments": 0, "matched_segments": 0, "gram_hashes": set()})
            for index, segment in enumerate(segments):
                total_segments += 1
                raw_digest = sha256_text(segment)
                normalized = normalize(segment)
                exact_ids = raw_to_sources.get(raw_digest, set())
                for source_id in exact_ids:
                    state = file_matches[source_id]
                    state["exact_segments"] += 1
                    state["matched_segments"] += 1
                if len(normalized) >= 24:
                    grams_in_segment: dict[str, set[str]] = defaultdict(set)
                    for start in range(len(normalized) - 23):
                        digest = sha256_text(normalized[start:start + 24])
                        for source_id in gram_to_sources.get(digest, ()):
                            grams_in_segment[source_id].add(digest)
                    for source_id, digests in grams_in_segment.items():
                        state = file_matches[source_id]
                        state["matched_segments"] += 1
                        state["gram_hashes"].update(digests)
                for source_id, state in file_matches.items():
                    if state["exact_segments"] or state["gram_hashes"]:
                        match_state[source_id]["matched_source_files"].setdefault(
                            (item["layer"], item["title"], item["url"], item["sha256"]),
                            {"exact_segments": 0, "matched_segments": 0, "gram_hashes": set()},
                        )
                        target = match_state[source_id]["matched_source_files"][(item["layer"], item["title"], item["url"], item["sha256"])]
                        target["exact_segments"] = state["exact_segments"]
                        target["matched_segments"] = state["matched_segments"]
                        target["gram_hashes"].update(state["gram_hashes"])

    results = []
    for source_id, state in sorted(match_state.items()):
        files = []
        exact_total = 0
        matched_total = 0
        gram_hashes: set[str] = set()
        for (layer, title, url, digest), values in sorted(state["matched_source_files"].items()):
            exact_total += values["exact_segments"]
            matched_total += values["matched_segments"]
            gram_hashes.update(values["gram_hashes"])
            files.append({
                "layer": layer,
                "title": title,
                "url": url,
                "source_file_sha256": digest,
                "exact_segment_matches": values["exact_segments"],
                "matched_segment_count": values["matched_segments"],
                "normalized_24gram_hash_count": len(values["gram_hashes"]),
            })
        results.append({
            "source_id": source_id,
            "reference": source_data[source_id]["reference"],
            "exact_segment_match_count": exact_total,
            "normalized_24gram_hash_count": len(gram_hashes),
            "matched_source_file_count": len(files),
            "matched_segments_count": matched_total,
            "matched_files": files,
            "match_basis": (
                "exact_sha256_and_normalized_24gram"
                if exact_total and gram_hashes
                else "exact_sha256"
                if exact_total
                else "normalized_24gram_only"
                if gram_hashes
                else "no_match_in_pinned_editor_lexicon_inputs"
            ),
        })

    result = {
        "schema_version": 1,
        "audit_id": "rambam-editor-lexicon-source-overlap-2026-12-30",
        "status": "completed",
        "lexicon_build": {
            "run_id": 51175257421,
            "artifact_id": 17596499217,
            "source_file_count": verified_files,
            "selected_source_file_count": len(source_rows),
            "processed_source_segments": total_records,
            "segments_scanned": total_segments,
            "layers": [
                {"layer": layer.get("layer"), "source_count": len(layer.get("sourceList", []))}
                for layer in layers
            ],
        },
        "approved_private_rambam_holdout_sources": len(results),
        "sources": results,
        "summary": {
            "sources_with_exact_segment_match": sum(bool(r["exact_segment_match_count"]) for r in results),
            "sources_with_normalized_24gram_match": sum(bool(r["normalized_24gram_hash_count"]) for r in results),
            "sources_with_any_match": sum(bool(r["matched_source_file_count"]) for r in results),
            "sources_without_match": sum(not r["matched_source_file_count"] for r in results),
        },
        "privacy": {
            "source_texts_in_report": False,
            "lexicon_source_texts_in_report": False,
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
    parser.add_argument("--expanded-manifest", type=Path, required=True)
    parser.add_argument("--holdout-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.expanded_manifest, args.holdout_manifest, args.output)
    print(json.dumps({
        "status": result["status"],
        "verified_files": result["lexicon_build"]["source_file_count"],
        "segments_scanned": result["lexicon_build"]["segments_scanned"],
        "approved_rambam_sources": result["approved_private_rambam_holdout_sources"],
        "sources_with_any_match": result["summary"]["sources_with_any_match"],
        "sources_without_match": result["summary"]["sources_without_match"],
        "source_texts_written": result["privacy"]["source_texts_in_report"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
