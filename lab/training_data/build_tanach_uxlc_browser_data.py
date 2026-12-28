#!/usr/bin/env python3
"""Verify a Tanach.us UXLC index bundle and emit a compact isolated browser dataset."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import xml.etree.ElementTree as ET

EXPECTED_ARCHIVE_SHA256 = "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3"
EXPECTED_INDEX_SHA256 = "572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e"
EXPECTED_RECORDS = 23213
ALLOWED_TAGS = {"v", "w", "k", "q", "pe", "samekh", "reversednun", "x", "s"}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def to_js(obj: object) -> str:
    return (json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=False)
            .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def build(
    index_dir: Path,
    authorization_path: Path,
    output_dir: Path,
    *,
    expected_archive_sha256: str = EXPECTED_ARCHIVE_SHA256,
    expected_index_sha256: str = EXPECTED_INDEX_SHA256,
    expected_records: int = EXPECTED_RECORDS,
    expected_books: int = 39,
    expected_variants: int = 1111,
    expected_excluded_dh_files: int = 5,
) -> dict:
    index_path = index_dir / "exact-verse-index" / "tanach_us_uxlc_exact_verse_index.jsonl"
    manifest_path = index_dir / "tanach_us_uxlc_snapshot_manifest.json"
    archive_path = index_dir / "Tanach.xml.zip"
    summary_path = index_dir / "exact-verse-index" / "tanach_us_uxlc_exact_verse_index_summary.json"
    for p in (index_path, manifest_path, archive_path, summary_path, authorization_path):
        if not p.is_file():
            raise FileNotFoundError(p)

    auth = json.loads(authorization_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    archive_bytes = archive_path.read_bytes()
    archive_hash = sha256(archive_bytes)
    index_hash = sha256(index_path.read_bytes())
    if len(archive_bytes) != int(auth["authorized_source_snapshot"]["archive_bytes"]):
        raise ValueError("official_archive_size_mismatch")
    if archive_hash != expected_archive_sha256 or archive_hash != auth["authorized_source_snapshot"]["archive_sha256"]:
        raise ValueError("official_archive_sha256_mismatch")
    if index_hash != expected_index_sha256 or index_hash != auth["project_training_rights_status"]["exact_verse_index_sha256"]:
        raise ValueError("exact_verse_index_sha256_mismatch")
    if auth["authorized_scopes"].get("sft") is not True or auth["authorized_scopes"].get("lora") is not True:
        raise ValueError("written_training_permission_missing")
    for field in ("model_weight_updates", "commercial_model_use", "model_weight_distribution", "attribution_required"):
        if auth["authorized_scopes"].get(field) is not True:
            raise ValueError("publisher_permission_scope_mismatch:" + field)
    if auth["authorized_source_snapshot"].get("historical_sefaria_snapshot_match_verified") is not False:
        raise ValueError("historical_sefaria_snapshot_status_must_remain_explicit")
    if auth["scope_limits"].get("only_biblical_hebrew_text") is not True:
        raise ValueError("source_scope_is_not_text_only")

    execution = auth["project_quality_and_execution"]
    if execution.get("exact_snapshot_integrity_verified") is not True:
        raise ValueError("official_snapshot_integrity_attestation_missing")
    if execution.get("project_training_run_authorized") is not False:
        raise ValueError("project_training_execution_must_remain_locked")
    if any(execution.get(key) is not False for key in ("dataset_created", "training_started", "model_weights_changed")):
        raise ValueError("project_training_state_must_remain_locked")

    if int(manifest.get("archive_bytes", -1)) != len(archive_bytes):
        raise ValueError("snapshot_manifest_size_mismatch")
    if manifest.get("archive_sha256") != archive_hash:
        raise ValueError("snapshot_manifest_hash_mismatch")
    if manifest.get("text_version") != auth["authorized_source_snapshot"]["text_version"] or \
        manifest.get("build") != auth["authorized_source_snapshot"]["build"]:
        raise ValueError("snapshot_manifest_version_mismatch")
    if int(manifest.get("dh_book_count_excluded_from_text_corpus", -1)) != expected_excluded_dh_files:
        raise ValueError("dh_books_must_remain_excluded")
    if manifest.get("unmarked_book_count") != expected_books:
        raise ValueError("unmarked_book_count_mismatch")
    if summary.get("source_archive_sha256") != archive_hash:
        raise ValueError("index_summary_archive_hash_mismatch")
    if summary.get("book_chapter_verse_order_verified") is not True:
        raise ValueError("source_index_order_not_verified")
    if summary.get("all_verse_fragments_have_sha256") is not True:
        raise ValueError("verse_fragment_hashes_not_verified")
    if summary.get("ketiv_qere_preserved_as_distinct_elements") is not True:
        raise ValueError("ketiv_qere_separation_not_verified")
    if summary.get("paragraph_and_special_markers_preserved") is not True:
        raise ValueError("source_markers_not_verified")
    if summary.get("text_normalized") is not False or summary.get("text_flattened") is not False:
        raise ValueError("source_index_was_normalized_or_flattened")
    if summary.get("training_dataset_created") is not False or summary.get("training_started") is not False:
        raise ValueError("source_index_must_not_claim_training")

    book_rows = sorted(summary["books"], key=lambda b: b["book_number"])
    books = [[b["book_number"], b["book_name_he"], b["book_name_en"]] for b in book_rows]
    summary_book_count = int(summary["unmarked_book_count"])
    if len(books) != expected_books or len(books) != summary_book_count:
        raise ValueError("unexpected_unmarked_book_count")

    source_books = {book["name"]: book["sha256"] for book in manifest.get("unmarked_book_files", [])}
    if len(source_books) != len(books):
        raise ValueError("snapshot_manifest_book_file_count_mismatch")
    book_ids = {b[0] for b in books}
    seen_refs: set[tuple[int, int, int]] = set()
    records = []
    element_counts: dict[str, int] = {}
    variants = 0
    last_key = None
    with index_path.open("r", encoding="utf-8") as src:
        for line_number, line in enumerate(src, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("source_archive_sha256") != archive_hash:
                raise ValueError(f"archive_link_mismatch_at_record:{line_number}")
            if row.get("text_normalized") is not False or row.get("text_flattened") is not False:
                raise ValueError(f"text_mutation_flag_at_record:{line_number}")
            if row.get("dataset_record") is not False or row.get("training_authorized") is not False:
                raise ValueError(f"training_state_flag_at_record:{line_number}")
            if row.get("book_number") not in book_ids:
                raise ValueError(f"unknown_book_number_at_record:{line_number}")
            if source_books.get(row.get("source_book_file")) != row.get("source_book_sha256"):
                raise ValueError(f"source_book_hash_mismatch_at_record:{line_number}")
            key = (row["book_number"], row["chapter"], row["verse"])
            if key in seen_refs:
                raise ValueError(f"duplicate_verse_reference:{key}")
            if last_key is not None and key <= last_key:
                raise ValueError(f"verse_records_not_in_canonical_order:{key}")
            last_key = key
            seen_refs.add(key)
            verse_xml = row.get("verse_xml")
            if not isinstance(verse_xml, str) or not verse_xml:
                raise ValueError(f"missing_verse_xml_at_record:{line_number}")
            if sha256(verse_xml.encode("utf-8")) != row.get("verse_xml_sha256"):
                raise ValueError(f"verse_xml_sha256_mismatch_at_record:{line_number}")
            root = ET.fromstring(verse_xml)
            if root.tag != "v" or root.attrib.get("n") != str(row["verse"]):
                raise ValueError(f"verse_xml_reference_mismatch_at_record:{line_number}")
            for node in root.iter():
                if node.tag not in ALLOWED_TAGS:
                    raise ValueError(f"unexpected_xml_tag_at_record:{line_number}:{node.tag}")
                if node.tag == "s" and node.attrib.get("t") not in {"large", "small", "suspended"}:
                    raise ValueError(f"unexpected_special_letter_type_at_record:{line_number}")
                if node.tag not in {"v", "s"} and node.attrib:
                    raise ValueError(f"unexpected_xml_attribute_at_record:{line_number}:{node.tag}")
            for node in list(root):
                element_counts[node.tag] = element_counts.get(node.tag, 0) + 1
            has_variants = row.get("variant_status") == "ketiv_qere_present_preserved_separately"
            actual_k = any(n.tag == "k" for n in list(root))
            actual_q = any(n.tag == "q" for n in list(root))
            if has_variants != (actual_k or actual_q):
                raise ValueError(f"ketiv_qere_status_mismatch_at_record:{line_number}")
            variants += int(has_variants)
            records.append([row["book_number"], row["chapter"], row["verse"], verse_xml,
                            row["verse_xml_sha256"], has_variants])

    if len(records) != expected_records or len(records) != summary.get("verse_count"):
        raise ValueError("verse_record_count_mismatch")
    if len(seen_refs) != len(records):
        raise ValueError("duplicate_reference_detected")
    if variants != expected_variants:
        raise ValueError("ketiv_qere_variant_count_mismatch")
    if element_counts != summary.get("element_counts"):
        raise ValueError("source_xml_element_counts_mismatch")

    output_dir.mkdir(parents=True, exist_ok=True)
    data_obj = {"books": books, "records": records}
    data_text = "(function(root){\n'use strict';\nroot.ApprovedTanachUxLCVerseData = Object.freeze(" + to_js(data_obj) + ");\n})(typeof globalThis !== 'undefined' ? globalThis : this);\n"
    data_path = output_dir / "approved_tanach_uxlc_verse_data.js"
    data_path.write_text(data_text, encoding="utf-8")

    authorization = {
        "sourceProvider": auth["source_provider"],
        "textVersion": auth["authorized_source_snapshot"]["text_version"],
        "build": auth["authorized_source_snapshot"]["build"],
        "buildDateTime": auth["authorized_source_snapshot"]["build_date_time"],
        "sourceUrl": auth["authorized_source_snapshot"]["url"],
        "licenseUrl": auth["official_license"]["url"],
        "sourceAttribution": auth["official_license"]["attribution_text"],
        "archiveSha256": archive_hash,
        "exactSnapshotIntegrityVerified": True,
        "indexSha256": index_hash,
        "publisherWrittenConfirmationAt": auth["authorization_evidence"]["received_at_utc"],
        "publisherTrainingPermission": True,
        "publisherModelWeightUpdatesPermission": True,
        "publisherCommercialUsePermission": True,
        "publisherModelWeightDistributionPermission": True,
        "attributionRequired": True,
        "historicalSefariaVersionMatchVerified": False,
        "scopeOnlyBiblicalHebrewText": True,
        "excludedDhFiles": int(manifest.get("dh_book_count_excluded_from_text_corpus", 5)),
        "verifiedUnmarkedBooks": len(books),
        "verifiedVerses": len(records),
        "ketivQereVerses": variants,
        "projectTrainingRunAuthorized": False,
        "trainingDatasetCreated": False,
        "trainingStarted": False,
        "modelWeightsChanged": False
    }
    auth_text = "(function(root){\n'use strict';\nroot.ApprovedTanachUxLCAuthorization = Object.freeze(" + to_js(authorization) + ");\n})(typeof globalThis !== 'undefined' ? globalThis : this);\n"
    auth_path = output_dir / "approved_tanach_uxlc_authorization.js"
    auth_path.write_text(auth_text, encoding="utf-8")
    return {
        "status": "approved_tanach_uxlc_browser_data_built",
        "book_count": len(books),
        "verse_count": len(records),
        "ketiv_qere_verses": variants,
        "xml_element_counts": element_counts,
        "archive_sha256": archive_hash,
        "index_sha256": index_hash,
        "browser_data_sha256": sha256(data_text.encode("utf-8")),
        "browser_data_bytes": data_path.stat().st_size,
        "authorization_metadata_bytes": auth_path.stat().st_size,
        "training_dataset_created": False,
        "training_started": False,
        "model_weights_changed": False
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index-dir", type=Path, required=True)
    parser.add_argument("--authorization", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.index_dir, args.authorization, args.output_dir), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
