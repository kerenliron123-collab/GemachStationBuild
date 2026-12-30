import unittest

from inventory_wikimedia_torah_cantillation import (
    IndexPageLinkParser,
    WikitextMappingParser,
    _clean,
    classify_index_details,
)


class WikimediaMetadataParserTests(unittest.TestCase):
    def test_clean_collapses_whitespace_and_direction_marks(self):
        self.assertEqual(_clean("  א,א - ב,ג‎ \n "), "א,א - ב,ג")

    def test_index_page_discovery_includes_parasha_calendar_and_books(self):
        parser = IndexPageLinkParser()
        parser.feed("""
          <div>
            <a href="/wiki/מקרא_על_פי_המסורה/ויבינו_במקרא/פרשת_בראשית">בראשית</a>
            <a href="/wiki/מקרא_על_פי_המסורה/ויבינו_במקרא/ראש_חודש">ראש חודש</a>
            <a href="/wiki/מקרא_על_פי_המסורה/ויבינו_במקרא/יהושע">יהושע</a>
            <a href="/wiki/מקרא_על_פי_המסורה/ויבינו_במקרא/תהלים">תהלים</a>
            <a href="/wiki/ויבינו_במקרא">דף אב</a>
            <a href="/wiki/עמוד_ראשי">ראשי</a>
            <a href="https://commons.wikimedia.org/wiki/File:audio.oga">file</a>
          </div>
        """)
        self.assertEqual(
            parser.links,
            [
                "מקרא על פי המסורה/ויבינו במקרא/פרשת בראשית",
                "מקרא על פי המסורה/ויבינו במקרא/ראש חודש",
                "מקרא על פי המסורה/ויבינו במקרא/יהושע",
                "מקרא על פי המסורה/ויבינו במקרא/תהלים",
            ],
        )

    def test_wikitext_template_maps_file_and_reference_fields(self):
        wikitext = """
{{תבנית:ויבינו במקרא/פרשת השבוע|בראשית}}
==ראשון==
הערה על חלוקת העלייה.
{{קובץ טעמים|Aa Genesis Bereshit-1 Asael Ashkenaz.oga|עשהאל|אשכנזית|אשכנזית|א,א-ב,ג}}
{{קובץ טעמים|Aa Genesis Bereshit-1 Asael.oga|עשהאל|אשכנזית|ישראלית|א,א-ב,ג}}
==שני==
{{קובץ טעמים|Aa Genesis Bereshit-2 Nahum.oga|Nahum|אשכנזית|אשכנזית|ב,ד-יט}}
"""
        rows = WikitextMappingParser(
            "מקרא על פי המסורה/ויבינו במקרא/פרשת בראשית"
        ).parse(wikitext)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["section"], "ראשון")
        self.assertEqual(rows[0]["file_title"], "File:Aa Genesis Bereshit-1 Asael Ashkenaz.oga")
        self.assertEqual(rows[0]["reader_as_indexed"], "עשהאל")
        self.assertEqual(rows[0]["melody_as_indexed"], "אשכנזית")
        self.assertEqual(rows[0]["pronunciation_as_indexed"], "אשכנזית")
        self.assertEqual(rows[0]["verse_range_as_indexed"], "א,א-ב,ג")
        self.assertEqual(rows[0]["index_reference_status"], "single_explicit_verse_span")
        self.assertEqual(rows[0]["extracted_verse_spans"][0]["end_chapter"], "ב")
        self.assertEqual(rows[1]["section"], "ראשון")
        self.assertEqual(rows[2]["section"], "שני")

    def test_h3_section_is_preserved_under_h2(self):
        wikitext = """
==מנחה לשבת, שני וחמישי==
===כהן===
{{קובץ טעמים|Aa Genesis Bereshit-0a-Kohen Asael.oga|עשהאל|אשכנזית|ישראלית|}}
"""
        rows = WikitextMappingParser(
            "מקרא על פי המסורה/ויבינו במקרא/פרשת בראשית"
        ).parse(wikitext)
        self.assertEqual(rows[0]["section"], "מנחה לשבת, שני וחמישי > כהן")
        self.assertEqual(rows[0]["verse_range_as_indexed"], "")
        self.assertEqual(rows[0]["index_reference_status"], "missing_index_details")

    def test_detail_classifier_distinguishes_ranges_from_notes(self):
        kind, spans = classify_index_details("א,א-ב,ג")
        self.assertEqual(kind, "single_explicit_verse_span")
        self.assertEqual(len(spans), 1)

        kind, spans = classify_index_details("נדר וקיומו (א,א-ב,כא); 49 פסוקים.")
        self.assertEqual(kind, "embedded_verse_span_in_notes")
        self.assertEqual(spans[0]["end_chapter"], "ב")

        kind, spans = classify_index_details("נבואת פורענות (ב,כב-לו); התגלות (ג,א-כא); יום פקודה (ד,א-כב)")
        self.assertEqual(kind, "multiple_explicit_verse_spans")
        self.assertEqual(len(spans), 3)

        kind, spans = classify_index_details("פרק א'")
        self.assertEqual(kind, "chapter_unit_or_chapter_range")
        self.assertEqual(spans, [])

        kind, spans = classify_index_details("עד סוף עובדיה")
        self.assertEqual(kind, "descriptive_boundary_only")
        self.assertEqual(spans, [])

        kind, spans = classify_index_details("מנגינה מיוחדת לפרק ג'")
        self.assertEqual(kind, "chapter_unit_or_chapter_range")
        self.assertEqual(spans, [])

    def test_empty_index_details_are_not_marked_as_exact_reference(self):
        kind, spans = classify_index_details("")
        self.assertEqual(kind, "missing_index_details")
        self.assertEqual(spans, [])

    def test_index_collection_types_distinguish_tanakh_sections(self):
        self.assertEqual(
            WikitextMappingParser("מקרא על פי המסורה/ויבינו במקרא/ספר שמואל").collection_type,
            "neviim",
        )
        self.assertEqual(
            WikitextMappingParser("מקרא על פי המסורה/ויבינו במקרא/מגילת רות").collection_type,
            "ketuvim",
        )
        self.assertEqual(
            WikitextMappingParser("מקרא על פי המסורה/ויבינו במקרא/ספר בראשית").collection_type,
            "torah_book_index",
        )
        self.assertEqual(
            WikitextMappingParser("מקרא על פי המסורה/ויבינו במקרא/פרשות מחוברות").collection_type,
            "weekly_parasha_combined",
        )
        self.assertEqual(
            WikitextMappingParser("מקרא על פי המסורה/ויבינו במקרא/ראש חודש").collection_type,
            "calendar_reading",
        )

    def test_template_with_direction_mark_in_filename_is_normalized(self):
        wikitext = (
            "==ראשון== {{קובץ טעמים|Aa Genesis Bereshit-1 Itamar Malka.oga‎"
            "|איתמר מלכא|נוסח מרוקו|ישראלית|א,א-יג}}"
        )
        rows = WikitextMappingParser(
            "מקרא על פי המסורה/ויבינו במקרא/פרשת בראשית"
        ).parse(wikitext)
        self.assertEqual(
            rows[0]["file_title"],
            "File:Aa Genesis Bereshit-1 Itamar Malka.oga",
        )

    def test_non_mapping_templates_are_ignored(self):
        wikitext = """
{{קובץ טעמים2}}
{{תבנית:ויבינו במקרא/פרשת השבוע|בראשית}}
"""
        rows = WikitextMappingParser(
            "מקרא על פי המסורה/ויבינו במקרא/פרשת בראשית"
        ).parse(wikitext)
        self.assertEqual(rows, [])


if __name__ == "__main__":
    unittest.main()
