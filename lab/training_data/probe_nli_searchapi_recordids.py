#!/usr/bin/env python3
"""One-query NLI Search API RecordId lookup using only the public guest key.

The guest key is discovered at runtime from NLI's official Search API help page.
It is never written to the report, GitHub repository, or process output.
Only selected bibliographic identifiers/metadata are retained.
"""
from __future__ import annotations

import argparse
import json
import re
import time
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


DOCS_URL = "https://www.nli.org.il/he/research-and-teach/open-library/search-api"
SEARCH_URL = "https://api.nli.org.il/openlibrary/search"
USER_AGENT = "Track1-NLI-RecordId-Lookup/1.0 (metadata-only)"
TARGETS = [
    {"source_id": "gemara_yerushalmi-2722de7dd33de4e4859a", "catalog_identifier": "NNL_ALEPH001901012", "system_number_candidate": "001901012"},
    {"source_id": "gemara_yerushalmi-2722de7dd33de4e4859a", "catalog_identifier": "NNL_ALEPH990019010120205171", "system_number_candidate": "990019010120205171"},
    {"source_id": "shulchan_aruch-8b59fda9120fb9e9f49d", "catalog_identifier": "NNL_ALEPH001157672", "system_number_candidate": "001157672"},
    {"source_id": "shulchan_aruch-8b59fda9120fb9e9f49d", "catalog_identifier": "NNL_ALEPH002084080", "system_number_candidate": "002084080"},
    {"source_id": "shulchan_aruch-8b59fda9120fb9e9f49d", "catalog_identifier": "NNL_ALEPH990020840800205171", "system_number_candidate": "990020840800205171"},
]


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def _fetch_text(url: str, timeout: int = 20) -> tuple[int, str]:
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html"})
    with urlopen(request, timeout=timeout) as response:
        return int(getattr(response, "status", 200)), response.read().decode("utf-8", "replace")


def discover_guest_api_key() -> dict[str, str]:
    status, html = _fetch_text(DOCS_URL)
    parser = _TextExtractor()
    parser.feed(html)
    visible = " ".join(" ".join(parser.parts).split())
    markers = ("מפתח של משתמש אורח", "Guest User API Key", "Guest user API Key")
    for marker in markers:
        position = visible.find(marker)
        if position < 0:
            continue
        window = visible[position:position + 700]
        match = re.search(r"(?<![A-Za-z0-9])[A-Za-z0-9]{35,50}(?![A-Za-z0-9])", window)
        if match:
            return {"api_key": match.group(0), "docs_http_status": str(status)}
    raise RuntimeError("The official NLI Search API help page did not expose a parsable guest key.")


def _walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk(child)


def _first(item: dict, names: tuple[str, ...]):
    lower = {str(k).lower(): v for k, v in item.items()}
    for name in names:
        value = lower.get(name.lower())
        if value not in (None, "", [], {}):
            return value
    return None


def _extract_records(payload: object) -> list[dict]:
    found = []
    seen = set()
    for item in _walk(payload):
        record_id = _first(item, ("RecordId", "recordId", "recordid"))
        if record_id in (None, ""):
            continue
        identifier = _first(item, ("Identifier", "identifier", "DOCID", "docid"))
        title = _first(item, ("Title", "title", "displayTitle", "display_title"))
        system_number = _first(item, ("SystemNumber", "system_number", "systemNumber"))
        key = (str(record_id), str(identifier), str(title))
        if key in seen:
            continue
        seen.add(key)
        found.append({
            "record_id": str(record_id),
            "identifier": str(identifier) if identifier is not None else None,
            "title": str(title) if title is not None else None,
            "system_number": str(system_number) if system_number is not None else None,
        })
    return found


def run_lookup() -> dict:
    key_info = discover_guest_api_key()
    key = key_info["api_key"]
    numbers = list(dict.fromkeys(item["system_number_candidate"] for item in TARGETS))
    query = ",OR;".join(f"system_number,exact,{number}" for number in numbers)
    params = {
        "api_key": key,
        "query": query,
        "output_format": "json",
        "items_per_page": "50",
        "count_mode": "false",
    }
    url = SEARCH_URL + "?" + urlencode(params)
    request = Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        method="GET",
    )
    result = {
        "schema_version": "nli-searchapi-recordid-lookup-v1",
        "source_documentation": DOCS_URL,
        "search_endpoint": SEARCH_URL,
        "query_system_numbers": numbers,
        "targets": TARGETS,
        "read_only": True,
        "guest_key_obtained_from_official_docs": True,
        "guest_key_persisted": False,
        "guest_key_printed": False,
        "guest_key_used_for_single_combined_query": True,
        "passage_text_requested": False,
        "page_images_requested": False,
        "training_authorized": False,
        "dataset_created": False,
        "model_weights_changed": False,
    }
    try:
        with urlopen(request, timeout=30) as response:
            raw = response.read()
            payload = json.loads(raw.decode("utf-8"))
            records = _extract_records(payload)
            result.update({
                "status": "search_api_success",
                "http_status": int(getattr(response, "status", 200)),
                "response_bytes": len(raw),
                "response_sha256": __import__("hashlib").sha256(raw).hexdigest(),
                "record_id_candidates": records,
                "record_id_candidate_count": len(records),
                "raw_api_response_saved": False,
                "api_key_redacted": True,
            })
    except HTTPError as exc:
        body = exc.read()
        result.update({
            "status": "search_api_http_error",
            "http_status": int(exc.code),
            "response_bytes": len(body),
            "response_sha256": __import__("hashlib").sha256(body).hexdigest(),
            "record_id_candidates": [],
            "record_id_candidate_count": 0,
            "error": f"HTTP {exc.code}",
            "api_key_redacted": True,
        })
    except (URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        result.update({
            "status": "search_api_request_error",
            "http_status": None,
            "record_id_candidates": [],
            "record_id_candidate_count": 0,
            "error_type": type(exc).__name__,
            "api_key_redacted": True,
        })
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = run_lookup()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "http_status": report.get("http_status"),
        "record_id_candidate_count": report.get("record_id_candidate_count"),
        "record_id_candidates": report.get("record_id_candidates"),
        "guest_key_persisted": report["guest_key_persisted"],
        "guest_key_printed": report["guest_key_printed"],
        "passage_text_requested": report["passage_text_requested"],
        "page_images_requested": report["page_images_requested"],
        "training_authorized": report["training_authorized"],
    }, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "search_api_success" else 2


if __name__ == "__main__":
    raise SystemExit(main())
