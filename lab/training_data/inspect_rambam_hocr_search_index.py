#!/usr/bin/env python3
"""Inspect IA compressed hOCR search text and page index for scan locators only.

OCR words are not exported. The report stores only page IDs, offsets, marker
IDs, structure metadata and SHA-256 digests.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import time
import unicodedata
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


VERSION = "1.0.0"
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
            with urlopen(req, timeout=30) as response:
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


def shape(value: Any, depth: int = 0) -> Any:
    if depth > 3:
        return {"type": type(value).__name__}
    if isinstance(value, dict):
        result = {"type": "dict", "keys": sorted(str(k) for k in value.keys())[:80]}
        for key, child in list(value.items())[:6]:
            if isinstance(child, (dict, list)):
                result[str(key)] = shape(child, depth + 1)
            elif isinstance(child, (int, float, bool)) or child is None:
                result[str(key)] = child
            elif isinstance(child, str):
                result[str(key)] = {"type": "str", "length": len(child)}
        return result
    if isinstance(value, list):
        numeric_rows = (
            len(value) > 0
            and all(
                isinstance(row, list)
                and len(row) == 4
                and all(isinstance(cell, int) for cell in row)
                for row in value
            )
        )
        if numeric_rows:
            positions = sorted(set([0, 1, 2, len(value) // 2, len(value) - 3, len(value) - 2, len(value) - 1]))
            return {
                "type": "numeric_page_index_rows",
                "length": len(value),
                "sample_rows": [{"row": index, "values": value[index]} for index in positions if 0 <= index < len(value)],
            }
        return {
            "type": "list",
            "length": len(value),
            "first_items": [shape(item, depth + 1) for item in value[:3]],
        }
    return {"type": type(value).__name__}


def find_page_ids(text: str, offset: int) -> list[dict[str, Any]]:
    found = []
    for match in re.finditer(r"page_[0-9]{6}", text):
        if match.start() >= offset:
            break
        found.append({"page_id": match.group(0), "text_offset": match.start()})
    return found[-3:]


def locate(text: str, item_id: str) -> dict[str, Any]:
    normalized_text = normalize(text)
    targets = {}
    for target_name, markers in ITEMS[item_id]["targets"].items():
        records = []
        for marker_id, marker in enumerate(markers, 1):
            needle = normalize(marker)
            offset = normalized_text.find(needle)
            if offset < 0:
                records.append({
                    "marker_id": marker_id,
                    "match_found": False,
                    "page_ids_before_match": [],
                })
            else:
                records.append({
                    "marker_id": marker_id,
                    "match_found": True,
                    "normalized_text_offset": offset,
                    "page_ids_before_match": find_page_ids(text, offset),
                })
        targets[target_name] = {
            "marker_count": len(records),
            "records": records,
        }
    return targets


def run(item_id: str) -> dict[str, Any]:
    base = f"https://archive.org/download/{item_id}"
    search_name = f"{item_id}_hocr_searchtext.txt.gz"
    index_name = f"{item_id}_hocr_pageindex.json.gz"
    search_gz = fetch(f"{base}/{search_name}", 8 * 1024 * 1024)
    index_gz = fetch(f"{base}/{index_name}", 2 * 1024 * 1024)
    search_text = gzip.decompress(search_gz).decode("utf-8", errors="replace")
    index_raw = gzip.decompress(index_gz)
    index_obj = json.loads(index_raw.decode("utf-8"))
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
            "page_id_count": len(re.findall(r"page_[0-9]{6}", search_text)),
            "form_feed_count": search_text.count("\f"),
            "line_count": len(search_text.splitlines()),
            "page_id_samples": [
                match.group(0)
                for match in list(re.finditer(r"page_[0-9]{6}", search_text))[:10]
            ],
            "contains_html_markup": bool(re.search(r"<(?:div|span|html)\b", search_text, re.I)),
        },
        "page_index_shape": shape(index_obj),
        "targets": locate(search_text, item_id),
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
        "search_text_metadata": report.get("search_text_metadata"),
        "page_index_shape": report.get("page_index_shape"),
        "targets": report.get("targets"),
        "error": report.get("error"),
        "ocr_text_exported": False,
        "training_authorized": False,
        "dataset_imported": False,
    }, ensure_ascii=False, indent=2))
    return 0 if report.get("retrieval_status") == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
