import unittest

from inventory_wikimedia_torah_cantillation import (
    IndexRowsParser,
    ParashaLinkParser,
    _clean,
)


class WikimediaMetadataParserTests(unittest.TestCase):
    def test_clean_collapses_whitespace(self):
        self.assertEqual(_clean("  א,א - ב,ג \n "), "א,א - ב,ג")

    def test_parasha_link_discovery_filters_other_sites_and_pages(self):
        parser = ParashaLinkParser()
        parser.feed("""
          <div>
            <a href="/wiki/מקרא_על_פי_המסורה/ויבינו_במקרא/פרשת_בראשית">בראשית</a>
            <a href="/wiki/מקרא_על_פי_המסורה/ויבינו_במקרא/פרשת_נח">נח</a>
            <a href="/wiki/עמוד_ראשי">ראשי</a>
            <a href="https://commons.wikimedia.org/wiki/File:audio.oga">file</a>
          </div>
        """)
        self.assertEqual(
            parser.links,
            [
                "מקרא על פי המסורה/ויבינו במקרא/פרשת בראשית",
                "מקרא על פי המסורה/ויבינו במקרא/פרשת נח",
            ],
        )

    def test_index_rows_capture_audio_reader_melody_pronunciation_and_range(self):
        parser = IndexRowsParser(
            "מקרא על פי המסורה/ויבינו במקרא/פרשת בראשית"
        )
        parser.feed("""
          <h2>ראשון</h2>
          <table>
            <tr>
              <th>קובץ</th><th>הקורא</th><th>מנגינה</th><th>הברה</th><th>פרטים</th>
            </tr>
            <tr>
              <td>
                <a href="https://upload.wikimedia.org/wikipedia/commons/a/a1/test.oga">שמיעה והורדה</a>
                <a href="https://commons.wikimedia.org/wiki/File:Test.oga">(מידע)</a>
              </td>
              <td><a href="/wiki/User:Asael">עשהאל</a></td>
              <td>אשכנזית</td>
              <td>ישראלית</td>
              <td>א,א-ב,ג</td>
            </tr>
          </table>
        """)
        self.assertEqual(len(parser.rows), 1)
        row = parser.rows[0]
        self.assertEqual(row["section"], "ראשון")
        self.assertEqual(row["file_title"], "File:Test.oga")
        self.assertEqual(row["reader_as_indexed"], "עשהאל")
        self.assertEqual(row["melody_as_indexed"], "אשכנזית")
        self.assertEqual(row["pronunciation_as_indexed"], "ישראלית")
        self.assertEqual(row["verse_range_as_indexed"], "א,א-ב,ג")
        self.assertEqual(row["index_reference_status"], "range_declared_by_index")

    def test_missing_verse_range_is_pending_not_inferred(self):
        parser = IndexRowsParser(
            "מקרא על פי המסורה/ויבינו במקרא/פרשת בראשית"
        )
        parser.feed("""
          <h2>מפטיר</h2>
          <table><tr>
            <td><a href="https://upload.wikimedia.org/wikipedia/commons/a/a1/test.oga">audio</a>
                <a href="https://commons.wikimedia.org/wiki/File:Test.oga">info</a></td>
            <td>עשהאל</td><td>אשכנזית</td><td>ישראלית</td><td></td>
          </tr></table>
        """)
        self.assertEqual(len(parser.rows), 1)
        self.assertEqual(parser.rows[0]["verse_range_as_indexed"], "")
        self.assertEqual(parser.rows[0]["index_reference_status"], "pending_exact_range")

    def test_non_audio_rows_are_ignored(self):
        parser = IndexRowsParser(
            "מקרא על פי המסורה/ויבינו במקרא/פרשת בראשית"
        )
        parser.feed("""
          <h2>ראשון</h2>
          <table><tr>
            <td><a href="https://commons.wikimedia.org/wiki/File:Picture.jpg">מידע</a></td>
            <td>עשהאל</td><td>אשכנזית</td><td>ישראלית</td><td>א,א-ב,ג</td>
          </tr></table>
        """)
        self.assertEqual(parser.rows, [])


if __name__ == "__main__":
    unittest.main()
