#!/usr/bin/env python3
"""Fetch the Commons PDM scan and export candidate page images for Track 2 source review.

This utility does NOT read project datasets, model weights, inference artifacts, or blind keys.
It downloads only the public-domain-marked Derenbourg PDF, searches its embedded page text
for the three specified opening mishnayot, and exports matching source pages plus hashes.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
import unicodedata
from pathlib import Path

import fitz  # PyMuPDF
import requests
from PIL import Image

FILE_NAME = "Mishnah_Tohorot_Rambam_Derenbourg_Berlin_1887-1892.pdf"
PDF_URL = (
    "https://upload.wikimedia.org/wikipedia/commons/9/9f/"
    + FILE_NAME
)
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
EXPECTED_PAGES = 727
RENDER_SCALE = 2.0

TARGETS = {
    "kelim_1_1": {
        "label": "Kelim 1:1",
        "terms": ["מסכת כלים", "פרק ראשון", "אבות הטמאות"],
    },
    "oholot_1_1": {
        "label": "Oholot 1:1",
        "terms": ["מסכת אהלות", "פרק ראשון", "שנים טמאים במת"],
    },
    "parah_1_1": {
        "label": "Parah 1:1",
        "terms": ["מסכת פרה", "פרק ראשון", "רבי אליעזר אומר עגלה בת שנתה"],
    },
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_hebrew(value: str) -> str:
    """Ignore whitespace, punctuation, niqqud, and cantillation for page lookup only."""
    value = unicodedata.normalize("NFKC", value)
    chars = []
    for ch in value:
        if unicodedata.category(ch).startswith("M"):
            continue
        if ch.isalnum():
            chars.append(ch)
    return "".join(chars)


def fetch_commons_metadata(session: requests.Session) -> dict:
    params = {
        "action": "query",
        "format": "json",
        "prop": "imageinfo",
        "iiprop": "url|extmetadata",
        "titles": "File:" + FILE_NAME,
    }
    response = session.get(COMMONS_API, params=params, timeout=60)
    response.raise_for_status()
    payload = response.json()
    pages = payload.get("query", {}).get("pages", {})
    if not pages:
        return {"status": "unavailable"}
    page = next(iter(pages.values()))
    info = (page.get("imageinfo") or [{}])[0]
    ext = info.get("extmetadata", {})
    result = {
        "status": "retrieved",
        "title": page.get("title"),
        "canonical_url": info.get("descriptionurl"),
        "file_url": info.get("url"),
        "license_short_name": (ext.get("LicenseShortName") or {}).get("value"),
        "license_url": (ext.get("LicenseUrl") or {}).get("value"),
        "usage_terms": (ext.get("UsageTerms") or {}).get("value"),
    }
    result["pdm_1_0_confirmed_by_api"] = (
        "publicdomain/mark/1.0" in (result.get("license_url") or "").lower()
    )
    return result


def download_pdf(session: requests.Session, destination: Path) -> None:
    response = session.get(PDF_URL, stream=True, timeout=(30, 180))
    response.raise_for_status()
    with destination.open("wb") as output:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if chunk:
                output.write(chunk)
    if destination.stat().st_size < 1_000_000:
        raise RuntimeError("Downloaded file is unexpectedly small; refusing to process.")


def render_page(page: fitz.Page, output: Path) -> None:
    pix = page.get_pixmap(matrix=fitz.Matrix(RENDER_SCALE, RENDER_SCALE), alpha=False)
    image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    image.save(output, format="JPEG", quality=94, optimize=True)


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="scan_artifacts")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    session = requests.Session()
    session.headers.update({
        "User-Agent": "TorahEditor-Track2-SourcePageAudit/1.0 (public scan retrieval)"
    })

    manifest = {
        "source": {
            "file_name": FILE_NAME,
            "commons_page": "https://commons.wikimedia.org/wiki/File:" + FILE_NAME,
            "internet_archive_item": (
                "https://archive.org/details/"
                "Mishnah_Tohorot_Rambam_Derenbourg_Berlin_1887-1892"
            ),
            "pdf_url": PDF_URL,
            "expected_pdf_pages": EXPECTED_PAGES,
        },
        "commons_metadata": {},
        "pdf": {},
        "targets": {},
        "scope": {
            "read_only_public_scan_retrieval": True,
            "project_datasets_accessed": False,
            "blind_material_accessed": False,
            "model_weights_accessed": False,
            "inference_or_training_performed": False,
        },
    }

    manifest["commons_metadata"] = fetch_commons_metadata(session)

    with tempfile.TemporaryDirectory(prefix="track2-derenbourg-") as temp_dir:
        pdf_path = Path(temp_dir) / FILE_NAME
        download_pdf(session, pdf_path)
        manifest["pdf"] = {
            "sha256": sha256_file(pdf_path),
            "bytes": pdf_path.stat().st_size,
        }

        document = fitz.open(pdf_path)
        manifest["pdf"]["page_count"] = document.page_count

        if document.page_count != EXPECTED_PAGES:
            manifest["pdf"]["version_check"] = "page_count_mismatch"
            raise RuntimeError(
                f"Expected {EXPECTED_PAGES} PDF pages, got {document.page_count}; "
                "no page images exported."
            )
        manifest["pdf"]["version_check"] = "passed"

        normalized_terms = {
            key: [normalize_hebrew(term) for term in target["terms"]]
            for key, target in TARGETS.items()
        }
        matches_by_target: dict[str, list[int]] = {
            key: [] for key in TARGETS
        }

        for page_index in range(document.page_count):
            page_text = document.load_page(page_index).get_text("text")
            normalized_page = normalize_hebrew(page_text)
            for key, terms in normalized_terms.items():
                if all(term in normalized_page for term in terms):
                    matches_by_target[key].append(page_index)

        for key, target in TARGETS.items():
            page_records = []
            for page_index in matches_by_target[key]:
                page_number = page_index + 1
                image_path = output_dir / f"{key}_pdf_page_{page_number:04d}.jpg"
                render_page(document.load_page(page_index), image_path)
                page_records.append({
                    "pdf_page_1based": page_number,
                    "pdf_page_index_0based": page_index,
                    "image_file": image_path.name,
                    "image_sha256": sha256_file(image_path),
                    "visual_verification": "not_yet_performed",
                    "text_match_used_only_for_page_location": True,
                })

            manifest["targets"][key] = {
                "label": target["label"],
                "required_terms": target["terms"],
                "candidate_count": len(page_records),
                "candidates": page_records,
                "status": (
                    "candidate_pages_exported"
                    if page_records
                    else "no_candidate_found_by_embedded_text"
                ),
            }

        document.close()

    found_targets = sum(
        1 for record in manifest["targets"].values()
        if record["candidate_count"] > 0
    )
    manifest["summary"] = {
        "targets_found": found_targets,
        "targets_total": len(TARGETS),
        "all_targets_have_candidates": found_targets == len(TARGETS),
        "important": (
            "Exported images are candidate pages only. They still require human visual "
            "verification before transcription, text SHA-256, split audit, or permissions."
        ),
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(
        f"PDF pages={manifest['pdf']['page_count']}; "
        f"candidate targets={found_targets}/{len(TARGETS)}"
    )
    for key, record in manifest["targets"].items():
        pages = [p["pdf_page_1based"] for p in record["candidates"]]
        print(f"{key}: candidate PDF pages={pages or 'none'}")
    print(f"Manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"RETRIEVAL_ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
