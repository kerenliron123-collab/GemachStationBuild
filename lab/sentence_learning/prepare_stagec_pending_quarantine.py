#!/usr/bin/env python3
"""Create a hash-only quarantine for two unchecked Choshen Mishpat builder records.

The exact unchecked source snippets are already present as explicitly marked
pending records in Stage C's WIKISOURCE_CHOSHEN constant. This tool extracts
only their hashes/24-gram hashes from that pinned builder, then identifies
related source groups in the pinned JSONL. It never writes or prints source text.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import html
import json
import unicodedata
from pathlib import Path
from typing import Any

EXPECTED = {
    "Shulchan Arukh, Choshen Mishpat 312:14": {
        "quarantine_id": "pending-chm-312-14",
        "source_group_key": "Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|312",
        "expected_variant_groups": {},
    },
    "Shulchan Arukh, Choshen Mishpat 34:34": {
        "quarantine_id": "pending-chm-34-34",
        "source_group_key": "Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|34",
        "expected_variant_groups": {
            "Gemara|Kiddushin|78": 5,
            "Gemara|Sanhedrin|48": 17,
        },
    },
}
DOMAIN_MAP = {
    "Gemara Bavli": "Gemara",
    "Gemara Yerushalmi": "Gemara",
    "Tanakh": "Torah",
    "Shulchan Aruch": "Shulchan Aruch",
}
VERSION = "Wikisource transcription (CC BY-SA 4.0; page marked unchecked)"
LICENSE = "CC-BY-SA-4.0"


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normalize(value: str) -> str:
    value = html.unescape(unicodedata.normalize("NFKC", value)).lower()
    chars: list[str] = []
    for char in value:
        category = unicodedata.category(char)
        if category.startswith("M"):
            continue
        chars.append(" " if category.startswith(("P", "S")) else char)
    normalized = " ".join("".join(chars).split())
    if not normalized:
        raise ValueError("Pending source normalized to an empty string.")
    return normalized


def normalized_24gram_hashes(value: str) -> set[str]:
    normalized = normalize(value)
    if len(normalized) < 24:
        raise ValueError("Pending source is too short for normalized 24-gram reservation.")
    return {
        sha256(normalized[index:index + 24])
        for index in range(len(normalized) - 23)
    }


def read_builder_pending_sources(path: Path) -> dict[str, dict[str, Any]]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    matches = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "WIKISOURCE_CHOSHEN"
            for target in node.targets
        ):
            matches.append(ast.literal_eval(node.value))
    if len(matches) != 1 or not isinstance(matches[0], list):
        raise ValueError("Pinned Stage C builder must contain one literal WIKISOURCE_CHOSHEN list.")

    found: dict[str, dict[str, Any]] = {}
    for row in matches[0]:
        reference = row.get("reference")
        if reference not in EXPECTED:
            continue
        if reference in found:
            raise ValueError(f"Duplicate pending builder record for {reference}.")
        if (
            row.get("note") is None
            or "לא בדוק" not in row.get("note", "")
            or row.get("license") != LICENSE
            or row.get("forced_split") not in {"train", "validation"}
        ):
            raise ValueError(f"Pending builder record status changed for {reference}.")
        config = EXPECTED[reference]
        if row.get("reference_group") != config["source_group_key"]:
            raise ValueError(f"Pending builder source-group key changed for {reference}.")
        text = row.get("text")
        if not isinstance(text, str) or not text:
            raise ValueError(f"Pending builder record is missing source text for {reference}.")
        normalized = normalize(text)
        found[reference] = {
            "quarantine_id": config["quarantine_id"],
            "reference": reference,
            "source_text_sha256": sha256(text),
            "normalized_24gram_sha256s": sorted(normalized_24gram_hashes(text)),
            "source_group_key": config["source_group_key"],
            "source_record_present_in_pinned_builder": True,
            "source_page_status": "unchecked",
            "canonical_ref_verified": False,
            "permission_status": "pending",
            "private_blind_permission": False,
            "metric_eligible": False,
            "sft_eligible": False,
            "lora_eligible": False,
            "version_title": VERSION,
            "license": LICENSE,
            "source_url": row.get("source_url"),
            "expected_variant_groups": [
                {
                    "source_group_key": key,
                    "matched_24gram_count": expected_count,
                }
                for key, expected_count in config["expected_variant_groups"].items()
            ],
        }

    missing = sorted(set(EXPECTED) - set(found))
    if missing:
        raise ValueError(f"Pending unchecked builder records are missing: {missing}.")
    return found


def related_group_key(row: dict[str, Any]) -> str | None:
    domain = DOMAIN_MAP.get(str(row.get("domain", "")), str(row.get("domain", "")))
    work = str(row.get("work", ""))
    path = row.get("segment_path") or []
    first_address = path[0] if path else "unknown"
    key = f"{domain}|{work}|{first_address}"
    if key not in {"Gemara|Kiddushin|78", "Gemara|Sanhedrin|48"}:
        return None
    structure = row.get("source_structure") or {}
    if structure.get("schema_status") != "single_jagged_array_node":
        raise ValueError(f"Related pending quotation group changed source shape: {key}.")
    return key


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--builder", type=Path, required=True)
    parser.add_argument("--input-jsonl", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    sources = read_builder_pending_sources(args.builder)
    grams_to_sources: dict[str, set[str]] = {}
    expected_source_hashes = {row["source_text_sha256"] for row in sources.values()}
    for reference, row in sources.items():
        for digest in row["normalized_24gram_sha256s"]:
            grams_to_sources.setdefault(digest, set()).add(reference)

    exact_source_matches = {reference: 0 for reference in sources}
    matched_grams_by_source_group: dict[tuple[str, str], set[str]] = {}
    source_group_input_counts: dict[str, int] = {}
    with args.input_jsonl.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            text = row.get("text")
            if not isinstance(text, str) or not text.strip():
                continue
            digest = sha256(text)
            for reference, source in sources.items():
                if digest == source["source_text_sha256"]:
                    exact_source_matches[reference] += 1

            key = related_group_key(row)
            if key is None:
                continue
            source_group_input_counts[key] = source_group_input_counts.get(key, 0) + 1
            normalized = normalize(text)
            if len(normalized) < 24:
                continue
            row_grams = {
                sha256(normalized[index:index + 24])
                for index in range(len(normalized) - 23)
            }
            for gram_digest in row_grams & set(grams_to_sources):
                for reference in grams_to_sources[gram_digest]:
                    matched_grams_by_source_group.setdefault((reference, key), set()).add(gram_digest)

    if any(count != 0 for count in exact_source_matches.values()):
        raise ValueError("Unchecked exact source text is also present in the pinned input JSONL; review the new source match.")
    expected_groups = {
        "Gemara|Kiddushin|78": 5,
        "Gemara|Sanhedrin|48": 17,
    }
    related_matches = []
    for key, expected_count in expected_groups.items():
        actual_counts = {
            reference: len(matched_grams_by_source_group.get((reference, key), set()))
            for reference in sources
        }
        matched_references = [reference for reference, count in actual_counts.items() if count]
        if matched_references != ["Shulchan Arukh, Choshen Mishpat 34:34"]:
            raise ValueError(f"Pending related-group attribution changed for {key}: {actual_counts}.")
        actual_count = actual_counts["Shulchan Arukh, Choshen Mishpat 34:34"]
        if actual_count != expected_count:
            raise ValueError(f"Pending related-group 24-gram count changed for {key}: expected {expected_count}, found {actual_count}.")
        input_records = source_group_input_counts.get(key, 0)
        if input_records <= 0:
            raise ValueError(f"Pending related source group is absent from the pinned input: {key}.")
        related_matches.append({
            "source_group_key": key,
            "prior_and_current_24gram_match_count": actual_count,
            "pinned_input_record_count": input_records,
        })

    for reference, source in sources.items():
        source["source_record_present_in_pinned_input_jsonl"] = False
        source["source_text_present_in_manifest"] = False
        source["exact_source_match_count_in_input_jsonl"] = exact_source_matches[reference]
        source["pending_reason"] = (
            "This source page is embedded in the pinned builder and explicitly marked unchecked. "
            "It is not present as a direct row in the pinned input JSONL; related source groups "
            "are kept outside public Train/Validation based on the current hash-only 24-gram match."
        )

    result = {
        "schema_version": "pending-source-quarantine-v2",
        "status": "pending_only_not_permissioned",
        "source_scope": "Stage C public Train/Validation hygiene only; not private Blind permission",
        "source_count": len(sources),
        "sources": [sources[key] for key in sorted(sources)],
        "source_records_found_by_exact_sha256_in_input_jsonl": sum(exact_source_matches.values()),
        "related_source_groups": related_matches,
        "expected_quarantine_result": {
            "pending_exact_source_records_in_input_jsonl": 0,
            "pending_direct_builder_records": 2,
            "related_source_group_count": len(related_matches),
            "matched_group_key_count": 4,
        },
        "policy": {
            "source_text_in_manifest": False,
            "blind_evaluation_permission": False,
            "metric_eligible": False,
            "train_or_validation_allowed": False,
            "runtime_retrieval_allowed": False,
            "sft_allowed": False,
            "lora_allowed": False,
            "model_weights_update_allowed": False,
            "related_groups_are_withheld_whole": True,
            "prior_24gram_matches_recomputed_in_this_run": True,
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "pending_sources": result["source_count"],
        "direct_pending_records_in_builder": 2,
        "direct_pending_records_in_input_jsonl": 0,
        "related_groups": related_matches,
        "blind_permission": False,
        "metric_eligible": False,
        "source_text_in_manifest": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
