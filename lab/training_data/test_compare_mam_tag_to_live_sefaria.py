import tempfile
import unittest
from pathlib import Path
from compare_mam_tag_to_live_sefaria import (
    TARGETS, html_to_text, normalize, single_text_leaf,
    verify_snapshot_identity, load_csv_segment, TAG_COMMIT_SHA, TAG_OBJECT_SHA,
)

class MamTagLiveComparisonTests(unittest.TestCase):
    def test_normalizer_preserves_hebrew_marks_and_folds_space(self):
        self.assertEqual(normalize("א\u05b0  ב"), normalize("א\u05b0\nב"))
        self.assertNotEqual(normalize("א\u05b0 ב"), normalize("א ב"))

    def test_html_extraction_keeps_inner_text_and_decodes_entities(self):
        self.assertEqual(html_to_text("<big>אב</big><span>ג</span>&nbsp;ד"), "אבג\u00a0ד")

    def test_single_leaf_requires_one_unambiguous_string(self):
        self.assertEqual(single_text_leaf(["abc"]), "abc")
        self.assertIsNone(single_text_leaf(["abc","def"]))
        self.assertIsNone(single_text_leaf([]))

    def test_snapshot_identity_is_exact(self):
        verify_snapshot_identity(TAG_COMMIT_SHA,TAG_OBJECT_SHA,TAG_COMMIT_SHA)
        with self.assertRaises(ValueError):
            verify_snapshot_identity("wrong",TAG_OBJECT_SHA,TAG_COMMIT_SHA)

    def test_csv_segment_and_header_are_selected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            p=root/"MAM-for-Sefaria"/"csv"
            p.mkdir(parents=True)
            (p/"Genesis.csv").write_text(
                "Index Title,Genesis\nVersion Title,Miqra according to the Masorah\n"
                "Language,he\nVersion Source,https://example.org\nVersion Notes,notes\n"
                "Genesis 1:3,אב <b>גד</b>\n",
                encoding="utf-8",
            )
            info=load_csv_segment(root,{"csv":"Genesis.csv","reference":"Genesis 1:3"})
            self.assertEqual(info["csv_version_title"],"Miqra according to the Masorah")
            self.assertEqual(info["_plain_text"],"אב גד")
            self.assertEqual(len(TARGETS),5)

if __name__=="__main__":
    unittest.main()
