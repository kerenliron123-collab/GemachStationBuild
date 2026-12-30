#!/usr/bin/env python3
"""Build a hash-only quarantine manifest from two unchecked rows in a prior public artifact.

The pending rows are not present as exact records in the pinned canonical input.
Their exact text is extracted only from the previously inspected public Train/
Validation artifact, validated by record ID and metadata, and never written to
the manifest. The current canonical input is scanned for normalized 24-gram
matches; every source group containing a quotation is added to quarantine.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import html
import json
import re
import unicodedata
from collections import defaultdict
from pathlib import Path
from typing import Any

EXPECTED_ROWS = {
    "a56c88093e2bb687288ffd4b4ee8eedebf3c04561fcb60efa8b564bd8c909722": {
        "reference": "Shulchan Arukh, Choshen Mishpat 312:14",
        "source_text_sha256": "852309098e8ec541484373c0789a29f86e857e311f2f6e09dceab6bd558d4380",
        "version_title": "Wikisource transcription (CC BY-SA 4.0; page marked unchecked)",
        "license": "CC-BY-SA-4.0",
        "prior_split": "train",
        "expected_gram_match_count": 314,
        "expected_matched_segment_count": 1,
        "expected_group_keys": [
            "Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|312"
        ],
    },
    "e8c44134c204d6393908a4a0b4d88a4406e02db3f8b06b9be8985f7f9374375f": {
        "reference": "Shulchan Arukh, Choshen Mishpat 34:34",
        "source_text_sha256": "4b1e7107b6b3791697b1bdc057a9ecb66c1861f69fbb75141fea38a3f05db8e3",
        "version_title": "Wikisource transcription (CC BY-SA 4.0; page marked unchecked)",
        "license": "CC-BY-SA-4.0",
        "prior_split": "validation",
        "expected_gram_match_count": 155,
        "expected_matched_segment_count": 6,
        "expected_group_keys": [
            "Gemara|Kiddushin|78",
            "Gemara|Sanhedrin|48",
            "Rambam|Mishneh Torah, Ritual Slaughter|10",
            "Rambam|Mishneh Torah, Testimony|12",
            "Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|34",
        ],
    },
}
EXPECTED_GROUP_RECORD_COUNTS = {
    "Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|312": 20,
    "Gemara|Kiddushin|78": 21,
    "Gemara|Sanhedrin|48": 19,
    "Rambam|Mishneh Torah, Ritual Slaughter|10": 14,
    "Rambam|Mishneh Torah, Testimony|12": 10,
    "Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|34": 35,
}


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


def normalized_24gram_hashes(value: str) -> set[str]:
    normalized = normalize(value)
    if len(normalized) < 24:
        raise ValueError("Pending source is too short for normalized 24-gram quarantine.")
    return {
        sha256(normalized[index:index + 24])
        for index in range(len(normalized) - 23)
    }


def source_group_key(row: dict[str, Any]) -> str:
    domain = str(row.get("domain", "")).strip()
    work = str(row.get("work", "")).strip()
    path = row.get("segment_path")
    if not isinstance(path, list) or not path:
        raise ValueError("A pending-source quotation match lacks a segment_path.")
    try:
        index = int(path[0])
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Cannot derive source group key from segment_path: {path!r}") from exc
    if domain == "Gemara Bavli":
        family, section = "Gemara", index
    elif domain == "Rambam":
        family, section = "Rambam", index + 1
    elif domain == "Shulchan Aruch":
        family, section = "Shulchan Arukh", index + 1
    elif domain == "Gemara Yerushalmi":
        family, section = "Yerushalmi", index
    else:
        family, section = domain, index
    return f"{family}|{work}|{section}"


def load_prior_pending_rows(prior_dir: Path) -> dict[str, dict[str, Any]]:
    found: dict[str, dict[str, Any]] = {}
    for split in ("train", "validation"):
        path = prior_dir / f"{split}.jsonl.gz"
        with gzip.open(path, "rt", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, 1):
                if not line.strip():
                    continue
                row = json.loads(line)
                record_id = str(row.get("record_id", ""))
                if record_id not in EXPECTED_ROWS:
                    continue
                expected = EXPECTED_ROWS[record_id]
                if record_id in found:
                    raise ValueError(f"Duplicate prior-artifact pending record: {record_id}.")
                text = row.get("text")
                if not isinstance(text, str) or not text.strip():
                    raise ValueError(f"Prior-artifact pending record has no text: {record_id}.")
                if sha256(text) != expected["source_text_sha256"]:
                    raise ValueError(f"Prior-artifact pending record SHA mismatch: {record_id}.")
                if split != expected["prior_split"]:
                    raise ValueError(f"Prior-artifact split changed for {record_id}: {split}.")
                if row.get("canonical_ref_candidate") != expected["reference"]:
                    raise ValueError(f"Prior-artifact reference candidate changed for {record_id}.")
                if row.get("canonical_ref_verified") is True:
                    raise ValueError(f"Prior-artifact source is no longer marked unverified: {record_id}.")
                if row.get("license") != expected["license"]:
                    raise ValueError(f"Prior-artifact license changed for {record_id}.")
                if row.get("version_title") != expected["version_title"]:
                    raise ValueError(f"Prior-artifact edition changed for {record_id}.")
                if "לא בדוק" not in str(row.get("source_note", "")):
                    raise ValueError(f"Prior-artifact row no longer carries its unchecked-page note: {record_id}.")
                if row.get("segment_path") not in (None, []):
                    raise ValueError(f"Prior-artifact pending row unexpectedly has a verified segment path: {record_id}.")
                if row.get("source_structure") is not None:
                    raise ValueError(f"Prior-artifact pending row unexpectedly has a verified source schema: {record_id}.")
                found[record_id] = {
                    "record_id": record_id,
                    "reference": expected["reference"],
                    "source_text": text,
                    "source_text_sha256": expected["source_text_sha256"],
                    "normalized_24gram_sha256s": normalized_24gram_hashes(text),
                    "prior_split": split,
                    "license": expected["license"],
                    "version_title": expected["version_title"],
                    "canonical_ref_verified": False,
                    "permission_status": "pending",
                    "private_blind_permission": False,
                    "metric_eligible": False,
                }
    missing = sorted(set(EXPECTED_ROWS) - set(found))
    if missing:
        raise ValueError(f"Pending records missing from prior public Train/Validation artifact: {missing}.")
    return found


def scan_current_corpus(input_jsonl: Path, pending_rows: dict[str, dict[str, Any]]) -> dict[str, Any]:
    grams_to_ids: dict[str, set[str]] = defaultdict(set)
    for record_id, row in pending_rows.items():
        for gram_hash in row["normalized_24gram_sha256s"]:
            grams_to_ids[gram_hash].add(record_id)
    pattern = re.compile("|".join(
        re.escape(gram)
        for record_id, row in pending_rows.items()
        for gram in [normalize(row["source_text"])[index:index + 24]
                     for index in range(len(normalize(row["source_text"])) - 23)]
    ))
    # Hash->source map is used after a string-level regex match; only source texts
    # are used in-memory and never serialized.
    string_gram_to_ids: dict[str, set[str]] = defaultdict(set)
    normalized_sources = {
        record_id: normalize(row["source_text"])
        for record_id, row in pending_rows.items()
    }
    for record_id, normalized in normalized_sources.items():
        for index in range(len(normalized) - 23):
            string_gram_to_ids[normalized[index:index + 24]].add(record_id)

    matched_gram_hashes = {record_id: set() for record_id in pending_rows}
    matched_segments = {record_id: set() for record_id in pending_rows}
    matched_groups = {record_id: set() for record_id in pending_rows}
    group_records: dict[str, set[tuple[str, str]]] = defaultdict(set)
    exact_current = {record_id: False for record_id in pending_rows}

    with input_jsonl.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            text = row.get("text")
            if not isinstance(text, str) or not text.strip():
                continue
            digest = sha256(text)
            for record_id, pending in pending_rows.items():
                if digest == pending["source_text_sha256"]:
                    exact_current[record_id] = True
            normalized = normalize(text)
            if len(normalized) < 24:
                continue
            if not pattern.search(normalized):
                continue
            source_group = source_group_key(row)
            row_matches: dict[str, set[str]] = defaultdict(set)
            for match in pattern.finditer(normalized):
                for record_id in string_gram_to_ids.get(match.group(0), ()):
                    row_matches[record_id].add(sha256(match.group(0)))
            for record_id, row_grams in row_matches.items():
                matched_gram_hashes[record_id].update(row_grams)
                segment_id = str(row.get("segment_id") or digest)
                matched_segments[record_id].add(segment_id)
                matched_groups[record_id].add(source_group)
            if row_matches:
                group_records[source_group].add((str(row.get("domain", "")), digest))

    all_groups = set().union(*matched_groups.values())
    group_counts = {key: len(group_records.get(key, set())) for key in sorted(all_groups)}
    summary = {}
    for record_id in pending_rows:
        summary[record_id] = {
            "normalized_24gram_match_count": len(matched_gram_hashes[record_id]),
            "matched_segment_count": len(matched_segments[record_id]),
            "matched_source_group_keys": sorted(matched_groups[record_id]),
            "exact_source_record_present_in_current_corpus": exact_current[record_id],
        }
    return {
        "per_source": summary,
        "group_record_counts": group_counts,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prior-public-splits-dir", type=Path, required=True)
    parser.add_argument("--input-jsonl", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    rows = load_prior_pending_rows(args.prior_public_splits_dir)
    scan = scan_current_corpus(args.input_jsonl, rows)

    combined_groups = set()
    for record_id, expected in EXPECTED_ROWS.items():
        actual = scan["per_source"][record_id]
        if actual["normalized_24gram_match_count"] != expected["expected_gram_match_count"]:
            raise ValueError(
                f"Pending text normalized 24-gram matches changed for {expected['reference']}: "
                f"expected {expected['expected_gram_match_count']}, found {actual['normalized_24gram_match_count']}."
            )
        if actual["matched_segment_count"] != expected["expected_matched_segment_count"]:
            raise ValueError(
                f"Pending text match-segment count changed for {expected['reference']}: "
                f"expected {expected['expected_matched_segment_count']}, found {actual['matched_segment_count']}."
            )
        if actual["matched_source_group_keys"] != expected["expected_group_keys"]:
            raise ValueError(
                f"Pending source-group coverage changed for {expected['reference']}: "
                f"expected {expected['expected_group_keys']}, found {actual['matched_source_group_keys']}."
            )
        if actual["exact_source_record_present_in_current_corpus"] is not False:
            raise ValueError("An unchecked page unexpectedly appeared as an exact row in the pinned current corpus.")
        combined_groups.update(actual["matched_source_group_keys"])

    if scan["group_record_counts"] != EXPECTED_GROUP_RECORD_COUNTS:
        raise ValueError(
            f"Pending quotation source-group record counts changed: expected {EXPECTED_GROUP_RECORD_COUNTS}, "
            f"found {scan['group_record_counts']}."
        )
    if len(combined_groups) != 6 or sum(scan["group_record_counts"].values()) != 119:
        raise ValueError("Pending quotation quarantine is not the expected six source groups / 119 canonical records.")

    source_manifest = []
    for record_id, row in rows.items():
        expected = EXPECTED_ROWS[record_id]
        source_manifest.append({
            "quarantine_id": "pending-chm-" + ("312-14" if "312:14" in row["reference"] else "34-34"),
            "reference": row["reference"],
            "record_id": record_id,
            "source_text_sha256": row["source_text_sha256"],
            "normalized_24gram_sha256s": sorted(row["normalized_24gram_sha256s"]),
            "prior_split": row["prior_split"],
            "source_page_status": "unchecked",
            "canonical_ref_verified": False,
            "permission_status": "pending",
            "private_blind_permission": False,
            "metric_eligible": False,
            "license": row["license"],
            "version_title": row["version_title"],
            "exact_source_record_present_in_current_corpus": False,
            "normalized_24gram_match_count": scan["per_source"][record_id]["normalized_24gram_match_count"],
            "matched_segment_count": scan["per_source"][record_id]["matched_segment_count"],
            "matched_source_group_keys": scan["per_source"][record_id]["matched_source_group_keys"],
        })

    result = {
        "schema_version": "pending-source-quarantine-v1",
        "status": "pending_only_not_permissioned",
        "source_scope": "Stage C public Train/Validation hygiene only; not private Blind permission",
        "source_count": 2,
        "sources": source_manifest,
        "expected_quarantine_result": {
            "matched_source_group_keys": sorted(combined_groups),
            "group_record_counts": scan["group_record_counts"],
            "expected_pending_quarantine_records": 119,
            "expected_pending_quarantine_source_groups": 6,
            "total_normalized_24gram_matches": 469,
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
        "pending_sources": 2,
        "exact_source_rows_in_current_corpus": 0,
        "matched_source_groups": len(combined_groups),
        "quarantined_source_group_rows": 119,
        "normalized_24gram_matches_by_source": {
            row["reference"]: row["normalized_24gram_match_count"] for row in source_manifest
        },
        "blind_permission": False,
        "metric_eligible": False,
        "source_text_in_manifest": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
