import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_tanach_us_uxlc_exact_verse_index import (
    EXPECTED_ARCHIVE_SHA256,
    build_index,
    parse_book,
)


BOOK_FIXTURE = """<?xml version="1.0" encoding="UTF-8"?>
<Tanach>
  <text><body><book>
    <names>
      <name>Genesis</name><abbrev>Gen</abbrev><number>1</number>
      <filename>Genesis</filename><hebrewname>בראשית</hebrewname>
    </names>
    <c n="1">
      <v n="1"><w>בְּרֵאשִׁ֖ית</w><k>כתיב</k><q>קרי</q><pe /></v>
      <vs>1</vs>
    </c>
    <cs>1</cs>
  </book></body></text>
</Tanach>
"""


class ExactVerseIndexTests(unittest.TestCase):
    def test_parser_preserves_ketiv_qere_and_parasha_markers(self):
        records, summary = parse_book("Books/Genesis.xml", BOOK_FIXTURE.encode("utf-8"), "a" * 64)
        self.assertEqual(len(records), 1)
        record = records[0]
        self.assertEqual(record["reference_he"], "בראשית 1:1")
        self.assertEqual(
            [item["tag"] for item in record["elements"]],
            ["w", "k", "q", "pe"],
        )
        self.assertEqual(record["elements"][0]["text"], "בְּרֵאשִׁ֖ית")
        self.assertEqual(record["elements"][1]["text"], "כתיב")
        self.assertEqual(record["elements"][2]["text"], "קרי")
        self.assertEqual(record["variant_status"], "ketiv_qere_present_preserved_separately")
        self.assertIn("<k>כתיב</k><q>קרי</q><pe", record["verse_xml"])
        self.assertEqual(record["source_archive_sha256"], "a" * 64)
        self.assertFalse(record["text_normalized"])
        self.assertFalse(record["text_flattened"])
        self.assertFalse(record["training_authorized"])
        self.assertEqual(summary["element_counts"], {"k": 1, "pe": 1, "q": 1, "w": 1})

    def test_parser_preserves_nested_xml_markers_and_tail_text(self):
        fixture = BOOK_FIXTURE.replace(
            "<w>בְּרֵאשִׁ֖ית</w>",
            "<w>לפני<x>t</x>אחרי</w>",
        )
        records, _ = parse_book("Books/Genesis.xml", fixture.encode("utf-8"), "b" * 64)
        word = records[0]["elements"][0]
        self.assertEqual(word["text"], "לפני")
        self.assertEqual(word["children"][0]["tag"], "x")
        self.assertEqual(word["children"][0]["text"], "t")
        self.assertEqual(word["children"][0]["tail"], "אחרי")

    def test_parser_rejects_nonsequential_verse_numbers(self):
        fixture = BOOK_FIXTURE.replace('<v n="1">', '<v n="2">')
        with self.assertRaisesRegex(ValueError, "verse_order_error"):
            parse_book("Books/Genesis.xml", fixture.encode("utf-8"), "c" * 64)

    def test_parser_rejects_unknown_direct_verse_markup(self):
        fixture = BOOK_FIXTURE.replace('</v>', '<unknown /> </v>')
        with self.assertRaisesRegex(ValueError, "unknown_verse_children"):
            parse_book("Books/Genesis.xml", fixture.encode("utf-8"), "d" * 64)

    def test_parser_rejects_chapter_verse_count_mismatch(self):
        fixture = BOOK_FIXTURE.replace('<vs>1</vs>', '<vs>2</vs>')
        with self.assertRaisesRegex(ValueError, "verse_count_mismatch"):
            parse_book("Books/Genesis.xml", fixture.encode("utf-8"), "e" * 64)

    def test_index_builder_rejects_unverified_source_archive(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "source_archive_integrity_mismatch"):
                build_index(b"not the official archive", Path(temp))

    def test_published_source_hash_constant_is_64_hex_characters(self):
        self.assertEqual(len(EXPECTED_ARCHIVE_SHA256), 64)
        self.assertTrue(all(char in "0123456789abcdef" for char in EXPECTED_ARCHIVE_SHA256))


if __name__ == "__main__":
    unittest.main()
