#!/usr/bin/env python3
"""Rank candidate pages using multi-token Rambam markers across IA search text.

The report exports page/leaf identifiers, printed folios and token-hit counts,
never OCR text. All candidates require visual confirmation.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import time
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


VERSION = "1.0.0"
UA = "TorahEditorRambamPageRanker/1.0"
ITEMS = {
    "sefermishnehtora038800": {
        "volume": "III",
        "targets": {
            "beit_habechirah_4_1": {
                "groups": [
                    ["אבן", "היתה", "בקדש", "הקדשים", "במערבו"],
                    ["אבן", "היתה", "הקדש", "מערב"],
                    ["קדש", "הקדשים", "מקום", "הארון"],
                ],
                "required_hits": 2,
            }
        },
    },
    "sefermishnehtora048800": {
        "volume": "IV",
        "targets": {
            "avadim_1_1": {
                "groups": [
                    ["עבד", "עברי", "האמור", "בתורה", "ישראלי"],
                    ["עבד", "עברי", "מכרו", "בית", "דין"],
                    ["הלכות", "עבדים", "פרק", "ראשון"],
                ],
                "required_hits": 2,
            }
        },
    },
}


def fetch(url: str, limit: int) -> bytes:
    last = None
    for attempt in range(3):
        request = Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
        try:
            with urlopen(request, timeout=90) as response:
                raw = response.read(limit + 1)
            if len(raw) > limit:
                raise RuntimeError(f"download exceeds limit: {url}")
            if not raw:
                raise RuntimeError(f"empty response: {url}")
            return raw
        except HTTPError as exc:
            last = exc
            if exc.code in (400, 401, 403, 404):
                break
        except (URLError, TimeoutError, OSError, RuntimeError) as exc:
            last = exc
        if attempt < 2:
            time.sleep(1 + attempt)
    raise RuntimeError(f"download failed: {last}") from last


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKC", value)
    chars = []
    for char in value:
        if unicodedata.category(char) in {"Mn", "Me"}:
            continue
        if unicodedata.category(char)[0] in {"L", "N"}:
            chars.append(char)
        else:
            chars.append(" ")
    return re.sub(r"\s+", " ", "".join(chars)).strip()


def read_scan_pages(item_id: str) -> dict[int, dict]:
    meta = json.loads(fetch(f"https://archive.org/metadata/{item_id}", 12 * 1024 * 1024).decode("utf-8"))
    server = meta.get("d1") or meta.get("d2")
    directory = meta.get("dir")
    if not server or not directory:
        raise RuntimeError("IA metadata missing server or directory")
    filename = f"{item_id}_scandata.xml"
    xml = fetch(f"https://{server}{directory}/{filename}", 32 * 1024 * 1024)
    root = ET.fromstring(xml)
    pages = {}
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] != "page":
            continue
        try:
            leaf = int(element.attrib.get("leafNum"))
        except (TypeError, ValueError):
            continue
        def child(name: str):
            node = next((x for x in element if x.tag.rsplit("}", 1)[-1] == name), None)
            return node.text.strip() if node is not None and node.text else None
        pages[leaf] = {
            "printed_page_number": child("pageNumber"),
            "page_type": child("pageType"),
            "included_in_access_formats": child("addToAccessFormats"),
            "hand_side": child("handSide"),
        }
    return pages


def rank_pages(search_text: str, page_index: list, scan_pages: dict, target: dict) -> dict:
    ranked = []
    for row_index, row in enumerate(page_index):
        if not isinstance(row, list) or len(row) != 4:
            continue
        start, end, html_start, html_end = row
        if end <= start or start < 0 or end > len(search_text):
            continue
        page_text = normalize(search_text[start:end])
        if not page_text:
            continue
        tokens = set(page_text.split())

        page_groups = []
        total_score = 0
        max_group_hits = 0
        for group_index, terms in enumerate(target["groups"], 1):
            hits = [term for term in terms if normalize(term) in tokens]
            score = len(hits)
            if score:
                page_groups.append({
                    "group_id": group_index,
                    "hit_count": score,
                    "marker_term_ids": [terms.index(term) + 1 for term in hits],
                })
            total_score += score
            max_group_hits = max(max_group_hits, score)

        # Prefer pages with several distinct target terms and multiple
        # independent marker groups, not one common word repeated in OCR.
        if total_score < target["required_hits"]:
            continue

        groups_hit = len(page_groups)
        score = total_score + (2 * groups_hit) + max_group_hits
        leaf = row_index  # IA hOCR page-index row 0-based aligns with scandata leafNum
        scan_info = scan_pages.get(leaf, {})
        ranked.append({
            "hocr_page_index_row_0based": row_index,
            "ia_leafNum": leaf,
            "printed_page_number": scan_info.get("printed_page_number"),
            "page_type": scan_info.get("page_type"),
            "included_in_access_formats": scan_info.get("included_in_access_formats"),
            "hand_side": scan_info.get("hand_side"),
            "token_hit_count": total_score,
            "marker_groups_hit": groups_hit,
            "rank_score": score,
            "group_hits": page_groups,
            "search_text_char_range": [start, end],
            "hocr_html_byte_range": [html_start, html_end],
            "requires_visual_review": True,
        })

    ranked.sort(key=lambda row: (
        -row["rank_score"],
        -row["token_hit_count"],
        row["ia_leafNum"],
    ))
    return {
        "candidate_count": len(ranked),
        "top_candidates": ranked[:20],
        "locator_confirmed": False,
        "text_transcription_verified": False,
    }


def run(item_id: str) -> dict:
    base = f"https://archive.org/download/{item_id}"
    search_name = f"{item_id}_hocr_searchtext.txt.gz"
    index_name = f"{item_id}_hocr_pageindex.json.gz"
    search_gz = fetch(f"{base}/{search_name}", 8 * 1024 * 1024)
    index_gz = fetch(f"{base}/{index_name}", 2 * 1024 * 1024)
    search_text = gzip.decompress(search_gz).decode("utf-8", errors="replace")
    page_index = json.loads(gzip.decompress(index_gz).decode("utf-8"))
    scan_pages = read_scan_pages(item_id)
    if len(page_index) != len(scan_pages):
        raise RuntimeError(
            f"page index/scandata mismatch: {len(page_index)} vs {len(scan_pages)}"
        )

    targets = {}
    for name, target in ITEMS[item_id]["targets"].items():
        targets[name] = rank_pages(search_text, page_index, scan_pages, target)

    return {
        "version": VERSION,
        "item_id": item_id,
        "volume": ITEMS[item_id]["volume"],
        "retrieval_status": "success",
        "integrity": {
            "search_text_gzip_sha256": hashlib.sha256(search_gz).hexdigest(),
            "page_index_gzip_sha256": hashlib.sha256(index_gz).hexdigest(),
            "page_index_count": len(page_index),
            "scandata_leaf_count": len(scan_pages),
            "page_index_scandata_count_match": len(page_index) == len(scan_pages),
        },
        "targets": targets,
        "ocr_text_exported": False,
        "training_authorized": False,
        "dataset_imported": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--item-id", required=True, choices=sorted(ITEMS))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        report = run(args.item_id)
    except Exception as exc:  # noqa: BLE001
        report = {
            "item_id": args.item_id,
            "volume": ITEMS[args.item_id]["volume"],
            "retrieval_status": "failed",
            "error_type": type(exc).__name__,
            "error": str(exc)[:1000],
            "ocr_text_exported": False,
            "training_authorized": False,
            "dataset_imported": False,
        }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("retrieval_status") == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
