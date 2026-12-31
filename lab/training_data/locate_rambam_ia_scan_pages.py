#!/usr/bin/env python3
"""Locate Rambam passages in IA hOCR for scan-page review only.

Only page locators, page-number metadata, bounding boxes and file hashes are
exported. OCR text is held in memory and is never written to the repository or
an Actions artifact. This is not a corpus builder and does not authorize use.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


MAX_HOCR_BYTES = 300 * 1024 * 1024
MAX_JSON_BYTES = 4 * 1024 * 1024
LOCATOR_VERSION = "1.1.0"
USER_AGENT = f"TorahEditorResearchScanLocator/{LOCATOR_VERSION} (read-only public scan audit)"

TARGETS: dict[str, tuple[str, ...]] = {
    "beit_habechirah_4_1": (
        "אבן היתה בקדש הקדשים במערבו",
        "בקדש הקדשים במערבו",
        "אבן היתה בקדש הקדשים",
        "שבנה שלמה את הבית וידע שסופו",
    ),
    "avadim_1_1": (
        "עבד עברי האמור בתורה",
        "זה ישראלי שמכרו אותו",
        "מכרו אותו בית דין על כרחו",
        "מכרו אותו בית דין",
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
            headers={"User-Agent": USER_AGENT, "Accept": "*/*"},
        )
        try:
            with urlopen(request, timeout=180) as response:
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


def parse_bbox(title: str) -> list[int] | None:
    match = re.search(r"(?:^|;)\s*bbox\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)", title)
    if not match:
        match = re.search(r"\bbbox\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)", title)
    if not match:
        return None
    return [int(value) for value in match.groups()]


class HocrPageParser(HTMLParser):
    """Streaming hOCR parser that retains only words from the current page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.pages: list[dict[str, Any]] = []
        self.in_page = False
        self.page_depth = 0
        self.page_id: str | None = None
        self.page_title = ""
        self.page_words: list[dict[str, Any]] = []
        self.current_word: dict[str, Any] | None = None
        self.current_word_data: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {key: value or "" for key, value in attrs}
        classes = set(attributes.get("class", "").split())

        if tag == "div" and "ocr_page" in classes:
            if self.in_page:
                self._finish_page()
            self.in_page = True
            self.page_depth = 1
            self.page_id = attributes.get("id") or None
            self.page_title = attributes.get("title", "")
            self.page_words = []
            return

        if self.in_page and tag == "div":
            self.page_depth += 1

        if self.in_page and tag == "span" and "ocrx_word" in classes:
            self.current_word = {
                "bbox": parse_bbox(attributes.get("title", "")),
            }
            self.current_word_data = []

    def handle_data(self, data: str) -> None:
        if self.current_word is not None:
            self.current_word_data.append(data)

    def handle_endtag(self, tag: str) -> None:
        if self.current_word is not None and tag == "span":
            word_text = "".join(self.current_word_data).strip()
            if word_text:
                self.current_word["text"] = word_text
                self.page_words.append(self.current_word)
            self.current_word = None
            self.current_word_data = []

        if self.in_page and tag == "div":
            self.page_depth -= 1
            if self.page_depth <= 0:
                self._finish_page()

    def _finish_page(self) -> None:
        if self.in_page:
            title_match = re.search(r"\bppageno\s+(\d+)", self.page_title)
            ppageno = int(title_match.group(1)) if title_match else None
            self.pages.append({
                "hocr_page_id": self.page_id,
                "ppageno": ppageno,
                "words": self.page_words,
            })
        self.in_page = False
        self.page_depth = 0
        self.page_id = None
        self.page_title = ""
        self.page_words = []
        self.current_word = None
        self.current_word_data = []

    def close(self) -> None:
        super().close()
        if self.in_page:
            self._finish_page()


def parse_hocr(payload: bytes) -> list[dict[str, Any]]:
    parser = HocrPageParser()
    decoder = payload.decode("utf-8", errors="replace")
    # Feed in manageable chunks so the HTML parser does not need a second full
    # copy of the already-downloaded hOCR file.
    chunk_size = 1024 * 1024
    for start in range(0, len(decoder), chunk_size):
        parser.feed(decoder[start:start + chunk_size])
    parser.close()
    return parser.pages


def extract_page_records(data: Any) -> tuple[dict[int, dict[str, Any]], dict[str, Any]]:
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


def matching_bbox(
    words: list[dict[str, Any]], normalized_page: str, marker: str
) -> list[int] | None:
    start = normalized_page.find(marker)
    if start < 0:
        return None
    end = start + len(marker)

    normalized_words: list[tuple[str, int, int, list[int] | None]] = []
    cursor = 0
    for word in words:
        normalized_word = normalize_hebrew(word.get("text", ""))
        if not normalized_word:
            continue
        if cursor:
            cursor += 1  # joined-space separator
        word_start = cursor
        word_end = word_start + len(normalized_word)
        normalized_words.append((
            normalized_word,
            word_start,
            word_end,
            word.get("bbox"),
        ))
        cursor = word_end

    boxes = [
        box
        for _, word_start, word_end, box in normalized_words
        if box is not None and word_end > start and word_start < end
    ]
    if not boxes:
        return None
    return [
        min(box[0] for box in boxes),
        min(box[1] for box in boxes),
        max(box[2] for box in boxes),
        max(box[3] for box in boxes),
    ]


def locate_targets(
    pages: list[dict[str, Any]], page_records: dict[int, dict[str, Any]]
) -> dict[str, Any]:
    normalized_markers = {
        target: [(index, normalize_hebrew(marker)) for index, marker in enumerate(markers, 1)]
        for target, markers in TARGETS.items()
    }
    results: dict[str, Any] = {}

    for target, markers in normalized_markers.items():
        candidates: list[dict[str, Any]] = []
        for page_index, page in enumerate(pages, 1):
            words = page.get("words", [])
            normalized_page = " ".join(
                normalize_hebrew(word.get("text", ""))
                for word in words
                if normalize_hebrew(word.get("text", ""))
            )

            matched: list[dict[str, Any]] = []
            for marker_id, marker in markers:
                if marker and marker in normalized_page:
                    matched.append({
                        "marker_id": marker_id,
                        "bbox_union": matching_bbox(words, normalized_page, marker),
                    })
            if not matched:
                continue

            candidates.append({
                "physical_leaf": page_index,
                "hocr_page_id": page.get("hocr_page_id"),
                "ppageno": page.get("ppageno"),
                "matched_markers": matched,
                "marker_match_count": len(matched),
                **page_number_for_leaf(page_index, page_records),
            })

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
    base_url = f"https://archive.org/download/{item_id}"
    hocr_filename = f"{item_id}_hocr.html"
    page_filename = f"{item_id}_page_numbers.json"

    hocr_bytes = fetch_bytes(f"{base_url}/{hocr_filename}", MAX_HOCR_BYTES)
    page_bytes = fetch_bytes(f"{base_url}/{page_filename}", MAX_JSON_BYTES)
    page_numbers = json.loads(page_bytes.decode("utf-8"))
    page_records, page_summary = extract_page_records(page_numbers)
    pages = parse_hocr(hocr_bytes)

    return {
        "locator_version": LOCATOR_VERSION,
        "item_id": item_id,
        "volume": ITEMS[item_id],
        "retrieval_status": "success",
        "files": {
            hocr_filename: {
                "bytes": len(hocr_bytes),
                "sha256": sha256(hocr_bytes),
            },
            page_filename: {
                "bytes": len(page_bytes),
                "sha256": sha256(page_bytes),
            },
        },
        "page_number_metadata": page_summary,
        "hocr_layout": {
            "hocr_page_count": len(pages),
            "page_number_leaf_count": len(page_records),
            "page_count_match": bool(pages) and len(pages) == len(page_records),
            "first_page_id": pages[0].get("hocr_page_id") if pages else None,
            "last_page_id": pages[-1].get("hocr_page_id") if pages else None,
        },
        "targets": locate_targets(pages, page_records),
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
        report = process_item(args.item_id)
    except Exception as exc:  # noqa: BLE001 - report structured retrieval failure
        report = {
            "locator_version": LOCATOR_VERSION,
            "item_id": args.item_id,
            "volume": ITEMS[args.item_id],
            "retrieval_status": "failed",
            "error_type": type(exc).__name__,
            "error": str(exc)[:1200],
            "ocr_text_exported": False,
            "training_use": False,
            "training_authorized": False,
            "dataset_imported": False,
        }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    targets_summary = {}
    for name, target in report.get("targets", {}).items():
        targets_summary[name] = {
            "candidate_count": target.get("candidate_count"),
            "candidates": target.get("candidates", [])[:8],
        }

    print(json.dumps({
        "item_id": report.get("item_id"),
        "volume": report.get("volume"),
        "retrieval_status": report.get("retrieval_status"),
        "hocr_layout": report.get("hocr_layout"),
        "targets": targets_summary,
        "ocr_text_exported": False,
        "training_use": False,
        "training_authorized": False,
        "dataset_imported": False,
    }, ensure_ascii=False, indent=2))

    return 0 if report.get("retrieval_status") == "success" else 1


if __name__ == "__main__":
    raise SystemExit(main())
