#!/usr/bin/env python3
"""Locate Rambam passages in IA OCR for scan-page review only.

This tool downloads only IA OCR text + page-number metadata, searches for
predeclared locator fragments, and emits page references/hashes. It does not
export OCR text, create a corpus, change rights, or authorize training.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import unicodedata
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


MAX_TEXT_BYTES = 50 * 1024 * 1024
MAX_JSON_BYTES = 4 * 1024 * 1024
LOCATOR_VERSION = "1.0.1"
USER_AGENT = f"TorahEditorResearchScanLocator/{LOCATOR_VERSION} (read-only public scan audit)"

TARGETS: dict[str, tuple[str, ...]] = {
    "beit_habechirah_4_1": (
        "אבן היתה בקדש הקדשים במערבו",
        "אבן היתה בקדש הקדשים",
        "שבנה שלמה את הבית וידע שסופו",
    ),
    "avadim_1_1": (
        "עבד עברי האמור בתורה",
        "זה ישראלי שמכרו אותו",
        "מכרו אותו בית דין על כרחו",
    ),
}

ITEMS = {
    "sefermishnehtora038800": "volume_III",
    "sefermishnehtora048800": "volume_IV",
}


def fetch_bytes(url: str, limit: int) -> bytes:
    last_error: Exception | None = None
    for attempt in range(4):
        request = Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "*/*",
            },
        )
        try:
            with urlopen(request, timeout=120) as response:
                payload = response.read(limit + 1)
                if len(payload) > limit:
                    raise RuntimeError(
                        f"download exceeded configured limit ({limit} bytes): {url}"
                    )
                if not payload:
                    raise RuntimeError(f"empty download: {url}")
                return payload
        except HTTPError as exc:
            last_error = exc
            if exc.code in (400, 401, 403, 404):
                break
        except (URLError, TimeoutError, OSError, RuntimeError) as exc:
            last_error = exc
        if attempt < 3:
            time.sleep(2 ** attempt)
    raise RuntimeError(f"download failed for {url}: {last_error}") from last_error


def sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def normalize_hebrew(value: str) -> str:
    value = unicodedata.normalize("NFKC", value)
    chars: list[str] = []
    for char in value:
        if unicodedata.category(char) in {"Mn", "Me"}:
            continue
        category = unicodedata.category(char)
        if category.startswith("L") or category.startswith("N"):
            chars.append(char)
        else:
            chars.append(" ")
    return re.sub(r"\s+", " ", "".join(chars)).strip()


def extract_page_records(data: Any) -> tuple[dict[int, dict[str, Any]], Any]:
    if not isinstance(data, dict):
        return {}, {"unexpected_root_type": type(data).__name__}
    raw_pages = data.get("pages")
    if not isinstance(raw_pages, list):
        return {}, {
            "top_level_keys": sorted(str(key) for key in data.keys()),
            "pages_type": type(raw_pages).__name__,
        }

    by_leaf: dict[int, dict[str, Any]] = {}
    for record in raw_pages:
        if not isinstance(record, dict):
            continue
        try:
            leaf = int(record.get("leafNum"))
        except (TypeError, ValueError):
            continue
        by_leaf[leaf] = record

    sample = []
    for leaf in sorted(by_leaf)[:3]:
        record = by_leaf[leaf]
        sample.append({
            "leafNum": leaf,
            "pageNumber": record.get("pageNumber"),
            "ocr_value": record.get("ocr_value"),
            "confidence": record.get("confidence"),
        })
    return by_leaf, {
        "top_level_keys": sorted(str(key) for key in data.keys()),
        "declared_pages_count": len(raw_pages),
        "parsed_leaf_records": len(by_leaf),
        "sample_records": sample,
        "global_confidence": data.get("confidence"),
    }


def split_ocr_pages(text: str) -> tuple[list[str], str]:
    if "\f" in text:
        pages = text.split("\f")
        while pages and not pages[0].strip():
            pages.pop(0)
        while pages and not pages[-1].strip():
            pages.pop()
        return pages, "form_feed"

    # Do not guess page boundaries from ordinary blank lines. The report will
    # retain global marker counts but will not assign a leaf number.
    return [], "no_reliable_page_separator"


def page_number_for_leaf(
    leaf: int, records: dict[int, dict[str, Any]]
) -> dict[str, Any]:
    record = records.get(leaf)
    if not record:
        return {
            "printed_page_number": None,
            "page_number_ocr_candidates": None,
            "page_number_confidence": None,
            "page_number_record_found": False,
        }
    return {
        "printed_page_number": record.get("pageNumber"),
        "page_number_ocr_candidates": record.get("ocr_value"),
        "page_number_confidence": record.get("confidence"),
        "page_number_record_found": True,
    }


def locate_targets(
    pages: list[str], page_records: dict[int, dict[str, Any]]
) -> dict[str, Any]:
    results: dict[str, Any] = {}
    normalized_markers = {
        target: [(index, normalize_hebrew(marker)) for index, marker in enumerate(markers, 1)]
        for target, markers in TARGETS.items()
    }

    for target, markers in normalized_markers.items():
        candidates: list[dict[str, Any]] = []
        for page_index, page_text in enumerate(pages, 1):
            normalized_page = normalize_hebrew(page_text)
            matched = [
                marker_id
                for marker_id, marker in markers
                if marker and marker in normalized_page
            ]
            if not matched:
                continue
            candidate = {
                "physical_leaf": page_index,
                "matched_marker_ids": matched,
                "marker_match_count": len(matched),
                **page_number_for_leaf(page_index, page_records),
            }
            candidates.append(candidate)

        candidates.sort(
            key=lambda candidate: (
                -candidate["marker_match_count"],
                candidate["physical_leaf"],
            )
        )
        results[target] = {
            "candidate_count": len(candidates),
            "candidates": candidates[:20],
            "locator_confirmed": False,
            "requires_visual_scan_review": True,
            "text_transcription_verified": False,
        }
    return results


def process_item(item_id: str) -> dict[str, Any]:
    text_filename = f"{item_id}_djvu.txt"
    page_filename = f"{item_id}_page_numbers.json"
    base_url = f"https://archive.org/download/{item_id}"

    text_bytes = fetch_bytes(f"{base_url}/{text_filename}", MAX_TEXT_BYTES)
    page_bytes = fetch_bytes(f"{base_url}/{page_filename}", MAX_JSON_BYTES)

    text = text_bytes.decode("utf-8", errors="replace")
    page_numbers = json.loads(page_bytes.decode("utf-8"))
    page_records, page_summary = extract_page_records(page_numbers)
    pages, split_method = split_ocr_pages(text)

    result: dict[str, Any] = {
        "item_id": item_id,
        "volume": ITEMS[item_id],
        "retrieval_status": "success",
        "files": {
            text_filename: {
                "bytes": len(text_bytes),
                "sha256": sha256(text_bytes),
            },
            page_filename: {
                "bytes": len(page_bytes),
                "sha256": sha256(page_bytes),
            },
        },
        "page_number_metadata": page_summary,
        "ocr_layout": {
            "character_count": len(text),
            "form_feed_count": text.count("\f"),
            "page_split_method": split_method,
            "ocr_page_count": len(pages),
            "page_number_leaf_count": len(page_records),
            "page_count_match": bool(pages) and len(pages) == len(page_records),
        },
        "targets": {},
        "source_text_exported": False,
        "training_use": False,
        "training_authorized": False,
        "dataset_imported": False,
    }

    if pages:
        result["targets"] = locate_targets(pages, page_records)
    else:
        normalized_all = normalize_hebrew(text)
        for target, markers in TARGETS.items():
            matched = [
                index
                for index, marker in enumerate(markers, 1)
                if normalize_hebrew(marker) in normalized_all
            ]
            result["targets"][target] = {
                "candidate_count": 0,
                "candidates": [],
                "global_marker_ids_found_without_page_boundaries": matched,
                "locator_confirmed": False,
                "requires_visual_scan_review": True,
                "text_transcription_verified": False,
            }
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--item-id", choices=sorted(ITEMS), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    try:
        report = process_item(args.item_id)
    except Exception as exc:  # noqa: BLE001 - report a structured retrieval failure
        report = {
            "item_id": args.item_id,
            "volume": ITEMS[args.item_id],
            "retrieval_status": "failed",
            "error_type": type(exc).__name__,
            "error": str(exc)[:1200],
            "source_text_exported": False,
            "training_use": False,
            "training_authorized": False,
            "dataset_imported": False,
        }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "item_id": report.get("item_id"),
        "volume": report.get("volume"),
        "retrieval_status": report.get("retrieval_status"),
        "ocr_layout": report.get("ocr_layout"),
        "targets": {
            name: {
                "candidate_count": target.get("candidate_count"),
                "candidates": target.get("candidates", [])[:8],
                "global_marker_ids_found_without_page_boundaries":
                    target.get("global_marker_ids_found_without_page_boundaries", []),
            }
            for name, target in report.get("targets", {}).items()
        },
        "source_text_exported": False,
        "training_use": False,
        "training_authorized": False,
        "dataset_imported": False,
    }, ensure_ascii=False, indent=2))

    return 0 if report.get("retrieval_status") == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
