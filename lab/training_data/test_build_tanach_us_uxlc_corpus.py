from __future__ import annotations

import unittest

from build_tanach_us_uxlc_corpus import (
    assign_group_splits,
    expand_exclusions_by_holdout_targets,
    parse_reference,
    reserve_blind_holdout_chapters,
)


class TanachCorpusPreparationTests(unittest.TestCase):
    def test_parse_reference_uses_canonical_book_chapter_verse(self):
        self.assertEqual(parse_reference("Genesis 1:1"), ("Genesis", 1, 1))

    def test_reserve_entire_chapter_for_every_eligible_tanakh_holdout(self):
        records = [
            {"reference_en":"Genesis 1:1","book_number":1,"chapter":1,"verse":1},
            {"reference_en":"Genesis 1:2","book_number":1,"chapter":1,"verse":2},
            {"reference_en":"Genesis 2:1","book_number":1,"chapter":2,"verse":1},
            {"reference_en":"Isaiah 11:14","book_number":10,"chapter":11,"verse":14},
        ]
        permissions = {"permissions":[
            {"private_blind_holdout_eligible":True,"blind_evaluation_allowed":True,
             "domain":"tanakh","permission_status":"approved","sft_eligible":False,
             "lora_eligible":False,"source_id":"blind-gen-1-1","reference":"Genesis 1:1",
             "source_text_sha256":"a"*64},
            {"private_blind_holdout_eligible":True,"blind_evaluation_allowed":True,
             "domain":"tanakh","permission_status":"approved","sft_eligible":False,
             "lora_eligible":False,"source_id":"blind-isa-11-14","reference":"Isaiah 11:14",
             "source_text_sha256":"b"*64},
            {"private_blind_holdout_eligible":True,"blind_evaluation_allowed":True,
             "domain":"rambam","permission_status":"approved","source_id":"blind-other"},
        ]}
        groups, rows, fingerprint, eligible_count = reserve_blind_holdout_chapters(records, permissions)
        self.assertEqual(groups, {(1,1),(10,11)})
        self.assertEqual(len(rows), 2)
        self.assertEqual(eligible_count, 3)
        self.assertEqual(len(fingerprint), 64)

    def test_duplicate_xml_targets_in_holdout_reserve_other_chapter_groups(self):
        records = [
            {"book_number":1,"chapter":1,"verse_xml_sha256":"a"},
            {"book_number":2,"chapter":2,"verse_xml_sha256":"a"},
            {"book_number":2,"chapter":3,"verse_xml_sha256":"b"},
            {"book_number":3,"chapter":4,"verse_xml_sha256":"c"},
        ]
        excluded, hashes, duplicate_groups = expand_exclusions_by_holdout_targets(records, {(1,1)})
        self.assertEqual(excluded, {(1,1),(2,2)})
        self.assertEqual(hashes, {"a"})
        self.assertEqual(duplicate_groups, {(2,2)})

    def test_identical_xml_targets_are_kept_in_one_split_component(self):
        records = []
        for book in (1,2,3,4):
            for chapter in range(1,5):
                row = {"book_number":book,"chapter":chapter,"verse_xml_sha256":f"{book}:{chapter}"}
                records.append(row)
        # A byte-identical XML target shared across chapters couples their components.
        records[0]["verse_xml_sha256"] = "duplicate-target"
        records[4]["verse_xml_sha256"] = "duplicate-target"
        assignment, train_groups, validation_groups = assign_group_splits(records, set())
        self.assertEqual(assignment[(1,1)], assignment[(2,1)])
        self.assertTrue(train_groups.isdisjoint(validation_groups))
        self.assertEqual(set(assignment), train_groups | validation_groups)

    def test_transitive_duplicate_xml_targets_form_one_split_component(self):
        records = []
        for book in (1,2,3,4,5):
            for chapter in range(1,5):
                records.append({"book_number":book,"chapter":chapter,
                                "verse_xml_sha256":f"unique-{book}-{chapter}"})
        # A shares with B, and B shares with C: all three chapter groups must stay together.
        records[0]["verse_xml_sha256"] = "shared-ab"
        records[4]["verse_xml_sha256"] = "shared-ab"
        records.append({"book_number":2,"chapter":1,"verse_xml_sha256":"shared-bc"})
        records.append({"book_number":3,"chapter":1,"verse_xml_sha256":"shared-bc"})
        assignment, train_groups, validation_groups = assign_group_splits(records, set())
        self.assertEqual(assignment[(1,1)], assignment[(2,1)])
        self.assertEqual(assignment[(2,1)], assignment[(3,1)])
        self.assertEqual(assignment[(1,1)], assignment[(3,1)])
        self.assertTrue(train_groups.isdisjoint(validation_groups))

    def test_group_split_is_deterministic_and_disjoint_without_optional_hashes(self):
        # Missing optional hashes must not be treated as one shared XML target.
        records = []
        for book in (1,2,3):
            for chapter in range(1,7):
                records.append({"book_number":book,"chapter":chapter})
        assignment1, train1, val1 = assign_group_splits(records, {(1,1)})
        assignment2, train2, val2 = assign_group_splits(records, {(1,1)})
        self.assertEqual(assignment1, assignment2)
        self.assertEqual(train1, train2)
        self.assertEqual(val1, val2)
        self.assertTrue(train1.isdisjoint(val1))
        self.assertIn(2, {book for book, _ in val1})
        self.assertTrue(all(group != (1,1) for group in assignment1))

    def test_rejects_missing_holdout_reference(self):
        permissions = {"permissions":[{
            "private_blind_holdout_eligible":True,"blind_evaluation_allowed":True,
            "domain":"tanakh","permission_status":"approved","sft_eligible":False,
            "lora_eligible":False,"source_id":"blind-missing","reference":"Job 1:1",
            "source_text_sha256":"c"*64,
        }]}
        with self.assertRaisesRegex(ValueError, "blind_holdout_reference_not_in_uxlc_index"):
            reserve_blind_holdout_chapters([], permissions)


if __name__ == "__main__":
    unittest.main()
