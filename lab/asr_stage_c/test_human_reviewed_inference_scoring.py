import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from infer_human_reviewed_audio_only import (
    latency_summary,
    read_audio_manifest,
    run_pair,
    write_predictions,
)
from score_human_reviewed_predictions import (
    score_human_reviewed_predictions,
    sha256_file,
)


def sha_text(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


class ReferenceFreeInferenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.audio = {}
        for name, payload in (("a.wav", b"audio-a"), ("b.wav", b"audio-b")):
            path = self.root / name
            path.write_bytes(payload)
            self.audio[name] = {
                "path": str(path),
                "sha": hashlib.sha256(payload).hexdigest(),
            }
        self.manifest = self.root / "test_audio_only.jsonl"
        self.audio_rows = [
            {
                "id": "clip-a", "path": self.audio["a.wav"]["path"],
                "duration_seconds": 4.0, "domain": "gemara_shiur",
                "recording_hash": "recording-a", "audio_sha256": self.audio["a.wav"]["sha"],
            },
            {
                "id": "clip-b", "path": self.audio["b.wav"]["path"],
                "duration_seconds": 5.0, "domain": "torah_reading",
                "recording_hash": "recording-b", "audio_sha256": self.audio["b.wav"]["sha"],
            },
        ]
        self.write_jsonl(self.manifest, self.audio_rows)

    def tearDown(self):
        self.tmp.cleanup()

    @staticmethod
    def write_jsonl(path, rows):
        path.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
            encoding="utf-8",
        )

    def scoring_files(self):
        refs = self.root / "test_references_for_scoring_only.jsonl"
        references = [
            {
                "id": "clip-a", "reference": "שלום עולם",
                "reference_sha256": sha_text("שלום עולם"),
                "human_review": {"reviewer_id": "reviewer-a", "reviewed_at": "2026-12-30T18:00:00Z"},
            },
            {
                "id": "clip-b", "reference": "אמר רב",
                "reference_sha256": sha_text("אמר רב"),
                "human_review": {"reviewer_id": "reviewer-b", "reviewed_at": "2026-12-30T18:05:00Z"},
            },
        ]
        self.write_jsonl(refs, references)

        predictions = self.root / "predictions.jsonl"
        pred_rows = [
            {
                "id": "clip-a", "audio_sha256": self.audio["a.wav"]["sha"],
                "domain": "gemara_shiur", "recording_hash": "recording-a",
                "predictions": {"base_raw": "שלום עולם", "adapted_raw": "שלום עולם"},
                "inference_seconds": {"base_raw": 0.4, "adapted_raw": 0.3},
            },
            {
                "id": "clip-b", "audio_sha256": self.audio["b.wav"]["sha"],
                "domain": "torah_reading", "recording_hash": "recording-b",
                "predictions": {"base_raw": "אמר", "adapted_raw": "אמר רב"},
                "inference_seconds": {"base_raw": 0.5, "adapted_raw": 0.6},
            },
        ]
        self.write_jsonl(predictions, pred_rows)

        inference = self.root / "inference_report.json"
        report = {
            "status": "reference_free_predictions_written",
            "reference_used": False,
            "predictions_include_reference": False,
            "audio_manifest_sha256": sha256_file(self.manifest),
            "prediction_file_sha256": sha256_file(predictions),
        }
        inference.write_text(json.dumps(report), encoding="utf-8")
        return refs, predictions, inference

    def test_audio_manifest_checks_sha_and_returns_no_reference(self):
        rows = read_audio_manifest(self.manifest)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["id"], "clip-a")
        self.assertNotIn("reference", rows[0])
        self.assertNotIn("transcript", rows[0])

    def test_audio_manifest_rejects_transcript_leakage(self):
        rows = [dict(self.audio_rows[0], transcript="אסור לחשוף")]
        path = self.root / "leaked.jsonl"
        self.write_jsonl(path, rows)
        with self.assertRaisesRegex(ValueError, "audio_manifest_contains_reference_fields"):
            read_audio_manifest(path)

    def test_audio_manifest_rejects_wrong_audio_hash(self):
        rows = [dict(self.audio_rows[0], audio_sha256="0" * 64)]
        path = self.root / "bad_hash.jsonl"
        self.write_jsonl(path, rows)
        with self.assertRaisesRegex(ValueError, "audio_sha256_mismatch"):
            read_audio_manifest(path)

    def test_run_pair_writes_reference_free_predictions(self):
        rows = read_audio_manifest(self.manifest)
        output, times = run_pair(
            rows,
            lambda path: "טקסט מקור",
            lambda path: "טקסט מותאם",
        )
        self.assertEqual(len(output), 2)
        self.assertEqual(output[0]["predictions"]["base_raw"], "טקסט מקור")
        self.assertNotIn("reference", output[0])
        self.assertNotIn("transcript", output[0])
        self.assertEqual(set(times), {"base_raw", "adapted_raw"})
        path = self.root / "predictions_from_run.jsonl"
        digest = write_predictions(path, output)
        self.assertEqual(digest, sha256_file(path))

    def test_latency_summary_reports_mean_and_percentiles(self):
        value = latency_summary([0.1, 0.2, 0.9, 0.4])
        self.assertEqual(value["samples"], 4)
        self.assertAlmostEqual(value["mean_seconds"], 0.4)
        self.assertAlmostEqual(value["p50_seconds"], 0.2)
        self.assertAlmostEqual(value["p95_seconds"], 0.9)

    def test_post_inference_scorer_reports_paired_domain_recording_and_latency(self):
        refs, predictions, inference = self.scoring_files()
        output = self.root / "score.json"
        report = score_human_reviewed_predictions(
            self.manifest, refs, predictions, inference, output
        )
        self.assertEqual(report["status"], "human_reviewed_test_scored_after_reference_free_inference")
        self.assertEqual(report["test_samples"], 2)
        self.assertEqual(report["systems"]["base_raw"]["wer"], 0.25)
        self.assertEqual(report["systems"]["adapted_raw"]["wer"], 0.0)
        self.assertIn("gemara_shiur", report["by_domain"])
        self.assertIn("recording-a", report["by_recording"])
        self.assertEqual(report["latency_seconds"]["adapted_raw"]["p95_seconds"], 0.6)
        self.assertTrue(output.is_file())

    def test_scorer_rejects_predictions_changed_after_inference(self):
        refs, predictions, inference = self.scoring_files()
        predictions.write_text(predictions.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "prediction_file_sha256_differs"):
            score_human_reviewed_predictions(
                self.manifest, refs, predictions, inference, self.root / "score.json"
            )

    def test_scorer_rejects_reference_embedded_in_prediction_rows(self):
        refs, predictions, inference = self.scoring_files()
        rows = [json.loads(line) for line in predictions.read_text(encoding="utf-8").splitlines()]
        rows[0]["reference"] = "דליפת תשובה"
        self.write_jsonl(predictions, rows)
        report = json.loads(inference.read_text(encoding="utf-8"))
        report["prediction_file_sha256"] = sha256_file(predictions)
        inference.write_text(json.dumps(report), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "prediction_contains_reference_fields"):
            score_human_reviewed_predictions(
                self.manifest, refs, predictions, inference, self.root / "score.json"
            )

    def test_scorer_rejects_reference_hash_mismatch(self):
        refs, predictions, inference = self.scoring_files()
        rows = [json.loads(line) for line in refs.read_text(encoding="utf-8").splitlines()]
        rows[0]["reference_sha256"] = "0" * 64
        self.write_jsonl(refs, rows)
        with self.assertRaisesRegex(ValueError, "reference_sha256_mismatch"):
            score_human_reviewed_predictions(
                self.manifest, refs, predictions, inference, self.root / "score.json"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
