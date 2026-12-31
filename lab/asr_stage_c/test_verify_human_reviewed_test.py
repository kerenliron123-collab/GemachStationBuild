import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from verify_human_reviewed_test import verify_manifest


def digest(value: bytes | str) -> str:
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


class HumanReviewGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.audio = {}
        for name, payload in (("train.wav", b"train"), ("val.wav", b"val"), ("test.wav", b"test")):
            path = self.root / name
            path.write_bytes(payload)
            self.audio[name] = (path, digest(payload))

    def tearDown(self):
        self.tmp.cleanup()

    def valid_rows(self):
        path, audio_hash = self.audio["test.wav"]
        reference = "בבא מציעא דף כז עמוד א"
        ref_hash = digest(reference)
        return [
            {
                "id": "tr-1", "path": str(self.audio["train.wav"][0]), "duration_seconds": 4.0,
                "domain": "gemara_reading", "dataset": "audited-corpus", "source": "recording-tr",
                "license": "CC-BY-4.0", "rights_confirmed": True, "recording_hash": "recording-tr",
                "split": "train", "audio_sha256": self.audio["train.wav"][1],
            },
            {
                "id": "va-1", "path": str(self.audio["val.wav"][0]), "duration_seconds": 4.0,
                "domain": "gemara_shiur", "dataset": "audited-corpus", "source": "recording-va",
                "license": "CC-BY-4.0", "rights_confirmed": True, "recording_hash": "recording-va",
                "split": "validation", "audio_sha256": self.audio["val.wav"][1],
            },
            {
                "id": "te-1", "path": str(path), "duration_seconds": 4.0,
                "domain": "torah_reading", "dataset": "audited-corpus", "source": "recording-te",
                "license": "CC-BY-4.0", "rights_confirmed": True, "recording_hash": "recording-te",
                "split": "test", "audio_sha256": audio_hash, "reference": reference,
                "reference_sha256": ref_hash,
                "human_review": {
                    "status": "approved", "reviewer_id": "reviewer-1",
                    "reviewed_at": "2026-12-30T17:00:00Z", "method": "listen_and_correct",
                    "listened_to_full_clip": True, "transcript_checked_against_audio": True,
                    "asr_suggestion_hidden": True, "audio_sha256": audio_hash,
                    "reference_sha256": ref_hash,
                },
            },
        ]

    def write_manifest(self, rows):
        path = self.root / "manifest.jsonl"
        path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
        return path

    def test_tosafot_and_tanakh_are_distinct_supported_domains(self):
        rows = self.valid_rows()
        rows[0]["domain"] = "tosafot_reading"
        rows[2]["domain"] = "tanakh_reading"
        summary, audio_only, references = verify_manifest(self.write_manifest(rows))
        self.assertEqual(summary["test_domains"], {"tanakh_reading": 1})
        self.assertNotIn("reference", audio_only[0])
        self.assertEqual(len(references), 1)

    def test_valid_manifest_separates_audio_from_references(self):
        summary, audio_only, references = verify_manifest(self.write_manifest(self.valid_rows()))
        self.assertEqual(summary["status"], "human_reviewed_test_gate_passed")
        self.assertEqual(summary["test_clips"], 1)
        self.assertNotIn("reference", audio_only[0])
        self.assertEqual(references[0]["reference"], "בבא מציעא דף כז עמוד א")
        self.assertTrue(summary["recording_disjoint"])

    def test_unapproved_test_label_is_rejected(self):
        rows = self.valid_rows()
        rows[2]["human_review"]["status"] = "pending"
        with self.assertRaisesRegex(ValueError, "human_review_not_approved"):
            verify_manifest(self.write_manifest(rows))

    def test_test_label_without_full_human_audio_review_is_rejected(self):
        rows = self.valid_rows()
        rows[2]["human_review"]["asr_suggestion_hidden"] = False
        with self.assertRaisesRegex(ValueError, "asr_suggestion_hidden"):
            verify_manifest(self.write_manifest(rows))

    def test_audio_hash_mismatch_is_rejected(self):
        rows = self.valid_rows()
        rows[2]["audio_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "audio_sha256_mismatch"):
            verify_manifest(self.write_manifest(rows))

    def test_reference_hash_mismatch_is_rejected(self):
        rows = self.valid_rows()
        rows[2]["reference_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "reference_sha256_mismatch"):
            verify_manifest(self.write_manifest(rows))

    def test_recording_overlap_is_rejected(self):
        rows = self.valid_rows()
        rows[2]["recording_hash"] = rows[0]["recording_hash"]
        with self.assertRaisesRegex(ValueError, "recording_overlap"):
            verify_manifest(self.write_manifest(rows))

    def test_missing_rights_confirmation_is_rejected(self):
        rows = self.valid_rows()
        rows[2]["rights_confirmed"] = False
        with self.assertRaisesRegex(ValueError, "rights_not_explicitly_confirmed"):
            verify_manifest(self.write_manifest(rows))

    def test_minimum_test_size_is_enforced(self):
        with self.assertRaisesRegex(ValueError, "insufficient_human_reviewed_test_clips"):
            verify_manifest(self.write_manifest(self.valid_rows()), min_test_clips=2)

    def test_minimum_distinct_test_recordings_is_enforced(self):
        with self.assertRaisesRegex(ValueError, "insufficient_human_reviewed_test_recordings:1<2"):
            verify_manifest(self.write_manifest(self.valid_rows()), min_test_recordings=2)


if __name__ == "__main__":
    unittest.main()
