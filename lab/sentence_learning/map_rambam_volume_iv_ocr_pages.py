#!/usr/bin/env python3
"""Locate Rambam Hilkhot Avadim passages in Internet Archive volume-IV OCR.

This tool returns OCR-derived scan-page candidates only. It does not approve
source authority, does not infer printed folio numbers, and does not activate
inference, blind evaluation, or training permissions.
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

ITEM_ID = "sefermishnehtora048800"
OUTPUT = Path("rambam_volume_iv_ocr_page_candidates.json")
USER_AGENT = "TorahEditorResearch/1.0 (public-source OCR locator; no model inference)"
QUERIES = {
    "Mishneh Torah, Slaves 1:1": [
        "עבד עברי האמור בתורה זה ישראלי שמכרו אותו",
        "עבד עברי האמור בתורה זה ישראלי",
        "מכרו אותו בית דין על כרחו",
    ],
    "Mishneh Torah, Slaves 1:2": [
        "כבר ביארנו שאין האשה נמכרת בגניבתה",
        "אין האשה נמכרת בגניבתה וכן אינה מוכרת את עצמה",
    ],
    "Mishneh Torah, Slaves 1:4": [
        "בא ואמר לך הריני מוכר עצמי",
        "לאחר שנמכר לעכו",
    ],
    "Mishneh Torah, Slaves 1:5": [
        "אחד המוכר את עצמו אינו נמכר בפרהסיא",
        "אינו נמכר בפרהסיא על אבן המקח",
    ],
    "Mishneh Torah, Slaves 1:6": [
        "כל עבד עברי אסור לעבוד בו בפרך",
        "עבודה שאין לה קצבה ועבודה שאינו צריך לה",
    ],
}


class ArchiveRequestError(RuntimeError):
    pass


def get_bytes(url: str, timeout: int = 60) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def get_json(url: str) -> dict[str, Any]:
    return json.loads(get_bytes(url).decode("utf-8"))


def unwrap_jsonp(value: str) -> dict[str, Any]:
    text = value.strip().lstrip("\ufeff")
    if text.startswith("{"):
        return json.loads(text)
    left = text.find("(")
    right = text.rfind(")")
    if left < 0 or right <= left:
        raise ValueError(f"Unrecognized Archive search response: {text[:250]!r}")
    return json.loads(text[left + 1:right])


def get_metadata() -> dict[str, Any]:
    url = f"https://archive.org/metadata/{ITEM_ID}"
    data = get_json(url)
    metadata = data.get("metadata", {})
    files = data.get("files", [])
    if not metadata or not files:
        raise ArchiveRequestError("Archive metadata lacks metadata/files fields.")
    return data


def search_inside(host: str, item_path: str, query: str) -> dict[str, Any]:
    params = {
        "item_id": ITEM_ID,
        "doc": ITEM_ID,
        "path": item_path,
        "q": f'"{query}"',
        "callback": "callback",
    }
    url = f"https://{host}/fulltext/inside.php?{urllib.parse.urlencode(params)}"
    raw = get_bytes(url, timeout=90).decode("utf-8", errors="replace")
    return unwrap_jsonp(raw)


def normalize_query_text(value: str) -> str:
    value = re.sub(r"[\u0591-\u05C7]", "", value)
    value = value.replace("״", '"').replace("׳", "'")
    value = re.sub(r"[^א-ת0-9]+", " ", value)
    return " ".join(value.split())


def find_file(files: list[dict[str, Any]], suffix: str) -> dict[str, Any] | None:
    return next((item for item in files if str(item.get("name", "")).endswith(suffix)), None)


def read_page_numbers(host: str, item_path: str) -> dict[str, Any]:
    name = f"{ITEM_ID}_page_numbers.json"
    url = f"https://{host}{item_path}/{name}"
    try:
        return get_json(url)
    except Exception as exc:  # metadata is corroboration, not the primary page locator
        return {"available": False, "error": f"{type(exc).__name__}: {exc}", "url": url}


def main() -> int:
    report: dict[str, Any] = {
        "item_id": ITEM_ID,
        "status": "started",
        "scope": "OCR page discovery only",
        "source_authority_approved": False,
        "printed_page_numbers_established": False,
        "source_authority_status": "pending_unreviewed_source_page",
        "inference_executed": False,
        "blind_packet_created": False,
        "training_authorized": False,
        "model_weights_changed": False,
        "queries": [],
    }
    try:
        metadata = get_metadata()
        item_metadata = metadata.get("metadata", {})
        d1 = str(metadata.get("d1", "")).strip()
        d2 = str(metadata.get("d2", "")).strip()
        item_path = str(metadata.get("dir", "")).strip()
        hosts = [host for host in (d1, d2) if host]
        report["archive_metadata"] = {
            "title": item_metadata.get("title"),
            "volume": item_metadata.get("volume"),
            "date": item_metadata.get("date"),
            "d1": d1 or None,
            "d2": d2 or None,
            "dir": item_path or None,
        }
        file_rows = metadata.get("files", [])
        report["available_ocr_files"] = [
            {"name": row.get("name"), "size": row.get("size"), "format": row.get("format")}
            for row in file_rows
            if any(token in str(row.get("name", "")) for token in ("djvu.txt", "hocr_pageindex", "page_numbers", "scandata.xml"))
        ]
        if not hosts or not item_path:
            raise ArchiveRequestError("Archive metadata did not provide d1/d2 host and item dir.")
        report["page_numbers_metadata"] = read_page_numbers(hosts[0], item_path)
        successful_searches = 0
        used_host: str | None = None
        for reference, phrases in QUERIES.items():
            entry = {"reference": reference, "attempts": [], "matches": []}
            for phrase in phrases:
                attempt: dict[str, Any] = {"query": phrase}
                response: dict[str, Any] | None = None
                response_error: str | None = None
                for host in hosts:
                    try:
                        response = search_inside(host, item_path, phrase)
                        used_host = host
                        response_error = None
                        break
                    except Exception as exc:
                        response_error = f"{host}: {type(exc).__name__}: {exc}"
                if response is None:
                    attempt["error"] = response_error or "No Archive datanode responded."
                    entry["attempts"].append(attempt)
                    continue
                successful_searches += 1
                matches = response.get("matches", [])
                attempt["page_count"] = response.get("page_count")
                attempt["match_count"] = len(matches) if isinstance(matches, list) else 0
                attempt["response_keys"] = sorted(response.keys())
                entry["attempts"].append(attempt)
                if isinstance(matches, list):
                    for match in matches[:20]:
                        paragraphs = match.get("par", []) if isinstance(match, dict) else []
                        for paragraph in paragraphs[:10]:
                            entry["matches"].append({
                                "query": phrase,
                                "ocr_page_index": paragraph.get("page"),
                                "page_width": paragraph.get("page_width"),
                                "page_height": paragraph.get("page_height"),
                                "bounds": {
                                    "left": paragraph.get("l"),
                                    "top": paragraph.get("t"),
                                    "right": paragraph.get("r"),
                                    "bottom": paragraph.get("b"),
                                },
                                "boxes": paragraph.get("boxes", []),
                                "matched_ocr_text": match.get("text"),
                            })
                if entry["matches"]:
                    break
            unique = {}
            for match in entry["matches"]:
                key = (match.get("ocr_page_index"), match.get("matched_ocr_text"))
                unique[key] = match
            entry["matches"] = list(unique.values())
            report["queries"].append(entry)
        report["search_host_used"] = used_host
        report["successful_search_requests"] = successful_searches
        total_matches = sum(len(row["matches"]) for row in report["queries"])
        report["total_matches"] = total_matches
        report["status"] = "search_completed" if successful_searches else "search_unavailable"
        if successful_searches == 0:
            report["error"] = "No Archive full-text search request returned a parseable response."
            exit_code = 2
        else:
            exit_code = 0
    except Exception as exc:
        report["status"] = "discovery_failed"
        report["error"] = f"{type(exc).__name__}: {exc}"
        exit_code = 2

    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "successful_search_requests": report.get("successful_search_requests", 0),
        "total_matches": report.get("total_matches", 0),
        "output": str(OUTPUT),
        "error": report.get("error"),
    }, ensure_ascii=False, indent=2))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
