import json
import tempfile
import unittest
from pathlib import Path

from export_portal_eval_metadata import ExportBlocked, extract_record, report_for, write_outputs
from audit_portal_source_overlap import inspect_new_row


class PortalEvalMetadataExportTests(unittest.TestCase):
    def test_only_identity_fields_are_retained(self):
        item = {"row_idx": 17, "row": {
            "id": "slice-17",
            "transcript": "TRANSCRIPT_SENTINEL",
            "audio": {"src": "https://example.invalid/audio.mp3"},
            "text": "TEXT_SENTINEL",
            "metadata": {
                "source": "lesson.srt", "source_id": "lesson-42",
                "entry_id": "entry-17", "id": "lesson-42",
                "duration": 14.25, "speaker_name": "PRIVATE_NAME",
                "transcript": "NESTED_SENTINEL", "audio_path": "/tmp/a.mp3",
            },
        }}
        rec = extract_record(item, "owner/dataset", "rev-1", "default", "eval")
        saved = json.dumps(rec, ensure_ascii=False)
        self.assertEqual(rec["row_index"], 17)
        self.assertEqual(rec["identity"]["source"], "lesson.srt")
        self.assertEqual(rec["identity"]["source_id"], "lesson-42")
        self.assertEqual(rec["identity"]["entry_id"], "entry-17")
        self.assertEqual(rec["identity"]["lesson_id"], "lesson-42")
        self.assertEqual(rec["row_record_id"], "slice-17")
        self.assertEqual(rec["id"], "slice-17")
        self.assertEqual(rec["source"], "lesson.srt")
        self.assertEqual(rec["source_id"], "lesson-42")
        self.assertEqual(rec["entry_id"], "entry-17")
        self.assertEqual(rec["metadata"]["id"], "lesson-42")
        for secret in ("TRANSCRIPT_SENTINEL", "TEXT_SENTINEL", "NESTED_SENTINEL",
                       "example.invalid", "PRIVATE_NAME", "audio_path"):
            self.assertNotIn(secret, saved)
        self.assertNotIn("audio", rec)
        self.assertNotIn("transcript", rec)

    def test_top_level_ids_are_preserved(self):
        rec = extract_record({"row_idx": 0, "row": {
            "source": "rec-0", "source_id": "s-0", "entry_id": "e-0",
            "recording_id": "r-0", "recording_hash": "a" * 64,
        }}, "d", "rev", "default", "eval")
        self.assertEqual(rec["identity"]["source"], "rec-0")
        self.assertEqual(rec["identity"]["source_id"], "s-0")
        self.assertEqual(rec["identity"]["entry_id"], "e-0")
        self.assertEqual(rec["identity"]["recording_id"], "r-0")


    def test_export_record_is_compatible_with_existing_overlap_auditor(self):
        rec = extract_record({"row_idx": 7, "row": {
            "id": "portal-row-7",
            "metadata": {
                "source": "lesson-a.srt", "source_id": "lesson-a",
                "entry_id": "entry-a-7", "id": "lesson-a",
            },
        }}, "owner/dataset", "rev", "default", "eval")
        old = {
            "sources": set(), "recording_ids": set(), "recording_hashes": set(),
            "entry_ids": set(), "audio_hashes": set(), "source_audio_hashes": set(),
        }
        checked = inspect_new_row(rec, old)
        self.assertEqual(checked["source"], "lesson-a.srt")
        self.assertEqual(checked["source_id"], "lesson-a")
        self.assertEqual(checked["entry_id"], "entry-a-7")
        self.assertEqual(checked["lesson_id"], "lesson-a")
        self.assertEqual(checked["overlap_status"], "pending_crosswalk_required")

    def test_missing_identity_is_explicit(self):
        rec = extract_record({"row_idx": 2, "row": {"metadata": {"quality_score": 0.9}}},
                             "d", "r", "default", "eval")
        self.assertEqual(rec["identity_status"], "missing_source_recording_identity")

    def test_report_uses_provisional_identity_group_language(self):
        rows = [
            extract_record({"row_idx": 0, "row": {"metadata": {"source_id": "lesson-1", "source": "a"}}}, "d", "r", "default", "eval"),
            extract_record({"row_idx": 1, "row": {"metadata": {"source_id": "lesson-1", "source": "b"}}}, "d", "r", "default", "eval"),
            extract_record({"row_idx": 2, "row": {"metadata": {"source_id": "lesson-2"}}}, "d", "r", "default", "eval"),
        ]
        report = report_for(rows, 4, "default", "r", None, "partial")
        self.assertEqual(report["provisional_identity_group_count"], 2)
        self.assertEqual(report["missing_row_indexes"], [3])
        self.assertNotIn("distinct_recordings", report)

    def test_429_report_records_retry_after_without_retrying(self):
        exc = ExportBlocked("http_429_rate_limited", "rate limited", 429, "60")
        report = report_for([], 437, "default", "r", None, "blocked", exc)
        self.assertEqual(report["blocking_error"]["http_status"], 429)
        self.assertEqual(report["blocking_error"]["retry_after"], "60")
        self.assertFalse(report["audio_bytes_requested"])
        self.assertFalse(report["transcript_content_saved"])

    def test_written_manifest_has_no_audio_or_transcript_content(self):
        rec = extract_record({"row_idx": 4, "row": {
            "metadata": {"source": "file", "entry_id": "entry-4"},
            "audio": {"src": "https://example.invalid"}, "transcript": "DO_NOT_SAVE",
        }}, "d", "r", "default", "eval")
        report = report_for([rec], 1, "default", "r", "r", "complete")
        with tempfile.TemporaryDirectory() as tmp:
            write_outputs(Path(tmp), [rec], report)
            manifest = (Path(tmp) / "portal_eval_identity_metadata.jsonl").read_text()
            self.assertIn("entry-4", manifest)
            self.assertNotIn("DO_NOT_SAVE", manifest)
            self.assertNotIn("example.invalid", manifest)
            self.assertNotIn('"audio"', manifest)
            saved = json.loads((Path(tmp) / "portal_eval_export_report.json").read_text())
            self.assertEqual(saved["rows_received"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
