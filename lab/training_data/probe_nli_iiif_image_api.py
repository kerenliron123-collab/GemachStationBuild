#!/usr/bin/env python3
"""Read-only probe of NLI IIIF image identifiers exposed by Rosetta thumbnails."""
from __future__ import annotations

import argparse
import hashlib
import json
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

UA = "TorahSourceAudit/1.0 (NLI IIIF image API probe)"


def get_bytes(url: str) -> tuple[int, bytes, str]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": UA, "Accept": "application/json,image/jpeg,*/*"},
    )
    try:
        with urllib.request.urlopen(req, timeout=45) as response:
            return int(getattr(response, "status", 200)), response.read(), response.headers.get("Content-Type", "")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(), exc.headers.get("Content-Type", "")
    except urllib.error.URLError as exc:
        raise RuntimeError(f"network_error: {exc}") from exc


def probe(image_id: str, out_dir: Path) -> dict[str, Any]:
    if not image_id.startswith("FL") or not image_id[2:].isdigit():
        raise ValueError(f"Invalid NLI image identifier: {image_id}")

    base = f"https://iiif.nli.org.il/IIIFv21/{image_id}"
    info_url = f"{base}/info.json"
    status, body, content_type = get_bytes(info_url)
    result: dict[str, Any] = {
        "image_id": image_id,
        "info_url": info_url,
        "http_status": status,
        "content_type": content_type,
        "info_downloaded": False,
        "preview_downloaded": False,
        "training_authorized": False,
        "dataset_created": False,
        "model_weights_changed": False,
    }
    if status != 200:
        result["status"] = "iiif_image_info_access_denied" if status == 403 else "iiif_image_info_http_error"
        result["error_excerpt"] = body[:500].decode("utf-8", errors="replace")
        return result

    info = json.loads(body.decode("utf-8"))
    result.update({
        "status": "iiif_image_info_retrieved",
        "info_downloaded": True,
        "width": info.get("width"),
        "height": info.get("height"),
        "profile": info.get("profile"),
        "license": info.get("license"),
        "attribution": info.get("attribution"),
    })

    preview_url = f"{base}/full/576,/0/default.jpg"
    image_status, image_bytes, image_type = get_bytes(preview_url)
    result["preview_url"] = preview_url
    result["preview_http_status"] = image_status
    result["preview_content_type"] = image_type
    if image_status == 200 and image_bytes:
        out_dir.mkdir(parents=True, exist_ok=True)
        target = out_dir / f"{image_id}.jpg"
        target.write_bytes(image_bytes)
        result.update({
            "status": "iiif_image_preview_downloaded",
            "preview_downloaded": True,
            "preview_bytes": len(image_bytes),
            "preview_sha256": hashlib.sha256(image_bytes).hexdigest(),
            "preview_path": str(target),
        })
    else:
        result["preview_error_excerpt"] = image_bytes[:500].decode("utf-8", errors="replace")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image-id", action="append", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--large-width", type=int, default=0, help="Also request a larger IIIF image, e.g. 2400 pixels wide; 0 disables.")
    args = parser.parse_args()

    reports = []
    for image_id in args.image_id:
        try:
            report = probe(image_id, args.output_dir)
            if args.large_width > 0 and report.get("info_downloaded"):
                base = f"https://iiif.nli.org.il/IIIFv21/{image_id}"
                large_url = f"{base}/full/{args.large_width},/0/default.jpg"
                large_status, large_bytes, large_type = get_bytes(large_url)
                report["large_preview_url"] = large_url
                report["large_preview_http_status"] = large_status
                report["large_preview_content_type"] = large_type
                report["large_preview_downloaded"] = False
                if large_status == 200 and large_bytes:
                    target = args.output_dir / f"{image_id}-{args.large_width}px.jpg"
                    target.write_bytes(large_bytes)
                    report.update({
                        "large_preview_downloaded": True,
                        "large_preview_bytes": len(large_bytes),
                        "large_preview_sha256": hashlib.sha256(large_bytes).hexdigest(),
                        "large_preview_path": str(target),
                    })
                else:
                    report["large_preview_error_excerpt"] = large_bytes[:500].decode("utf-8", errors="replace")
            reports.append(report)
        except Exception as exc:
            reports.append({
                "image_id": image_id,
                "status": "probe_error",
                "error": str(exc),
                "training_authorized": False,
                "dataset_created": False,
                "model_weights_changed": False,
            })

    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "report.json").write_text(
        json.dumps(reports, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(reports, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
