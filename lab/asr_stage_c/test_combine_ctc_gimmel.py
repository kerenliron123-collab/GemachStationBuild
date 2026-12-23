import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from combine_ctc_gimmel_predictions import convert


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
            source.write_text(json.dumps({
                "id": "clip-1",
                "reference": "שלום עולם",
                "domain": "gemara_reading",
                "recording_hash": "rec-1",
                "predictions": {
                    "greedy": "שלומ",
                    "beam_lm_0.3": "שלום עולם",
                    "beam_lm_0.4": "שלום עלם"
                }
            }, ensure_ascii=False) + "\n", encoding="utf-8")
            output = root / "gimmel.jsonl"
            report = convert(source, config, train, output)
            row = json.loads(output.read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(report["prediction_key"], "beam_lm_0.3")
            self.assertEqual(row["prediction"], "שלום עולם")
            self.assertEqual(row["ctc_selected_lm_weight"], 0.3)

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
