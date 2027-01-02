#!/usr/bin/env python3
"""One-shot, metadata-only lookup through NLI's documented legacy Primo Brief Search."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SEARCH_ENDPOINT = "http://primo.nli.org.il/PrimoWebServices/xservice/search/brief"
USER_AGENT = "Track1-NLI-Legacy-Primo-Lookup/1.0 (metadata-only)"
TARGETS = [
    {"source_id": "gemara_yerushalmi-2722de7dd33de4e4859a", "identifier": "NNL_ALEPH001901012", "search_token": "001901012"},
    {"source_id": "gemara_yerushalmi-2722de7dd33de4e4859a", "identifier": "NNL_ALEPH990019010120205171", "search_token": "990019010120205171"},
    {"source_id": "shulchan_aruch-8b59fda9120fb9e9f49d", "identifier": "NNL_ALEPH001157672", "search_token": "001157672"},
    {"source_id": "shulchan_aruch-8b59fda9120fb9e9f49d", "identifier": "NNL_ALEPH002084080", "search_token": "002084080"},
    {"source_id": "shulchan_aruch-8b59fda9120fb9e9f49d", "identifier": "NNL_ALEPH990020840800205171", "search_token": "990020840800205171"},
]


def _walk(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from _walk(child)


def _text(value):
    if value is None:
        return None
    if isinstance(value, list):
        values = [_text(item) for item in value]
        return " | ".join(item for item in values if item) or None
    if isinstance(value, dict):
        for key in ("text", "value", "display", "title"):
            if key in value:
                return _text(value[key])
        return None
    return str(value)


def extract_primo_records(payload: object) -> list[dict]:
    records = []
    seen = set()
    for node in _walk(payload):
        control = node.get("control") if isinstance(node, dict) else None
        if not isinstance(control, dict):
            continue
        record_id = control.get("recordid") or control.get("RecordId") or control.get("recordId")
        if not record_id:
            continue
        display = node.get("display") or {}
        title = _text(display.get("title")) if isinstance(display, dict) else None
        source_id = control.get("sourceid") or control.get("sourceId")
        source_record_id = control.get("sourcerecordid") or control.get("sourceRecordId")
        record = {
            "primo_recordid": str(record_id),
            "source_id": _text(source_id),
            "source_record_id": _text(source_record_id),
            "title": title,
        }
        key = (record["primo_recordid"], record["title"])
        if key not in seen:
            seen.add(key)
            records.append(record)
    return records


def run_lookup() -> dict:
    tokens = list(dict.fromkeys(item["search_token"] for item in TARGETS))
    query_value = " OR ".join(tokens)
    params = {
        "institution": "NNL",
        "loc": "local,scope:(NNL)",
        "query": f"any,contains,{query_value}",
        "indx": "1",
        "bulkSize": "50",
        "json": "true",
    }
    url = SEARCH_ENDPOINT + "?" + urlencode(params)
    request = Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        method="GET",
    )
    report = {
        "schema_version": "nli-legacy-primo-recordid-lookup-v1",
        "documentation": "https://nli-dev.webflow.io/search-api",
        "search_endpoint": SEARCH_ENDPOINT,
        "query_tokens": tokens,
        "targets": TARGETS,
        "query_count": 1,
        "read_only": True,
        "bibliographic_metadata_only": True,
        "passage_text_requested": False,
        "page_images_requested": False,
        "training_authorized": False,
        "dataset_created": False,
        "model_weights_changed": False,
        "raw_response_saved": False,
    }
    try:
        with urlopen(request, timeout=30) as response:
            raw = response.read()
            payload = json.loads(raw.decode("utf-8"))
            records = extract_primo_records(payload)
            report.update({
                "status": "legacy_primo_search_success",
                "http_status": int(getattr(response, "status", 200)),
                "final_url": response.geturl(),
                "response_bytes": len(raw),
                "response_sha256": hashlib.sha256(raw).hexdigest(),
                "record_count": len(records),
                "recordid_candidates": records,
            })
    except HTTPError as exc:
        body = exc.read()
        try:
            parsed = json.loads(body.decode("utf-8", "replace"))
            error_summary = str(parsed.get("message") or parsed.get("error") or parsed.get("Errors") or "")[:500] if isinstance(parsed, dict) else ""
        except Exception:
            error_summary = body.decode("utf-8", "replace")[:500]
        report.update({
            "status": "legacy_primo_http_error",
            "http_status": int(exc.code),
            "response_bytes": len(body),
            "response_sha256": hashlib.sha256(body).hexdigest(),
            "error_summary": error_summary,
            "record_count": 0,
            "recordid_candidates": [],
        })
    except (URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        report.update({
            "status": "legacy_primo_request_error",
            "http_status": None,
            "error_type": type(exc).__name__,
            "error_summary": str(exc)[:500],
            "record_count": 0,
            "recordid_candidates": [],
        })
    return report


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
        "record_count": report.get("record_count"),
        "recordid_candidates": report.get("recordid_candidates"),
        "passage_text_requested": report["passage_text_requested"],
        "page_images_requested": report["page_images_requested"],
        "training_authorized": report["training_authorized"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
