#!/usr/bin/env python3
"""Validate the geometry-only Rambam page-region map.

This validator checks structure, coordinate bounds, page/image scale and
training/data safety flags. It does not read OCR text or perform ingestion.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

EXPECTED_PASSAGES = {
    "beit_habechirah_4_1": {
        "item_id": "sefermishnehtora038800",
        "leaf": 219,
        "printed_page": "9",
        "page_bbox": [0, 0, 2840, 4248],
        "image_size": [1420, 2124],
        "region_bbox": [900, 1370, 2120, 3360],
        "word_count": 112,
        "line_count": 17,
        "bbox_union": [819, 1378, 2197, 2463],
        "included_line_indices": [75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 102, 103, 104, 105, 106, 107],
        "excluded_line_indices": [95, 99, 101, 108, 109, 110, 111, 112, 114, 115, 116, 117, 118, 119, 120, 121],
    },
    "avadim_1_1": {
        "item_id": "sefermishnehtora048800",
        "leaf": 341,
        "printed_page": "61",
        "page_bbox": [0, 0, 2886, 4165],
        "image_size": [1443, 2083],
        "region_bbox": [860, 1150, 2045, 2190],
        "word_count": 126,
        "line_count": 14,
        "bbox_union": [866, 1155, 2039, 2109],
        "included_line_indices": [38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51],
        "excluded_line_indices": [52],
    },
}


EXPECTED_EDITION = {
    "beit_habechirah_4_1": {"part": "חלק ג׳", "pdf_page_number": 7},
    "avadim_1_1": {"part": "חלק ד׳", "pdf_page_number": 7},
}

FORBIDDEN_TEXT_KEYS = {
    "ocr_text",
    "source_text",
    "transcript",
    "transcription",
    "extracted_text",
    "raw_text",
    "token_text",
}


def fail(message: str) -> None:
    raise ValueError(message)


def walk_for_forbidden_keys(value: Any, path: str = "$") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if str(key).lower() in FORBIDDEN_TEXT_KEYS:
                fail(f"forbidden text-bearing field at {path}.{key}")
            walk_for_forbidden_keys(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            walk_for_forbidden_keys(child, f"{path}[{index}]")


def validate_bbox(bbox: Any, page_bbox: list[int], label: str) -> None:
    if not isinstance(bbox, list) or len(bbox) != 4:
        fail(f"{label}: bbox must contain four integers")
    if not all(isinstance(value, int) for value in bbox):
        fail(f"{label}: bbox values must be integers")
    x0, y0, x1, y1 = bbox
    px0, py0, px1, py1 = page_bbox
    if not (px0 <= x0 < x1 <= px1 and py0 <= y0 < y1 <= py1):
        fail(f"{label}: bbox outside page bounds or invalid order")


def validate_map(data: dict[str, Any]) -> list[str]:
    if data.get("schema_version") != "1.0.0":
        fail("unexpected schema_version")
    if data.get("status") != "candidate_spatial_masks_visually_reviewed":
        fail("unexpected global status")

    walk_for_forbidden_keys(data)

    controls = data.get("global_controls")
    required_false = [
        "ocr_text_exported",
        "source_text_exported",
        "source_text_hash_created",
        "dataset_imported",
        "training_authorized",
        "blind_data_accessed",
        "model_weights_changed",
        "main_branch_changed",
        "production_changed",
        "merged",
    ]
    if not isinstance(controls, dict):
        fail("missing global_controls")
    for key in required_false:
        if controls.get(key) is not False:
            fail(f"global control must remain false: {key}")

    transform = data.get("coordinate_convention", {}).get("image_transform", {})
    if transform.get("x_scale") != 0.5 or transform.get("y_scale") != 0.5:
        fail("unexpected hOCR-to-image coordinate scale")

    sources = data.get("sources")
    if not isinstance(sources, list) or len(sources) != 2:
        fail("exactly two source records are required")
    by_key = {source.get("passage_key"): source for source in sources}
    if set(by_key) != set(EXPECTED_PASSAGES):
        fail("passage keys do not match the two approved visual locators")

    summaries = []
    for passage_key, expected in EXPECTED_PASSAGES.items():
        source = by_key[passage_key]
        if source.get("item_id") != expected["item_id"]:
            fail(f"{passage_key}: incorrect IA item_id")
        if source.get("ia_leaf_num") != expected["leaf"]:
            fail(f"{passage_key}: incorrect IA leaf number")
        if source.get("printed_page") != expected["printed_page"]:
            fail(f"{passage_key}: incorrect printed page")

        edition = source.get("edition_evidence")
        expected_edition = EXPECTED_EDITION[passage_key]
        if not isinstance(edition, dict):
            fail(f"{passage_key}: missing structured edition_evidence")
        required_edition_fields = {
            "status": "edition_and_title_page_visually_confirmed",
            "pdf_page_number": expected_edition["pdf_page_number"],
            "title_page_visual_reviewed": True,
            "part": expected_edition["part"],
            "title": "משנה תורה — היד החזקה",
            "place": "Vilna",
            "publisher_printer": "Rozenkrantz & Shriftzetser",
            "publication_year": 1900,
            "source_edition_oclc": "77310533",
            "rights_status": "scan_level_pdm_only_pending_text_layer_review",
        }
        for field, expected_value in required_edition_fields.items():
            if edition.get(field) != expected_value:
                fail(f"{passage_key}: incorrect or missing edition field {field}")
        for field in ("title_page_file_page_url", "title_page_image_url"):
            if not isinstance(edition.get(field), str) or not edition[field].startswith("https://"):
                fail(f"{passage_key}: missing HTTPS title-page evidence URL")

        boundary = source.get("halakhah_boundary_review")
        expected_next_line = 108 if passage_key == "beit_habechirah_4_1" else 52
        if not isinstance(boundary, dict):
            fail(f"{passage_key}: missing halakhah boundary review")
        required_boundary = {
            "target_halakhah": 1,
            "visually_reviewed": True,
            "cross_checked_against_chapter_text": True,
            "next_halakhah_begins_at_hocr_line_index": expected_next_line,
            "next_halakhah_lines_excluded": True,
        }
        for field, expected_value in required_boundary.items():
            if boundary.get(field) != expected_value:
                fail(f"{passage_key}: incorrect boundary field {field}")
        if not isinstance(boundary.get("comparison_reference_url"), str) or not boundary["comparison_reference_url"].startswith("https://"):
            fail(f"{passage_key}: missing HTTPS boundary comparison reference")

        image = source.get("review_image", {})
        image_size = [image.get("width_px"), image.get("height_px")]
        if image_size != expected["image_size"]:
            fail(f"{passage_key}: incorrect review image dimensions")
        if not isinstance(image.get("sha256"), str) or len(image["sha256"]) != 64:
            fail(f"{passage_key}: missing review image SHA-256")

        hocr = source.get("hocr", {})
        page_bbox = hocr.get("page_bbox")
        if page_bbox != expected["page_bbox"]:
            fail(f"{passage_key}: unexpected hOCR page bbox")
        if abs(page_bbox[2] * 0.5 - image_size[0]) > 1:
            fail(f"{passage_key}: horizontal scale mismatch")
        if abs(page_bbox[3] * 0.5 - image_size[1]) > 1:
            fail(f"{passage_key}: vertical scale mismatch")
        for digest_key in ("file_sha256", "page_fragment_sha256", "page_index_sha256"):
            digest = hocr.get(digest_key)
            if not isinstance(digest, str) or len(digest) != 64:
                fail(f"{passage_key}: missing {digest_key}")

        mask = source.get("main_text_mask", {})
        validate_bbox(mask.get("bbox_hocr"), page_bbox, f"{passage_key}.mask")
        validate_bbox(
            mask.get("candidate_word_bbox_union_hocr"),
            page_bbox,
            f"{passage_key}.candidate_union",
        )
        if mask.get("bbox_hocr") != expected["region_bbox"]:
            fail(f"{passage_key}: unexpected region bbox")
        if mask.get("minimum_word_height_hocr_px") != 35:
            fail(f"{passage_key}: unexpected minimum word height")
        if mask.get("candidate_word_box_count") != expected["word_count"]:
            fail(f"{passage_key}: unexpected word-box count")
        if mask.get("candidate_line_count") != expected["line_count"]:
            fail(f"{passage_key}: unexpected line count")
        if mask.get("candidate_word_bbox_union_hocr") != expected["bbox_union"]:
            fail(f"{passage_key}: unexpected filtered word-box union")
        if mask.get("included_hocr_line_indices") != expected["included_line_indices"]:
            fail(f"{passage_key}: unexpected included hOCR line indices")
        if mask.get("excluded_hocr_line_indices") != expected["excluded_line_indices"]:
            fail(f"{passage_key}: unexpected excluded hOCR line indices")
        if mask.get("mask_revision") != 2:
            fail(f"{passage_key}: expected revision-2 filtered mask")
        line_summaries = mask.get("selected_line_summaries")
        if not isinstance(line_summaries, list) or len(line_summaries) != expected["line_count"]:
            fail(f"{passage_key}: selected_line_summaries must cover every retained line")
        line_indices = []
        aggregate_count = 0
        union_parts = []
        for line in line_summaries:
            if not isinstance(line, dict):
                fail(f"{passage_key}: each line summary must be an object")
            index = line.get("hocr_line_index")
            count = line.get("word_box_count")
            bbox = line.get("bbox_union_hocr")
            if not isinstance(index, int) or not isinstance(count, int) or count <= 0:
                fail(f"{passage_key}: invalid line index or word-box count")
            validate_bbox(bbox, page_bbox, f"{passage_key}.line_{index}")
            x0, y0, x1, y1 = bbox
            rx0, ry0, rx1, ry1 = mask["bbox_hocr"]
            if not (rx0 <= (x0 + x1) / 2 <= rx1 and ry0 <= (y0 + y1) / 2 <= ry1):
                fail(f"{passage_key}: line {index} center falls outside mask region")
            line_indices.append(index)
            aggregate_count += count
            union_parts.append(bbox)
        if line_indices != expected["included_line_indices"]:
            fail(f"{passage_key}: line summaries do not match included line indexes")
        if aggregate_count != expected["word_count"]:
            fail(f"{passage_key}: line word-box counts do not sum to candidate_word_box_count")
        computed_union = [
            min(b[0] for b in union_parts),
            min(b[1] for b in union_parts),
            max(b[2] for b in union_parts),
            max(b[3] for b in union_parts),
        ]
        if computed_union != expected["bbox_union"]:
            fail(f"{passage_key}: line-level geometry unions do not match candidate union")
        if mask.get("visual_overlay_reviewed") is not True:
            fail(f"{passage_key}: visual overlay is not marked reviewed")

        review = source.get("source_review", {})
        for key in (
            "edition_and_colophon_identified",
            "exact_character_transcription_verified",
            "deterministic_commentary_separation_verified",
            "rights_cleared",
            "training_authorized",
            "dataset_imported",
        ):
            if review.get(key) is not False:
                fail(f"{passage_key}: source-review gate must remain false: {key}")

        summaries.append(
            f"{passage_key}: leaf {expected['leaf']} / printed p.{expected['printed_page']}; "
            f"{expected['word_count']} word boxes / {expected['line_count']} lines"
        )

    return summaries


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--map",
        type=Path,
        default=Path("lab/training_data/RAMBAM_MAIN_TEXT_REGION_MAP_2026-12-31.json"),
    )
    args = parser.parse_args()

    try:
        data = json.loads(args.map.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            fail("map root must be a JSON object")
        summaries = validate_map(data)
    except Exception as exc:  # noqa: BLE001
        print(f"Rambam region map validation FAILED: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1

    print("Rambam region map validation PASSED")
    for summary in summaries:
        print(f"- {summary}")
    print("- no OCR/source text fields; all training, data-import and production controls remain false")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
