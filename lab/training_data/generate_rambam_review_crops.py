#!/usr/bin/env python3
"""Regenerate geometry-only Rambam review crops from the canonical region map.

Inputs are the hOCR geometry report emitted by map_rambam_maintext_regions.py,
the canonical region map, and the exact reviewed scan images. The script does
not read OCR words from the report, does not save transcripts, and has no
training/dataset integration.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from PIL import Image


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def bbox_union(boxes: list[list[int]]) -> list[int]:
    if not boxes:
        raise ValueError("cannot compute a union from zero boxes")
    return [
        min(box[0] for box in boxes),
        min(box[1] for box in boxes),
        max(box[2] for box in boxes),
        max(box[3] for box in boxes),
    ]


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"cannot read JSON {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object in {path}")
    return value


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def build_crops(
    *,
    map_data: dict[str, Any],
    report: dict[str, Any],
    image_path: Path,
    output_dir: Path,
    padding_px: int,
    upscale: int,
) -> dict[str, Any]:
    item_id = report.get("item_id")
    source = next(
        (row for row in map_data.get("sources", []) if row.get("item_id") == item_id),
        None,
    )
    require(source is not None, f"item {item_id!r} is not in canonical map")

    source_review = source.get("source_review", {})
    for gate in (
        "edition_and_colophon_identified",
        "exact_character_transcription_verified",
        "deterministic_commentary_separation_verified",
        "rights_cleared",
        "training_authorized",
        "dataset_imported",
    ):
        require(source_review.get(gate) is False, f"source gate {gate} is not false for {item_id}")

    edition = source.get("edition_evidence", {})
    require(
        edition.get("rights_status") == "scan_level_pdm_only_pending_text_layer_review",
        f"unexpected rights status for {item_id}",
    )
    require(report.get("retrieval_status") == "success", f"geometry report for {item_id} did not succeed")
    require(report.get("ocr_text_exported") is False, f"OCR text export flag is not false for {item_id}")
    require(report.get("source_text_exported") is False, f"source text export flag is not false for {item_id}")
    require(report.get("training_authorized") is False, f"training flag is not false for {item_id}")
    require(report.get("dataset_imported") is False, f"dataset import flag is not false for {item_id}")
    require(report.get("ia_leafNum") == source.get("ia_leaf_num"), f"leaf mismatch for {item_id}")
    require(
        str(report.get("printed_page")) == str(source.get("printed_page")),
        f"printed page mismatch for {item_id}",
    )

    image_meta = source.get("review_image", {})
    require(image_path.is_file(), f"review image does not exist: {image_path}")
    image_sha = sha256_file(image_path)
    require(image_sha == image_meta.get("sha256"), f"review image SHA-256 mismatch for {item_id}")

    with Image.open(image_path) as opened:
        image = opened.convert("L")
    require(
        list(image.size) == [image_meta.get("width_px"), image_meta.get("height_px")],
        f"image dimensions mismatch for {item_id}",
    )

    hocr = source.get("hocr", {})
    page_bbox = hocr.get("page_bbox")
    require(report.get("page_bbox") == page_bbox, f"hOCR page bbox mismatch for {item_id}")
    for report_key, map_key in (
        ("hocr_file_sha256", "file_sha256"),
        ("hocr_fragment_sha256", "page_fragment_sha256"),
        ("page_index_sha256", "page_index_sha256"),
    ):
        require(
            report.get(report_key) == hocr.get(map_key),
            f"hOCR digest mismatch for {item_id}: {report_key}",
        )

    scale = map_data.get("coordinate_convention", {}).get("image_transform", {})
    sx, sy = scale.get("x_scale"), scale.get("y_scale")
    require(isinstance(sx, (int, float)) and isinstance(sy, (int, float)), "missing coordinate scale")
    require(sx > 0 and sy > 0, "coordinate scale must be positive")

    mask = source.get("main_text_mask", {})
    required_indices = mask.get("included_hocr_line_indices")
    require(isinstance(required_indices, list) and required_indices, f"missing retained lines for {item_id}")
    expected_summaries = mask.get("selected_line_summaries")
    require(isinstance(expected_summaries, list), f"missing line summaries for {item_id}")
    expected_by_index = {entry.get("hocr_line_index"): entry for entry in expected_summaries}
    require(list(expected_by_index) == required_indices, f"line summary order mismatch for {item_id}")

    region = mask.get("bbox_hocr")
    rx0, ry0, rx1, ry1 = region
    min_height = mask.get("minimum_word_height_hocr_px")
    raw_candidates = report.get("proposed_main_text_region", {}).get("candidate_word_boxes")
    require(isinstance(raw_candidates, list), f"missing candidate word boxes for {item_id}")

    selected: dict[int, list[list[int]]] = defaultdict(list)
    for entry in raw_candidates:
        line_index = entry.get("line_index")
        if line_index not in required_indices:
            continue
        box = entry.get("bbox")
        height = entry.get("word_height")
        require(
            isinstance(box, list) and len(box) == 4 and all(isinstance(v, int) for v in box),
            f"invalid word bbox in {item_id}",
        )
        x0, y0, x1, y1 = box
        require(
            0 <= x0 < x1 <= page_bbox[2] and 0 <= y0 < y1 <= page_bbox[3],
            f"word bbox outside page in {item_id}",
        )
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        require(
            rx0 <= cx <= rx1 and ry0 <= cy <= ry1,
            f"word center outside canonical mask in {item_id}",
        )
        require(height == y1 - y0 and height >= min_height, f"word height filter mismatch in {item_id}")
        selected[line_index].append(box)

    require(set(selected) == set(required_indices), f"selected line set mismatch for {item_id}")
    selected_word_count = sum(len(boxes) for boxes in selected.values())
    require(
        selected_word_count == mask.get("candidate_word_box_count"),
        f"selected word count mismatch for {item_id}",
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    line_manifest = []
    for line_index in required_indices:
        boxes = selected[line_index]
        union = bbox_union(boxes)
        expected = expected_by_index[line_index]
        require(
            len(boxes) == expected.get("word_box_count"),
            f"word count mismatch on line {line_index} ({item_id})",
        )
        require(
            union == expected.get("bbox_union_hocr"),
            f"bbox union mismatch on line {line_index} ({item_id})",
        )

        x0, y0, x1, y1 = union
        left = max(0, math.floor(x0 * sx) - padding_px)
        top = max(0, math.floor(y0 * sy) - padding_px)
        right = min(image.width, math.ceil(x1 * sx) + padding_px)
        bottom = min(image.height, math.ceil(y1 * sy) + padding_px)
        require(left < right and top < bottom, f"empty crop on line {line_index} ({item_id})")

        crop = image.crop((left, top, right, bottom))
        if upscale != 1:
            crop = crop.resize(
                (crop.width * upscale, crop.height * upscale),
                Image.Resampling.LANCZOS,
            )

        filename = f"{source['passage_key']}-line-{line_index:03d}.png"
        crop_path = output_dir / filename
        crop.save(crop_path, format="PNG", optimize=False)
        line_manifest.append(
            {
                "hocr_line_index": line_index,
                "word_box_count": len(boxes),
                "bbox_union_hocr": union,
                "crop_bbox_image_px": [left, top, right, bottom],
                "crop_width_px": crop.width,
                "crop_height_px": crop.height,
                "crop_file": filename,
                "crop_sha256": sha256_file(crop_path),
            }
        )

    require(
        len(line_manifest) == mask.get("candidate_line_count"),
        f"selected line count mismatch for {item_id}",
    )
    all_unions = [entry["bbox_union_hocr"] for entry in line_manifest]
    require(
        bbox_union(all_unions) == mask.get("candidate_word_bbox_union_hocr"),
        f"overall word bbox union mismatch for {item_id}",
    )

    return {
        "passage_key": source["passage_key"],
        "item_id": item_id,
        "volume": source["volume"],
        "ia_leaf_num": source["ia_leaf_num"],
        "printed_page": source["printed_page"],
        "source_image_sha256": image_sha,
        "geometry_report_hocr_sha256": report.get("hocr_file_sha256"),
        "mask_revision": mask.get("mask_revision"),
        "word_box_count": selected_word_count,
        "line_count": len(line_manifest),
        "padding_px": padding_px,
        "upscale": upscale,
        "lines": line_manifest,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region-map", type=Path, required=True)
    parser.add_argument("--vol-iii-report", type=Path, required=True)
    parser.add_argument("--vol-iv-report", type=Path, required=True)
    parser.add_argument("--vol-iii-image", type=Path, required=True)
    parser.add_argument("--vol-iv-image", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--padding-px", type=int, default=8)
    parser.add_argument("--upscale", type=int, default=3)
    args = parser.parse_args()
    require(args.padding_px >= 0, "padding must be non-negative")
    require(args.upscale >= 1, "upscale must be at least 1")

    map_data = load_json(args.region_map)
    controls = map_data.get("global_controls", {})
    for gate in (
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
    ):
        require(controls.get(gate) is False, f"region-map safety control must remain false: {gate}")
    region_map_sha256 = sha256_file(args.region_map)

    reports = [
        (load_json(args.vol_iii_report), args.vol_iii_image),
        (load_json(args.vol_iv_report), args.vol_iv_image),
    ]
    results = []
    for report, image_path in reports:
        results.append(
            build_crops(
                map_data=map_data,
                report=report,
                image_path=image_path,
                output_dir=args.output_dir,
                padding_px=args.padding_px,
                upscale=args.upscale,
            )
        )

    manifest = {
        "schema_version": "1.0.0",
        "region_map_sha256": region_map_sha256,
        "purpose": "human review crops only; not a text corpus or training dataset",
        "ocr_text_exported": False,
        "source_text_exported": False,
        "source_text_hash_created": False,
        "dataset_imported": False,
        "training_authorized": False,
        "model_weights_changed": False,
        "blind_data_accessed": False,
        "main_branch_changed": False,
        "production_changed": False,
        "merged": False,
        "sources": results,
    }
    output_path = args.output_dir / "review_crop_manifest.json"
    output_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "manifest": str(output_path),
                "sources": [
                    {
                        "passage_key": item["passage_key"],
                        "word_boxes": item["word_box_count"],
                        "lines": item["line_count"],
                    }
                    for item in results
                ],
                "controls": {
                    key: manifest[key]
                    for key in (
                        "ocr_text_exported",
                        "source_text_exported",
                        "dataset_imported",
                        "training_authorized",
                        "model_weights_changed",
                        "blind_data_accessed",
                        "main_branch_changed",
                        "production_changed",
                        "merged",
                    )
                },
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        raise SystemExit(2)
