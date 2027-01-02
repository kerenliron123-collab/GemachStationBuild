#!/usr/bin/env python3
"""Map Internet Archive per-page DjVu OCR to the Commons PDM PDF and export images.

OCR is used only to LOCATE candidate page images. It is never used as an approved
transcription or source text. No project datasets, blind material, model weights,
or inference artifacts are accessed.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import tempfile
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

import fitz
import requests
from rapidfuzz import fuzz
from PIL import Image

FILE_NAME = "Mishnah_Tohorot_Rambam_Derenbourg_Berlin_1887-1892.pdf"
IDENTIFIER = "Mishnah_Tohorot_Rambam_Derenbourg_Berlin_1887-1892"
PDF_URL = (
    "https://upload.wikimedia.org/wikipedia/commons/9/9f/" + FILE_NAME
)
DJVU_XML_URL = (
    "https://archive.org/download/" + IDENTIFIER + "/" + IDENTIFIER + "_djvu.xml"
)
DJVU_TEXT_URL = (
    "https://archive.org/stream/" + IDENTIFIER + "/" + IDENTIFIER + "_djvu.txt"
)
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
EXPECTED_PAGES = 727
RENDER_SCALE = 2.2
FUZZY_THRESHOLD = 78.0

TARGETS = {
    "kelim_1_1": {
        "label": "Kelim 1:1",
        "terms": ["מסכת כלים", "פרק ראשון", "אבות הטמאות"],
        "strong_terms": ["מסכת כלים פרק ראשון", "אבות הטמאות"],
        "ocr_line_range": [3561, 3569],

    },
    "oholot_1_1": {
        "label": "Oholot 1:1",
        "terms": ["מסכת אהלות", "פרק ראשון", "שנים טמאים במת"],
        "strong_terms": ["אהלות פרק א הלכה א", "שנים טמאים במת אחד טמא"],
        "ocr_line_range": [24015, 24024],

    },
    "parah_1_1": {
        "label": "Parah 1:1",
        "terms": [
            "מסכת פרה",
            "פרק ראשון",
            "רבי אליעזר אומר",
            "עגלה בת שנתה",
        ],
        "strong_terms": ["פרה פרק א הלכה א", "רבי אליעזר אומר עגלה בת שנתה"],
        "ocr_line_range": [41552, 41570],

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
        "api_reports_public_domain": (
            "public domain" in (usage_terms or "").lower()
        ),
        "pdm_1_0_url_confirmed_by_api": (
            "publicdomain/mark/1.0" in (license_url or "").lower()
        ),
        "note": (
            "Commons file page separately displays PDM 1.0; API metadata may "
            "expose only the broader Public domain usage term."
        ),
    }


def download(session: requests.Session, url: str, destination: Path,
             minimum_bytes: int = 100_000) -> None:
    response = session.get(url, stream=True, timeout=(30, 240))
    response.raise_for_status()
    with destination.open("wb") as output:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if chunk:
                output.write(chunk)
    if destination.stat().st_size < minimum_bytes:
        raise RuntimeError(
            f"Downloaded file unexpectedly small ({destination.stat().st_size} bytes): {url}"
        )


def extract_page_ocr(xml_path: Path) -> list[dict]:
    """Parse each DjVuXML OBJECT, which represents one physical scan page."""
    pages: list[dict] = []
    next_line_number = 1
    for _event, element in ET.iterparse(xml_path, events=("end",)):
        if element.tag.split("}")[-1].upper() != "OBJECT":
            continue
        page_value = None
        for param in element.iter():
            if (
                param.tag.split("}")[-1].upper() == "PARAM"
                and (param.attrib.get("name") or "").upper() == "PAGE"
            ):
                page_value = param.attrib.get("value")
                break
        text = " ".join(
            part.strip() for part in element.itertext() if part and part.strip()
        )
        line_count = sum(
            1 for node in element.iter()
            if node.tag.split("}")[-1].upper() == "LINE"
        )
        line_start = next_line_number
        line_end = line_start + max(line_count, 1) - 1
        next_line_number = line_end + 1
        match = re.search(r"_(\d+)\.djvu$", page_value or "", flags=re.I)
        page_token_number = int(match.group(1)) if match else None
        pages.append({
            "xml_object_ordinal_1based": len(pages) + 1,
            "page_token": page_value,
            "page_token_number": page_token_number,
            "ocr_line_start_approx": line_start,
            "ocr_line_end_approx": line_end,
            "ocr_line_count": line_count,
            "text": text,
            "normalized_text": normalize_hebrew(text),
        })
        element.clear()
    return pages


def map_text_line_ranges(text_path: Path, expected_pages: int) -> dict:
    """Map original DjVu TXT line numbers using IA's multi-LF page separators."""
    raw = text_path.read_text(encoding="utf-8", errors="replace")
    # IA's human-readable _djvu.txt derivative commonly separates scanned
    # pages with four or more consecutive LF characters (not form-feed chars).
    separator = re.compile(r"(?:\r?\n[ \t]*){4,}")
    matches = list(separator.finditer(raw))
    spans = []
    start_char = 0
    for match in matches:
        end_char = match.start()
        start_line = raw.count("\n", 0, start_char) + 1
        end_line = raw.count("\n", 0, end_char) + 1
        spans.append({
            "page_ordinal_1based": len(spans) + 1,
            "line_start": start_line,
            "line_end": max(start_line, end_line),
            "text_chars": end_char - start_char,
        })
        start_char = match.end()

    start_line = raw.count("\n", 0, start_char) + 1
    end_line = raw.count("\n", 0, len(raw)) + 1
    spans.append({
        "page_ordinal_1based": len(spans) + 1,
        "line_start": start_line,
        "line_end": max(start_line, end_line),
        "text_chars": len(raw) - start_char,
    })

    # Drop a final empty segment if the file ends with a page separator.
    if len(spans) == expected_pages + 1 and spans[-1]["text_chars"] == 0:
        spans.pop()

    run_lengths = [
        len(match.group(0).replace("\r", "").replace("\n", ""))
        for match in matches
    ]
    return {
        "sha256": sha256_file(text_path),
        "bytes": text_path.stat().st_size,
        "form_feed_count": raw.count("\f"),
        "long_newline_separator_count": len(matches),
        "page_segment_count": len(spans),
        "page_count_matches_pdf": len(spans) == expected_pages,
        "separator_sample_lengths": run_lengths[:20],
        "page_spans": spans,
    }


def find_text_line_anchor(page_spans: list[dict], line_start: int, line_end: int) -> dict:
    midpoint = (line_start + line_end) / 2.0
    chosen = min(
        page_spans,
        key=lambda page: (
            0 if page["line_start"] <= midpoint <= page["line_end"]
            else min(
                abs(midpoint - page["line_start"]),
                abs(midpoint - page["line_end"]),
            )
        )
    )
    return {
        **chosen,
        "target_line_range": [line_start, line_end],
        "range_overlaps_target": (
            chosen["line_start"] <= midpoint <= chosen["line_end"]
        ),
    }


def score_pages(ocr_pages: list[dict], txt_lines: list[str]) -> dict[str, list[dict]]:
    """Match historical OCR line excerpts to page-level DjVuXML text."""
    results = {}
    for key, target in TARGETS.items():
        start_line, end_line = target["ocr_line_range"]
        excerpt_lines = txt_lines[start_line - 1:end_line]
        excerpt = "\n".join(excerpt_lines)
        excerpt_norm = normalize_hebrew(excerpt)
        if len(excerpt_norm) < 12:
            raise RuntimeError(
                f"Historical OCR line range {start_line}-{end_line} is empty/too short for {key}"
            )

        scored = []
        for record in ocr_pages:
            page_norm = record["normalized_text"]
            exact = excerpt_norm in page_norm
            score = 100.0 if exact else float(fuzz.partial_ratio(excerpt_norm, page_norm))
            if score >= 55.0:
                scored.append({
                    "xml_object_ordinal_1based": record["xml_object_ordinal_1based"],
                    "page_token": record["page_token"],
                    "page_token_number": record["page_token_number"],
                    "historical_ocr_line_range": [start_line, end_line],
                    "ocr_line_excerpt_sha256": hashlib.sha256(excerpt.encode("utf-8")).hexdigest(),
                    "excerpt_page_match_score": score,
                    "excerpt_exact_match": exact,
                    "excerpt_line_count": len(excerpt_lines),
                })
        scored.sort(
            key=lambda item: (-item["excerpt_page_match_score"], item["xml_object_ordinal_1based"])
        )
        results[key] = scored[:6]
    return results


def render_page(page: fitz.Page, output: Path) -> None:
    pix = page.get_pixmap(matrix=fitz.Matrix(RENDER_SCALE, RENDER_SCALE), alpha=False)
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
        "User-Agent": "TorahEditor-Track2-SourcePageAudit/1.2 (public scan page review)"
    })

    manifest = {
        "source": {
            "file_name": FILE_NAME,
            "commons_page": "https://commons.wikimedia.org/wiki/File:" + FILE_NAME,
            "internet_archive_item": "https://archive.org/details/" + IDENTIFIER,
            "pdf_url": PDF_URL,
            "djvu_xml_url": DJVU_XML_URL,
            "expected_pdf_pages": EXPECTED_PAGES,
        },
        "commons_metadata": {},
        "pdf": {},
        "djvu_xml": {},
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

    with tempfile.TemporaryDirectory(prefix="track2-derenbourg-") as temp_dir:
        temp_path = Path(temp_dir)
        pdf_path = temp_path / FILE_NAME
        xml_path = temp_path / (IDENTIFIER + "_djvu.xml")
        txt_path = temp_path / (IDENTIFIER + "_djvu.txt")
        download(session, PDF_URL, pdf_path, minimum_bytes=1_000_000)
        download(session, DJVU_XML_URL, xml_path, minimum_bytes=100_000)
        download(session, DJVU_TEXT_URL, txt_path, minimum_bytes=100_000)

        manifest["pdf"] = {
            "sha256": sha256_file(pdf_path),
            "bytes": pdf_path.stat().st_size,
        }
        manifest["djvu_xml"] = {
            "sha256": sha256_file(xml_path),
            "bytes": xml_path.stat().st_size,
        }
        document = fitz.open(pdf_path)
        manifest["pdf"]["page_count"] = document.page_count
        if document.page_count != EXPECTED_PAGES:
            raise RuntimeError(
                f"Expected {EXPECTED_PAGES} PDF pages, got {document.page_count}"
            )
        manifest["pdf"]["version_check"] = "passed"

        ocr_pages = extract_page_ocr(xml_path)
        manifest["djvu_xml"]["object_count"] = len(ocr_pages)
        manifest["djvu_xml"]["page_count_matches_pdf"] = (
            len(ocr_pages) == document.page_count
        )
        if len(ocr_pages) != document.page_count:
            raise RuntimeError(
                "DjVuXML page-object count does not match PDF page count; "
                "refusing to export potentially mis-mapped pages."
            )

        txt_lines = txt_path.read_text(encoding="utf-8", errors="replace").splitlines()
        max_required_line = max(end for _start, end in (t["ocr_line_range"] for t in TARGETS.values()))
        if len(txt_lines) < max_required_line:
            raise RuntimeError(
                f"Full-text OCR has {len(txt_lines)} lines; requires at least {max_required_line}"
            )
        manifest["djvu_text"] = {
            "sha256": sha256_file(txt_path),
            "bytes": txt_path.stat().st_size,
            "line_count": len(txt_lines),
            "target_ranges": {key: t["ocr_line_range"] for key, t in TARGETS.items()},
        }
        candidates = score_pages(ocr_pages, txt_lines)
        found = 0

        for key, target in TARGETS.items():
            page_records = []
            for candidate in candidates[key]:
                # The ordered DjVuXML OBJECT list and PDF page list were both
                # checked to contain 727 pages; use the OBJECT ordinal for mapping.
                ordinal = candidate["xml_object_ordinal_1based"]
                pdf_page_1based = ordinal
                if not (1 <= pdf_page_1based <= document.page_count):
                    continue

                image_path = output_dir / (
                    f"{key}_pdf_page_{pdf_page_1based:04d}.jpg"
                )
                render_page(document.load_page(pdf_page_1based - 1), image_path)
                page_records.append({
                    **candidate,
                    "pdf_page_1based": pdf_page_1based,
                    "pdf_page_index_0based": pdf_page_1based - 1,
                    "image_file": image_path.name,
                    "image_bytes": image_path.stat().st_size,
                    "image_sha256": sha256_file(image_path),
                    "visual_verification": "not_yet_performed",
                    "text_match_used_only_for_page_location": True,
                })

            if page_records:
                found += 1
            manifest["targets"][key] = {
                "label": target["label"],
                "required_terms": target["terms"],
                "strong_terms_reference_only": target["strong_terms"],
                "historical_ocr_line_range": target["ocr_line_range"],
                "candidate_count": len(page_records),
                "candidates": page_records,
                "status": (
                    "candidate_images_exported"
                    if page_records
                    else "no_candidate_page_exported"
                ),
            }
        document.close()

    manifest["summary"] = {
        "targets_with_candidate_images": found,
        "targets_total": len(TARGETS),
        "all_targets_have_candidates": found == len(TARGETS),
        "important": (
            "DjVu OCR was used only for page location. Candidate images require "
            "visual verification. No OCR text is approved as a source transcription."
        ),
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(
        f"PDF pages={manifest['pdf']['page_count']}; "
        f"DjVuXML objects={manifest['djvu_xml']['object_count']}; "
        f"candidate targets={found}/{len(TARGETS)}"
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
