#!/usr/bin/env python3
"""Build a hash-only Stage C holdout manifest from separately approved source records."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import unicodedata
from pathlib import Path
from typing import Any


STAGEC_DOMAINS = {"tanakh", "gemara_bavli", "gemara_yerushalmi", "shulchan_aruch"}
PUBLIC_OVERLAP_EXCLUDED_IDS = {
    "rambam-cbd2cd997cb2aad9034c",  # Mishneh Torah, Sales 19:1
    "rambam-01d3a81648ce5276f727",  # Mishneh Torah, Appraisals and Devoted Property 4:28
}
LOCKED_FALSE = (
    "runtime_retrieval_allowed",
    "sft_eligible",
    "lora_eligible",
    "model_rewrite_allowed",
    "model_weights_update_allowed",
)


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
    normalized = " ".join("".join(chars).split())
    if not normalized:
        raise ValueError("Approved source becomes empty after normalized split cleaning.")
    return normalized


def gram_hashes(value: str, size: int = 24) -> list[str]:
    normalized = normalize(value)
    if len(normalized) < size:
        return []
    return sorted({sha256(normalized[i:i + size]) for i in range(len(normalized) - size + 1)})


def read_source_registry(path: Path) -> list[dict[str, Any]]:
    content = path.read_text(encoding="utf-8")
    match = re.search(r"Object\.freeze\(\s*(\[[\s\S]*\])\s*\);?\s*$", content)
    if not match:
        raise ValueError("Approved source registry did not match the pinned Object.freeze(JSON) format.")
    rows = json.loads(match.group(1))
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("Approved source registry must contain an array of objects.")
    by_id: dict[str, dict[str, Any]] = {}
    for row in rows:
        source_id = str(row.get("source_id", "")).strip()
        if not source_id or source_id in by_id:
            raise ValueError("Approved source registry has missing or duplicate source IDs.")
        by_id[source_id] = row
    return rows


def build_manifest(
    permissions_path: Path,
    source_registry_path: Path,
    template_path: Path,
    output_path: Path,
) -> dict[str, Any]:
    permission_doc = json.loads(permissions_path.read_text(encoding="utf-8"))
    template = json.loads(template_path.read_text(encoding="utf-8"))
    permissions = permission_doc.get("permissions")
    if not isinstance(permissions, list) or len(permissions) != 22:
        raise ValueError("Expected exactly 22 separately approved source permissions.")
    registry_rows = read_source_registry(source_registry_path)
    registry_by_id = {str(row["source_id"]): row for row in registry_rows}
    # The preservation registry may also contain pending or out-of-scope records.
    # Only source IDs with explicit permissions below are eligible for this manifest.

    permission_by_id: dict[str, dict[str, Any]] = {}
    for row in permissions:
        source_id = str(row.get("source_id", "")).strip()
        if not source_id or source_id in permission_by_id:
            raise ValueError("Permission registry contains missing or duplicate source IDs.")
        if row.get("permission_status") != "approved":
            raise ValueError(f"Permission {source_id} is not approved.")
        if row.get("usage_scope") != "private_blind_evaluation_only":
            raise ValueError(f"Permission {source_id} is not private-blind-only.")
        if row.get("private_blind_holdout_eligible") is not True:
            raise ValueError(f"Permission {source_id} is not holdout eligible.")
        if any(row.get(key) is not False for key in LOCKED_FALSE):
            raise ValueError(f"Permission {source_id} has an expanded retrieval/training capability.")
        permission_by_id[source_id] = row

    missing_registry_ids = set(permission_by_id) - set(registry_by_id)
    if missing_registry_ids:
        raise ValueError(
            "Approved permission source IDs are missing exact-source preservation records: "
            + ", ".join(sorted(missing_registry_ids))
        )

    stagec_rows = []
    excluded_out_of_scope = []
    public_overlap_excluded = []
    for source_id, permission in sorted(permission_by_id.items()):
        registry = registry_by_id[source_id]
        if permission.get("source_text_sha256") != registry.get("source_text_sha256"):
            raise ValueError(f"Raw source SHA-256 differs between registries for {source_id}.")
        text = registry.get("source_text")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"Exact source text is missing for {source_id}.")
        if sha256(text) != permission["source_text_sha256"]:
            raise ValueError(f"Exact source text SHA-256 mismatch for {source_id}.")
        if permission.get("domain") not in STAGEC_DOMAINS:
            if source_id in PUBLIC_OVERLAP_EXCLUDED_IDS:
                public_overlap_excluded.append(source_id)
            else:
                excluded_out_of_scope.append(source_id)
            continue
        if permission.get("public_test_overlap") is not False:
            raise ValueError(f"Stage C source {source_id} has public-question overlap.")
        if len(normalize(text)) < 24:
            raise ValueError(f"Stage C source {source_id} is too short for the normalized 24-gram reservation.")
        stagec_rows.append({
            "source_id": source_id,
            "domain": permission["domain"],
            "reference": permission["reference"],
            "source_text_sha256": permission["source_text_sha256"],
            "permission_status": permission["permission_status"],
            "usage_scope": permission["usage_scope"],
            "private_blind_holdout_eligible": True,
            "independent_metric_eligible": True,
            "public_test_overlap": False,
            "runtime_retrieval_allowed": False,
            "sft_eligible": False,
            "lora_eligible": False,
            "model_rewrite_allowed": False,
            "model_weights_update_allowed": False,
            "normalized_24gram_sha256s": gram_hashes(text),
        })

    counts = template.get("counts") or {}
    if len(stagec_rows) != counts.get("stagec_source_reservations"):
        raise ValueError("Stage C source permission count changed from the reviewed 13-source manifest.")
    if len(excluded_out_of_scope) != counts.get("out_of_scope_rambam_independent_sources"):
        raise ValueError("Out-of-scope source count changed from the reviewed manifest.")
    if len(public_overlap_excluded) != counts.get("public_overlap_excluded_sources"):
        raise ValueError("Public-overlap source exclusion count changed from the reviewed manifest.")
    if counts.get("global_independent_metric_eligible_sources") != 20:
        raise ValueError("Global independent metric gate must remain 20 sources.")
    if len(stagec_rows) + len(excluded_out_of_scope) != 20:
        raise ValueError("Stage C plus out-of-scope independent sources must account for all 20 eligible sources.")

    out_of_scope_rows = []
    for source_id in excluded_out_of_scope:
        permission = permission_by_id[source_id]
        registry = registry_by_id[source_id]
        text = registry.get("source_text")
        if not isinstance(text, str) or not text.strip() or sha256(text) != permission["source_text_sha256"]:
            raise ValueError(f"Out-of-scope source exact-text hash mismatch for {source_id}.")
        if permission.get("domain") != "rambam":
            raise ValueError(f"Only Rambam sources may be outside the Stage C builder scope: {source_id}.")
        out_of_scope_rows.append({
            "source_id": source_id,
            "domain": permission["domain"],
            "reference": permission["reference"],
            "source_text_sha256": permission["source_text_sha256"],
            "permission_status": permission["permission_status"],
            "usage_scope": permission["usage_scope"],
            "private_blind_holdout_eligible": True,
            "independent_metric_eligible": True,
            "public_test_overlap": False,
            "runtime_retrieval_allowed": False,
            "sft_eligible": False,
            "lora_eligible": False,
            "model_rewrite_allowed": False,
            "model_weights_update_allowed": False,
            "normalized_24gram_sha256s": gram_hashes(text),
        })

    result = dict(template)
    result["sources"] = stagec_rows
    result["out_of_scope_sources"] = out_of_scope_rows
    result["out_of_scope_source_ids"] = excluded_out_of_scope
    result["public_overlap_excluded_source_ids"] = public_overlap_excluded
    result["normalization"] = {
        "algorithm": "NFKC; HTML entity decode; lowercase; remove Unicode Mark; punctuation/symbols to spaces; collapse whitespace",
        "reservation_match": "SHA-256 of every contiguous 24-character window of normalized approved source text",
        "source_texts_in_manifest": False,
    }
    result["counts"] = dict(counts)
    result["counts"]["stagec_approved_source_records"] = len(stagec_rows)
    result["counts"]["out_of_scope_rambam_sources"] = len(excluded_out_of_scope)
    result["counts"]["public_overlap_excluded_sources"] = len(public_overlap_excluded)
    result["privacy"] = {
        "source_texts_written": False,
        "answer_key_opened": False,
        "blind_questions_opened": False,
        "training_authorized": False,
        "weights_update_authorized": False,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--permissions", type=Path, required=True)
    parser.add_argument("--source-registry", type=Path, required=True)
    parser.add_argument("--template", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = build_manifest(args.permissions, args.source_registry, args.template, args.output)
    print(json.dumps({
        "status": "hash_only_manifest_prepared",
        "stagec_sources": len(result["sources"]),
        "global_independent_sources": result["counts"]["global_independent_metric_eligible_sources"],
        "out_of_scope_sources": len(result["out_of_scope_source_ids"]),
        "public_excerpt_reservations": len(result["legacy_public_excerpt_reservations"]),
        "source_texts_written": False,
        "answer_key_opened": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
