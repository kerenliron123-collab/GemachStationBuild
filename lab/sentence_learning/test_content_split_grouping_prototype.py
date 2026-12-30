import unittest

from content_split_grouping_prototype import (
    assert_group_split_isolation,
    build_content_groups,
    find_cross_split_group_collisions,
    normalize_content,
)


class NormalizationTests(unittest.TestCase):
    def test_hebrew_marks_punctuation_and_html_entities_normalize(self):
        self.assertEqual(
            normalize_content("בְּרֵאשִׁ֖ית, אָמֵן! &amp; אַבְרָהָם"),
            normalize_content("בראשית אמן אברהם"),
        )

    def test_nfkc_compatibility_characters_normalize(self):
        self.assertEqual(normalize_content("ＡＢＣ"), normalize_content("abc"))

    def test_word_boundaries_are_preserved(self):
        self.assertNotEqual(normalize_content("אב גד"), normalize_content("אבגד"))


class GlobalGroupingTests(unittest.TestCase):
    def test_same_normalized_text_groups_across_references_without_losing_provenance(self):
        rows = [
            {"record_id": "r1", "work": "II Samuel", "reference": "22:10", "text": "בְּרֵאשִׁ֖ית, בָּרָא"},
            {"record_id": "r2", "work": "Psalms", "reference": "18:10", "text": "בראשית ברא"},
        ]
        groups = build_content_groups(rows)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["record_count"], 2)
        self.assertEqual(
            [(m["work"], m["reference"]) for m in groups[0]["members"]],
            [("II Samuel", "22:10"), ("Psalms", "18:10")],
        )

    def test_group_ids_and_member_order_are_independent_of_input_order(self):
        rows = [
            {"record_id": "b", "reference": "B", "text": "נוסח שני"},
            {"record_id": "a", "reference": "A", "text": "נוסח אחד"},
            {"record_id": "c", "reference": "C", "text": "נוסח, שני"},
        ]
        self.assertEqual(build_content_groups(rows), build_content_groups(list(reversed(rows))))

    def test_distinct_content_is_not_merged(self):
        rows = [
            {"record_id": "r1", "text": "אב גד"},
            {"record_id": "r2", "text": "אבגד"},
        ]
        self.assertEqual(len(build_content_groups(rows)), 2)

    def test_duplicate_ids_and_unusable_text_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "duplicate record_id"):
            build_content_groups([
                {"record_id": "same", "text": "א"},
                {"record_id": "same", "text": "ב"},
            ])
        with self.assertRaisesRegex(ValueError, "empty after normalization"):
            build_content_groups([{"record_id": "blank", "text": "—"}])


class SplitIsolationTests(unittest.TestCase):
    def setUp(self):
        self.groups = build_content_groups([
            {"record_id": "train-copy", "work": "Work A", "reference": "1:1", "text": "אותו נוסח מדויק"},
            {"record_id": "blind-copy", "work": "Work B", "reference": "2:4", "text": "אותו נוסח, מדויק"},
            {"record_id": "val-only", "text": "נוסח אחר"},
        ])

    def test_cross_split_assignment_is_reported(self):
        collisions = find_cross_split_group_collisions(
            self.groups,
            {"train-copy": "train", "blind-copy": "blind", "val-only": "validation"},
        )
        self.assertEqual(len(collisions), 1)
        self.assertEqual(collisions[0]["splits"], ["blind", "train"])
        self.assertEqual(collisions[0]["record_ids"], ["blind-copy", "train-copy"])

    def test_same_group_in_one_split_passes(self):
        assert_group_split_isolation(
            self.groups,
            {"train-copy": "train", "blind-copy": "train", "val-only": "validation"},
        )

    def test_missing_assignment_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "no split assignment"):
            find_cross_split_group_collisions(self.groups, {"train-copy": "train", "val-only": "validation"})


if __name__ == "__main__":
    unittest.main()
