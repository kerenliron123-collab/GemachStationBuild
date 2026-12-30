#!/usr/bin/env python3
"""Prepare a hash/count-only quarantine for two unchecked Choshen Mishpat pages.

The exact source pages are not present in the pinned Stage C JSONL. To avoid
reconstructing or inventing their text, this manifest records their approved
pending-page hashes as absent and reserves the two complete related Gemara
source groups already identified by the prior 24-gram audit. The source pages
remain unapproved, non-metric and non-training data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

EXPECTED = {
    "Shulchan Arukh, Choshen Mishpat 312:14": {
        "quarantine_id": "pending-chm-312-14",
        "source_text_sha256": "852309098e8ec541484373c0789a29f86e857e311f2f6e09dceab6bd558d4380",
        "source_url": "https://he.wikisource.org/wiki/%D7%A9%D7%95%D7%9C%D7%97%D7%9F_%D7%A2%D7%A8%D7%95%D7%9A_%D7%97%D7%95%D7%A9%D7%9F_%D7%9E%D7%A9%D7%A4%D7%98_%D7%A9%D7%99%D7%91_%D7%99%D7%93",
        "expected_variant_groups": [],
    },
    "Shulchan Arukh, Choshen Mishpat 34:34": {
        "quarantine_id": "pending-chm-34-34",
        "source_text_sha256": "4b1e7107b6b3791697b1bdc057a9ecb66c1861f69fbb75141fea38a3f05db8e3",
        "source_url": "https://he.wikisource.org/wiki/%D7%A9%D7%95%D7%9C%D7%97%D7%9F_%D7%A2%D7%A8%D7%95%D7%9A_%D7%97%D7%95%D7%A9%D7%9F_%D7%9E%D7%A9%D7%A4%D7%98_%D7%9C%D7%93_%D7%9C%D7%93",
        "expected_variant_groups": [
            {
                "source_group_key": "Gemara|Kiddushin|78",
                "prior_audit_24gram_match_count": 5,
                "pinned_corpus_record_count": 21,
            },
            {
                "source_group_key": "Gemara|Sanhedrin|48",
                "prior_audit_24gram_match_count": 17,
                "pinned_corpus_record_count": 19,
            },
        ],
    },
}

DOMAIN_MAP = {
    "Gemara Bavli": "Gemara",
    "Gemara Yerushalmi": "Gemara",
    "Tanakh": "Torah",
    "Shulchan Aruch": "Shulchan Aruch",
}


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def group_key(row: dict[str, Any]) -> str:
    domain = DOMAIN_MAP.get(str(row.get("domain", "")), str(row.get("domain", "")))
    work = str(row.get("work", ""))
    path = row.get("segment_path") or []
    structure = row.get("source_structure") or {}
    if structure.get("schema_status") != "single_jagged_array_node":
        raise ValueError("A related pending group row no longer has the reviewed single-node source shape.")
    first_address = path[0] if path else "unknown"
    return f"{domain}|{work}|{first_address}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input-jsonl", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    pending_hashes = {
        reference: item["source_text_sha256"]
        for reference, item in EXPECTED.items()
    }
    exact_source_matches = {reference: 0 for reference in EXPECTED}
    related_group_counts = {
        group["source_group_key"]: 0
        for item in EXPECTED.values()
        for group in item["expected_variant_groups"]
    }
    with args.input_jsonl.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            text = row.get("text")
            if not isinstance(text, str) or not text.strip():
                continue
            digest = sha256(text)
            for reference, expected_hash in pending_hashes.items():
                if digest == expected_hash:
                    exact_source_matches[reference] += 1
            key = group_key(row)
            if key in related_group_counts:
                related_group_counts[key] += 1

    if any(exact_source_matches.values()):
        raise ValueError(
            "The pinned corpus now contains an exact pending source page; "
            "the pending-only manifest assumptions must be reviewed again."
        )
    expected_groups = {
        group["source_group_key"]: group["pinned_corpus_record_count"]
        for item in EXPECTED.values()
        for group in item["expected_variant_groups"]
    }
    if set(related_group_counts) != set(expected_groups):
        raise ValueError("Pending related-group manifest is incomplete.")
    for key, expected_count in expected_groups.items():
        actual = related_group_counts[key]
        if actual != expected_count:
            raise ValueError(
                f"Pending related source group changed for {key}: "
                f"expected {expected_count} input rows, found {actual}."
            )

    sources = []
    for reference, item in sorted(EXPECTED.items()):
        sources.append({
            "quarantine_id": item["quarantine_id"],
            "reference": reference,
            "source_text_sha256": item["source_text_sha256"],
            "source_record_present_in_pinned_corpus": False,
            "source_match_count": exact_source_matches[reference],
            "source_url": item["source_url"],
            "source_page_status": "unchecked",
            "canonical_ref_verified": False,
            "permission_status": "pending",
            "private_blind_permission": False,
            "metric_eligible": False,
            "sft_eligible": False,
            "lora_eligible": False,
            "source_text_present_in_manifest": False,
            "pending_reason": (
                "The exact unchecked page hash is absent from the pinned source snapshot. "
                "No source text was reconstructed. Related complete source groups identified "
                "by the prior normalized 24-gram review are quarantined conservatively."
            ),
            "expected_variant_groups": item["expected_variant_groups"],
        })

    result = {
        "schema_version": "pending-source-quarantine-v2",
        "status": "pending_only_not_permissioned",
        "source_scope": "Stage C public Train/Validation hygiene only; not private Blind permission",
        "source_count": 2,
        "sources": sources,
        "source_records_found_by_exact_sha256": sum(exact_source_matches.values()),
        "related_source_groups": [
            {
                "source_group_key": key,
                "pinned_corpus_input_record_count": related_group_counts[key],
                "prior_audit_24gram_match_count": next(
                    group["prior_audit_24gram_match_count"]
                    for item in EXPECTED.values()
                    for group in item["expected_variant_groups"]
                    if group["source_group_key"] == key
                ),
            }
            for key in sorted(related_group_counts)
        ],
        "expected_quarantine_result": {
            "pending_exact_source_records_in_pinned_corpus": 0,
            "related_source_group_count": len(related_group_counts),
            "related_source_group_input_records": sum(related_group_counts.values()),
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
            "prior_24gram_matches_recomputed_in_this_run": False,
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "status": result["status"],
        "pending_sources": result["source_count"],
        "exact_pending_source_records_in_pinned_corpus": 0,
        "related_group_count": len(related_group_counts),
        "related_group_record_counts": related_group_counts,
        "blind_permission": False,
        "metric_eligible": False,
        "source_text_in_manifest": False,
        "prior_24gram_matches_recomputed": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
