#!/usr/bin/env python3
"""Prototype global normalized-content grouping for leakage-safe corpus splits.

This module is deliberately independent of corpus generation. It groups records
that have the same normalized text across different references while retaining
each record and its provenance. A downstream builder may assign a split to a
group, but must not split members of the same group across Train/Validation/Blind.

The module consumes source rows only. It never opens Blind artifacts, answer
keys, model outputs, or training checkpoints.
"""
from __future__ import annotations

import hashlib
import html
import unicodedata
from collections import defaultdict
from typing import Any, Iterable


def normalize_content(text: str) -> str:
    """Normalize like the independent collision audit: NFKC, no marks,
    punctuation/symbols to spaces, and collapsed whitespace.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    value = html.unescape(unicodedata.normalize("NFKC", text)).casefold()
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


def normalized_content_sha256(text: str) -> str:
    normalized = normalize_content(text)
    if not normalized:
        raise ValueError("text is empty after normalization")
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _optional_string(value: Any) -> str | None:
    if value is None:
        return None
    result = str(value).strip()
    return result or None


def build_content_groups(
    rows: Iterable[dict[str, Any]],
    *,
    text_field: str = "text",
    id_field: str = "record_id",
) -> list[dict[str, Any]]:
    """Build stable global content groups without deleting provenance rows.

    Each row must have a non-empty unique ID and non-empty text. Group IDs are
    content-derived and independent of input order, work, reference, and split.
    Returned group records contain IDs and provenance metadata, not source text.
    """
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    seen_ids: set[str] = set()

    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise TypeError(f"row {index} must be an object")
        record_id = str(row.get(id_field, "")).strip()
        if not record_id:
            raise ValueError(f"row {index} is missing {id_field}")
        if record_id in seen_ids:
            raise ValueError(f"duplicate {id_field}: {record_id}")
        seen_ids.add(record_id)

        text = row.get(text_field)
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"record {record_id} is missing non-empty {text_field}")
        digest = normalized_content_sha256(text)
        grouped[digest].append({
            "record_id": record_id,
            "work": _optional_string(row.get("work")),
            "reference": _optional_string(row.get("reference")),
            "domain": _optional_string(row.get("domain")),
            "version_title": _optional_string(row.get("version_title")),
        })

    result: list[dict[str, Any]] = []
    for digest in sorted(grouped):
        members = sorted(grouped[digest], key=lambda item: item["record_id"])
        result.append({
            "group_id": f"normalized-text-sha256:{digest}",
            "normalized_text_sha256": digest,
            "record_count": len(members),
            "members": members,
        })
    return result


def find_cross_split_group_collisions(
    groups: Iterable[dict[str, Any]],
    split_by_record_id: dict[str, str],
) -> list[dict[str, Any]]:
    """Report any normalized-content group assigned to more than one split.

    All group members must have exactly one non-empty split assignment. This is
    a fail-closed validation helper; it does not choose or change assignments.
    """
    if not isinstance(split_by_record_id, dict):
        raise TypeError("split_by_record_id must be a dictionary")
    collisions: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for group in groups:
        group_id = str(group.get("group_id", "")).strip()
        members = group.get("members")
        if not group_id or not isinstance(members, list) or not members:
            raise ValueError("each content group must have a group_id and non-empty members")
        record_ids = [str(member.get("record_id", "")).strip() for member in members]
        if any(not record_id for record_id in record_ids):
            raise ValueError(f"group {group_id} has a member without record_id")
        if len(record_ids) != len(set(record_ids)):
            raise ValueError(f"group {group_id} contains duplicate record IDs")
        for record_id in record_ids:
            if record_id in seen_ids:
                raise ValueError(f"record appears in more than one content group: {record_id}")
            seen_ids.add(record_id)
            split = split_by_record_id.get(record_id)
            if not isinstance(split, str) or not split.strip():
                raise ValueError(f"record {record_id} has no split assignment")

        splits = sorted({split_by_record_id[record_id].strip() for record_id in record_ids})
        if len(splits) > 1:
            collisions.append({
                "group_id": group_id,
                "normalized_text_sha256": group.get("normalized_text_sha256"),
                "splits": splits,
                "record_ids": sorted(record_ids),
            })
    return collisions


def assert_group_split_isolation(
    groups: Iterable[dict[str, Any]],
    split_by_record_id: dict[str, str],
) -> None:
    collisions = find_cross_split_group_collisions(groups, split_by_record_id)
    if collisions:
        raise ValueError(
            f"normalized content groups cross split boundaries: {len(collisions)} group(s)"
        )
