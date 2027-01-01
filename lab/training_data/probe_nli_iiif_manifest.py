#!/usr/bin/env python3
"""Probe NLI IIIF Presentation manifests for scan/canonical-record linkage."""
from __future__ import annotations
import argparse, json, urllib.request
from urllib.error import HTTPError, URLError
from pathlib import Path
from typing import Any, Callable

UA = "TorahSourceAudit/1.0 (NLI IIIF manifest metadata probe)"


def _label(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        for key in ("none", "en", "he"):
            if key in value:
                item = value[key]
                if isinstance(item, list) and item:
                    return str(item[0])
                if isinstance(item, str):
                    return item
        for item in value.values():
            if isinstance(item, list) and item:
                return str(item[0])
            if isinstance(item, str):
                return item
    return ""


def _canvas_page_record(canvas: dict[str, Any], index: int) -> dict[str, Any]:
    """Extract page locators only; deliberately never fetch an image."""
    image_resource = ""
    image_service = ""
    images = canvas.get("images") or []
    if images:
        resource = images[0].get("resource") or {}
        image_resource = resource.get("@id") or resource.get("id") or ""
        services = resource.get("service") or []
        if isinstance(services, dict):
            services = [services]
        if services:
            image_service = services[0].get("@id") or services[0].get("id") or ""
    else:
        # IIIF Presentation 3 shape.
        items = canvas.get("items") or []
        annotations = items[0].get("items") or [] if items else []
        if annotations:
            body = annotations[0].get("body") or {}
            if isinstance(body, list):
                body = body[0] if body else {}
            image_resource = body.get("id") or body.get("@id") or ""
            services = body.get("service") or []
            if isinstance(services, dict):
                services = [services]
            if services:
                image_service = services[0].get("id") or services[0].get("@id") or ""

    return {
        "index_zero_based": index,
        "page_number_one_based": index + 1,
        "canvas_label": _label(canvas.get("label")),
        "canvas_id": canvas.get("@id") or canvas.get("id"),
        "image_resource": image_resource,
        "image_service": image_service,
        "width": canvas.get("width"),
        "height": canvas.get("height"),
    }


def fetch_manifest(docid: str, fetcher: Callable[[str], dict[str, Any]] | None = None) -> dict[str, Any]:
    if not docid.startswith("NNL_ALEPH"):
        raise ValueError("Expected an NLI NNL_ALEPH identifier")
    url = f"https://iiif.nli.org.il/IIIFv21/DOCID/{docid}/manifest"
    if fetcher is None:
        def fetcher(target: str) -> dict[str, Any]:
            req = urllib.request.Request(target, headers={"User-Agent": UA, "Accept": "application/ld+json, application/json"})
            with urllib.request.urlopen(req, timeout=45) as response:
                if getattr(response, "status", 200) != 200:
                    raise RuntimeError(f"NLI IIIF returned HTTP {response.status}")
                return json.loads(response.read().decode("utf-8"))
    try:
        manifest = fetcher(url)
    except HTTPError as exc:
        return {
            "status": "nli_iiif_access_denied" if exc.code == 403 else "nli_iiif_http_error",
            "docid": docid,
            "manifest_url": url,
            "http_status": exc.code,
            "error": str(exc),
            "manifest_bytes_downloaded": False,
            "page_images_downloaded": False,
            "training_authorized": False,
            "dataset_created": False,
            "model_weights_changed": False,
        }
    except URLError as exc:
        return {
            "status": "nli_iiif_network_error",
            "docid": docid,
            "manifest_url": url,
            "error": str(exc),
            "manifest_bytes_downloaded": False,
            "page_images_downloaded": False,
            "training_authorized": False,
            "dataset_created": False,
            "model_weights_changed": False,
        }
    sequences = manifest.get("sequences") or []
    canvases = []
    if sequences:
        canvases = sequences[0].get("canvases") or []
    if not canvases:
        canvases = manifest.get("items") or []
    if not canvases:
        raise ValueError(f"NLI returned no canvases for {docid}")
    first = canvases[0]
    last = canvases[-1]
    page_map = [_canvas_page_record(canvas, index) for index, canvas in enumerate(canvases)]
    images = first.get("images") or []
    image_service = ""
    image_resource = ""
    if images:
        resource = images[0].get("resource") or {}
        image_resource = resource.get("@id") or resource.get("id") or ""
        services = resource.get("service") or []
        if isinstance(services, dict):
            services = [services]
        if services:
            image_service = services[0].get("@id") or services[0].get("id") or ""
    metadata = []
    for item in manifest.get("metadata") or []:
        metadata.append({"label": _label(item.get("label")), "value": _label(item.get("value"))})
    return {
        "status": "nli_iiif_manifest_retrieved",
        "docid": docid,
        "manifest_url": url,
        "manifest_label": _label(manifest.get("label")),
        "manifest_type": manifest.get("@type") or manifest.get("type"),
        "canvas_count": len(canvases),
        "canvas_page_map": page_map,
        "first_canvas_label": _label(first.get("label")),
        "last_canvas_label": _label(last.get("label")),
        "first_canvas_id": first.get("@id") or first.get("id"),
        "last_canvas_id": last.get("@id") or last.get("id"),
        "first_image_resource": image_resource,
        "first_image_service": image_service,
        "metadata": metadata,
        "rights_metadata": manifest.get("license") or manifest.get("rights") or None,
        "manifest_bytes_downloaded": True,
        "page_images_downloaded": False,
        "training_authorized": False,
        "dataset_created": False,
        "model_weights_changed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docid", action="append", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    reports = []
    for docid in args.docid:
        reports.append(fetch_manifest(docid))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(reports, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(reports, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
