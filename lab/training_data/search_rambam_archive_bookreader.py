#!/usr/bin/env python3
"""Read-only Internet Archive BookReader search for Rambam scan-page locators.

Only page identifiers, coordinates, response schema and hashes of snippets are
saved. Search result text itself is never exported or added to the corpus.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


VERSION = "1.0.0"
UA = f"TorahEditorBookReaderLocator/{VERSION} (read-only source audit)"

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


def fetch_json(url: str, limit: int = 8 * 1024 * 1024) -> tuple[Any, bytes]:
    last: Exception | None = None
    for attempt in range(4):
        req = Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urlopen(req, timeout=60) as response:
                raw = response.read(limit + 1)
            if len(raw) > limit:
                raise RuntimeError(f"response exceeded {limit} bytes")
            return json.loads(raw.decode("utf-8")), raw
        except HTTPError as exc:
            last = exc
            if exc.code in (400, 401, 403, 404):
                break
        except (URLError, TimeoutError, OSError, RuntimeError, json.JSONDecodeError) as exc:
            last = exc
        if attempt < 3:
            time.sleep(2 ** attempt)
    raise RuntimeError(f"BookReader search request failed: {last}") from last


def is_coord_key(key: str) -> bool:
    return any(word in key.lower() for word in ("coord", "bbox", "bound", "rect", "region"))


def is_page_key(key: str) -> bool:
    return any(word in key.lower() for word in ("page", "leaf", "canvas", "index", "sequence"))


def collect_hits(node: Any, path: str = "$", depth: int = 0) -> list[dict[str, Any]]:
    hits: list[dict[str, Any]] = []
    if depth > 8:
        return hits

    if isinstance(node, dict):
        keys = list(node.keys())
        page_values = {
            key: node[key]
            for key in keys
            if is_page_key(str(key)) and isinstance(node[key], (str, int, float, type(None)))
        }
        coord_values = {
            key: node[key]
            for key in keys
            if is_coord_key(str(key)) and isinstance(node[key], (str, int, float, list, dict))
        }
        string_values = [
            (key, value)
            for key, value in node.items()
            if isinstance(value, str) and len(value) > 20
        ]

        if page_values or coord_values:
            item: dict[str, Any] = {
                "path": path,
                "object_keys": sorted(str(key) for key in keys)[:50],
                "page_fields": page_values,
                "coordinate_fields": coord_values,
            }
            for key, value in string_values:
                if any(word in key.lower() for word in ("snippet", "text", "match", "content", "highlight")):
                    item[f"{key}_sha256"] = hashlib.sha256(value.encode("utf-8")).hexdigest()
            hits.append(item)

        for key, value in node.items():
            hits.extend(collect_hits(value, f"{path}.{key}", depth + 1))

    elif isinstance(node, list):
        for index, value in enumerate(node[:500]):
            hits.extend(collect_hits(value, f"{path}[{index}]", depth + 1))
    return hits


def summarize_response(payload: Any, raw: bytes) -> dict[str, Any]:
    if isinstance(payload, dict):
        top_keys = sorted(str(key) for key in payload.keys())
        counts = {
            key: len(value)
            for key, value in payload.items()
            if isinstance(value, (list, dict, str))
        }
    else:
        top_keys = []
        counts = {"root_type": type(payload).__name__}

    hits = collect_hits(payload)
    return {
        "http_json_sha256": hashlib.sha256(raw).hexdigest(),
        "response_bytes": len(raw),
        "top_level_keys": top_keys,
        "top_level_value_sizes": counts,
        "hit_object_count": len(hits),
        "hit_objects": hits[:30],
        "result_text_exported": False,
    }


def run_item(item_id: str) -> dict[str, Any]:
    item = ITEMS[item_id]
    target_results: dict[str, Any] = {}
    query_count = 0
    for target_name, markers in item["targets"].items():
        marker_results = []
        for marker_index, marker in enumerate(markers, 1):
            query_count += 1
            url = (
                f"https://api.archivelab.org/books/{item_id}/searchinside"
                f"?q={quote(marker)}"
            )
            try:
                payload, raw = fetch_json(url)
                summary = summarize_response(payload, raw)
                marker_results.append({
                    "marker_id": marker_index,
                    "query_sha256": hashlib.sha256(marker.encode("utf-8")).hexdigest(),
                    "request_status": "success",
                    **summary,
                    "candidate_page_confirmed": False,
                    "requires_visual_page_review": True,
                })
            except Exception as exc:  # noqa: BLE001
                marker_results.append({
                    "marker_id": marker_index,
                    "query_sha256": hashlib.sha256(marker.encode("utf-8")).hexdigest(),
                    "request_status": "failed",
                    "error_type": type(exc).__name__,
                    "error": str(exc)[:1000],
                    "candidate_page_confirmed": False,
                    "requires_visual_page_review": True,
                    "result_text_exported": False,
                })
        target_results[target_name] = {
            "query_count": len(marker_results),
            "marker_results": marker_results,
            "page_mapping_confirmed": False,
            "text_transcription_verified": False,
        }

    return {
        "locator_version": VERSION,
        "item_id": item_id,
        "volume": item["volume"],
        "retrieval_status": "completed",
        "query_count": query_count,
        "targets": target_results,
        "result_text_exported": False,
        "training_use": False,
        "training_authorized": False,
        "dataset_imported": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--item-id", required=True, choices=sorted(ITEMS))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    report = run_item(args.item_id)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    compact = {}
    for target, target_result in report["targets"].items():
        compact[target] = []
        for marker in target_result["marker_results"]:
            compact[target].append({
                "marker_id": marker["marker_id"],
                "request_status": marker["request_status"],
                "top_level_keys": marker.get("top_level_keys"),
                "hit_object_count": marker.get("hit_object_count"),
                "hit_objects": marker.get("hit_objects", [])[:10],
                "error": marker.get("error"),
                "result_text_exported": False,
            })
    print(json.dumps({
        "item_id": args.item_id,
        "volume": report["volume"],
        "targets": compact,
        "training_use": False,
        "training_authorized": False,
        "dataset_imported": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
