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


def manifest_url_candidates(identifier: str) -> list[dict[str, str]]:
    """Return the documented Presentation API routes.

    NLI's current documentation examples use a numeric RecordId (without the
    NNL_ALEPH prefix), while the secondary route uses the full Primo DOCID.
    The numeric suffix is therefore tested only as an unverified candidate.
    """
    if not identifier.startswith("NNL_ALEPH"):
        raise ValueError("Expected an NLI NNL_ALEPH identifier")
    numeric_candidate = identifier.removeprefix("NNL_ALEPH")
    if not numeric_candidate.isdigit():
        raise ValueError("Expected numeric NLI RecordId candidate after the NNL_ALEPH prefix")
    return [
        {"route": "record_id_numeric_candidate_https", "identifier_type": "unverified_numeric_record_id_candidate",
         "record_id_candidate": numeric_candidate,
         "url": f"https://iiif.nli.org.il/IIIFv21/{numeric_candidate}/manifest"},
        {"route": "record_id_numeric_candidate_http", "identifier_type": "unverified_numeric_record_id_candidate",
         "record_id_candidate": numeric_candidate,
         "url": f"http://iiif.nli.org.il/IIIFv21/{numeric_candidate}/manifest"},
        {"route": "docid_https", "identifier_type": "primo_docid",
         "record_id_candidate": None,
         "url": f"https://iiif.nli.org.il/IIIFv21/DOCID/{identifier}/manifest"},
        {"route": "docid_http", "identifier_type": "primo_docid",
         "record_id_candidate": None,
         "url": f"http://iiif.nli.org.il/IIIFv21/DOCID/{identifier}/manifest"},
    ]


def _manifest_canvas_list(manifest: dict[str, Any]) -> list[dict[str, Any]]:
    sequences = manifest.get("sequences") or []
    canvases = sequences[0].get("canvases") or [] if sequences else []
    if not canvases:
        canvases = manifest.get("items") or []
    return canvases


def _manifest_metadata_summary(manifest: Any) -> dict[str, Any]:
    """Retain catalog/IIIF identity fields only; never copy page or passage text."""
    if not isinstance(manifest, dict):
        return {
            "response_type": type(manifest).__name__,
            "response_top_level_keys": [],
            "response_error_fields": {},
        }
    allowed_error_fields = ("error", "message", "description", "status", "reason", "detail")
    errors = {}
    for key in allowed_error_fields:
        value = manifest.get(key)
        if isinstance(value, str):
            errors[key] = value[:240]
        elif isinstance(value, (int, float, bool)):
            errors[key] = value

    selected_labels = {"title", "doc id", "source", "type", "format", "sysnum", "publisher"}
    metadata = []
    for item in manifest.get("metadata") or []:
        label = _label(item.get("label")).strip()
        if label.lower() not in selected_labels:
            continue
        value = _label(item.get("value"))
        metadata.append({"label": label, "value": value[:200]})

    sequences = manifest.get("sequences") or []
    canvas_counts = []
    for sequence in sequences:
        canvases = sequence.get("canvases") or []
        canvas_counts.append(len(canvases) if isinstance(canvases, list) else 0)

    return {
        "response_type": manifest.get("@type") or manifest.get("type") or "json_object",
        "response_top_level_keys": sorted(str(key) for key in manifest.keys())[:30],
        "manifest_id": manifest.get("@id") or manifest.get("id"),
        "manifest_label": _label(manifest.get("label"))[:240],
        "manifest_related": _label(manifest.get("related"))[:300],
        "rights_metadata": manifest.get("license") or manifest.get("rights") or None,
        "attribution": _label(manifest.get("attribution"))[:240],
        "sequence_count": len(sequences),
        "canvas_counts_by_sequence": canvas_counts,
        "selected_catalog_metadata": metadata,
        "response_error_fields": errors,
    }


def fetch_manifest(
    docid: str,
    fetcher: Callable[[str], dict[str, Any]] | None = None,
    timeout_seconds: int = 12,
) -> dict[str, Any]:
    """Try official RecordId and DOCID routes; never fetch page images."""
    candidates = manifest_url_candidates(docid)
    attempts: list[dict[str, Any]] = []

    for candidate in candidates:
        url = candidate["url"]
        try:
            if fetcher is not None:
                manifest = fetcher(url)
                status = 200
                final_url = url
                content_type = "application/json (test fetcher)"
            else:
                req = urllib.request.Request(
                    url,
                    headers={"User-Agent": UA, "Accept": "application/ld+json, application/json"},
                )
                with urllib.request.urlopen(req, timeout=timeout_seconds) as response:
                    status = getattr(response, "status", 200)
                    final_url = response.geturl()
                    content_type = response.headers.get("Content-Type")
                    if status < 200 or status >= 300:
                        raise RuntimeError(f"Unexpected HTTP status {status}")
                    manifest = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            attempts.append({
                "route": candidate["route"], "identifier_type": candidate["identifier_type"],
                "url": url, "http_status": exc.code, "status": "http_error",
            })
            continue
        except (URLError, TimeoutError, OSError) as exc:
            attempts.append({
                "route": candidate["route"], "identifier_type": candidate["identifier_type"],
                "url": url, "status": "network_error", "error": str(exc),
            })
            continue
        except (json.JSONDecodeError, UnicodeDecodeError, RuntimeError) as exc:
            attempts.append({
                "route": candidate["route"], "identifier_type": candidate["identifier_type"],
                "url": url, "status": "invalid_response", "error": str(exc),
            })
            continue

        canvases = _manifest_canvas_list(manifest) if isinstance(manifest, dict) else []
        if not canvases:
            manifest_summary = _manifest_metadata_summary(manifest)
            response_is_manifest = "manifest" in str(manifest_summary.get("response_type") or "").lower()
            attempts.append({
                "route": candidate["route"],
                "identifier_type": candidate["identifier_type"],
                "url": url,
                "final_url": final_url,
                "status": (
                    "nli_iiif_manifest_no_canvases"
                    if response_is_manifest else "invalid_manifest_no_canvases"
                ),
                "http_status": status,
                "content_type": content_type,
                "api_response_payload_received": True,
                "response_diagnostics": manifest_summary,
            })
            continue

        first, last = canvases[0], canvases[-1]
        page_map = [_canvas_page_record(canvas, index) for index, canvas in enumerate(canvases)]
        metadata = [
            {"label": _label(item.get("label")), "value": _label(item.get("value"))}
            for item in (manifest.get("metadata") or [])
        ]
        attempts.append({
            "route": candidate["route"], "identifier_type": candidate["identifier_type"],
            "url": url, "final_url": final_url, "http_status": status, "status": "success",
        })
        return {
            "status": "nli_iiif_manifest_retrieved", "docid": docid,
            "identifier_type_used": candidate["identifier_type"], "record_id_verified": False,
            "manifest_route_used": candidate["route"], "manifest_url": url, "final_url": final_url,
            "manifest_label": _label(manifest.get("label")),
            "manifest_type": manifest.get("@type") or manifest.get("type"),
            "canvas_count": len(canvases), "canvas_page_map": page_map,
            "first_canvas_label": _label(first.get("label")), "last_canvas_label": _label(last.get("label")),
            "first_canvas_id": first.get("@id") or first.get("id"),
            "last_canvas_id": last.get("@id") or last.get("id"),
            "metadata": metadata, "rights_metadata": manifest.get("license") or manifest.get("rights") or None,
            "attempts": attempts, "manifest_bytes_downloaded": True, "page_images_downloaded": False,
            "training_authorized": False, "dataset_created": False, "model_weights_changed": False,
        }

    statuses = [item.get("http_status") for item in attempts]
    manifest_attempt = next(
        (item for item in attempts if item.get("status") == "nli_iiif_manifest_no_canvases"),
        None,
    )
    if manifest_attempt:
        final_status = "nli_iiif_manifest_no_canvases"
    elif attempts and all(status == 403 for status in statuses):
        final_status = "nli_iiif_access_denied"
    elif any(item.get("status") == "network_error" for item in attempts):
        final_status = "nli_iiif_network_error"
    else:
        final_status = "nli_iiif_no_resolvable_manifest"
    response_summary = (manifest_attempt or {}).get("response_diagnostics") or {}
    return {
        "status": final_status, "docid": docid,
        "manifest_url_candidates": [item["url"] for item in candidates],
        "attempts": attempts,
        "manifest_bytes_downloaded": bool(manifest_attempt),
        "manifest_id": response_summary.get("manifest_id"),
        "manifest_label": response_summary.get("manifest_label"),
        "manifest_related": response_summary.get("manifest_related"),
        "rights_metadata": response_summary.get("rights_metadata"),
        "attribution": response_summary.get("attribution"),
        "sequence_count": response_summary.get("sequence_count"),
        "canvas_counts_by_sequence": response_summary.get("canvas_counts_by_sequence"),
        "selected_catalog_metadata": response_summary.get("selected_catalog_metadata"),
        "api_response_payload_received": any(a.get("http_status") == 200 for a in attempts),
        "page_images_downloaded": False,
        "record_id_verified": False, "training_authorized": False,
        "dataset_created": False, "model_weights_changed": False,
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
