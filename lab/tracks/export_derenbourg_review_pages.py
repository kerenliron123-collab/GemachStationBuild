#!/usr/bin/env python3
"""Export a small, predetermined set of pages from the public-domain-mark scan.

This is a page-image export only. It does not OCR, transcribe, access project
splits, read evaluation artifacts, or touch model/runtime data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from pathlib import Path

import fitz
import requests
from PIL import Image

FILE_NAME = "Mishnah_Tohorot_Rambam_Derenbourg_Berlin_1887-1892.pdf"
PDF_URL = (
    "https://archive.org/download/Mishnah_Tohorot_Rambam_Derenbourg_Berlin_1887-1892/"
    + FILE_NAME
)
COMMONS_URL = "https://commons.wikimedia.org/wiki/File:" + FILE_NAME
EXPECTED_PAGES = 727
EXPECTED_PDF_SHA256 = (
    "b7b46cd3b06023d1dcd5043a8ef0dcf2b2f10968885cb12e87bef4065da8ff59"
)
# These ranges are navigation candidates only. Images must be visually checked.
PAGE_NUMBERS = list(range(235, 241)) + list(range(409, 420))
DPI = 120


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download_pdf(destination: Path) -> None:
    headers = {
        "User-Agent": "TorahEditor-Track2-Targeted-Page-Review/1.0"
    }
    last_error = None
    for attempt in range(3):
        try:
            with requests.get(
                PDF_URL, headers=headers, stream=True, timeout=(30, 240)
            ) as response:
                response.raise_for_status()
                with destination.open("wb") as output:
                    for chunk in response.iter_content(1024 * 1024):
                        if chunk:
                            output.write(chunk)
            last_error = None
            break
        except requests.RequestException as exc:
            last_error = exc
            if attempt < 2:
                import time
                time.sleep(5 * (2 ** attempt))
    if last_error is not None:
        raise RuntimeError(f"Archive.org PDF download failed after retries: {last_error}")
    if destination.stat().st_size < 1_000_000:
        raise RuntimeError("Downloaded PDF is unexpectedly small.")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="targeted_scan_artifacts")
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    manifest = {
        "source": {
            "file_name": FILE_NAME,
            "commons_url": COMMONS_URL,
            "pdf_url": PDF_URL,
            "expected_page_count": EXPECTED_PAGES,
            "expected_pdf_sha256": EXPECTED_PDF_SHA256,
        },
        "scope": {
            "public_scan_read_only": True,
            "page_numbers_are_pdf_1_based": True,
            "ocr_performed": False,
            "transcription_performed": False,
            "project_datasets_accessed": False,
            "blind_or_answer_key_accessed": False,
            "evaluation_artifacts_accessed": False,
            "model_weights_accessed": False,
            "inference_or_training_performed": False,
        },
        "render": {"dpi": DPI, "format": "JPEG"},
        "pages": [],
    }

    with tempfile.TemporaryDirectory(prefix="track2-targeted-pages-") as tmp:
        pdf_path = Path(tmp) / FILE_NAME
        download_pdf(pdf_path)
        actual_sha = sha256_file(pdf_path)
        if actual_sha != EXPECTED_PDF_SHA256:
            raise RuntimeError(
                "PDF SHA-256 mismatch; refusing to export from a changed source: "
                + actual_sha
            )

        document = fitz.open(pdf_path)
        if document.page_count != EXPECTED_PAGES:
            raise RuntimeError(
                f"Expected {EXPECTED_PAGES} pages, got {document.page_count}"
            )

        for page_number in PAGE_NUMBERS:
            if page_number < 1 or page_number > document.page_count:
                raise RuntimeError(f"Page out of range: {page_number}")
            page = document.load_page(page_number - 1)
            pix = page.get_pixmap(
                dpi=DPI, colorspace=fitz.csGRAY, alpha=False
            )
            image = Image.frombytes("L", (pix.width, pix.height), pix.samples)
            image_path = output_dir / f"derenbourg_pdf_page_{page_number:04d}.jpg"
            image.save(image_path, format="JPEG", quality=93, optimize=True)
            manifest["pages"].append({
                "pdf_page_1based": page_number,
                "pdf_page_index_0based": page_number - 1,
                "image_file": image_path.name,
                "image_bytes": image_path.stat().st_size,
                "image_sha256": sha256_file(image_path),
                "visual_verification": "not_yet_performed",
            })
        document.close()

    manifest["status"] = (
        "candidate_images_exported_not_source_verified"
    )
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"Exported {len(manifest['pages'])} images from unchanged "
        f"{EXPECTED_PAGES}-page PDF. No OCR or transcription performed."
    )
    print(f"Manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    main()
