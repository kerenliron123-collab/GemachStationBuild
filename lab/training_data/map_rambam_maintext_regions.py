#!/usr/bin/env python3
"""Locate main-text OCR lines on two visually confirmed Rambam scan pages.

Fetches only the page-specific hOCR byte range selected by the IA page index.
The report contains line/word bounding boxes, token IDs and layout diagnostics;
it never exports OCR text and never authorizes corpus ingestion or training.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import time
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


VERSION = "1.0.0"
USER_AGENT = "TorahEditorMainTextRegionMapper/1.0"

ITEMS = {
    "sefermishnehtora038800": {
        "volume": "III",
        "leaf": 219,
        "printed_page": "9",
        "expected_groups": [
            ["אבן", "היתה", "בקדש", "הקדשים", "במערבו"],
            ["אבן", "היתה", "בקדש"],
        ],
        "main_text_region": {
            "bbox": [900, 1370, 2220, 3360],
            "min_word_height": 35,
            "exclusion_bboxes": [
                [900, 1370, 2220, 3360]
            ],
        },
    },
    "sefermishnehtora048800": {
        "volume": "IV",
        "leaf": 341,
        "printed_page": "61",
        "expected_groups": [
            ["עבד", "עברי", "האמור", "בתורה"],
            ["ישראלי", "מכרו", "אותו", "בית", "דין"],
            ["על", "כרחו"],
        ],
        "main_text_region": {
            "bbox": [860, 1150, 2045, 2190],
            "min_word_height": 35,
            "exclusion_bboxes": [],
        },
    },
}


def request_bytes(url: str, *, limit: int, headers: dict[str, str] | None = None) -> tuple[bytes, int, dict[str, str]]:
    last_error: Exception | None = None
    for attempt in range(3):
        request_headers = {
            "User-Agent": USER_AGENT,
            "Accept": "*/*",
        }
        if headers:
            request_headers.update(headers)
        request = Request(url, headers=request_headers)
        try:
            with urlopen(request, timeout=90) as response:
                status = int(getattr(response, "status", 200))
                response_headers = {key.lower(): value for key, value in response.headers.items()}
                payload = response.read(limit + 1)
            if len(payload) > limit:
                raise RuntimeError(f"response exceeded limit ({limit} bytes)")
            if not payload:
                raise RuntimeError("empty response")
            return payload, status, response_headers
        except HTTPError as exc:
            last_error = exc
            if exc.code in (400, 401, 403, 404, 416):
                break
        except (URLError, TimeoutError, OSError, RuntimeError) as exc:
            last_error = exc
        if attempt < 2:
            time.sleep(1 + attempt)
    raise RuntimeError(f"request failed for {url}: {last_error}") from last_error


def normalize_word(value: str) -> str:
    value = unicodedata.normalize("NFKC", value)
    chars = []
    for char in value:
        if unicodedata.category(char) in {"Mn", "Me"}:
            continue
        if unicodedata.category(char)[0] in {"L", "N"}:
            chars.append(char)
    return "".join(chars)


def bbox_from_title(title: str) -> list[int] | None:
    match = re.search(r"\bbbox\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)", title or "")
    return [int(value) for value in match.groups()] if match else None


class PageLineParser(HTMLParser):
    """Retain only geometric metadata and in-memory word strings."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.page_bbox: list[int] | None = None
        self.lines: list[dict] = []
        self.current_line: dict | None = None
        self.current_word: dict | None = None
        self.word_data: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {key: value or "" for key, value in attrs}
        classes = set(attributes.get("class", "").split())

        if tag == "div" and "ocr_page" in classes:
            self.page_bbox = bbox_from_title(attributes.get("title", ""))

        if tag == "span" and "ocr_line" in classes:
            if self.current_line is not None:
                self._finish_line()
            self.current_line = {
                "bbox": bbox_from_title(attributes.get("title", "")),
                "words": [],
            }

        if tag == "span" and "ocrx_word" in classes:
            self.current_word = {
                "bbox": bbox_from_title(attributes.get("title", "")),
            }
            self.word_data = []

    def handle_data(self, data: str) -> None:
        if self.current_word is not None:
            self.word_data.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag != "span":
            return
        if self.current_word is not None:
            raw = "".join(self.word_data).strip()
            if self.current_line is not None and raw:
                self.current_line["words"].append({
                    "text": raw,
                    "normalized": normalize_word(raw),
                    "bbox": self.current_word.get("bbox"),
                })
            self.current_word = None
            self.word_data = []
            return
        if self.current_line is not None:
            self._finish_line()

    def _finish_line(self) -> None:
        if self.current_line is not None and self.current_line["words"]:
            self.lines.append(self.current_line)
        self.current_line = None

    def close(self) -> None:
        super().close()
        if self.current_line is not None:
            self._finish_line()


def get_archive_paths(item_id: str) -> tuple[str, str]:
    payload, _, _ = request_bytes(
        f"https://archive.org/metadata/{item_id}",
        limit=12 * 1024 * 1024,
    )
    metadata = json.loads(payload.decode("utf-8"))
    server = metadata.get("d1") or metadata.get("d2")
    directory = metadata.get("dir")
    if not server or not directory:
        raise RuntimeError("IA metadata has no download server/directory")
    return str(server), str(directory)


def get_page_html_range(item_id: str, leaf: int) -> tuple[int, int, bytes, bytes]:
    base_url = f"https://archive.org/download/{item_id}"
    index_name = f"{item_id}_hocr_pageindex.json.gz"
    compressed, _, _ = request_bytes(f"{base_url}/{index_name}", limit=2 * 1024 * 1024)
    index_raw = gzip.decompress(compressed)
    page_index = json.loads(index_raw.decode("utf-8"))
    if not isinstance(page_index, list) or leaf >= len(page_index):
        raise RuntimeError(f"leaf {leaf} is outside hOCR page-index length {len(page_index)}")
    row = page_index[leaf]
    if not isinstance(row, list) or len(row) != 4:
        raise RuntimeError(f"invalid hOCR page-index row for leaf {leaf}")
    text_start, text_end, html_start, html_end = row
    if not (0 <= html_start < html_end):
        raise RuntimeError("invalid hOCR HTML byte range")
    return html_start, html_end, index_raw, compressed


def parse_page(item_id: str) -> dict:
    config = ITEMS[item_id]
    leaf = int(config["leaf"])
    server, directory = get_archive_paths(item_id)
    html_start, html_end, index_raw, index_gzip = get_page_html_range(item_id, leaf)

    # IA's file servers reject HTTP Range for the large hOCR derivative.
    # Download it once into memory, then retain only the selected page slice.
    # The full OCR file is never written to disk or uploaded as an artifact.
    hocr_url = f"https://archive.org/download/{item_id}/{item_id}_hocr.html"
    full_hocr, status, response_headers = request_bytes(
        hocr_url,
        limit=300 * 1024 * 1024,
    )
    if html_end > len(full_hocr):
        raise RuntimeError(
            f"page byte range ends at {html_end}, but hOCR file contains only {len(full_hocr)} bytes"
        )
    fragment = full_hocr[html_start:html_end]
    if not fragment:
        raise RuntimeError("selected page-specific hOCR slice is empty")
    content_range = f"bytes {html_start}-{html_end - 1}/{len(full_hocr)}"


    parser = PageLineParser()
    parser.feed(fragment.decode("utf-8", errors="replace"))
    parser.close()

    if not parser.lines:
        raise RuntimeError("no OCR lines found in the selected page-specific hOCR fragment")

    expected = [
        [normalize_word(term) for term in group]
        for group in config["expected_groups"]
    ]
    expected_terms = {
        (group_index, term_index): term
        for group_index, group in enumerate(expected, 1)
        for term_index, term in enumerate(group, 1)
    }

    scored_lines = []
    column_lines: dict[int, list[dict]] = {}
    all_x = []
    all_y = []
    hebrew_word_count = 0
    reverse_expected_word_count = 0
    for line_index, line in enumerate(parser.lines):
        line_box = line.get("bbox")
        if not line_box:
            continue
        x0, y0, x1, y1 = line_box
        all_x.extend([x0, x1])
        all_y.extend([y0, y1])
        center_x = (x0 + x1) / 2
        # Coarse 500-pixel buckets are layout diagnostics only; actual
        # extraction boundaries are based on contiguous word/line boxes.
        bucket = int(center_x // 500)
        column_lines.setdefault(bucket, []).append(line)

        words = [word["normalized"] for word in line["words"] if word["normalized"]]
        word_set = set(words)
        if any("\u0590" <= char <= "\u05ff" for word in words for char in word):
            hebrew_word_count += len(words)

        group_hits = []
        matched_word_boxes = []
        for group_index, terms in enumerate(expected, 1):
            found_ids = []
            for term_index, term in enumerate(terms, 1):
                if term in word_set:
                    found_ids.append(term_index)
                elif term[::-1] in word_set:
                    found_ids.append(term_index)
                    reverse_expected_word_count += 1
            if found_ids:
                group_hits.append({
                    "group_id": group_index,
                    "hit_count": len(found_ids),
                    "token_ids": found_ids,
                })

        if group_hits:
            for word in line["words"]:
                normalized = word["normalized"]
                if not normalized or not word.get("bbox"):
                    continue
                for (group_index, term_index), term in expected_terms.items():
                    direction = None
                    if normalized == term:
                        direction = "logical"
                    elif normalized == term[::-1]:
                        direction = "visual_reversed"
                    if direction:
                        matched_word_boxes.append({
                            "group_id": group_index,
                            "token_id": term_index,
                            "direction": direction,
                            "bbox": word["bbox"],
                        })
                        break

        score = sum(item["hit_count"] for item in group_hits)
        if score:
            scored_lines.append({
                "line_index": line_index,
                "line_bbox": line_box,
                "word_count": len(words),
                "matching_groups": group_hits,
                "token_hit_count": score,
                "word_boxes": matched_word_boxes,
            })

    line_layout = []
    for line_index, line in enumerate(parser.lines):
        box = line.get("bbox")
        if not box:
            continue
        word_boxes = [word.get("bbox") for word in line["words"] if word.get("bbox")]
        heights = sorted((word_box[3] - word_box[1]) for word_box in word_boxes)
        median_height = heights[len(heights) // 2] if heights else None
        line_layout.append({
            "line_index": line_index,
            "bbox": box,
            "word_count": len(line["words"]),
            "median_word_height": median_height,
            "center_x": round((box[0] + box[2]) / 2, 1),
            "center_y": round((box[1] + box[3]) / 2, 1),
        })

    column_summary = []
    for bucket, lines in sorted(column_lines.items()):
        boxes = [line.get("bbox") for line in lines if line.get("bbox")]
        column_summary.append({
            "x_bucket_500px": bucket,
            "line_count": len(lines),
            "bbox_union": [
                min(box[0] for box in boxes),
                min(box[1] for box in boxes),
                max(box[2] for box in boxes),
                max(box[3] for box in boxes),
            ] if boxes else None,
        })

    region_cfg = config["main_text_region"]
    region_bbox = region_cfg["bbox"]
    min_word_height = int(region_cfg["min_word_height"])
    rx0, ry0, rx1, ry1 = region_bbox
    candidate_word_boxes = []
    candidate_line_indices = set()
    for line_index, line in enumerate(parser.lines):
        for word in line["words"]:
            box = word.get("bbox")
            if not box:
                continue
            x0, y0, x1, y1 = box
            center_x = (x0 + x1) / 2
            center_y = (y0 + y1) / 2
            word_height = y1 - y0
            if (
                rx0 <= center_x <= rx1
                and ry0 <= center_y <= ry1
                and word_height >= min_word_height
            ):
                candidate_line_indices.add(line_index)
                candidate_word_boxes.append({
                    "line_index": line_index,
                    "bbox": box,
                    "word_height": word_height,
                })

    candidate_union = None
    if candidate_word_boxes:
        boxes = [entry["bbox"] for entry in candidate_word_boxes]
        candidate_union = [
            min(box[0] for box in boxes),
            min(box[1] for box in boxes),
            max(box[2] for box in boxes),
            max(box[3] for box in boxes),
        ]

    return {
        "item_id": item_id,
        "volume": config["volume"],
        "ia_leafNum": leaf,
        "printed_page": config["printed_page"],
        "hocr_html_byte_range": [html_start, html_end],
        "hocr_file_bytes": len(full_hocr),
        "hocr_file_sha256": hashlib.sha256(full_hocr).hexdigest(),
        "hocr_fragment_bytes": len(fragment),
        "hocr_fragment_sha256": hashlib.sha256(fragment).hexdigest(),
        "page_index_sha256": hashlib.sha256(index_raw).hexdigest(),
        "hocr_http_status": status,
        "hocr_page_slice_range": content_range,
        "page_bbox": parser.page_bbox,
        "ocr_line_count": len(parser.lines),
        "word_box_count": sum(len(line["words"]) for line in parser.lines),
        "hebrew_word_count": hebrew_word_count,
        "reverse_expected_word_count": reverse_expected_word_count,
        "page_text_bounds": [
            min(all_x) if all_x else None,
            min(all_y) if all_y else None,
            max(all_x) if all_x else None,
            max(all_y) if all_y else None,
        ],
        "column_layout": column_summary,
        "line_layout": line_layout,
        "proposed_main_text_region": {
            "bbox": region_bbox,
            "min_word_height": min_word_height,
            "candidate_word_count": len(candidate_word_boxes),
            "candidate_line_count": len(candidate_line_indices),
            "candidate_word_bbox_union": candidate_union,
            "candidate_word_boxes": candidate_word_boxes,
            "visual_confirmation_required": True,
        },
        "matching_lines": scored_lines[:40],
        "ocr_text_exported": False,
        "source_text_exported": False,
        "training_authorized": False,
        "dataset_imported": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--item-id", choices=sorted(ITEMS), required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    try:
        report = parse_page(args.item_id)
        report["retrieval_status"] = "success"
    except Exception as exc:  # noqa: BLE001
        report = {
            "item_id": args.item_id,
            "volume": ITEMS[args.item_id]["volume"],
            "ia_leafNum": ITEMS[args.item_id]["leaf"],
            "printed_page": ITEMS[args.item_id]["printed_page"],
            "retrieval_status": "failed",
            "error_type": type(exc).__name__,
            "error": str(exc)[:1200],
            "ocr_text_exported": False,
            "source_text_exported": False,
            "training_authorized": False,
            "dataset_imported": False,
        }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("retrieval_status") == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
