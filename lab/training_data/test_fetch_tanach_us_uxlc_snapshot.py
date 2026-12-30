import io
import sys
import unittest
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch_tanach_us_uxlc_snapshot import (
    EXPECTED_DH_BOOK_COUNT,
    EXPECTED_UNMARKED_BOOK_COUNT,
    classify_xml_files,
    inspect_xml_book,
    sha256,
)


def make_archive_names():
    books = [f"Book{i}.xml" for i in range(EXPECTED_UNMARKED_BOOK_COUNT)]
    dh = [f"Book{i}.DH.xml" for i in range(EXPECTED_DH_BOOK_COUNT)]
    return books + dh + ["TanachHeader.xml", "TanachIndex.xml", "License.txt", "Publisher.txt"]


class SnapshotTests(unittest.TestCase):
    def test_classifier_separates_unmarked_and_dh_files(self):
        result = classify_xml_files(make_archive_names())
        self.assertEqual(len(result["unmarked_books"]), 39)
        self.assertEqual(len(result["dh_files_excluded_from_text_corpus"]), 5)
        self.assertEqual(set(result["metadata_files"]), {"TanachHeader.xml", "TanachIndex.xml"})

    def test_classifier_rejects_missing_xml_file(self):
        names = make_archive_names()
        names.remove("Book0.xml")
        with self.assertRaisesRegex(ValueError, "expected_46_xml_files"):
            classify_xml_files(names)

    def test_classifier_rejects_missing_dh_file(self):
        names = make_archive_names()
        names.remove("Book0.DH.xml")
        with self.assertRaisesRegex(ValueError, "expected_46_xml_files"):
            classify_xml_files(names)

    def test_text_tag_ancestry_and_counts_are_recorded(self):
        xml = b"""<?xml version="1.0" encoding="UTF-8"?>
        <TEI><text><body><div type="chapter" n="1"><ab n="1">
        <w>word</w><k>ketiv</k><q>qere</q></ab></div></body></text></TEI>"""
        result = inspect_xml_book("Genesis.xml", xml)
        self.assertEqual(result["root_tag"], "TEI")
        self.assertEqual(result["w_count"], 1)
        self.assertEqual(result["k_count"], 1)
        self.assertEqual(result["q_count"], 1)
        self.assertEqual(result["first_text_ancestor_path"][-2]["tag"], "ab")

    def test_sha256_is_stable(self):
        self.assertEqual(
            sha256(b"Tanach.us"),
            "18a463e33ea68635cf45c76d233f57bbe8c670384e326263001bd78f820a0526"
        )


if __name__ == "__main__":
    unittest.main()
