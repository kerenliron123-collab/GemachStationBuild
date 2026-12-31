#!/usr/bin/env python3
"""Map Rambam OCR fragments to IA physical scan leaves using hOCR page index.

The script exports page numbers, offsets, candidate scores and hashes only.
OCR/source text itself is never written to an artifact or the repository.
"""

from __future__ import annotations

import argparse
import difflib
import gzip
import hashlib
import json
import math
import re
import time
import unicodedata
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


VERSION = "1.1.0"
UA = f"TorahEditorHocrIndexAudit/{VERSION}"
ITEMS = {
    "sefermishnehtora038800": {
        "volume": "III",
        "targets": {
            "beit_habechirah_4_1": [
                "אבן היתה בקדש הקדשים במערבו",
                "בקדש הקדשים במערבו",
                "אבן היתה בקדש הקדשים",
                "שבנה שלמה את הבית וידע שסופו",
            ]
        },
    },
    "sefermishnehtora048800": {
        "volume": "IV",
        "targets": {
            "avadim_1_1": [
                "עבד עברי האמור בתורה",
                "זה ישראלי שמכרו אותו",
                "מכרו אותו בית דין על כרחו",
                "מכרו אותו בית דין",
            ]
        },
    },
}


def fetch(url: str, limit: int) -> bytes:
    last: Exception | None = None
    for attempt in range(2):
        req = Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
        try:
            with urlopen(req, timeout=45) as response:
                raw = response.read(limit + 1)
            if len(raw) > limit:
                raise RuntimeError(f"file exceeds limit: {url}")
            if not raw:
                raise RuntimeError(f"empty file: {url}")
            return raw
        except HTTPError as exc:
            last = exc
            if exc.code in (400, 401, 403, 404):
                break
        except (URLError, TimeoutError, OSError, RuntimeError) as exc:
            last = exc
        if attempt == 0:
            time.sleep(1)
    raise RuntimeError(f"download failed: {last}") from last


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKC", value)
    out = []
    for ch in value:
        if unicodedata.category(ch) in {"Mn", "Me"}:
            continue
        if unicodedata.category(ch)[0] in {"L", "N"}:
            out.append(ch)
        else:
            out.append(" ")
    return re.sub(r"\s+", " ", "".join(out)).strip()


def index_shape(value: Any) -> Any:
    if (
        isinstance(value, list)
        and value
        and all(
            isinstance(row, list)
            and len(row) == 4
            and all(isinstance(cell, int) for cell in row)
            for row in value
        )
    ):
        positions = sorted(set([0, 1, 2, len(value) // 2, len(value) - 3, len(value) - 2, len(value) - 1]))
        return {
            "type": "numeric_page_index_rows",
            "length": len(value),
            "sample_rows": [{"row": index, "values": value[index]} for index in positions if 0 <= index < len(value)],
        }
    return {"root_type": type(value).__name__}


def read_page_numbers(item_id: str) -> dict[int, dict[str, Any]]:
    url = f"https://archive.org/download/{item_id}/{item_id}_page_numbers.json"
    raw = fetch(url, 4 * 1024 * 1024)
    obj = json.loads(raw.decode("utf-8"))
    pages = obj.get("pages", []) if isinstance(obj, dict) else []
    out = {}
    for record in pages:
        if not isinstance(record, dict):
            continue
        try:
            out[int(record.get("leafNum"))] = record
        except (TypeError, ValueError):
            continue
    return out


def best_window_score(marker_tokens: list[str], page_tokens: list[str]) -> tuple[float, int, int, int] | None:
    if not marker_tokens or not page_tokens:
        return None
    n = len(marker_tokens)
    lengths = sorted({max(1, n - 1), n, n + 1})
    best: tuple[float, int, int, int] | None = None
    marker_text = " ".join(marker_tokens)

    for window_len in lengths:
        if window_len > len(page_tokens):
            continue
        for start in range(0, len(page_tokens) - window_len + 1):
            window = page_tokens[start:start + window_len]
            window_text = " ".join(window)
            score = difflib.SequenceMatcher(None, marker_text, window_text, autojunk=False).ratio()
            exact = sum(
                1 for a, b in zip(marker_tokens, window)
                if a == b
            )
            candidate = (score, exact, start, window_len)
            if best is None or candidate[:2] > best[:2]:
                best = candidate
    return best


def page_number_fields(leaf: int, page_numbers: dict[int, dict[str, Any]]) -> dict[str, Any]:
    record = page_numbers.get(leaf)
    if record is None:
        return {
            "page_number_record_found": False,
            "printed_page_number": None,
            "page_number_ocr_value": None,
            "page_number_confidence": None,
        }
    return {
        "page_number_record_found": True,
        "printed_page_number": record.get("pageNumber"),
        "page_number_ocr_value": record.get("ocr_value"),
        "page_number_confidence": record.get("confidence"),
    }


def search_pages(
    search_text: str,
    page_index: list[list[int]],
    page_numbers: dict[int, dict[str, Any]],
    item_id: str,
) -> dict[str, Any]:
    targets: dict[str, Any] = {}
    for target_name, markers in ITEMS[item_id]["targets"].items():
        marker_records = []
        for marker_id, marker in enumerate(markers, 1):
            marker_norm = normalize(marker)
            marker_tokens = marker_norm.split()
            exact_pages = []
            fuzzy_candidates = []

                    marker_set = set(marker_tokens)
            minimum_exact = max(1, math.ceil(len(marker_tokens) / 3))
            for row_index, row in enumerate(page_index):
                if not isinstance(row, list) or len(row) != 4:
                    continue
                text_start, text_end, html_start, html_end = row
                if text_end <= text_start or text_start < 0 or text_end > len(search_text):
                    continue
                page_chunk = search_text[text_start:text_end]
                page_norm = normalize(page_chunk)
                if not page_norm:
                    continue

                leaf = row_index + 1
                if marker_norm in page_norm:
                    exact_pages.append({
                        "physical_leaf_index_0based": row_index,
                        "physical_leaf_number_1based": leaf,
                        "search_text_char_range": [text_start, text_end],
                        "hocr_html_byte_range": [html_start, html_end],
                        "match_type": "exact_normalized",
                        "score": 1.0,
                        **page_number_fields(leaf, page_numbers),
                    })
                    continue

                page_tokens = page_norm.split()
                exact_overlap = len(marker_set.intersection(page_tokens))
                if exact_overlap < minimum_exact:
                    continue
                score = best_window_score(marker_tokens, page_tokens)
                if score is None:
                    continue
                ratio, exact_count, token_start, window_len = score
                minimum_exact = max(1, math.ceil(len(marker_tokens) / 3))
                if ratio >= 0.70 and exact_count >= minimum_exact:
                    fuzzy_candidates.append({
                        "physical_leaf_index_0based": row_index,
                        "physical_leaf_number_1based": leaf,
                        "search_text_char_range": [text_start, text_end],
                        "hocr_html_byte_range": [html_start, html_end],
                        "match_type": "fuzzy_word_window",
                        "score": round(ratio, 4),
                        "exact_token_count": exact_count,
                        "marker_token_count": len(marker_tokens),
                        "window_token_start_0based": token_start,
                        "window_token_count": window_len,
                        **page_number_fields(leaf, page_numbers),
                    })

            fuzzy_candidates.sort(key=lambda item: (-item["score"], -item["exact_token_count"], item["physical_leaf_index_0based"]))
            marker_records.append({
                "marker_id": marker_id,
                "exact_match_count": len(exact_pages),
                "exact_matches": exact_pages[:10],
                "fuzzy_candidate_count": len(fuzzy_candidates),
                "fuzzy_candidates": fuzzy_candidates[:10],
                "locator_confirmed": False,
                "requires_visual_scan_review": True,
            })
        targets[target_name] = {
            "marker_count": len(marker_records),
            "records": marker_records,
            "page_mapping_confirmed": False,
            "text_transcription_verified": False,
        }
    return targets


def run(item_id: str) -> dict[str, Any]:
    base = f"https://archive.org/download/{item_id}"
    search_name = f"{item_id}_hocr_searchtext.txt.gz"
    index_name = f"{item_id}_hocr_pageindex.json.gz"
    search_gz = fetch(f"{base}/{search_name}", 8 * 1024 * 1024)
    index_gz = fetch(f"{base}/{index_name}", 2 * 1024 * 1024)
    search_text = gzip.decompress(search_gz).decode("utf-8", errors="replace")
    page_index = json.loads(gzip.decompress(index_gz).decode("utf-8"))
    page_numbers = read_page_numbers(item_id)

    if not isinstance(page_index, list):
        raise RuntimeError("hOCR page index root is not a list")
    if not all(isinstance(row, list) and len(row) == 4 for row in page_index):
        raise RuntimeError("hOCR page index rows do not have four numeric values")

    return {
        "version": VERSION,
        "item_id": item_id,
        "volume": ITEMS[item_id]["volume"],
        "retrieval_status": "success",
        "files": {
            search_name: {"compressed_bytes": len(search_gz), "sha256": hashlib.sha256(search_gz).hexdigest()},
            index_name: {"compressed_bytes": len(index_gz), "sha256": hashlib.sha256(index_gz).hexdigest()},
        },
        "search_text_metadata": {
            "decompressed_characters": len(search_text),
            "line_count": len(search_text.splitlines()),
            "contains_hocr_page_ids": bool(re.search(r"page_[0-9]{6}", search_text)),
        },
        "page_index": index_shape(page_index),
        "page_number_map": {
            "record_count": len(page_numbers),
            "first_leaf": min(page_numbers) if page_numbers else None,
            "last_leaf": max(page_numbers) if page_numbers else None,
            "index_count": len(page_index),
            "extra_hocr_pages_vs_page_number_records": len(page_index) - len(page_numbers),
            "leaf_mapping_assumption": "page-index row n maps to physical leaf n+1; not verified when counts differ",
        },
        "targets": search_pages(search_text, page_index, page_numbers, item_id),
        "ocr_text_exported": False,
        "training_use": False,
        "training_authorized": False,
        "dataset_imported": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--item-id", choices=sorted(ITEMS), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = run(args.item_id)
    except Exception as exc:  # noqa: BLE001
        report = {
            "version": VERSION,
            "item_id": args.item_id,
            "volume": ITEMS[args.item_id]["volume"],
            "retrieval_status": "failed",
            "error_type": type(exc).__name__,
            "error": str(exc)[:1200],
            "ocr_text_exported": False,
            "training_use": False,
            "training_authorized": False,
            "dataset_imported": False,
        }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps({
        "item_id": args.item_id,
        "volume": report.get("volume"),
        "retrieval_status": report.get("retrieval_status"),
        "page_number_map": report.get("page_number_map"),
        "targets": report.get("targets"),
        "error": report.get("error"),
        "ocr_text_exported": False,
        "training_authorized": False,
        "dataset_imported": False,
    }, ensure_ascii=False, indent=2))
    return 0 if report.get("retrieval_status") == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
