#!/usr/bin/env python3
"""Probe NLI Bavli catalogue pages for exact edition, scan and download metadata.

This is metadata-only: it does not download scans, run OCR, create transcriptions,
or grant any source permission.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urljoin

import requests

ITEMS = {
    "NNL_ALEPH990020919840205171": ("book", "Bavli print with Rashi/Tosafot and R. Asher"),
    "NNL_ALEPH990020921760205171": ("book", "Basel-described Bavli print with commentaries"),
    "NNL_ALEPH990049103350205171": ("book", "Bava Metzia print with commentaries"),
    "NNL_ALEPH990020920390205171": ("book", "Venice-model Bavli print with commentaries"),
    "NNL_ALEPH990012823910205171": ("book", "Early Bavli print catalogue record"),
    "NNL_ALEPH990053513200205171": ("manuscript", "Bavli manuscript record"),
}

class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.metas: list[dict[str, str]] = []
        self.links: list[dict[str, str]] = []
        self.text: list[str] = []
        self.current_link: dict[str, str] | None = None
        self.capture_button_text = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: v or "" for k, v in attrs}
        if tag == "meta":
            self.metas.append(a)
        if tag in ("a", "link") and a.get("href"):
            self.current_link = {
                "tag": tag, "href": a["href"],
                "title": a.get("title", ""),
                "aria_label": a.get("aria-label", ""),
            }
            self.links.append(self.current_link)
        if tag in ("button", "input"):
            self.capture_button_text = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "a":
            self.current_link = None
        if tag in ("button", "input"):
            self.capture_button_text = False

    def handle_data(self, data: str) -> None:
        value = " ".join(data.split())
        if value:
            self.text.append(value)
            if self.current_link is not None:
                self.current_link["text"] = (self.current_link.get("text", "") + " " + value).strip()

def record_url(record_id: str, item_type: str) -> str:
    if item_type == "manuscript":
        return f"https://www.nli.org.il/en/manuscripts/{record_id}/NLI"
    return f"https://www.nli.org.il/en/books/{record_id}/NLI"

def probe(session: requests.Session, record_id: str) -> dict[str, Any]:
    item_type, label = ITEMS[record_id]
    url = record_url(record_id, item_type)
    result: dict[str, Any] = {
        "record_id": record_id,
        "item_type": item_type,
        "label": label,
        "requested_url": url,
        "metadata_only": True,
        "scan_downloaded": False,
        "ocr_performed": False,
        "transcription_created": False,
        "training_authorized": False,
        "blind_evaluation_authorized": False,
    }
    started = time.time()
    try:
        response = session.get(url, timeout=(20, 90))
        result.update({
            "http_status": response.status_code,
            "final_url": response.url,
            "content_type": response.headers.get("Content-Type"),
            "content_length_header": response.headers.get("Content-Length"),
        })
        response.raise_for_status()
        parser = PageParser()
        parser.feed(response.text)
        metas = parser.metas
        result["page_title"] = next(
            (x.get("content") for x in metas if x.get("property") == "og:title"), None
        )
        result["description"] = next(
            (x.get("content") for x in metas if x.get("name") == "description"), None
        )
        result["metadata_sample"] = [
            x for x in metas
            if any(k in json.dumps(x, ensure_ascii=False).casefold()
                   for k in ("title", "description", "identifier", "extent", "rights", "license", "iiif", "manifest"))
        ][:100]
        links = []
        for item in parser.links:
            href = urljoin(url, item["href"])
            label_text = " ".join(
                str(item.get(k, "")) for k in ("text", "title", "aria_label")
            ).strip()
            links.append({
                **item,
                "absolute_url": href,
                "label_text": label_text,
            })
        result["links"] = [
            x for x in links
            if any(token in (x["absolute_url"] + " " + x["label_text"]).casefold()
                   for token in ("download", "manifest", "iiif", "pdf", "image", "delivery", "fulltext", "full-text", "rosetta", "view"))
        ][:120]
        page_text = " ".join(parser.text)
        needles = ("Public Domain", "נחלת הכלל", "Full text", "קריאה מקוונת", "היקף החומר", "Download")
        result["page_signals"] = {
            needle: needle.casefold() in page_text.casefold() for needle in needles
        }
        result["page_text_sample"] = page_text[:12000]
        html = response.text
        result["technical_identifiers"] = sorted(set(
            re.findall(r"(?:dps_pid|manifest|iiif|FL\d{6,}|https?://[^\s\"'<>]+(?:pdf|manifest)[^\s\"'<>]*)", html, flags=re.I)
        ))[:100]
    except Exception as exc:
        result["error_type"] = type(exc).__name__
        result["error"] = str(exc)[:1600]
    result["elapsed_seconds"] = round(time.time() - started, 2)
    return result

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record-id", action="append", choices=sorted(ITEMS), default=None)
    parser.add_argument("--output", default="nli-bavli-candidate-probe.json")
    args = parser.parse_args()
    selected = args.record_id or list(ITEMS)
    session = requests.Session()
    session.headers.update({"User-Agent": "TorahLab-NLI-catalogue-metadata-probe/1.0"})
    results = [probe(session, record_id) for record_id in selected]
    summary = {
        "status": "metadata_probe_completed" if all("error" not in x for x in results) else "metadata_probe_partial",
        "record_count": len(results),
        "successful_record_count": sum(1 for x in results if "error" not in x),
        "scan_downloaded": False,
        "ocr_performed": False,
        "transcription_created": False,
        "training_authorized": False,
        "blind_evaluation_authorized": False,
        "records": results,
    }
    with open(args.output, "w", encoding="utf-8") as handle:
        json.dump(summary, handle, ensure_ascii=False, indent=2)
    print(json.dumps({
        "status": summary["status"],
        "record_count": summary["record_count"],
        "successful_record_count": summary["successful_record_count"],
        "output": args.output,
        "per_record": [
            {
                "record_id": x["record_id"],
                "http_status": x.get("http_status"),
                "page_title": x.get("page_title"),
                "links_found": len(x.get("links", [])),
                "signals": x.get("page_signals"),
                "error": x.get("error"),
            } for x in results
        ],
        "scan_downloaded": False,
        "ocr_performed": False,
        "transcription_created": False,
    }, ensure_ascii=False, indent=2))
    return 0 if summary["status"] == "metadata_probe_completed" else 1

if __name__ == "__main__":
    raise SystemExit(main())
