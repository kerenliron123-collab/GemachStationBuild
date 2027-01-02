#!/usr/bin/env python3
"""Locate the three opening Mishnayot by OCRing the actual Commons PDM PDF pages.

Tesseract is used only to identify page candidates. No OCR output is approved
as source text. Candidate page images must be visually checked before any
transcription, SHA-256 of text, split audit, or permissions.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

import fitz
import requests
from PIL import Image

FILE_NAME = "Mishnah_Tohorot_Rambam_Derenbourg_Berlin_1887-1892.pdf"
PDF_URL = (
    "https://upload.wikimedia.org/wikipedia/commons/9/9f/" + FILE_NAME
)
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
EXPECTED_PAGES = 727
OCR_DPI = 150
OCR_LANGUAGE = "heb"
CANDIDATES_PER_TARGET = 8

TARGETS = {
    "kelim_1_1": {
        "label": "Kelim 1:1",
        "heading": "מסכת כלים",
        "opening": "אבות הטמאות",
        "context": "פרק ראשון",
    },
    "oholot_1_1": {
        "label": "Oholot 1:1",
        "heading": "מסכת אהלות",
        "opening": "שנים טמאים במת",
        "context": "פרק ראשון",
    },
    "parah_1_1": {
        "label": "Parah 1:1",
        "heading": "מסכת פרה",
        "opening": "רבי אליעזר אומר עגלה בת שנתה",
        "context": "פרק ראשון",
    },
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_hebrew(value: str) -> str:
    value = unicodedata.normalize("NFKC", value)
    final_map = str.maketrans({
        "ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ",
    })
    value = value.translate(final_map)
    return "".join(
        ch for ch in value
        if ch.isalnum() and not unicodedata.category(ch).startswith("M")
    )


def commons_metadata(session: requests.Session) -> dict:
    params = {
        "action": "query",
        "format": "json",
        "prop": "imageinfo",
        "iiprop": "url|extmetadata",
        "titles": "File:" + FILE_NAME,
    }
    response = session.get(COMMONS_API, params=params, timeout=60)
    response.raise_for_status()
    pages = response.json().get("query", {}).get("pages", {})
    page = next(iter(pages.values()), {})
    info = (page.get("imageinfo") or [{}])[0]
    ext = info.get("extmetadata", {})
    license_url = (ext.get("LicenseUrl") or {}).get("value")
    usage_terms = (ext.get("UsageTerms") or {}).get("value")
    return {
        "status": "retrieved",
        "title": page.get("title"),
        "canonical_url": info.get("descriptionurl"),
        "file_url": info.get("url"),
        "license_short_name": (ext.get("LicenseShortName") or {}).get("value"),
        "license_url": license_url,
        "usage_terms": usage_terms,
        "pdm_1_0_url_confirmed_by_api": (
            "publicdomain/mark/1.0" in (license_url or "").lower()
        ),
    }


def download_pdf(session: requests.Session, destination: Path) -> None:
    response = session.get(PDF_URL, stream=True, timeout=(30, 240))
    response.raise_for_status()
    with destination.open("wb") as output:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if chunk:
                output.write(chunk)
    if destination.stat().st_size < 1_000_000:
        raise RuntimeError("Downloaded PDF is unexpectedly small.")


def tesseract_version() -> str:
    result = subprocess.run(
        ["tesseract", "--version"],
        check=True, capture_output=True, text=True, timeout=30,
    )
    return result.stdout.splitlines()[0] if result.stdout else "unknown"


def ocr_page(page: fitz.Page) -> str:
    pix = page.get_pixmap(dpi=OCR_DPI, colorspace=fitz.csGRAY, alpha=False)
    image_bytes = pix.tobytes("png")
    result = subprocess.run(
        [
            "tesseract", "stdin", "stdout",
            "-l", OCR_LANGUAGE,
            "--psm", "3",
            "--dpi", str(OCR_DPI),
        ],
        input=image_bytes,
        capture_output=True,
        timeout=45,
        check=False,
    )
    if result.returncode != 0:
        error = result.stderr.decode("utf-8", errors="replace")[-1000:]
        raise RuntimeError(f"Tesseract failed on page {page.number + 1}: {error}")
    return result.stdout.decode("utf-8", errors="replace")


def score_text(ocr_text: str, target: dict) -> dict:
    from rapidfuzz import fuzz

    normalized_text = normalize_hebrew(ocr_text)
    heading = normalize_hebrew(target["heading"])
    opening = normalize_hebrew(target["opening"])
    context = normalize_hebrew(target["context"])

    heading_score = float(fuzz.partial_ratio(heading, normalized_text))
    opening_score = float(fuzz.partial_ratio(opening, normalized_text))
    context_score = float(fuzz.partial_ratio(context, normalized_text))
    combined = (
        0.4 * heading_score
        + 0.5 * opening_score
        + 0.1 * context_score
    )
    return {
        "heading_score": heading_score,
        "opening_score": opening_score,
        "context_score": context_score,
        "combined_score": combined,
        "heading_exact": heading in normalized_text,
        "opening_exact": opening in normalized_text,
        "normalized_preview": normalized_text[:1600],
    }


def render_page(page: fitz.Page, output: Path) -> None:
    pix = page.get_pixmap(dpi=OCR_DPI, alpha=False)
    image = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    image.save(output, format="JPEG", quality=95, optimize=True)


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="scan_artifacts")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    session = requests.Session()
    session.headers.update({
        "User-Agent": "TorahEditor-Track2-SourcePageAudit/2.0 (public scan page review)"
    })

    manifest = {
        "source": {
            "file_name": FILE_NAME,
            "commons_page": "https://commons.wikimedia.org/wiki/File:" + FILE_NAME,
            "pdf_url": PDF_URL,
            "expected_pdf_pages": EXPECTED_PAGES,
        },
        "commons_metadata": {},
        "pdf": {},
        "ocr": {
            "engine": "Tesseract",
            "language": OCR_LANGUAGE,
            "dpi": OCR_DPI,
            "purpose": "page location only; not approved source transcription",
        },
        "targets": {},
        "scope": {
            "read_only_public_scan_retrieval": True,
            "project_datasets_accessed": False,
            "blind_material_accessed": False,
            "model_weights_accessed": False,
            "inference_or_training_performed": False,
        },
    }

    manifest["commons_metadata"] = commons_metadata(session)
    manifest["ocr"]["version"] = tesseract_version()

    with tempfile.TemporaryDirectory(prefix="track2-commons-pdf-") as temp_dir:
        pdf_path = Path(temp_dir) / FILE_NAME
        download_pdf(session, pdf_path)
        manifest["pdf"] = {
            "sha256": sha256_file(pdf_path),
            "bytes": pdf_path.stat().st_size,
        }

        document = fitz.open(pdf_path)
        manifest["pdf"]["page_count"] = document.page_count
        if document.page_count != EXPECTED_PAGES:
            raise RuntimeError(
                f"Expected {EXPECTED_PAGES} pages, got {document.page_count}; "
                "PDF version mismatch."
            )
        manifest["pdf"]["version_check"] = "passed"

        scores_by_target = {key: [] for key in TARGETS}
        for page_index in range(document.page_count):
            page = document.load_page(page_index)
            recognized = ocr_page(page)
            if not recognized.strip():
                continue

            for key, target in TARGETS.items():
                score = score_text(recognized, target)
                scores_by_target[key].append({
                    "pdf_page_1based": page_index + 1,
                    "pdf_page_index_0based": page_index,
                    "score": score,
                })

        found_targets = 0
        for key, target in TARGETS.items():
            ranked = sorted(
                scores_by_target[key],
                key=lambda item: (
                    -item["score"]["combined_score"],
                    item["pdf_page_1based"],
                ),
            )[:CANDIDATES_PER_TARGET]

            page_records = []
            for candidate in ranked:
                page_number = candidate["pdf_page_1based"]
                image_path = output_dir / (
                    f"{key}_pdf_page_{page_number:04d}.jpg"
                )
                render_page(document.load_page(page_number - 1), image_path)
                page_records.append({
                    **candidate,
                    "image_file": image_path.name,
                    "image_bytes": image_path.stat().st_size,
                    "image_sha256": sha256_file(image_path),
                    "visual_verification": "not_yet_performed",
                })

            if page_records:
                found_targets += 1
            manifest["targets"][key] = {
                "label": target["label"],
                "search_heading": target["heading"],
                "search_opening": target["opening"],
                "candidate_count": len(page_records),
                "candidates": page_records,
                "status": (
                    "candidate_images_exported"
                    if page_records
                    else "no_ocr_text_on_pages"
                ),
            }

        document.close()

    manifest["summary"] = {
        "targets_with_candidate_images": found_targets,
        "targets_total": len(TARGETS),
        "all_targets_have_candidates": found_targets == len(TARGETS),
        "important": (
            "Images are actual pages from the Commons PDF. Tesseract only ranks "
            "candidate pages; each candidate must be visually verified before "
            "transcription, text SHA-256, split audit, or permissions."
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
        pages = [
            item["pdf_page_1based"] for item in record["candidates"]
        ]
        print(f"{key}: candidate PDF pages={pages or 'none'}")
    print(f"Manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"RETRIEVAL_ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise
