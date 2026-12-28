#!/usr/bin/env python3
"""Build an exact UXLC chapter/verse index without flattening or choosing variants."""
from __future__ import annotations

import argparse
import collections
import hashlib
import io
import json
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

SOURCE_VERSION = "UXLC 2.6"
SOURCE_BUILD = "27.7"
SOURCE_ATTRIBUTION = (
    "Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), "
    "Tanach.us Inc., West Redding, CT, USA, Oct 2026."
)
EXPECTED_ARCHIVE_SHA256 = "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3"
EXPECTED_ARCHIVE_BYTES = 2_395_050
EXPECTED_BOOK_COUNT = 39
EXPECTED_CHAPTER_COUNT = 929
EXPECTED_VERSE_COUNT = 23_213
EXPECTED_ELEMENT_COUNTS = {
    "w": 304223, "k": 1269, "q": 1279, "pe": 1181,
    "samekh": 1981, "x": 11, "reversednun": 9,
}
METADATA_FILES = {"Books/TanachHeader.xml", "Books/TanachIndex.xml"}
ALLOWED_VERSE_CHILDREN = {"w", "k", "q", "pe", "samekh", "reversednun", "x"}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def lname(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def xml_node_to_record(node: ET.Element) -> dict[str, Any]:
    """Preserve each XML node's name, attributes, text, children and tail in order."""
    return {
        "tag": lname(node.tag),
        "attributes": {lname(k): v for k, v in node.attrib.items()},
        "text": node.text,
        "children": [xml_node_to_record(child) for child in list(node)],
        "tail": node.tail,
    }


def one_text(parent: ET.Element, tag: str, required: bool = True) -> str | None:
    found = [e.text for e in list(parent) if lname(e.tag) == tag]
    if len(found) > 1:
        raise ValueError(f"duplicate_{tag}_metadata")
    if not found or found[0] is None or not found[0].strip():
        if required:
            raise ValueError(f"missing_{tag}_metadata")
        return None
    return found[0].strip()


def parse_book(filename: str, payload: bytes, archive_sha: str) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    root = ET.fromstring(payload)
    if lname(root.tag) != "Tanach":
        raise ValueError(f"{filename}:unexpected_root_{lname(root.tag)}")

    books = [element for element in root.iter() if lname(element.tag) == "book"]
    if len(books) != 1:
        raise ValueError(f"{filename}:expected_one_book_node_found_{len(books)}")
    book = books[0]

    names_nodes = [element for element in list(book) if lname(element.tag) == "names"]
    if len(names_nodes) != 1:
        raise ValueError(f"{filename}:expected_one_names_node_found_{len(names_nodes)}")
    names = names_nodes[0]
    book_en = one_text(names, "name")
    book_he = one_text(names, "hebrewname")
    abbreviation = one_text(names, "abbrev", required=False)
    book_number = int(one_text(names, "number"))
    declared_chapters = int(one_text(book, "cs"))
    source_filename = one_text(names, "filename", required=False) or Path(filename).stem
    if source_filename != Path(filename).stem:
        raise ValueError(f"{filename}:book_filename_metadata_mismatch:{source_filename}")

    chapter_nodes = [element for element in list(book) if lname(element.tag) == "c"]
    if len(chapter_nodes) != declared_chapters:
        raise ValueError(f"{filename}:chapter_count_mismatch:{len(chapter_nodes)}:{declared_chapters}")

    records: list[dict[str, Any]] = []
    per_book_counts: collections.Counter[str] = collections.Counter()
    chapter_summaries = []

    for chapter_expected, chapter in enumerate(chapter_nodes, 1):
        chapter_number = int(chapter.attrib.get("n", "0"))
        if chapter_number != chapter_expected:
            raise ValueError(
                f"{filename}:chapter_order_error:{chapter_number}:expected:{chapter_expected}"
            )

        verses = [element for element in list(chapter) if lname(element.tag) == "v"]
        declared_verses = one_text(chapter, "vs", required=False)
        if declared_verses is not None and int(declared_verses) != len(verses):
            raise ValueError(
                f"{filename}:{chapter_number}:verse_count_mismatch:{len(verses)}:{declared_verses}"
            )

        chapter_counts: collections.Counter[str] = collections.Counter()
        for verse_expected, verse in enumerate(verses, 1):
            verse_number = int(verse.attrib.get("n", "0"))
            if verse_number != verse_expected:
                raise ValueError(
                    f"{filename}:{chapter_number}:verse_order_error:{verse_number}:expected:{verse_expected}"
                )

            children = list(verse)
            unknown = sorted({lname(child.tag) for child in children} - ALLOWED_VERSE_CHILDREN)
            if unknown:
                raise ValueError(
                    f"{filename}:{chapter_number}:{verse_number}:unknown_verse_children:{unknown}"
                )

            token_counts: collections.Counter[str] = collections.Counter(
                lname(child.tag) for child in children
            )
            per_book_counts.update(token_counts)
            chapter_counts.update(token_counts)

            # This serializes the full verse fragment; the JSON elements below
            # independently expose its ordered structure for retrieval.
            verse_xml = ET.tostring(verse, encoding="unicode", short_empty_elements=True)
            has_variants = token_counts.get("k", 0) > 0 or token_counts.get("q", 0) > 0

            records.append({
                "schema_version": "tanach-us-uxlc-exact-verse-v1",
                "record_id": f"uxlc-2.6-27.7:{book_number}:{chapter_number}:{verse_number}",
                "source_provider": "Tanach.us Inc.",
                "source_version": SOURCE_VERSION,
                "source_build": SOURCE_BUILD,
                "source_attribution": SOURCE_ATTRIBUTION,
                "source_archive_url": "https://www.tanach.us/Books/Tanach.xml.zip",
                "source_archive_sha256": archive_sha,
                "source_book_file": filename,
                "source_book_sha256": sha256(payload),
                "book_number": book_number,
                "book_name_en": book_en,
                "book_name_he": book_he,
                "book_abbreviation": abbreviation,
                "chapter": chapter_number,
                "verse": verse_number,
                "reference_en": f"{book_en} {chapter_number}:{verse_number}",
                "reference_he": f"{book_he} {chapter_number}:{verse_number}",
                "content_policy": "ordered_xml_preserved_no_ketiv_qere_selection",
                "variant_status": (
                    "ketiv_qere_present_preserved_separately"
                    if has_variants else "no_ketiv_qere_elements_in_verse"
                ),
                "element_counts": dict(sorted(token_counts.items())),
                "elements": [xml_node_to_record(child) for child in children],
                "verse_xml": verse_xml,
                "verse_xml_sha256": sha256(verse_xml.encode("utf-8")),
                "text_normalized": False,
                "text_flattened": False,
                "dataset_record": False,
                "training_authorized": False,
            })

        chapter_summaries.append({
            "chapter": chapter_number,
            "verse_count": len(verses),
            "element_counts": dict(sorted(chapter_counts.items())),
        })

    return records, {
        "source_book_file": filename,
        "source_book_sha256": sha256(payload),
        "book_number": book_number,
        "book_name_en": book_en,
        "book_name_he": book_he,
        "book_abbreviation": abbreviation,
        "chapter_count": len(chapter_nodes),
        "verse_count": len(records),
        "element_counts": dict(sorted(per_book_counts.items())),
        "chapters": chapter_summaries,
    }


def build_index(archive_bytes: bytes, output_dir: Path) -> dict[str, Any]:
    archive_sha = sha256(archive_bytes)
    if len(archive_bytes) != EXPECTED_ARCHIVE_BYTES or archive_sha != EXPECTED_ARCHIVE_SHA256:
        raise ValueError(f"source_archive_integrity_mismatch:{len(archive_bytes)}:{archive_sha}")

    output_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
        corrupt_member = archive.testzip()
        if corrupt_member:
            raise ValueError(f"source_zip_crc_failure:{corrupt_member}")
        members = set(archive.namelist())
        book_files = sorted(
            name for name in members
            if name.startswith("Books/") and name.casefold().endswith(".xml")
            and not name.casefold().endswith(".dh.xml") and name not in METADATA_FILES
        )
        dh_files = sorted(name for name in members if name.casefold().endswith(".dh.xml"))
        if len(book_files) != EXPECTED_BOOK_COUNT:
            raise ValueError(f"expected_{EXPECTED_BOOK_COUNT}_unmarked_books_found_{len(book_files)}")
        if len(dh_files) != 5:
            raise ValueError(f"expected_5_DH_files_found_{len(dh_files)}")
        if not METADATA_FILES.issubset(members):
            raise ValueError("official_tanach_index_metadata_files_missing")

        all_records: list[dict[str, Any]] = []
        book_summaries: list[dict[str, Any]] = []
        total_counts: collections.Counter[str] = collections.Counter()
        seen_book_numbers: set[int] = set()

        for filename in book_files:
            payload = archive.read(filename)
            records, book_summary = parse_book(filename, payload, archive_sha)
            number = book_summary["book_number"]
            if number in seen_book_numbers:
                raise ValueError(f"duplicate_book_number:{number}")
            seen_book_numbers.add(number)
            all_records.extend(records)
            book_summaries.append(book_summary)
            total_counts.update(book_summary["element_counts"])

    book_summaries.sort(key=lambda item: item["book_number"])
    all_records.sort(key=lambda item: (
        item["book_number"], item["chapter"], item["verse"]
    ))

    if len(book_summaries) != EXPECTED_BOOK_COUNT:
        raise ValueError("source_book_total_mismatch")
    if sum(item["chapter_count"] for item in book_summaries) != EXPECTED_CHAPTER_COUNT:
        raise ValueError("source_chapter_total_mismatch")
    if len(all_records) != EXPECTED_VERSE_COUNT:
        raise ValueError(f"expected_{EXPECTED_VERSE_COUNT}_verses_found_{len(all_records)}")
    if dict(sorted(total_counts.items())) != dict(sorted(EXPECTED_ELEMENT_COUNTS.items())):
        raise ValueError(f"source_element_total_mismatch:{dict(total_counts)}")
    if seen_book_numbers != set(range(1, 40)):
        raise ValueError(f"book_numbers_not_complete_1_to_39:{sorted(seen_book_numbers)}")

    index_path = output_dir / "tanach_us_uxlc_exact_verse_index.jsonl"
    with index_path.open("w", encoding="utf-8", newline="\n") as handle:
        for record in all_records:
            handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")

    summary = {
        "schema_version": "tanach-us-uxlc-exact-verse-index-summary-v1",
        "status": "exact_verse_index_built_source_structure_preserved",
        "source_provider": "Tanach.us Inc.",
        "source_version": SOURCE_VERSION,
        "source_build": SOURCE_BUILD,
        "source_attribution": SOURCE_ATTRIBUTION,
        "source_archive_sha256": archive_sha,
        "source_archive_bytes": len(archive_bytes),
        "unmarked_book_count": len(book_summaries),
        "dh_files_excluded_count": len(dh_files),
        "chapter_count": EXPECTED_CHAPTER_COUNT,
        "verse_count": len(all_records),
        "element_counts": dict(sorted(total_counts.items())),
        "books": book_summaries,
        "book_chapter_verse_order_verified": True,
        "all_verse_fragments_have_sha256": True,
        "ketiv_qere_preserved_as_distinct_elements": True,
        "paragraph_and_special_markers_preserved": True,
        "text_normalized": False,
        "text_flattened": False,
        "sefaria_version_match_assumed": False,
        "training_dataset_created": False,
        "training_started": False,
        "model_weights_changed": False,
        "training_authorized": False,
        "attribution_required": True,
        "note_he": (
            "אינדקס שליפה מדויק מתוך קובצי ה-XML הרשמיים. כל רכיבי הפסוק נשמרו בסדרם; "
            "כתיב/קרי וסימני פרשה וסימנים מיוחדים נשמרו בנפרד. אין הכרעה איזו קריאה להציג, "
            "אין נרמול, אין מאגר אימון ואין שינוי משקולות."
        ),
    }
    (output_dir / "tanach_us_uxlc_exact_verse_index_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    summary = build_index(args.archive.read_bytes(), args.output_dir)
    print(json.dumps({
        key: summary[key] for key in (
            "status", "unmarked_book_count", "dh_files_excluded_count",
            "chapter_count", "verse_count", "element_counts",
            "book_chapter_verse_order_verified",
            "ketiv_qere_preserved_as_distinct_elements",
            "paragraph_and_special_markers_preserved",
            "training_dataset_created", "training_started", "model_weights_changed",
        )
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
