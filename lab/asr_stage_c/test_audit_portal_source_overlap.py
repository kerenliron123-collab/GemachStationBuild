import csv
import json
import tempfile
import unittest
from pathlib import Path

from audit_portal_source_overlap import audit_overlap, collect_old, inspect_new_row


class PortalOverlapAuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.train = self.root / "train.tsv"
        self.val = self.root / "val.tsv"
        self.test = self.root / "test.jsonl"
        self.new = self.root / "new.jsonl"
        self.old_import = self.root / "portal_gemara.jsonl"

        for path, rows in (
            (self.train, [{"dataset":"old-dataset","source":"recording-A","recording_hash":"a"*20}]),
            (self.val, [{"dataset":"old-dataset","source":"recording-B","recording_hash":"b"*20}]),
        ):
            with path.open("w",encoding="utf-8",newline="") as f:
                writer=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter="\t")
                writer.writeheader()
                writer.writerows(rows)
        self.write_jsonl(self.test, [{
            "id":"old-test","dataset":"old-dataset","source":"recording-C",
            "recording_hash":"c"*20,"source_entry_id":"entry-legacy"
        }])

    def tearDown(self):
        self.tmp.cleanup()

    @staticmethod
    def write_jsonl(path, rows):
        path.write_text("".join(json.dumps(row)+"\n" for row in rows),encoding="utf-8")

    def old(self, import_path=None):
        return collect_old({"train":self.train,"validation":self.val,"test":self.test}, import_path=import_path)

    def test_requires_all_three_old_splits(self):
        with self.assertRaisesRegex(ValueError,"old_train_validation_test_manifests_required"):
            collect_old({"train":self.train,"test":self.test})

    def test_matches_new_source_against_all_old_splits(self):
        result=inspect_new_row({"id":"new-1","metadata":{"source":"recording-B","source_id":"lesson-22"}},self.old())
        self.assertEqual(result["overlap_status"],"overlap_detected")
        self.assertIn("source_exact_match",result["match_reasons"])

    def test_matches_legacy_entry_id(self):
        result=inspect_new_row({"id":"new-2","metadata":{"source":"new-source","entry_id":"entry-legacy","source_id":"lesson-23"}},self.old())
        self.assertEqual(result["overlap_status"],"overlap_detected")
        self.assertIn("source_entry_id_exact_match",result["match_reasons"])

    def test_nonmatching_stable_identity_stays_pending(self):
        result=inspect_new_row({"id":"new-3","metadata":{"source":"new-source","source_id":"new-lesson"}},self.old())
        self.assertEqual(result["overlap_status"],"pending_crosswalk_required")
        self.assertFalse(result["eligible_for_review_queue"])

    def test_missing_identity_stays_pending(self):
        result=inspect_new_row({"id":"new-4","metadata":{}},self.old())
        self.assertEqual(result["overlap_status"],"pending_missing_identity")

    def test_groups_new_slices_by_source_id(self):
        self.write_jsonl(self.new,[
            {"id":"slice-1","metadata":{"source":"new-source","source_id":"lesson-1"}},
            {"id":"slice-2","metadata":{"source":"new-source","source_id":"lesson-1"}},
            {"id":"slice-3","metadata":{"source":"new-source-2","source_id":"lesson-2"}},
        ])
        report=audit_overlap(self.train,self.val,self.test,self.new)
        self.assertEqual(report["new_rows_examined"],3)
        self.assertEqual(report["new_source_groups"],2)
        self.assertEqual(report["source_group_status_counts"]["pending_crosswalk_required"],2)
        self.assertFalse(report["no_overlap_claimed"])
        self.assertFalse(report["ready_for_human_review"])

    def test_exact_source_match_excludes_entire_group(self):
        self.write_jsonl(self.new,[
            {"id":"slice-1","metadata":{"source":"recording-A","source_id":"lesson-1"}},
            {"id":"slice-2","metadata":{"source":"unmatched","source_id":"lesson-1"}},
        ])
        report=audit_overlap(self.train,self.val,self.test,self.new)
        group=report["groups"][0]
        self.assertEqual(group["status"],"overlap_detected")
        self.assertEqual(group["matched_rows"],1)

    def test_old_split_counts_are_all_present(self):
        self.write_jsonl(self.new,[{"id":"new-1","metadata":{"source":"new-source","source_id":"new-lesson"}}])
        report=audit_overlap(self.train,self.val,self.test,self.new)
        self.assertEqual(report["old_split_counts"],{"train":1,"validation":1,"test":1})


    def test_old_import_adds_source_entry_ids_and_source_audio_hashes(self):
        self.write_jsonl(self.old_import, [{
            "id":"old-row",
            "dataset":"old-dataset",
            "source":"old-recording.srt",
            "recording_id":"old-dataset::old-recording.srt",
            "source_entry_id":"original-entry-uuid",
            "source_audio_sha256":"f"*64
        }])
        old=self.old(import_path=self.old_import)
        self.assertIn("original-entry-uuid",old["entry_ids"])
        self.assertIn("old-dataset::old-recording.srt",old["recording_ids"])
        self.assertIn("f"*64,old["source_audio_hashes"])

    def test_matches_original_source_audio_sha256_from_import(self):
        self.write_jsonl(self.old_import, [{
            "id":"old-row",
            "dataset":"old-dataset",
            "source":"old-recording.srt",
            "recording_id":"old-dataset::old-recording.srt",
            "source_entry_id":"original-entry-uuid",
            "source_audio_sha256":"f"*64
        }])
        result=inspect_new_row({
            "id":"new-slice",
            "source_audio_sha256":"f"*64,
            "metadata":{"source":"different-label","source_id":"new-lesson-id"}
        },self.old(import_path=self.old_import))
        self.assertEqual(result["overlap_status"],"overlap_detected")
        self.assertIn("source_audio_sha256_exact_match",result["match_reasons"])

    def test_matches_new_source_entry_id_from_full_import(self):
        self.write_jsonl(self.old_import, [{
            "id":"old-row",
            "dataset":"old-dataset",
            "source":"old-recording.srt",
            "recording_id":"old-dataset::old-recording.srt",
            "source_entry_id":"original-entry-uuid",
            "source_audio_sha256":"f"*64
        }])
        result=inspect_new_row({
            "id":"new-slice",
            "metadata":{"source":"different-label","source_id":"new-lesson-id","entry_id":"original-entry-uuid"}
        },self.old(import_path=self.old_import))
        self.assertEqual(result["overlap_status"],"overlap_detected")
        self.assertIn("source_entry_id_exact_match",result["match_reasons"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
