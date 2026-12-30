import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from combine_ctc_gimmel_predictions import convert


def write_predictions(path: Path, beam_key: str) -> None:
    path.write_text(json.dumps({
        "id": "clip-1",
        "reference": "שלום עולם",
        "domain": "gemara_reading",
        "recording_hash": "rec-1",
        "predictions": {
            "greedy": "שלומ",
            beam_key: "שלום עולם",
        }
    }, ensure_ascii=False) + "\n", encoding="utf-8")


class CtcGimmelAdapterTests(unittest.TestCase):
    def test_uses_only_the_validation_selected_beam_and_checks_manifest_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            train = root / "train.tsv"
            train.write_text("path\ttranscription_raw\nx.wav\tשלום עולם\n", encoding="utf-8")
            train_hash = hashlib.sha256(train.read_bytes()).hexdigest()
            config = root / "config.json"
            config.write_text(json.dumps({
                "selection_source": "validation_manifest",
                "selected_lm_weight": 0.3,
                "train_manifest_sha256": train_hash,
                "extra_text_sha256": None
            }), encoding="utf-8")
            source = root / "predictions.jsonl"
            write_predictions(source, "beam_lm_0.3")
            output = root / "gimmel.jsonl"
            report = convert(source, config, train, output)
            row = json.loads(output.read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(report["prediction_key"], "beam_lm_0.3")
            self.assertEqual(row["prediction"], "שלום עולם")
            self.assertEqual(row["ctc_selected_lm_weight"], 0.3)
            self.assertIsNone(row["ctc_extra_text_sha256"])
            self.assertFalse(report["extra_text_verified"])

    def test_accepts_canonical_text_only_when_exact_sha_matches_config(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            train = root / "train.tsv"
            train.write_text("train-manifest", encoding="utf-8")
            corpus = root / "extra_text.txt"
            corpus.write_text("תנ״ך גמרא שולחן ערוך\n", encoding="utf-8")
            train_hash = hashlib.sha256(train.read_bytes()).hexdigest()
            corpus_hash = hashlib.sha256(corpus.read_bytes()).hexdigest()
            config = root / "config.json"
            config.write_text(json.dumps({
                "selection_source": "validation_manifest",
                "selected_lm_weight": 0.4,
                "train_manifest_sha256": train_hash,
                "extra_text_sha256": corpus_hash
            }), encoding="utf-8")
            source = root / "predictions.jsonl"
            write_predictions(source, "beam_lm_0.4")
            output = root / "gimmel.jsonl"

            report = convert(source, config, train, output, extra_text_path=corpus)
            row = json.loads(output.read_text(encoding="utf-8").splitlines()[0])
            self.assertTrue(report["extra_text_verified"])
            self.assertEqual(report["extra_text_sha256"], corpus_hash)
            self.assertEqual(row["ctc_extra_text_sha256"], corpus_hash)

    def test_rejects_missing_or_changed_extra_text_corpus(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            train = root / "train.tsv"
            train.write_text("train-manifest", encoding="utf-8")
            corpus = root / "extra_text.txt"
            corpus.write_text("canonical corpus", encoding="utf-8")
            train_hash = hashlib.sha256(train.read_bytes()).hexdigest()
            config = root / "config.json"
            config.write_text(json.dumps({
                "selection_source": "validation_manifest",
                "selected_lm_weight": 0.4,
                "train_manifest_sha256": train_hash,
                "extra_text_sha256": "wrong-hash"
            }), encoding="utf-8")
            source = root / "predictions.jsonl"
            write_predictions(source, "beam_lm_0.4")

            with self.assertRaisesRegex(ValueError, "requires the exact"):
                convert(source, config, train, root / "missing.jsonl")
            with self.assertRaisesRegex(ValueError, "Extra-text corpus hash"):
                convert(source, config, train, root / "changed.jsonl", extra_text_path=corpus)

    def test_rejects_a_changed_training_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            train = root / "train.tsv"
            train.write_text("changed", encoding="utf-8")
            config = root / "config.json"
            config.write_text(json.dumps({
                "selection_source": "validation_manifest",
                "selected_lm_weight": 0.3,
                "train_manifest_sha256": "not-the-hash",
                "extra_text_sha256": None
            }), encoding="utf-8")
            source = root / "predictions.jsonl"
            source.write_text("{}\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Train manifest hash"):
                convert(source, config, train, root / "out.jsonl")

    def test_rejects_test_selected_config(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            train = root / "train.tsv"
            train.write_text("same", encoding="utf-8")
            train_hash = hashlib.sha256(train.read_bytes()).hexdigest()
            config = root / "config.json"
            config.write_text(json.dumps({
                "selection_source": "locked_test",
                "selected_lm_weight": 0.3,
                "train_manifest_sha256": train_hash,
                "extra_text_sha256": None
            }), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "validation manifest"):
                convert(root / "missing.jsonl", config, train, root / "out.jsonl")


if __name__ == "__main__":
    unittest.main(verbosity=2)
