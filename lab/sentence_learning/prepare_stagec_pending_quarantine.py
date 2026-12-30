#!/usr/bin/env python3
"""Build a hash-only quarantine manifest for two unverified Choshen Mishpat pages.

These records are *not* approved Blind sources and do not receive any private
evaluation or training permission. The manifest is only for keeping unchecked
pages and all source groups containing their normalized 24-gram quotations
out of public Train/Validation.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import unicodedata
from pathlib import Path
from typing import Any

EXPECTED = {
    "Shulchan Arukh, Choshen Mishpat 312:14": {
        "quarantine_id": "pending-chm-312-14",
        "record_id": "a56c88093e2bb687288ffd4b4ee8eedebf3c04561fcb60efa8b564bd8c909722",
        "source_text_sha256": "852309098e8ec541484373c0789a29f86e857e311f2f6e09dceab6bd558d4380",
        "source_group_key": "Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|312",
        "source_url": "https://he.wikisource.org/wiki/%D7%A9%D7%95%D7%9C%D7%97%D7%9F_%D7%A2%D7%A8%D7%95%D7%9A_%D7%97%D7%95%D7%A9%D7%9F_%D7%9E%D7%A9%D7%A4%D7%98_%D7%A9%D7%99%D7%91_%D7%99%D7%93",
        "expected_variant_groups": [],
    },
    "Shulchan Arukh, Choshen Mishpat 34:34": {
        "quarantine_id": "pending-chm-34-34",
        "record_id": "e8c44134c204d6393908a4a0b4d88a4406e02db3f8b06b9be8985f7f9374375f",
        "source_text_sha256": "4b1e7107b6b3791697b1bdc057a9ecb66c1861f69fbb75141fea38a3f05db8e3",
        "source_group_key": "Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|34",
        "source_url": "https://he.wikisource.org/wiki/%D7%A9%D7%95%D7%9C%D7%97%D7%9F_%D7%A2%D7%A8%D7%95%D7%9A_%D7%97%D7%95%D7%A9%D7%9F_%D7%9E%D7%A9%D7%A4%D7%98_%D7%9C%D7%93_%D7%9C%D7%93",
        "expected_variant_groups": [
            {"source_group_key": "Gemara|Kiddushin|78", "matched_24gram_count": 5},
            {"source_group_key": "Gemara|Sanhedrin|48", "matched_24gram_count": 17},
        ],
    },
}
VERSION = "Wikisource transcription (CC BY-SA 4.0; page marked unchecked)"
LICENSE = "CC-BY-SA-4.0"


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normalize(value: str) -> str:
    value = html.unescape(unicodedata.normalize("NFKC", value)).lower()
    chars = []
    for char in value:
        category = unicodedata.category(char)
        if category.startswith("M"):
            continue
        chars.append(" " if category.startswith(("P", "S")) else char)
    return " ".join("".join(chars).split())


def normalized_24gram_hashes(value: str) -> list[str]:
    normalized = normalize(value)
    if len(normalized) < 24:
        raise ValueError("Pending source is too short to reserve normalized 24-grams.")
    return sorted({
        sha256(normalized[index:index + 24])
        for index in range(len(normalized) - 23)
    })


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-jsonl", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    found: dict[str, dict[str, Any]] = {}
    with args.input_jsonl.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            text = row.get("text")
            if not isinstance(text, str) or not text.strip():
                continue
            digest = sha256(text)
            expected = next(
                (reference for reference, config in EXPECTED.items()
                 if config["source_text_sha256"] == digest),
                None,
            )
            if expected is None:
                continue
            if expected in found:
                raise ValueError(f"Duplicate pending source record for {expected}.")
            config = EXPECTED[expected]
            if row.get("license") != LICENSE:
                raise ValueError(f"Unexpected license for pending source {expected}.")
            if row.get("version_title") != VERSION:
                raise ValueError(f"Unexpected edition title for pending source {expected}.")
            if row.get("source_note") is None or "לא בדוק" not in row.get("source_note", ""):
                raise ValueError(f"Pending source {expected} no longer carries the unchecked-page note.")
            if row.get("segment_path") not in (None, []):
                raise ValueError(f"Pending source {expected} unexpectedly has a verified segment path.")
            if row.get("source_structure") is not None:
                raise ValueError(f"Pending source {expected} unexpectedly has a source schema.")
            source_url = row.get("source_url") or row.get("version_source")
            if source_url and source_url != config["source_url"]:
                raise ValueError(f"Source URL changed for pending source {expected}.")
            found[expected] = {
                "quarantine_id": config["quarantine_id"],
                "reference": expected,
                "record_id": config["record_id"],
                "source_group_key": config["source_group_key"],
                "source_text_sha256": digest,
                "normalized_24gram_sha256s": normalized_24gram_hashes(text),
                "version_title": VERSION,
                "license": LICENSE,
                "source_url": config["source_url"],
                "source_page_status": "unchecked",
                "canonical_ref_verified": False,
                "permission_status": "pending",
                "private_blind_permission": False,
                "metric_eligible": False,
                "source_text_present_in_manifest": False,
                "pending_reason": (
                    "Source page explicitly marked unchecked; exact equivalence to the previously "
                    "pinned Lemberg 1898 text has not been independently established."
                ),
                "expected_variant_groups": config["expected_variant_groups"],
            }

    missing = sorted(set(EXPECTED) - set(found))
    if missing:
        raise ValueError(f"Pending source records missing from pinned corpus: {missing}.")
    if len(found) != 2:
        raise ValueError(f"Expected two pending sources, found {len(found)}.")

    result = {
        "schema_version": "pending-source-quarantine-v1",
        "status": "pending_only_not_permissioned",
        "source_scope": "Stage C public Train/Validation hygiene only; not private Blind permission",
        "source_count": 2,
        "sources": [found[key] for key in sorted(found)],
        "expected_quarantine_result": {
            "pending_exact_source_records": 2,
            "pending_related_variant_source_groups": 2,
            "pending_related_variant_records": 39,
            "expected_pending_quarantine_records": 41,
            "expected_pending_quarantine_source_groups": 4,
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
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "source_count": result["source_count"],
        "references": [row["reference"] for row in result["sources"]],
        "all_sources_unchecked": True,
        "blind_permission": False,
        "metric_eligible": False,
        "source_text_in_manifest": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
