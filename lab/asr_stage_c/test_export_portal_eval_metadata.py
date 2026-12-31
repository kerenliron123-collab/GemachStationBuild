import json
import tempfile
import unittest
from pathlib import Path

from export_portal_eval_metadata import (
    ExportBlocked, extract_record, build_report,
    select_identity_columns, write_outputs,
)
from audit_portal_source_overlap import inspect_new_row


class PortalEvalMetadataExportTests(unittest.TestCase):
    def test_only_identity_fields_are_retained_and_auditor_layout_is_supported(self):
        row = {
            "id": "slice-17",
            "transcript": "TRANSCRIPT_SENTINEL",
            "audio": {"src": "https://example.invalid/audio.mp3"},
            "text": "TEXT_SENTINEL",
            "metadata": {
                "source": "lesson.srt", "source_id": "lesson-42",
                "entry_id": "entry-17", "id": "lesson-42",
                "duration": 14.25, "creator": "source-owner", "speaker_name": "PRIVATE_NAME",
                "transcript": "NESTED_SENTINEL", "audio_path": "/tmp/a.mp3",
            },
        }
        rec = extract_record(row, 17, "owner/dataset", "rev-1", "default", "eval", "0000.parquet", 0, 17)
        saved = json.dumps(rec, ensure_ascii=False)
        self.assertEqual(rec["row_index"], 17)
        self.assertEqual(rec["identity"]["source"], "lesson.srt")
        self.assertEqual(rec["identity"]["source_id"], "lesson-42")
        self.assertEqual(rec["identity"]["entry_id"], "entry-17")
        self.assertEqual(rec["identity"]["creator"], "source-owner")
        self.assertEqual(rec["creator"], "source-owner")
        self.assertEqual(rec["metadata"]["creator"], "source-owner")
        self.assertEqual(rec["identity"]["lesson_id"], "lesson-42")
        self.assertEqual(rec["row_record_id"], "slice-17")
        self.assertEqual(rec["source"], "lesson.srt")
        self.assertEqual(rec["source_id"], "lesson-42")
        self.assertEqual(rec["entry_id"], "entry-17")
        self.assertEqual(rec["metadata"]["id"], "lesson-42")
        for secret in ("TRANSCRIPT_SENTINEL", "TEXT_SENTINEL", "NESTED_SENTINEL",
                       "example.invalid", "PRIVATE_NAME", "audio_path"):
            self.assertNotIn(secret, saved)
        old = {
            "sources": set(), "recording_ids": set(), "recording_hashes": set(),
            "entry_ids": set(), "audio_hashes": set(), "source_audio_hashes": set(),
        }
        audited = inspect_new_row(rec, old)
        self.assertEqual(audited["source"], "lesson.srt")
        self.assertEqual(audited["source_id"], "lesson-42")
        self.assertEqual(audited["entry_id"], "entry-17")
        self.assertEqual(audited["lesson_id"], "lesson-42")
        self.assertEqual(audited["overlap_status"], "pending_crosswalk_required")

    def test_column_projection_excludes_audio_and_text(self):
        selected = select_identity_columns(
            ["id", "source", "audio", "transcript", "text", "metadata"],
            ["source", "source_id", "entry_id", "creator", "id", "transcript"],
        )
        self.assertIn("source", selected)
        self.assertIn("id", selected)
        self.assertIn("metadata.source", selected)
        self.assertIn("metadata.entry_id", selected)
        self.assertIn("metadata.creator", selected)
        self.assertTrue(all(c.split(".", 1)[0] not in {"audio", "transcript", "text"} for c in selected))

    def test_column_projection_requires_identity_fields(self):
        with self.assertRaisesRegex(ExportBlocked, "no recognized identity"):
            select_identity_columns(["audio", "transcript"], [])

    def test_top_level_ids_are_preserved(self):
        row = {
            "source": "rec-0", "source_id": "s-0", "entry_id": "e-0",
            "recording_id": "r-0", "recording_hash": "a" * 64,
        }
        rec = extract_record(row, 0, "d", "rev", "default", "eval", "0000.parquet", 0, 0)
        self.assertEqual(rec["source"], "rec-0")
        self.assertEqual(rec["source_id"], "s-0")
        self.assertEqual(rec["entry_id"], "e-0")
        self.assertEqual(rec["recording_id"], "r-0")
        self.assertEqual(rec["recording_hash"], "a" * 64)

    def test_missing_identity_is_explicit(self):
        rec = extract_record({"metadata": {"quality_score": 0.9}}, 2, "d", "r", "default", "eval", "0000.parquet", 0, 2)
        self.assertEqual(rec["identity_status"], "missing_source_recording_identity")

    def test_report_uses_provisional_identity_group_language(self):
        rows = [
            extract_record({"metadata": {"source_id": "lesson-1", "source": "a", "creator": "reader-a"}}, 0, "d", "r", "default", "eval", "p", 0, 0),
            extract_record({"metadata": {"source_id": "lesson-1", "source": "b", "creator": "reader-a"}}, 1, "d", "r", "default", "eval", "p", 0, 1),
            extract_record({"metadata": {"source_id": "lesson-2"}}, 2, "d", "r", "default", "eval", "p", 0, 2),
        ]
        report = build_report(rows, 4, "default", "m", "m", "p", "p", [], [], "partial")
        self.assertEqual(report["provisional_identity_group_count"], 2)
        self.assertEqual(report["missing_row_indexes"], [3])
        self.assertEqual(report["creator_value_counts"], {"reader-a": 2})
        self.assertNotIn("distinct_recordings", report)
        self.assertFalse(report["audio_column_read"])
        self.assertFalse(report["transcript_or_text_column_read"])

    def test_report_preserves_requested_train_split(self):
        report = build_report(
            [], 8286, "default", "main-rev", "main-rev",
            "parquet-rev", "parquet-rev", [], [],
            "complete_metadata_export_no_audio_no_transcript",
            split="train",
        )
        self.assertEqual(report["original_split"], "train")
        self.assertEqual(report["expected_rows"], 8286)
        self.assertFalse(report["audio_column_read"])
        self.assertFalse(report["transcript_or_text_column_read"])

    def test_429_report_records_retry_after_without_retrying(self):
        exc = ExportBlocked("http_429_rate_limited", "rate limited", 429, "60")
        report = build_report([], 437, "default", "m", None, "p", None, [], [], "blocked", exc)
        self.assertEqual(report["blocking_error"]["http_status"], 429)
        self.assertEqual(report["blocking_error"]["retry_after"], "60")
        self.assertFalse(report["audio_bytes_requested"])
        self.assertFalse(report["transcript_content_saved"])

    def test_written_manifest_has_no_audio_or_transcript_content(self):
        rec = extract_record({"metadata": {"source": "file", "entry_id": "entry-4"},
                              "audio": {"src": "https://example.invalid"},
                              "transcript": "DO_NOT_SAVE"},
                             4, "d", "r", "default", "eval", "p", 0, 4)
        report = build_report([rec], 1, "default", "r", "r", "p", "p", [], [], "complete")
        with tempfile.TemporaryDirectory() as tmp:
            write_outputs(Path(tmp), [rec], report)
            manifest = (Path(tmp) / "portal_eval_identity_metadata.jsonl").read_text()
            self.assertIn("entry-4", manifest)
            self.assertNotIn("DO_NOT_SAVE", manifest)
            self.assertNotIn("example.invalid", manifest)
            self.assertNotIn('"audio"', manifest)
            saved = json.loads((Path(tmp) / "portal_eval_export_report.json").read_text())
            self.assertEqual(saved["rows_received"], 1)

    def test_train_outputs_use_train_filename(self):
        rec = extract_record(
            {"metadata": {"source": "train-file.srt", "entry_id": "train-entry"}},
            0, "d", "r", "default", "train", "0000.parquet", 0, 0,
        )
        report = build_report([rec], 1, "default", "r", "r", "p", "p", [], [],
                              "complete_metadata_export_no_audio_no_transcript", split="train")
        with tempfile.TemporaryDirectory() as tmp:
            write_outputs(Path(tmp), [rec], report)
            self.assertTrue((Path(tmp) / "portal_train_identity_metadata.jsonl").exists())
            saved = json.loads((Path(tmp) / "portal_train_export_report.json").read_text())
            self.assertEqual(saved["original_split"], "train")


if __name__ == "__main__":
    unittest.main(verbosity=2)
