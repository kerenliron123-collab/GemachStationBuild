#!/usr/bin/env python3
"""Compare Sefaria Tanach-with-Text-Only candidate verses to pinned UXLC XML."""
from __future__ import annotations
import argparse
import json
import re
import unicodedata
import zipfile
from pathlib import Path
from typing import Any
import xml.etree.ElementTree as ET

BOOK_FILES = {
    "Amos": "Amos.xml",
    "Daniel": "Daniel.xml",
    "Deuteronomy": "Deuteronomy.xml",
    "Ecclesiastes": "Ecclesiastes.xml",
    "Esther": "Esther.xml",
    "Exodus": "Exodus.xml",
    "Ezekiel": "Ezekiel.xml",
    "Ezra": "Ezra.xml",
    "Genesis": "Genesis.xml",
    "Habakkuk": "Habakkuk.xml",
    "Haggai": "Haggai.xml",
    "Hosea": "Hosea.xml",
    "I Chronicles": "Chronicles_1.xml",
    "I Kings": "Kings_1.xml",
    "I Samuel": "Samuel_1.xml",
    "Isaiah": "Isaiah.xml",
    "Jeremiah": "Jeremiah.xml",
    "Job": "Job.xml",
    "Joel": "Joel.xml",
    "Jonah": "Jonah.xml",
    "Joshua": "Joshua.xml",
    "Judges": "Judges.xml",
    "II Chronicles": "Chronicles_2.xml",
    "II Kings": "Kings_2.xml",
    "II Samuel": "Samuel_2.xml",
    "Lamentations": "Lamentations.xml",
    "Leviticus": "Leviticus.xml",
    "Malachi": "Malachi.xml",
    "Micah": "Micah.xml",
    "Nahum": "Nahum.xml",
    "Nehemiah": "Nehemiah.xml",
    "Numbers": "Numbers.xml",
    "Obadiah": "Obadiah.xml",
    "Proverbs": "Proverbs.xml",
    "Psalms": "Psalms.xml",
    "Ruth": "Ruth.xml",
    "Song of Songs": "Song_of_Songs.xml",
    "Zechariah": "Zechariah.xml",
    "Zephaniah": "Zephaniah.xml",
}

def normalize_consonantal_text(value: str) -> str:
    """Drop Hebrew marks and invisible joiners; retain letters within each word."""
    value = unicodedata.normalize("NFD", value)
    output: list[str] = []
    for char in value:
        code = ord(char)
        category = unicodedata.category(char)
        if 0x05D0 <= code <= 0x05EA:
            output.append(char)
        elif code in (0x05BE, 0x05C0):
            output.append(" ")
        elif char.isspace():
            output.append(" ")
        elif category.startswith("M") or category == "Cf":
            # Includes niqqud, cantillation, meteg, and U+034F CGJ.
            continue
        else:
            output.append(" ")
    return " ".join("".join(output).split())

def consonantal_letter_stream(value: str) -> str:
    """Return only consonant letters, ignoring spaces/word and verse boundaries."""
    return normalize_consonantal_text(value).replace(" ", "")

def read_candidates(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path.name}:{line_no}: invalid JSON: {exc}") from exc
        if isinstance(row, dict) and row.get("source_group_id") == "tanach-full-book":
            rows.append(row)
    return rows

def _plain_xml_node_text(node: ET.Element) -> str:
    """Read TEI text while dropping <x> transcription/control markers."""
    pieces = [node.text or ""]
    for child in list(node):
        if child.tag != "x":
            pieces.append(_plain_xml_node_text(child))
        pieces.append(child.tail or "")
    return "".join(pieces)

def xml_verse_text(verse: ET.Element) -> str:
    """Read words plus both ketiv (<k>) and qere (<q>) in source order."""
    token_tags = {"w", "k", "q"}
    tokens = [
        _plain_xml_node_text(child)
        for child in list(verse)
        if child.tag in token_tags
    ]
    return " ".join(token for token in tokens if token.strip())

def xml_book_verses(archive: zipfile.ZipFile, filename: str) -> list[list[str]]:
    member = f"Books/{filename}"
    try:
        root = ET.fromstring(archive.read(member))
    except KeyError as exc:
        raise ValueError(f"Missing publisher XML book file: {member}") from exc
    book = root.find("./tanach/book")
    if book is None:
        raise ValueError(f"Invalid UXLC XML layout in {member}: missing tanach/book")
    chapters: list[list[str]] = []
    for chapter in book.findall("./c"):
        verses = []
        for verse in chapter.findall("./v"):
            verses.append(xml_verse_text(verse))
        chapters.append(verses)
    return chapters

def compare_book(candidate: dict[str, Any], archive: zipfile.ZipFile) -> dict[str, Any]:
    ref = candidate["reference"]
    filename = BOOK_FILES[ref]
    expected = candidate.get("source_text_structure")
    if not isinstance(expected, list):
        raise ValueError(f"{ref}: missing nested source_text_structure")
    actual = xml_book_verses(archive, filename)
    book_report = {
        "reference": ref,
        "xml_file": f"Books/{filename}",
        "candidate_sha256": candidate.get("source_text_sha256"),
        "candidate_chapters": len(expected),
        "xml_chapters": len(actual),
        "candidate_verses": sum(len(ch) if isinstance(ch, list) else 0 for ch in expected),
        "xml_verses": sum(len(ch) for ch in actual),
        "matched_verses_after_mark_normalization": 0,
        "mismatched_verses": 0,
        "structure_mismatches": [],
        "text_mismatch_samples": [],
    }
    for ci in range(max(len(expected), len(actual))):
        exp_ch = expected[ci] if ci < len(expected) else []
        act_ch = actual[ci] if ci < len(actual) else []
        if not isinstance(exp_ch, list):
            book_report["structure_mismatches"].append({"chapter": ci + 1, "problem": "candidate chapter is not an array"})
            continue
        if len(exp_ch) != len(act_ch):
            book_report["structure_mismatches"].append({
                "chapter": ci + 1,
                "candidate_verse_count": len(exp_ch),
                "xml_verse_count": len(act_ch),
            })
        for vi in range(max(len(exp_ch), len(act_ch))):
            candidate_verse = exp_ch[vi] if vi < len(exp_ch) else ""
            xml_verse = act_ch[vi] if vi < len(act_ch) else ""
            c_norm = normalize_consonantal_text(candidate_verse if isinstance(candidate_verse, str) else "")
            x_norm = normalize_consonantal_text(xml_verse)
            if c_norm == x_norm:
                book_report["matched_verses_after_mark_normalization"] += 1
            else:
                book_report["mismatched_verses"] += 1
                if len(book_report["text_mismatch_samples"]) < 8:
                    book_report["text_mismatch_samples"].append({
                        "reference": f"{ref} {ci + 1}:{vi + 1}",
                        "candidate": c_norm[:240],
                        "uxlc": x_norm[:240],
                    })
    candidate_stream = consonantal_letter_stream(" ".join(
        verse for chapter in expected if isinstance(chapter, list)
        for verse in chapter if isinstance(verse, str)
    ))
    xml_stream = consonantal_letter_stream(" ".join(
        verse for chapter in actual for verse in chapter
    ))
    book_report["candidate_consonantal_stream_sha256"] = __import__("hashlib").sha256(candidate_stream.encode("utf-8")).hexdigest()
    book_report["xml_consonantal_stream_sha256"] = __import__("hashlib").sha256(xml_stream.encode("utf-8")).hexdigest()
    book_report["full_book_consonantal_stream_exact_match"] = candidate_stream == xml_stream
    book_report["full_book_consonantal_stream_candidate_length"] = len(candidate_stream)
    book_report["full_book_consonantal_stream_xml_length"] = len(xml_stream)
    if candidate_stream != xml_stream:
        prefix = 0
        limit = min(len(candidate_stream), len(xml_stream))
        while prefix < limit and candidate_stream[prefix] == xml_stream[prefix]:
            prefix += 1
        suffix = 0
        max_suffix = min(len(candidate_stream) - prefix, len(xml_stream) - prefix)
        while suffix < max_suffix and candidate_stream[-(suffix + 1)] == xml_stream[-(suffix + 1)]:
            suffix += 1
        candidate_end = len(candidate_stream) - suffix if suffix else len(candidate_stream)
        xml_end = len(xml_stream) - suffix if suffix else len(xml_stream)
        book_report["consonantal_sequence_diff_samples"] = [{
            "operation": "middle_sequence_difference",
            "common_prefix_length": prefix,
            "common_suffix_length": suffix,
            "candidate_fragment": candidate_stream[prefix:candidate_end][:120],
            "xml_fragment": xml_stream[prefix:xml_end][:120],
        }]
    else:
        book_report["consonantal_sequence_diff_samples"] = []
    return book_report

def compare(candidates: list[dict[str, Any]], archive_path: Path) -> dict[str, Any]:
    by_ref = {row.get("reference"): row for row in candidates}
    if len(by_ref) != len(candidates):
        raise ValueError("Duplicate full-book Tanach candidate reference.")
    if set(by_ref) != set(BOOK_FILES):
        raise ValueError(
            f"Full-book reference set mismatch: missing={sorted(set(BOOK_FILES)-set(by_ref))}, "
            f"extra={sorted(set(by_ref)-set(BOOK_FILES))}"
        )
    with zipfile.ZipFile(archive_path) as archive:
        reports = [compare_book(by_ref[ref], archive) for ref in sorted(BOOK_FILES)]
    matched = sum(x["matched_verses_after_mark_normalization"] for x in reports)
    mismatched = sum(x["mismatched_verses"] for x in reports)
    structural = sum(len(x["structure_mismatches"]) for x in reports)
    sequence_mismatch_books = [x["reference"] for x in reports if not x["full_book_consonantal_stream_exact_match"]]
    sequence_match_books = len(reports) - len(sequence_mismatch_books)
    status = (
        "all_full_book_consonantal_streams_match"
        if not sequence_mismatch_books
        else "consonantal_letter_sequence_differences_found_pending_review"
    )
    return {
        "schema_version": "tanach-sefaria-candidate-vs-uxlc-comparison-v1",
        "status": status,
        "compared_book_count": len(reports),
        "matched_verses_after_mark_normalization": matched,
        "mismatched_verses": mismatched,
        "chapter_structure_mismatch_count": structural,
        "full_book_consonantal_sequence_match_count": sequence_match_books,
        "full_book_consonantal_sequence_mismatch_count": len(sequence_mismatch_books),
        "books_with_consonantal_sequence_mismatches": sequence_mismatch_books,
        "normalization": "Read w/k/q tokens in source order (ketiv then qere where encoded), drop x control notes, then normalize to Hebrew consonantal words. Vowels, cantillation, maqaf, paseq and punctuation are excluded.",
        "interpretation": "Verse-level matching preserves word boundaries. Full-book consonantal stream matching ignores spaces, word, verse and chapter boundaries; it checks only the ordered consonantal letters, including both encoded ketiv/qere forms. Neither measure verifies vocalization, cantillation, typography, editorial notes, nor training permission.",
        "books": reports,
        "training_authorized_count": 0,
        "dataset_created": False,
        "training_started": False,
        "model_weights_changed": False,
        "blind_test_accessed": False,
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = compare(read_candidates(args.input), args.archive)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
