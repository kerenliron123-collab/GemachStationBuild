#!/usr/bin/env python3
"""Build an exact file-name navigation index for the Leiden Yerushalmi scan collection.

The catalog's folio/tractate/chapter strings are preserved verbatim. This index is
not a printed daf locator and does not claim textual transcription or source approval.
"""
from __future__ import annotations
import argparse, json, re
from collections import defaultdict
from pathlib import Path
from typing import Any

PATTERN = re.compile(
    r"\bYL\s+(?P<leaf>[ab]\d{3})\s+"
    r"(?:(?:\d{4}\s+\d{2}\s*)|(?:\d{4}\s+\d{2}-))?"
    r"(?P<tractate>[A-Z][A-Z' -]*?)\s+"
    r"(?P<catalog_chapter>\d{2}(?:[,.-]\d{2})?)\s*-\s*"
    r"(?P<side>left|right)\s+page\.",
    re.IGNORECASE,
)

def parse_file(row: dict[str, Any]) -> dict[str, Any]:
    title = str(row.get("file_title", ""))
    match = PATTERN.search(title)
    if not match:
        raise ValueError(f"Unparsed Leiden scan title: {title}")
    if row.get("status") != "verified_public_domain_scan":
        raise ValueError(f"File is not a verified Public Domain scan: {title}")
    if str(row.get("license_short_name", "")).casefold() != "public domain":
        raise ValueError(f"File license label is not Public domain: {title}")
    if str(row.get("usage_terms", "")).casefold() != "public domain":
        raise ValueError(f"File usage terms are not Public domain: {title}")
    if str(row.get("copyrighted", "")).casefold() not in {"false", "no", "0"}:
        raise ValueError(f"File Copyrighted flag is not false: {title}")

    groups = match.groupdict()
    leaf = groups["leaf"].lower()
    tractate = re.sub(r"\s+", " ", groups["tractate"].strip()).upper()
    chapter = groups["catalog_chapter"]
    side = groups["side"].lower()
    return {
        "file_title": title,
        "page_url": row.get("page_url"),
        "original_file_url": row.get("original_file_url"),
        "catalog_leaf_code": leaf,
        "catalog_leaf_number": int(leaf[1:]),
        "catalog_side": side,
        "catalog_tractate_label": tractate,
        "catalog_chapter_label": chapter,
        "catalog_locator_label": f"{tractate} {chapter}",
        "image_width": row.get("width"),
        "image_height": row.get("height"),
        "file_size_bytes": row.get("size_bytes"),
        "commons_page_id": row.get("pageid"),
        "rights_status": row.get("status"),
        "license_short_name": row.get("license_short_name"),
        "usage_terms": row.get("usage_terms"),
        "copyrighted": row.get("copyrighted"),
    }

def build_index(report: dict[str, Any], expected_minimum: int = 1341) -> dict[str, Any]:
    rows = report.get("files")
    if not isinstance(rows, list):
        raise ValueError("Inventory report has no files array.")
    if len(rows) < expected_minimum:
        raise ValueError(f"Expected at least {expected_minimum} files, got {len(rows)}.")

    pages = [parse_file(row) for row in rows]
    seen = set()
    for page in pages:
        title = page["file_title"]
        if title in seen:
            raise ValueError(f"Duplicate file title in inventory: {title}")
        seen.add(title)

    pages.sort(key=lambda page: (
        page["catalog_tractate_label"],
        page["catalog_leaf_code"],
        page["catalog_chapter_label"],
        page["catalog_side"],
    ))

    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for page in pages:
        groups[page["catalog_tractate_label"]].append(page)

    tractates = []
    for tractate, items in sorted(groups.items()):
        tractates.append({
            "catalog_tractate_label": tractate,
            "file_count": len(items),
            "distinct_leaf_codes": len({x["catalog_leaf_code"] for x in items}),
            "catalog_chapter_labels": sorted({x["catalog_chapter_label"] for x in items}),
            "pages": items,
        })

    return {
        "status": "leiden_yerushalmi_scan_locator_index_completed",
        "manuscript": "Leiden University Libraries Or. 4720 (Scaliger 3)",
        "copy_date": "1289",
        "copy_location": "Rome",
        "scribe": "Jehiel ben Jekuthiel ben Benjamin ha-Rofe",
        "source_inventory_file_count": len(rows),
        "indexed_file_count": len(pages),
        "unparsed_file_count": 0,
        "distinct_tractate_labels": len(tractates),
        "all_file_level_rights_verified": True,
        "all_catalog_chapter_labels_preserved_verbatim": True,
        "index_policy": (
            "The index exposes catalog filename labels only: manuscript leaf code, "
            "left/right scan side, tractate label, and chapter label. These are not "
            "printed daf references, not a transcription, and not a claim that a "
            "specific passage has been textually verified."
        ),
        "tractates": tractates,
        "flat_pages": pages,
        "training_authorized_count": 0,
        "dataset_created": False,
        "model_weights_changed": False,
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-minimum", type=int, default=1341)
    args = parser.parse_args()
    report = json.loads(args.input.read_text(encoding="utf-8"))
    result = build_index(report, args.expected_minimum)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": result["status"],
        "source_inventory_file_count": result["source_inventory_file_count"],
        "indexed_file_count": result["indexed_file_count"],
        "unparsed_file_count": result["unparsed_file_count"],
        "distinct_tractate_labels": result["distinct_tractate_labels"],
        "training_authorized_count": result["training_authorized_count"],
    }, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
