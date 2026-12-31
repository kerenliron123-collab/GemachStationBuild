#!/usr/bin/env python3
"""Map OCR page-index rows to Internet Archive scan leaves via scandata.xml."""

from __future__ import annotations

import argparse
import json
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ITEMS = {
    "sefermishnehtora038800": {
        "volume": "III",
        "candidate_rows": [225, 227],
    },
    "sefermishnehtora048800": {
        "volume": "IV",
        "candidate_rows": [817],
    },
}
UA = "TorahEditorLeafMapAudit/1.0"


def get_json(url: str) -> dict:
    req = Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urlopen(req, timeout=45) as response:
        raw = response.read(12 * 1024 * 1024 + 1)
    if len(raw) > 12 * 1024 * 1024:
        raise RuntimeError("metadata JSON exceeds 12 MB")
    return json.loads(raw.decode("utf-8"))


def get_bytes(url: str, limit: int = 32 * 1024 * 1024) -> bytes:
    last = None
    for attempt in range(3):
        req = Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
        try:
            with urlopen(req, timeout=90) as response:
                payload = response.read(limit + 1)
            if len(payload) > limit:
                raise RuntimeError(f"file exceeds {limit} bytes")
            return payload
        except HTTPError as exc:
            last = exc
            if exc.code in (400, 401, 403, 404):
                break
        except (URLError, TimeoutError, OSError, RuntimeError) as exc:
            last = exc
        if attempt < 2:
            time.sleep(1 + attempt)
    raise RuntimeError(f"download failed: {last}") from last


def file_name(meta: dict, suffix: str) -> str:
    files = meta.get("files", [])
    candidates = [f.get("name") for f in files if isinstance(f, dict) and str(f.get("name", "")).endswith(suffix)]
    if not candidates:
        raise RuntimeError(f"no item file ending in {suffix}")
    # Prefer a file whose name starts with the item identifier, where possible.
    identifier = meta.get("metadata", {}).get("identifier", "")
    candidates.sort(key=lambda name: (not str(name).startswith(identifier), len(str(name))))
    return str(candidates[0])


def flatten_page(element: ET.Element) -> dict:
    def find_text(name: str):
        child = element.find(name)
        if child is None:
            # Handle namespaced XML if the item happens to include one.
            child = next((c for c in element if c.tag.rsplit("}", 1)[-1] == name), None)
        return child.text.strip() if child is not None and child.text else None

    attrs = dict(element.attrib)
    return {
        "attrs": attrs,
        "leafNum": attrs.get("leafNum"),
        "pageNumber": find_text("pageNumber"),
        "pageType": find_text("pageType"),
        "addToAccessFormats": find_text("addToAccessFormats"),
        "handSide": find_text("handSide"),
        "cropBox": find_text("cropBox"),
        "origWidth": find_text("origWidth"),
        "origHeight": find_text("origHeight"),
        "rotation": find_text("rotation"),
    }


def run(item_id: str) -> dict:
    item_cfg = ITEMS[item_id]
    metadata = get_json(f"https://archive.org/metadata/{item_id}")
    server = metadata.get("d1") or metadata.get("d2")
    directory = metadata.get("dir")
    if not server or not directory:
        raise RuntimeError("IA metadata did not supply d1/d2 and dir")

    scandata = file_name(metadata, "_scandata.xml")
    scandata_url = f"https://{server}{directory}/{scandata}"
    xml_bytes = get_bytes(scandata_url)
    root = ET.fromstring(xml_bytes)
    all_pages = []
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] == "page":
            all_pages.append(flatten_page(element))

    by_leaf = {}
    for page in all_pages:
        try:
            by_leaf[int(page["leafNum"])] = page
        except (TypeError, ValueError):
            continue

    mapped = []
    for row_index in item_cfg["candidate_rows"]:
        # hOCR page-index row is zero-based; compare both index and index+1.
        probe_leaves = sorted(set([row_index, row_index + 1]))
        for leaf in probe_leaves:
            mapped.append({
                "hocr_page_index_row_0based": row_index,
                "candidate_leafNum": leaf,
                "scandata_record": by_leaf.get(leaf),
            })

    return {
        "item_id": item_id,
        "volume": item_cfg["volume"],
        "metadata": {
            "server": server,
            "directory": directory,
            "scandata_file": scandata,
            "scandata_bytes": len(xml_bytes),
            "scandata_root_tag": root.tag,
            "scandata_page_count": len(all_pages),
            "scandata_leaf_count": len(by_leaf),
            "first_leafNum": min(by_leaf) if by_leaf else None,
            "last_leafNum": max(by_leaf) if by_leaf else None,
        },
        "candidate_mappings": mapped,
        "training_authorized": False,
        "dataset_imported": False,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--item-id", required=True, choices=sorted(ITEMS))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        report = run(args.item_id)
        status = "success"
    except Exception as exc:
        report = {
            "item_id": args.item_id,
            "volume": ITEMS[args.item_id]["volume"],
            "retrieval_status": "failed",
            "error_type": type(exc).__name__,
            "error": str(exc)[:1200],
            "training_authorized": False,
            "dataset_imported": False,
        }
        status = "failed"

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"retrieval_status": status, **report}, ensure_ascii=False, indent=2))
    if status != "success":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
