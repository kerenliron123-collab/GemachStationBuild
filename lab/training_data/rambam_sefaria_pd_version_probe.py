#!/usr/bin/env python3
"""Probe exact Sefaria Hebrew version/license metadata for selected Rambam refs.

This is a metadata-and-integrity probe only. It does not export source text,
create a training corpus, approve rights, or change model weights.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import time
from pathlib import Path
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

VERSION = "Torat Emet 363"
API_ROOT = "https://www.sefaria.org/api/v3/texts/"
RETRYABLE = {429, 500, 502, 503, 504}


def flatten_text(node: Any) -> list[str]:
    if isinstance(node, str):
        return [node] if node.strip() else []
    if isinstance(node, list):
        result: list[str] = []
        for item in node:
            result.extend(flatten_text(item))
        return result
    raise ValueError("Unsupported text structure returned by Sefaria API.")


def _get_json(url: str, opener: Callable[..., Any] = urlopen) -> dict[str, Any]:
    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "TorahEditorResearch/1.0 (source-rights metadata probe)",
        },
    )
    last_error: Exception | None = None
    for attempt in range(2):
        try:
            with opener(request, timeout=30) as response:
                status = getattr(response, "status", 200)
                if status != 200:
                    raise RuntimeError(f"Sefaria API returned HTTP {status}.")
                payload = json.loads(response.read().decode("utf-8"))
            if not isinstance(payload, dict):
                raise ValueError("Sefaria API response is not a JSON object.")
            return payload
        except HTTPError as exc:
            last_error = exc
            if exc.code not in RETRYABLE or attempt == 1:
                raise RuntimeError(f"Sefaria API HTTP {exc.code}.") from exc
        except (URLError, TimeoutError, OSError) as exc:
            last_error = exc
            if attempt == 1:
                raise RuntimeError(f"Sefaria API request failed: {exc}") from exc
        if attempt == 0:
            time.sleep(2)
    raise RuntimeError(f"Sefaria API request failed: {last_error}")


def probe_candidate(
    spec: dict[str, Any],
    opener: Callable[..., Any] = urlopen,
) -> dict[str, Any]:
    reference = str(spec["reference"])
    query = urlencode({
        "version": f"hebrew|{VERSION}",
        "return_format": "text_only",
        "fill_in_missing_segments": "0",
    })
    url = f"{API_ROOT}{quote(reference, safe='')}?{query}"
    payload = _get_json(url, opener=opener)

    returned_ref = payload.get("ref") or payload.get("heRef")
    if not isinstance(returned_ref, str) or returned_ref.strip().casefold() != reference.strip().casefold():
        raise ValueError(
            f"Reference mismatch: requested {reference!r}, received {returned_ref!r}."
        )

    versions = payload.get("versions")
    if not isinstance(versions, list):
        raise ValueError("Sefaria API did not return a versions array.")
    selected = [
        row for row in versions
        if isinstance(row, dict) and row.get("versionTitle") == VERSION
    ]
    if len(selected) != 1:
        raise ValueError(
            f"Expected one exact {VERSION!r} version, received {len(selected)}."
        )
    version = selected[0]
    language = str(version.get("language") or "").casefold()
    if language not in {"he", "hebrew"}:
        raise ValueError(f"Expected Hebrew version, received {language!r}.")

    license_name = str(version.get("license") or "").strip()
    expected_license = str(spec.get("expected_license") or "Public Domain")
    if license_name.casefold() != expected_license.casefold():
        raise ValueError(
            f"License mismatch for {reference}: expected {expected_license!r}, "
            f"received {license_name!r}."
        )

    source = str(version.get("versionSource") or version.get("source") or "").strip()
    if "toratemetfreeware.com" not in source.casefold():
        raise ValueError(f"Unexpected source for {reference}: {source!r}.")

    raw_text = version.get("text")
    flattened = flatten_text(raw_text)
    if not flattened:
        raise ValueError(f"No Hebrew text returned for {reference}.")
    canonical_text = "\n".join(flattened)
    digest = hashlib.sha256(canonical_text.encode("utf-8")).hexdigest()

    return {
        "candidate_id": spec["candidate_id"],
        "domain": "rambam",
        "work": spec["work"],
        "reference": reference,
        "edition": VERSION,
        "source_language": "he",
        "license": license_name,
        "version_source": source,
        "about_url": spec["about_url"],
        "api_url": url,
        "returned_reference": returned_ref,
        "api_exact_reference_verified": True,
        "api_exact_version_verified": True,
        "api_language_verified": True,
        "api_license_verified": True,
        "api_version_source_verified": True,
        "source_text_sha256": digest,
        "source_segment_count": len(flattened),
        "source_character_count": len(canonical_text),
        "source_text_exported": False,
        "human_review_status": "pending_source_and_rights_review",
        "training_rights_verified": False,
        "training_authorized": False,
        "dataset_imported": False,
        "model_weights_changed": False,
        "status": "exact_version_pd_metadata_verified_pending_source_and_jurisdiction_review",
    }


def run_probe(
    specs: list[dict[str, Any]],
    opener: Callable[..., Any] = urlopen,
    max_workers: int = 4,
) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        future_map = {
            pool.submit(probe_candidate, spec, opener): spec
            for spec in specs
        }
        for future in concurrent.futures.as_completed(future_map):
            spec = future_map[future]
            try:
                results.append(future.result())
            except Exception as exc:
                errors.append({
                    "candidate_id": str(spec.get("candidate_id", "")),
                    "reference": str(spec.get("reference", "")),
                    "error": str(exc),
                })
    results.sort(key=lambda row: row["candidate_id"])
    errors.sort(key=lambda row: row["candidate_id"])
    return {
        "schema_version": "rambam-sefaria-pd-probe-report-v1",
        "status": "completed" if not errors else "blocked_api_or_metadata_mismatch",
        "target_version": VERSION,
        "requested_candidate_count": len(specs),
        "verified_candidate_count": len(results),
        "failed_candidate_count": len(errors),
        "candidates": results,
        "errors": errors,
        "source_text_exported": False,
        "training_authorized_count": 0,
        "dataset_created": False,
        "training_started": False,
        "model_weights_changed": False,
        "note_he": (
            "הבדיקה מאמתת רק שה-API החזיר למראה המקום המדויק את גרסת Torat Emet 363, "
            "שפה עברית, מקור toratemetfreeware.com ורישיון Public Domain. "
            "היא אינה אישור משפטי, אינה מאמתת מהדורה מודפסת או נאמנות לסריקה, "
            "אינה מייצאת את הטקסט ואינה מתירה אימון או שינוי משקולות."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    config = json.loads(args.config.read_text(encoding="utf-8"))
    specs = config.get("candidates")
    if not isinstance(specs, list) or not specs:
        raise SystemExit("Config must contain a non-empty candidates array.")
    report = run_probe(specs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "status": report["status"],
        "requested_candidate_count": report["requested_candidate_count"],
        "verified_candidate_count": report["verified_candidate_count"],
        "failed_candidate_count": report["failed_candidate_count"],
        "training_authorized_count": report["training_authorized_count"],
        "dataset_created": report["dataset_created"],
        "model_weights_changed": report["model_weights_changed"],
    }, ensure_ascii=False, indent=2))
    return 2 if report["failed_candidate_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
