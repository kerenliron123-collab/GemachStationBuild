#!/usr/bin/env python3
"""Download a small, predeclared set of IA Rambam page images for visual review."""

from __future__ import annotations

import argparse
import json
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ITEMS = {
    "sefermishnehtora038800": {
        "volume": "III",
        "server": "ia601407.us.archive.org",
        "directory": "/31/items/sefermishnehtora038800",
        "leaves": [216, 220, 221, 226, 227],
    },
    "sefermishnehtora048800": {
        "volume": "IV",
        "server": "ia601504.us.archive.org",
        "directory": "/12/items/sefermishnehtora048800",
        "leaves": [132, 156, 343, 347, 353, 789, 894],
    },
}
UA = "TorahEditorVisualScanAudit/1.0"


def fetch(url: str, limit: int) -> tuple[bytes, str]:
    last = None
    for attempt in range(3):
        request = Request(url, headers={"User-Agent": UA, "Accept": "image/jpeg, application/xml, */*"})
        try:
            with urlopen(request, timeout=90) as response:
                content_type = response.headers.get("Content-Type", "")
                payload = response.read(limit + 1)
            if len(payload) > limit:
                raise RuntimeError(f"response too large: {url}")
            if not payload:
                raise RuntimeError(f"empty response: {url}")
            return payload, content_type
        except HTTPError as exc:
            last = exc
            if exc.code in (400, 401, 403, 404):
                break
        except (URLError, TimeoutError, OSError, RuntimeError) as exc:
            last = exc
        if attempt < 2:
            time.sleep(1 + attempt)
    raise RuntimeError(f"download failed: {last}") from last


def get_printed_pages(item_id: str) -> dict[int, dict]:
    cfg = ITEMS[item_id]
    url = f"https://{cfg['server']}{cfg['directory']}/{item_id}_scandata.xml"
    raw, _ = fetch(url, 32 * 1024 * 1024)
    root = ET.fromstring(raw)
    pages = {}
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] != "page":
            continue
        try:
            leaf = int(element.attrib.get("leafNum"))
        except (TypeError, ValueError):
            continue
        def child_text(name: str):
            el = next((x for x in element if x.tag.rsplit("}",1)[-1] == name), None)
            return el.text.strip() if el is not None and el.text else None
        pages[leaf] = {
            "leafNum": leaf,
            "pageNumber": child_text("pageNumber"),
            "pageType": child_text("pageType"),
            "addToAccessFormats": child_text("addToAccessFormats"),
            "handSide": child_text("handSide"),
        }
    return pages


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--item-id", choices=sorted(ITEMS), required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()

    cfg = ITEMS[args.item_id]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    page_data = get_printed_pages(args.item_id)
    image_zip = f"{cfg['directory']}/{args.item_id}_jp2.zip"
    results = []

    for leaf in cfg["leaves"]:
        page = page_data.get(leaf)
        if page is None:
            results.append({"leafNum": leaf, "status": "missing_scandata_leaf"})
            continue
        file_in_zip = f"{args.item_id}_jp2/{args.item_id}_{leaf:04d}.jp2"
        url = (
            f"https://{cfg['server']}/BookReader/BookReaderImages.php"
            f"?zip={image_zip}&file={file_in_zip}&scale=2&rotate=0&id={args.item_id}"
        )
        raw, content_type = fetch(url, 24 * 1024 * 1024)
        if not raw.startswith(b"\xff\xd8\xff"):
            raise RuntimeError(
                f"BookReader did not return a JPEG for leaf {leaf}; content_type={content_type!r}"
            )
        filename = f"rambam-vol{cfg['volume']}-leaf-{leaf:04d}-print-{page.get('pageNumber') or 'unknown'}.jpg"
        (args.output_dir / filename).write_bytes(raw)
        results.append({
            **page,
            "status": "image_downloaded",
            "filename": filename,
            "image_bytes": len(raw),
            "content_type": content_type,
            "image_url": url,
        })

    manifest = {
        "item_id": args.item_id,
        "volume": cfg["volume"],
        "scan_image_count": sum(1 for x in results if x.get("status") == "image_downloaded"),
        "pages": results,
        "ocr_text_exported": False,
        "training_authorized": False,
        "dataset_imported": False,
    }
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "item_id": args.item_id,
        "volume": cfg["volume"],
        "pages": [
            {k: v for k, v in item.items() if k not in {"image_url"}}
            for item in results
        ],
        "training_authorized": False,
        "dataset_imported": False,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
