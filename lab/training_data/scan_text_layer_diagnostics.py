#!/usr/bin/env python3
"""Inspect PDF embedded text layers without OCR or source-text modification."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any
from pypdf import PdfReader


def hebrew_character_count(text: str) -> int:
    return sum(1 for char in text if "\u0590" <= char <= "\u05ff")


def classify_text_layer(page_texts: list[str]) -> dict[str, Any]:
    nonempty = [text for text in page_texts if text.strip()]
    total_chars = sum(len(text) for text in page_texts)
    hebrew_chars = sum(hebrew_character_count(text) for text in page_texts)
    if not nonempty:
        status = "image_only_no_embedded_text"
    elif hebrew_chars == 0:
        status = "embedded_text_has_no_hebrew_characters"
    else:
        status = "embedded_hebrew_text_present_pending_source_comparison"
    return {
        "nonempty_text_pages": len(nonempty),
        "embedded_text_characters": total_chars,
        "hebrew_characters": hebrew_chars,
        "hebrew_character_ratio": round(hebrew_chars / total_chars, 6) if total_chars else 0.0,
        "text_layer_status": status,
        "usable_as_training_text": False,
        "ocr_performed": False,
    }


def inspect_pdf(candidate: dict[str, Any]) -> dict[str, Any]:
    path = Path(candidate["path"])
    if not path.is_file():
        raise FileNotFoundError(path)
    raw = path.read_bytes()
    if not raw.startswith(b"%PDF-"):
        raise ValueError(f"Not a PDF: {path}")
    reader = PdfReader(str(path), strict=True)
    page_texts: list[str] = []
    page_lengths: list[dict[str, Any]] = []
    extraction_errors = 0
    for page_number, page in enumerate(reader.pages, 1):
        try:
            text = page.extract_text() or ""
        except Exception as exc:
            text = ""
            extraction_error = f"{type(exc).__name__}: {exc}"
            extraction_errors += 1
        else:
            extraction_error = ""
        page_texts.append(text)
        item: dict[str, Any] = {"page": page_number, "characters": len(text.strip())}
        if extraction_error:
            item["extraction_error"] = extraction_error
        page_lengths.append(item)
    layer = classify_text_layer(page_texts)
    metadata = reader.metadata or {}
    return {
        "candidate_id": candidate["candidate_id"],
        "title": candidate["title"],
        "domain": candidate["domain"],
        "file_name": path.name,
        "file_bytes": len(raw),
        "file_sha256": hashlib.sha256(raw).hexdigest(),
        "pdf_page_count": len(reader.pages),
        "pdf_metadata_title": str(metadata.get("/Title", "")),
        "pdf_metadata_author": str(metadata.get("/Author", "")),
        "pdf_metadata_creator": str(metadata.get("/Creator", "")),
        "extraction_error_pages": extraction_errors,
        **layer,
        "sample_page_text_lengths_first_20": page_lengths[:20],
        "manual_visual_review": candidate.get("manual_visual_review", ""),
        "transcription_created": False,
        "dataset_imported": False,
        "training_authorized": False,
        "model_weights_changed": False,
    }


def build_report(candidates: list[dict[str, Any]]) -> dict[str, Any]:
    if not candidates:
        raise ValueError("No PDF candidates provided")
    results = [inspect_pdf(candidate) for candidate in candidates]
    return {
        "status": "scan_pdf_text_layer_diagnostics_completed",
        "candidate_count": len(results),
        "page_count_total": sum(item["pdf_page_count"] for item in results),
        "embedded_hebrew_candidates": sum(item["hebrew_characters"] > 0 for item in results),
        "image_only_candidates": sum(item["text_layer_status"] == "image_only_no_embedded_text" for item in results),
        "non_hebrew_or_garbled_embedded_text_candidates": sum(
            item["text_layer_status"] == "embedded_text_has_no_hebrew_characters" for item in results
        ),
        "ocr_performed": False,
        "transcription_created": False,
        "dataset_created": False,
        "training_authorized_count": 0,
        "model_weights_changed": False,
        "results": results,
        "note": (
            "Embedded PDF text extraction only. No OCR was performed. An embedded text layer "
            "is not accepted as a source transcription without Hebrew-character and source-image "
            "checks; even a Hebrew layer remains pending exact folio/reference and edition review."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    candidates = json.loads(args.input.read_text(encoding="utf-8"))
    report = build_report(candidates)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        key: report[key] for key in (
            "status", "candidate_count", "page_count_total", "embedded_hebrew_candidates",
            "image_only_candidates", "non_hebrew_or_garbled_embedded_text_candidates",
            "ocr_performed", "training_authorized_count", "dataset_created", "model_weights_changed"
        )
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
