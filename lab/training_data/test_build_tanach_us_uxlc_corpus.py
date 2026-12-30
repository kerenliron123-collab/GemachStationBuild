from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from build_tanach_us_uxlc_corpus import (
    assign_group_splits,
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

    def test_group_split_is_deterministic_and_disjoint(self):
        records = []
        for book in (1,2,3):
            for chapter in range(1,7):
                records.append({"book_number":book,"chapter":chapter})
        assignment1, train1, val1 = assign_group_splits(records, {(1,1)})
        assignment2, train2, val2 = assign_group_splits(records, {(1,1)})
        self.assertEqual(assignment1, assignment2)
        self.assertEqual(train1, train2)
        self.assertEqual(val1, val2)
        self.assertFalse(train1 & val1)
        self.assertIn(2, {book for book, _ in val1})
        self.assertTrue(all((book, chapter) != (1,1) for book, chapter in assignment1))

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
