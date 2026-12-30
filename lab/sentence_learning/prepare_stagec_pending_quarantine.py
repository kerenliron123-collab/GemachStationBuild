#!/usr/bin/env python3
"""Create a hash-only quarantine for two unchecked Choshen Mishpat builder records."""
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
        "source_url": "https://he.wikisource.org/wiki/%D7%A9%D7%95%D7%9C%D7%97%D7%9F_%D7%A2%D7%A8%D7%95%D7%9A_%D7%97%D7%95%D7%A9%D7%9F_%D7%9E%D7%A9%D7%A4%D7%98_%D7%A9%D7%99%D7%91_%D7%99%D7%93",
        "expected_variant_groups": {},
    },
    "Shulchan Arukh, Choshen Mishpat 34:34": {
        "quarantine_id": "pending-chm-34-34",
        "source_group_key": "Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|34",
        "source_url": "https://he.wikisource.org/wiki/%D7%A9%D7%95%D7%9C%D7%97%D7%9F_%D7%A2%D7%A8%D7%95%D7%9A_%D7%97%D7%95%D7%A9%D7%9F_%D7%9E%D7%A9%D7%A4%D7%98_%D7%9C%D7%93_%D7%9C%D7%93",
        "expected_variant_groups": {
            "Gemara|Kiddushin|78": 5,
            "Gemara|Sanhedrin|48": 17,
        },
    },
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


def normalized_24gram_hashes(value: str) -> list[str]:
    normalized = normalize(value)
    if len(normalized) < 24:
        raise ValueError("Pending source is too short for normalized 24-gram reservation.")
    return sorted({
        sha256(normalized[index:index + 24])
        for index in range(len(normalized) - 23)
    })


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
            or "CC BY-SA 4.0" not in row.get("note", "")
            or row.get("forced_split") not in {"train", "validation"}
        ):
            raise ValueError(f"Pending builder record status changed for {reference}.")
        config = EXPECTED[reference]
        if row.get("reference_group") != config["source_group_key"]:
            raise ValueError(f"Pending builder source-group key changed for {reference}.")
        text = row.get("text")
        if not isinstance(text, str) or not text:
            raise ValueError(f"Pending builder record is missing source text for {reference}.")
        found[reference] = {
            "quarantine_id": config["quarantine_id"],
            "reference": reference,
            "source_text_sha256": sha256(text),
            "normalized_24gram_sha256s": normalized_24gram_hashes(text),
            "source_group_key": config["source_group_key"],
            "source_record_present_in_pinned_builder": True,
            "source_record_present_in_pinned_input_jsonl": False,
            "source_text_present_in_manifest": False,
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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--builder", type=Path, required=True)
    parser.add_argument("--input-jsonl", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    sources = read_builder_pending_sources(args.builder)
    pending_hashes = {row["source_text_sha256"] for row in sources.values()}
    found_in_input = 0
    with args.input_jsonl.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            row = json.loads(line)
            text = row.get("text")
            if isinstance(text, str) and text.strip() and sha256(text) in pending_hashes:
                found_in_input += 1
    if found_in_input:
        raise ValueError(
            "Unchecked source hashes unexpectedly occur in the pinned raw input JSONL; "
            "review source inclusion before creating a public split."
        )

    required_related_groups = [
        {"source_group_key": "Gemara|Kiddushin|78", "matched_24gram_count": 5},
        {"source_group_key": "Gemara|Sanhedrin|48", "matched_24gram_count": 17},
    ]
    for source in sources.values():
        variants = {row["source_group_key"]: row["matched_24gram_count"] for row in source["expected_variant_groups"]}
        if source["reference"].endswith("34:34"):
            if variants != {row["source_group_key"]: row["matched_24gram_count"] for row in required_related_groups}:
                raise ValueError(f"Prior pending quotation match audit changed: {variants}.")
        elif variants:
            raise ValueError("Unexpected related-group matches are attached to the first pending page.")

    result = {
        "schema_version": "pending-source-quarantine-v2",
        "status": "pending_only_not_permissioned",
        "source_scope": "Stage C public Train/Validation hygiene only; not private Blind permission",
        "source_count": 2,
        "sources": [sources[key] for key in sorted(sources)],
        "source_records_found_by_exact_sha256_in_input_jsonl": 0,
        "related_source_groups": required_related_groups,
        "expected_quarantine_result": {
            "matched_group_key_count": 4,
            "minimum_matched_group_key_count": 4,
            "direct_builder_group_count": 2,
            "required_related_source_groups": required_related_groups,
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
            "extra_related_groups_must_also_be_withheld": True,
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "pending_sources": result["source_count"],
        "direct_builder_records": 2,
        "direct_records_in_raw_input_jsonl": 0,
        "minimum_related_group_keys": 4,
        "required_related_source_groups": required_related_groups,
        "blind_permission": False,
        "metric_eligible": False,
        "source_text_in_manifest": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
