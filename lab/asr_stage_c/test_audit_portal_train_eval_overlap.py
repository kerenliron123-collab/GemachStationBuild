import json
import tempfile
import unittest
from pathlib import Path

from audit_portal_train_eval_overlap import audit, read_manifest, write_outputs


class PortalTrainEvalOverlapTests(unittest.TestCase):
    def test_exact_source_and_entry_matches_are_detected(self):
        train = [
            {"row_index": 0, "source": "Bsafa_Brura-02_SB-17.srt", "entry_id": "uuid-17", "creator": "zisman"},
            {"row_index": 1, "source": "Bsafa_Brura-02_SB-18.srt", "entry_id": "uuid-18", "creator": "zisman"},
        ]
        evaluation = [
            {"row_index": 9, "source": "Bsafa_Brura-02_SB-17.srt", "entry_id": "uuid-17", "creator": "zisman"},
            {"row_index": 10, "source": "New.srt", "entry_id": "uuid-new", "creator": "zisman"},
        ]
        report = audit(train, evaluation)
        self.assertEqual(report["exact_source_overlap_rows"], 1)
        self.assertEqual(report["exact_entry_id_overlap_rows"], 1)
        self.assertEqual(report["eval_row_status_counts"]["overlap_detected"], 1)
        self.assertEqual(report["pending_group_count"], 1)
        self.assertEqual(report["pending_row_count"], 1)
        self.assertFalse(report["ready_for_human_review"])
        self.assertTrue(report["no_recording_independence_claimed"])

    def test_same_recording_with_temporal_overlap_is_counted(self):
        train = [{
            "row_index": 0, "source": "shared.srt", "entry_id": "shared-id",
            "identity": {"seek": 0.0, "duration": 30.0},
        }]
        evaluation = [{
            "row_index": 1, "source": "shared.srt", "entry_id": "shared-id",
            "identity": {"seek": 20.0, "duration": 30.0},
        }]
        report = audit(train, evaluation)
        self.assertEqual(report["exact_source_and_entry_id_overlap_rows"], 1)
        self.assertEqual(report["exact_source_seek_duration_window_overlap_rows"], 0)
        self.assertEqual(report["eval_temporally_overlapping_rows"], 1)
        self.assertEqual(report["eval_duration_overlapping_train_seconds"], 10.0)
        self.assertAlmostEqual(report["eval_duration_overlap_fraction"], 1 / 3, places=6)

    def test_same_recording_nonoverlapping_time_window_is_not_independent(self):
        train = [{
            "row_index": 0, "source": "shared.srt", "entry_id": "shared-id",
            "identity": {"seek": 0.0, "duration": 30.0},
        }]
        evaluation = [{
            "row_index": 1, "source": "shared.srt", "entry_id": "shared-id",
            "identity": {"seek": 60.0, "duration": 30.0},
        }]
        report = audit(train, evaluation)
        self.assertEqual(report["eval_row_status_counts"]["overlap_detected"], 1)
        self.assertEqual(report["eval_temporally_overlapping_rows"], 0)
        self.assertEqual(report["eval_temporally_disjoint_rows_with_shared_source"], 1)
        self.assertEqual(report["pending_group_count"], 0)
        self.assertFalse(report["ready_for_human_review"])

    def test_normalized_stem_match_is_detected_without_exact_match(self):
        train = [{"source": "Folder\\Lesson_01.MP3", "entry_id": "train-id"}]
        evaluation = [{"row_index": 4, "source": "lesson-01.srt", "entry_id": "eval-id"}]
        report = audit(train, evaluation)
        self.assertEqual(report["additional_normalized_stem_overlap_rows"], 1)
        self.assertEqual(report["eval_row_status_counts"]["overlap_detected"], 1)
        self.assertIn("source_normalized_stem_match_train", report["rows"][0]["match_reasons"])

    def test_unmatched_rows_remain_pending_not_independent(self):
        train = [{"source": "old.srt", "entry_id": "old-id"}]
        evaluation = [{"row_index": 2, "source": "new.srt", "entry_id": "new-id"}]
        report = audit(train, evaluation)
        self.assertEqual(report["pending_group_count"], 1)
        self.assertEqual(report["pending_row_count"], 1)
        self.assertEqual(report["eval_source_group_status_counts"]["pending_crosswalk_required"], 1)
        self.assertTrue(report["no_recording_independence_claimed"])

    def test_missing_source_remains_explicit_pending(self):
        report = audit([{"source": "old.srt", "entry_id": "old"}], [{"row_index": 1, "entry_id": "new"}])
        self.assertEqual(report["eval_row_status_counts"]["pending_missing_source_identity"], 1)
        self.assertEqual(report["pending_group_count"], 1)

    def test_metadata_only_outputs_contain_no_audio_or_text(self):
        report = audit(
            [{"source": "old.srt", "entry_id": "old-id", "creator": "zisman"}],
            [{"row_index": 0, "source": "new.srt", "entry_id": "new-id", "creator": "zisman",
              "audio": {"bytes": "DO_NOT_SAVE"}, "transcript": "DO_NOT_SAVE_TEXT"}],
        )
        with tempfile.TemporaryDirectory() as tmp:
            write_outputs(Path(tmp), report)
            raw = (Path(tmp) / "portal_train_eval_overlap.json").read_text(encoding="utf-8")
            self.assertNotIn("DO_NOT_SAVE", raw)
            self.assertNotIn('"audio"', raw)
            self.assertNotIn('"transcript":', raw)
            self.assertNotIn("DO_NOT_SAVE_TEXT", raw)
            self.assertTrue((Path(tmp) / "portal_train_eval_pending_groups.csv").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
