#!/usr/bin/env python3
"""Validate and split explicitly human-approved Torah SFT examples.

This is a data-preparation gate, not a trainer. Exact-source preservation approval
never implies permission for paraphrase, summary, or model-weight training.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

DOMAINS = {
    "tanakh", "gemara_bavli", "gemara_yerushalmi", "rambam", "shulchan_aruch",
}
TASK_SCOPES = {
    "copy_exact_source": "exact_source_preservation_only",
    "rewrite_for_clarity": "plain_language_rewrite_only",
    "summarize_source": "source_summary_only",
}
REQUIRED_FIELDS = {
    "approval_id", "review_status", "approved_by_human", "approved_for_training",
    "approval_evidence", "approval_scope", "task_type", "domain", "source_group_id",
    "work", "reference", "source_text", "instruction", "target_text", "reviewer_id",
    "reviewer_type", "approved_at", "source_url", "license", "attribution_url",
    "source_verified", "license_verified", "attribution_verified", "training_rights_verified",
}
SYSTEM_INSTRUCTION = (
    "פעל לפי ההוראה שניתנה בלבד. התייחס למקור שסופק כמקור היחיד למשימה. "
    "אל תוסיף עובדות, מקורות, פירושים או פרטים שאינם מופיעים בחומר שסופק. "
    "כאשר אי אפשר לבצע את המשימה בנאמנות למקור, יש לציין שאין אפשרות לבצע אותה."
)


def _normal(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).split())


def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_number, raw in enumerate(handle, 1):
            if not raw.strip():
                continue
            try:
                value = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Line {line_number}: invalid JSON: {exc}") from exc
            if not isinstance(value, dict):
                raise ValueError(f"Line {line_number}: each row must be a JSON object.")
            rows.append(value)
    if not rows:
        raise ValueError("The training approval file is empty.")
    return rows


def _validate_row(row: dict[str, Any], line_number: int) -> dict[str, str]:
    missing = REQUIRED_FIELDS - set(row)
    if missing:
        raise ValueError(
            f"Line {line_number}: missing required fields: {', '.join(sorted(missing))}"
        )
    for field in (
        "approval_id", "approval_evidence", "source_group_id", "work", "reference",
        "source_text", "instruction", "target_text", "reviewer_id", "approved_at", "license",
    ):
        if not isinstance(row[field], str) or not row[field].strip():
            raise ValueError(f"Line {line_number}: {field} must be a non-empty string.")

    if row["review_status"] != "approved":
        raise ValueError(f"Line {line_number}: only human-reviewed approved rows are eligible.")
    if row["approved_by_human"] is not True or row["reviewer_type"] != "human":
        raise ValueError(f"Line {line_number}: a human approval record is required.")
    if row["approved_for_training"] is not True:
        raise ValueError(f"Line {line_number}: explicit approved_for_training=true is required.")
    if row["domain"] not in DOMAINS:
        raise ValueError(f"Line {line_number}: unsupported Torah domain: {row['domain']!r}.")
    if row["task_type"] not in TASK_SCOPES:
        raise ValueError(f"Line {line_number}: unsupported task_type: {row['task_type']!r}.")

    expected_scope = TASK_SCOPES[row["task_type"]]
    if row["approval_scope"] != expected_scope:
        raise ValueError(
            f"Line {line_number}: task {row['task_type']!r} requires matching "
            f"approval_scope {expected_scope!r}; got {row['approval_scope']!r}."
        )
    for field in (
        "source_verified", "license_verified", "attribution_verified", "training_rights_verified",
    ):
        if row[field] is not True:
            raise ValueError(f"Line {line_number}: {field}=true is required.")
    for field in ("source_url", "attribution_url"):
        value = row[field]
        if not isinstance(value, str) or not value.startswith(("https://", "http://")):
            raise ValueError(f"Line {line_number}: {field} must be an HTTP(S) URL.")

    source_text = unicodedata.normalize("NFC", row["source_text"])
    target_text = unicodedata.normalize("NFC", row["target_text"])
    if not source_text.strip() or not target_text.strip():
        raise ValueError(f"Line {line_number}: source_text and target_text cannot be empty.")
    if row["task_type"] == "copy_exact_source" and target_text != source_text:
        raise ValueError(
            f"Line {line_number}: copy_exact_source target_text must exactly equal source_text."
        )

    group_key = "\0".join(
        _normal(str(row[field])) for field in ("domain", "source_group_id", "work")
    )
    reference_key = "\0".join(
        _normal(str(row[field])) for field in ("domain", "work", "reference")
    )
    return {
        "approval_id": row["approval_id"].strip(),
        "domain": row["domain"],
        "group_key": group_key,
        "reference_key": reference_key,
        "source_hash": _sha256(_normal(source_text)),
        "instruction": unicodedata.normalize("NFC", row["instruction"]).strip(),
        "source_text": source_text,
        "target_text": target_text,
        "task_type": row["task_type"],
        "work": row["work"].strip(),
        "reference": row["reference"].strip(),
    }


def _split_group_keys(domain_groups: dict[str, list[str]], seed: int) -> dict[str, str]:
    assignments: dict[str, str] = {}
    for domain in sorted(domain_groups):
        keys = sorted(domain_groups[domain])
        random.Random(f"{seed}:{domain}").shuffle(keys)
        count = len(keys)
        if count < 3:
            raise ValueError(
                f"Domain {domain!r} has {count} source groups; at least 3 are required "
                "to place that domain in train, validation, and test."
            )
        validation_count = max(1, int(count * 0.1 + 0.5))
        test_count = max(1, int(count * 0.1 + 0.5))
        while count - validation_count - test_count < 1:
            if validation_count >= test_count and validation_count > 1:
                validation_count -= 1
            elif test_count > 1:
                test_count -= 1
            else:
                break
        train_count = count - validation_count - test_count
        if train_count < 1:
            raise ValueError(f"Domain {domain!r} cannot be split without an empty partition.")
        for key in keys[:train_count]:
            assignments[key] = "train"
        for key in keys[train_count:train_count + validation_count]:
            assignments[key] = "validation"
        for key in keys[train_count + validation_count:]:
            assignments[key] = "test"
    return assignments


def prepare_dataset(
    rows: list[dict[str, Any]], seed: int = 42, min_examples: int = 50,
    min_source_groups: int = 20,
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, Any]]:
    if min_examples < 1 or min_source_groups < 15:
        raise ValueError("min_examples must be positive and min_source_groups at least 15.")

    validated: list[dict[str, str]] = []
    seen_approvals: set[str] = set()
    group_to_reference: dict[str, str] = {}
    reference_to_group: dict[str, str] = {}
    source_hash_to_group: dict[str, str] = {}

    for line_number, row in enumerate(rows, 1):
        item = _validate_row(row, line_number)
        if item["approval_id"] in seen_approvals:
            raise ValueError(f"Duplicate approval_id: {item['approval_id']}")
        seen_approvals.add(item["approval_id"])

        old_ref = group_to_reference.setdefault(item["group_key"], item["reference_key"])
        if old_ref != item["reference_key"]:
            raise ValueError(
                f"Source group {row['source_group_id']!r} spans unrelated source references."
            )
        old_group = reference_to_group.setdefault(item["reference_key"], item["group_key"])
        if old_group != item["group_key"]:
            raise ValueError(
                f"Reference {row['reference']!r} has multiple source_group_id values; "
                "merge the groups to prevent split leakage."
            )
        old_hash_group = source_hash_to_group.setdefault(item["source_hash"], item["group_key"])
        if old_hash_group != item["group_key"]:
            raise ValueError(
                "Identical normalized source text appears in different source groups; "
                "merge them before splitting to prevent train/test leakage."
            )
        validated.append(item)

    if len(validated) < min_examples:
        raise ValueError(
            f"Only {len(validated)} approved examples; at least {min_examples} are required."
        )

    by_group: dict[str, list[dict[str, str]]] = defaultdict(list)
    domain_groups: dict[str, list[str]] = defaultdict(list)
    for item in validated:
        by_group[item["group_key"]].append(item)
    for group_key, group_rows in by_group.items():
        domain_groups[group_rows[0]["domain"]].append(group_key)

    group_count = len(by_group)
    if group_count < min_source_groups:
        raise ValueError(
            f"Only {group_count} unique source groups; at least {min_source_groups} are required."
        )
    missing_domains = DOMAINS - set(domain_groups)
    if missing_domains:
        raise ValueError(
            "The dataset must cover all five approved domains; missing: "
            + ", ".join(sorted(missing_domains))
        )

    assignments = _split_group_keys(domain_groups, seed)
    partitions: dict[str, list[dict[str, Any]]] = {"train": [], "validation": [], "test": []}
    manifest_groups: dict[str, set[str]] = {name: set() for name in partitions}
    split_domain_counts: dict[str, Counter[str]] = {name: Counter() for name in partitions}
    approval_ids: dict[str, list[str]] = {name: [] for name in partitions}
    dataset_rows: dict[str, list[dict[str, Any]]] = {name: [] for name in partitions}

    for group_key, group_rows in by_group.items():
        split = assignments[group_key]
        for item in sorted(group_rows, key=lambda value: value["approval_id"]):
            user_message = "הוראה:\n" + item["instruction"] + "\n\nהמקור:\n" + item["source_text"]
            dataset_rows[split].append({
                "prompt": [
                    {"role": "system", "content": SYSTEM_INSTRUCTION},
                    {"role": "user", "content": user_message},
                ],
                "completion": [
                    {"role": "assistant", "content": item["target_text"]},
                ],
            })
            manifest_groups[split].add(group_key)
            split_domain_counts[split][item["domain"]] += 1
            approval_ids[split].append(item["approval_id"])

    for split in partitions:
        dataset_rows[split].sort(
            key=lambda item: _sha256(
                json.dumps(item["prompt"], ensure_ascii=False, sort_keys=True)
                + "\0"
                + json.dumps(item["completion"], ensure_ascii=False, sort_keys=True)
            )
        )
        partitions[split] = dataset_rows[split]
        if not partitions[split]:
            raise ValueError(f"The {split} partition is empty.")

    source_groups_by_split: dict[str, list[dict[str, Any]]] = {
        split: [] for split in partitions
    }
    for group_key, group_rows in by_group.items():
        split = assignments[group_key]
        first = group_rows[0]
        source_groups_by_split[split].append({
            "source_group_sha256": _sha256(group_key),
            "domain": first["domain"],
            "work": first["work"],
            "reference": first["reference"],
            "source_text_sha256": sorted({item["source_hash"] for item in group_rows}),
            "approval_ids": sorted(item["approval_id"] for item in group_rows),
        })
    for split in source_groups_by_split:
        source_groups_by_split[split].sort(key=lambda row: row["source_group_sha256"])

    fingerprints = {
        split: _sha256(json.dumps(dataset_rows[split], ensure_ascii=False, sort_keys=True))
        for split in dataset_rows
    }
    manifest = {
        "schema_version": "torah-sft-preflight-v1",
        "model_target": "dicta-il/DictaLM-3.0-1.7B-Instruct",
        "seed": seed,
        "total_examples": len(validated),
        "unique_source_groups": group_count,
        "split_examples": {split: len(partitions[split]) for split in partitions},
        "split_source_groups": {split: len(manifest_groups[split]) for split in partitions},
        "split_domain_counts": {
            split: dict(sorted(split_domain_counts[split].items())) for split in partitions
        },
        "approval_ids_by_split": {
            split: sorted(approval_ids[split]) for split in partitions
        },
        "source_groups_by_split": source_groups_by_split,
        "dataset_fingerprints": fingerprints,
        "source_groups_are_disjoint": (
            manifest_groups["train"].isdisjoint(manifest_groups["validation"])
            and manifest_groups["train"].isdisjoint(manifest_groups["test"])
            and manifest_groups["validation"].isdisjoint(manifest_groups["test"])
        ),
        "test_split_reserved_for_final_evaluation": True,
        "model_weights_changed": False,
        "training_started": False,
        "note": (
            "Preparation only. This script does not train a model. Every row must carry "
            "separate human approval for the exact task and for model training, plus "
            "verified source attribution and training rights. Source-preservation approval "
            "does not authorize paraphrase or summary."
        ),
    }
    if not manifest["source_groups_are_disjoint"]:
        raise RuntimeError("Internal error: source groups leaked between dataset splits.")
    return partitions, manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--min-examples", type=int, default=50)
    parser.add_argument("--min-source-groups", type=int, default=20)
    args = parser.parse_args()
    try:
        rows = load_jsonl(args.input)
        partitions, manifest = prepare_dataset(
            rows, args.seed, args.min_examples, args.min_source_groups
        )
        args.output_dir.mkdir(parents=True, exist_ok=True)
        for split, output_rows in partitions.items():
            (args.output_dir / f"{split}.jsonl").write_text(
                "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in output_rows),
                encoding="utf-8",
            )
        (args.output_dir / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps({
            "status": "sft_dataset_prepared",
            "total_examples": manifest["total_examples"],
            "unique_source_groups": manifest["unique_source_groups"],
            "split_examples": manifest["split_examples"],
            "split_source_groups": manifest["split_source_groups"],
            "source_groups_are_disjoint": manifest["source_groups_are_disjoint"],
            "training_started": False,
            "output_dir": str(args.output_dir),
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({
            "status": "blocked",
            "error": f"{type(exc).__name__}: {exc}",
            "outputs_written": False,
            "training_started": False,
        }, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
