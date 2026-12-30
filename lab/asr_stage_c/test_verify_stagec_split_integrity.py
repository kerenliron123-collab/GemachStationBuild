import csv
import json
import tempfile
import unittest
from pathlib import Path

from verify_stagec_split_integrity import digest20, verify_integrity


class StageCSplitIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.audio = self.root / "audio"
        self.audio.mkdir()
        self.train = self.root / "train.tsv"
        self.validation = self.root / "validation.tsv"
        self.test = self.root / "test.jsonl"
        self.import_manifest = self.root / "portal_gemara.jsonl"
        self.rows = [
            self.make_row("chunk-a.wav", "Recording-A", "entry-a", "a" * 64),
            self.make_row("chunk-b.wav", "Recording-B", "entry-b", "b" * 64),
            self.make_row("chunk-c.wav", "Recording-C", "entry-c", "c" * 64),
        ]
        for row in self.rows:
            (self.audio / Path(row["audio_path"]).name).write_bytes(row["audio_path"].encode())
        self.write_import(self.rows)
        self.write_split(self.train, [self.split_row(self.rows[0])])
        self.write_split(self.validation, [self.split_row(self.rows[1])])
        self.write_jsonl(self.test, [self.make_test_row(self.rows[2])])

    def tearDown(self):
        self.tmp.cleanup()

    def make_row(self, filename, recording, entry, source_hash):
        recording_id = "dataset::" + recording
        return {
            "audio_path": "/runner/artifacts/audio/" + filename,
            "dataset": "dataset",
            "source_dataset": "dataset",
            "source": recording,
            "recording_id": recording_id,
            "source_entry_id": entry,
            "source_audio_sha256": source_hash,
        }

    @staticmethod
    def split_row(row):
        return {
            "path": row["audio_path"],
            "dataset": row["dataset"],
            "source": row["source"],
            "recording_hash": digest20("recording:" + row["recording_id"]),
            "license": "cc-by-4.0",
        }

    @staticmethod
    def make_test_row(row):
        return {
            **StageCSplitIntegrityTests.split_row(row),
            "id": row["source_entry_id"],
            "transcript": "reference text",
        }

    def write_import(self, rows):
        self.write_jsonl(self.import_manifest, rows)

    @staticmethod
    def write_jsonl(path, rows):
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")

    @staticmethod
    def write_split(path, rows):
        with path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), delimiter="\t")
            writer.writeheader()
            writer.writerows(rows)

    def run_audit(self):
        return verify_integrity(
            self.train, self.validation, self.test, self.import_manifest, self.audio
        )

    def test_complete_recording_disjoint_baseline_passes(self):
        report = self.run_audit()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["matched_import_split_chunks"], 3)
        self.assertEqual(report["audio_files_verified"], 3)
        self.assertTrue(report["recording_disjoint"])
        self.assertTrue(report["source_entry_disjoint"])
        self.assertTrue(report["source_audio_disjoint"])
        self.assertIsNone(report["speaker_disjoint"])

    def test_recording_reused_across_splits_fails(self):
        duplicate = self.make_row("chunk-b.wav", "Recording-A", "entry-b", "b" * 64)
        self.write_import([self.rows[0], duplicate, self.rows[2]])
        self.write_split(self.validation, [self.split_row(duplicate)])
        report = self.run_audit()
        self.assertEqual(report["status"], "failed")
        self.assertFalse(report["recording_disjoint"])

    def test_source_audio_hash_reused_across_splits_fails(self):
        duplicate = self.make_row("chunk-b.wav", "Recording-B", "entry-b", "a" * 64)
        self.write_import([self.rows[0], duplicate, self.rows[2]])
        self.write_split(self.validation, [self.split_row(duplicate)])
        report = self.run_audit()
        self.assertEqual(report["status"], "failed")
        self.assertFalse(report["source_audio_disjoint"])

    def test_source_entry_reused_across_splits_fails(self):
        duplicate = self.make_row("chunk-b.wav", "Recording-B", "entry-a", "b" * 64)
        self.write_import([self.rows[0], duplicate, self.rows[2]])
        self.write_split(self.validation, [self.split_row(duplicate)])
        report = self.run_audit()
        self.assertEqual(report["status"], "failed")
        self.assertFalse(report["source_entry_disjoint"])

    def test_import_split_missing_chunk_fails(self):
        self.write_split(self.validation, [self.split_row(self.rows[1])])
        self.write_import(self.rows[:2])
        report = self.run_audit()
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["missing_from_splits"], 0)
        self.assertEqual(report["extra_in_splits"], 1)

    def test_split_identity_mismatch_fails(self):
        wrong = self.split_row(self.rows[1])
        wrong["source"] = "another-source"
        self.write_split(self.validation, [wrong])
        report = self.run_audit()
        self.assertEqual(report["status"], "failed")
        self.assertTrue(any("identity_mismatch" in error for error in report["errors"]))

    def test_duplicate_chunk_path_across_splits_fails(self):
        self.write_split(self.validation, [self.split_row(self.rows[0])])
        report = self.run_audit()
        self.assertEqual(report["status"], "failed")
        self.assertTrue(any("duplicate_chunk_path" in error for error in report["errors"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
