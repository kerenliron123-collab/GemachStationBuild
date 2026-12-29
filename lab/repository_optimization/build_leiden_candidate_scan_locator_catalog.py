#!/usr/bin/env python3
"""Build a metadata-only locator catalog for selected Leiden Yerushalmi scans.

Reads only the existing Commons scan locator index. It does not download or
inspect image pixels, OCR/transcribe text, infer modern references, or authorize
retrieval, blind evaluation, inference, or training.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

INDEX_RELATIVE_PATH = "lab/training_data/leiden_yerushalmi_scan_locator_index_2026-12-27.json"

CANDIDATES: tuple[dict[str, Any], ...] = (
    {"catalog_tractate_label":"QIDUSHIN","catalog_chapter_label":"01","tractate_he":"קידושין","leaf_codes":[f"b{i}" for i in range(150,160)]},
    {"catalog_tractate_label":"BERAKHOT","catalog_chapter_label":"04","tractate_he":"ברכות","leaf_codes":[f"a{i:03d}" for i in range(13,17)]},
    {"catalog_tractate_label":"MEGILA","catalog_chapter_label":"04","tractate_he":"מגילה","leaf_codes":[f"a{i}" for i in range(335,339)]},
    {"catalog_tractate_label":"AVODA ZARA","catalog_chapter_label":"04","tractate_he":"עבודה זרה","leaf_codes":[f"b{i}" for i in range(288,291)]},
    {"catalog_tractate_label":"HALA","catalog_chapter_label":"01","tractate_he":"חלה","leaf_codes":[f"a{i}" for i in range(132,135)]},
    {"catalog_tractate_label":"KIL'AYIM","catalog_chapter_label":"09","tractate_he":"כלאים","leaf_codes":[f"a{i:03d}" for i in range(72,75)]},
    {"catalog_tractate_label":"MA'ASROT","catalog_chapter_label":"01","tractate_he":"מעשרות","leaf_codes":[f"a{i}" for i in range(111,114)]},
    {"catalog_tractate_label":"SUKA","catalog_chapter_label":"01","tractate_he":"סוכה","leaf_codes":[f"a{i}" for i in range(274,277)]},
    {"catalog_tractate_label":"YOMA","catalog_chapter_label":"01","tractate_he":"יומא","leaf_codes":[f"a{i}" for i in range(241,244)]},
    {"catalog_tractate_label":"BETSA","catalog_chapter_label":"03","tractate_he":"ביצה","leaf_codes":[f"a{i}" for i in range(301,303)]},
    {"catalog_tractate_label":"GITIM","catalog_chapter_label":"07","tractate_he":"גיטין","leaf_codes":[f"b{i}" for i in range(123,125)]},
    {"catalog_tractate_label":"NEDARIM","catalog_chapter_label":"11","tractate_he":"נדרים","leaf_codes":[f"b{i}" for i in range(107,109)]},
    {"catalog_tractate_label":"SANHEDRIN","catalog_chapter_label":"05","tractate_he":"סנהדרין","leaf_codes":[f"b{i}" for i in range(230,232)]},
    {"catalog_tractate_label":"SHEQALIM","catalog_chapter_label":"05","tractate_he":"שקלים","leaf_codes":[f"a{i}" for i in range(266,268)]},
    {"catalog_tractate_label":"BAVABATRA","catalog_chapter_label":"04","tractate_he":"בבא בתרא","leaf_codes":["b209"]},
    {"catalog_tractate_label":"BAVAQAMA","catalog_chapter_label":"07","tractate_he":"בבא קמא","leaf_codes":["b183"]},
)

PAGE_FIELDS = (
    "commons_page_id","file_title","page_url","original_file_url",
    "catalog_leaf_code","catalog_leaf_number","catalog_side","image_width",
    "image_height","file_size_bytes","rights_status","license_short_name",
    "usage_terms","copyrighted",
)
NOT_AUTHORIZED = [
    "modern_reference_mapping","text_transcription_or_ocr",
    "exact_text_verification_or_text_sha256","runtime_source_retrieval",
    "private_blind_evaluation_or_holdout","model_inference_or_pair_generation",
    "sft_lora_or_weight_updates",
]


def _leaf_key(value: str) -> tuple[str, int]:
    match = re.fullmatch(r"([ab])(\d+)", value)
    if not match:
        raise ValueError(f"unexpected catalog leaf code: {value!r}")
    return match.group(1), int(match.group(2))


def build_candidate_records(index: dict[str, Any], source_index_git_blob_sha: str) -> list[dict[str, Any]]:
    if index.get("status") != "leiden_yerushalmi_scan_locator_index_completed":
        raise ValueError("scan locator index is missing the completed status")
    if index.get("all_file_level_rights_verified") is not True or index.get("unparsed_file_count") != 0:
        raise ValueError("scan index failed its file-level rights or parsing gate")
    by_label: dict[str, list[dict[str, Any]]] = {}
    for tractate in index.get("tractates", []):
        label = tractate.get("catalog_tractate_label")
        if isinstance(label, str):
            by_label.setdefault(label, []).append(tractate)

    result: list[dict[str, Any]] = []
    seen_page_ids: set[str] = set()
    for spec in CANDIDATES:
        label, chapter = spec["catalog_tractate_label"], spec["catalog_chapter_label"]
        matches = by_label.get(label, [])
        if len(matches) != 1:
            raise ValueError(f"expected one catalog tractate {label!r}; found {len(matches)}")
        pages = [p for p in matches[0].get("pages", []) if p.get("catalog_chapter_label") == chapter]
        pages.sort(key=lambda p: (_leaf_key(str(p.get("catalog_leaf_code", ""))), {"left":0,"right":1}.get(p.get("catalog_side"),2)))
        expected_leaves = spec["leaf_codes"]
        actual_leaves = sorted({str(p.get("catalog_leaf_code")) for p in pages}, key=_leaf_key)
        if actual_leaves != expected_leaves:
            raise ValueError(f"leaf-code mismatch for {label} {chapter}: expected {expected_leaves}, got {actual_leaves}")
        if len(pages) != len(expected_leaves) * 2:
            raise ValueError(f"expected two scan sides per leaf for {label} {chapter}; found {len(pages)}")

        packed_pages: list[dict[str, Any]] = []
        sides: dict[str, set[str]] = {}
        for page in pages:
            missing = [key for key in PAGE_FIELDS if key not in page or page[key] in (None, "")]
            if missing:
                raise ValueError(f"missing fields for Commons page {page.get('commons_page_id')}: {missing}")
            if page["rights_status"] != "verified_public_domain_scan" or page["license_short_name"] != "Public domain" or page["usage_terms"] != "Public domain" or str(page["copyrighted"]).lower() != "false":
                raise ValueError(f"scan Public Domain gate failed for Commons page {page['commons_page_id']}")
            page_id = str(page["commons_page_id"])
            if page_id in seen_page_ids:
                raise ValueError(f"duplicate Commons page id: {page_id}")
            seen_page_ids.add(page_id)
            leaf, side = str(page["catalog_leaf_code"]), str(page["catalog_side"])
            if side not in {"left","right"}:
                raise ValueError(f"invalid scan side for page {page_id}: {side}")
            sides.setdefault(leaf, set()).add(side)
            packed_pages.append({key:page[key] for key in PAGE_FIELDS})
        if set(sides) != set(expected_leaves) or any(value != {"left","right"} for value in sides.values()):
            raise ValueError(f"each leaf must have both scan sides for {label} {chapter}")

        slug = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
        result.append({
            "candidate_id":f"leiden-yerushalmi-{slug}-ch{chapter}",
            "status":"metadata_candidate_only",
            "scope":"catalog_scan_locator_metadata_only",
            "tractate_he_label":spec["tractate_he"],
            "catalog_tractate_label":label,
            "catalog_chapter_label":chapter,
            "catalog_locator_label":f"{label} {chapter}",
            "catalog_leaf_codes":expected_leaves,
            "distinct_leaf_count":len(expected_leaves),
            "scan_page_count":len(packed_pages),
            "manuscript":index.get("manuscript"),
            "copy_date":index.get("copy_date"),
            "copy_location":index.get("copy_location"),
            "scribe":index.get("scribe"),
            "rights_evidence":{
                "basis":"Commons file-page metadata in the supplied scan locator index",
                "scan_rights_status":"verified_public_domain_scan",
                "license_short_name":"Public domain",
                "usage_terms":"Public domain",
                "scope_note":"Applies to scan files only; it does not verify a modern text, transcription, edition mapping, or separate source-use permission."
            },
            "source_index_path":INDEX_RELATIVE_PATH,
            "source_index_git_blob_sha":source_index_git_blob_sha,
            "not_authorized":NOT_AUTHORIZED,
            "scan_pages":packed_pages
        })
    if len(result) != 16 or len({r["catalog_tractate_label"] for r in result}) != 16:
        raise ValueError("shortlist must contain exactly 16 distinct tractates")
    return result


def render_markdown(records: list[dict[str, Any]], source_index_git_blob_sha: str) -> str:
    total = sum(r["scan_page_count"] for r in records)
    lines = [
        "# Leiden Yerushalmi candidate scan locators — metadata only","",
        f"- Candidate tractates: **{len(records)}**",
        f"- Individual scan files: **{total}**",
        f"- Source index Git blob SHA: \`{source_index_git_blob_sha}\`",
        "- Scope: catalog labels and Commons scan metadata only; no text was read or transcribed.","",
        "| Tractate | Catalog chapter | Leaf codes | Scan files | Commons pages |",
        "|---|---:|---|---:|---|"
    ]
    for record in records:
        ids = ", ".join(f"[{p['commons_page_id']}]({p['page_url']})" for p in record["scan_pages"])
        lines.append(f"| {record['tractate_he_label']} (\`{record['catalog_tractate_label']}\`) | {record['catalog_chapter_label']} | {', '.join(record['catalog_leaf_codes'])} | {record['scan_page_count']} | {ids} |")
    lines += [
        "","## Restrictions","",
        "These are catalog scan locators, not modern references, transcriptions, exact-text validations, or permissions for retrieval, blind evaluation, inference, or training.",
        "Scan-level Public Domain metadata does not by itself authorize text extraction, model inference, evaluation, or training.",""
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", required=True)
    parser.add_argument("--out-jsonl", required=True)
    parser.add_argument("--out-md", required=True)
    args = parser.parse_args(argv)
    raw = Path(args.index).read_bytes()
    git_blob_sha = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    index = json.loads(raw.decode("utf-8"))
    records = build_candidate_records(index, git_blob_sha)
    Path(args.out_jsonl).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_md).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_jsonl).write_text("".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\\n" for r in records),encoding="utf-8")
    Path(args.out_md).write_text(render_markdown(records,git_blob_sha),encoding="utf-8")
    print(json.dumps({"status":"completed_metadata_only","candidate_tractates":len(records),"scan_pages":sum(r["scan_page_count"] for r in records),"source_index_git_blob_sha":git_blob_sha,"text_extracted":False,"private_blind_permission_created":False,"training_authorized":False},ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
