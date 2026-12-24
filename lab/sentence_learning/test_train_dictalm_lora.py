import json
import tempfile
import unittest
from pathlib import Path

from prepare_sft_dataset import prepare_dataset
from test_prepare_sft_dataset import make_rows
from train_dictalm_lora import validate_dataset_bundle, validate_quality_gate


class TrainDictalmLoraTests(unittest.TestCase):
    def _write_bundle(self, root: Path):
        splits, manifest = prepare_dataset(
            make_rows(), seed=42, min_examples=20, min_source_groups=20
        )
        root.mkdir(parents=True, exist_ok=True)
        for split, rows in splits.items():
            (root / f"{split}.jsonl").write_text(
                "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
                encoding="utf-8",
            )
        (root / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def test_bundle_integrity_and_test_is_not_training_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            self._write_bundle(root)
            bundle = validate_dataset_bundle(
                root, min_train_examples=5, min_validation_examples=1, min_test_examples=1
            )
            self.assertEqual(len(bundle["train_rows"]), 10)
            self.assertEqual(len(bundle["validation_rows"]), 5)
            self.assertEqual(bundle["test_example_count"], 5)
            self.assertFalse(bundle["test_split_loaded_for_training"])
            sample = bundle["train_rows"][0]
            self.assertEqual([m["role"] for m in sample["prompt"]], ["system", "user"])
            self.assertEqual([m["role"] for m in sample["completion"]], ["assistant"])

    def test_rejects_tampered_split_fingerprint(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            self._write_bundle(root)
            path = root / "train.jsonl"
            first = path.read_text(encoding="utf-8").splitlines()[0]
            path.write_text(path.read_text(encoding="utf-8") + first + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Example count mismatch|fingerprint mismatch"):
                validate_dataset_bundle(
                    root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
                )

    def test_rejects_source_group_leakage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            self._write_bundle(root)
            path = root / "manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            leaked = manifest["source_groups_by_split"]["train"][0]
            manifest["source_groups_by_split"]["test"].append(leaked)
            manifest["split_source_groups"]["test"] += 1
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Source-group leakage"):
                validate_dataset_bundle(
                    root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
                )

    def test_rejects_test_split_not_reserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "data"
            self._write_bundle(root)
            path = root / "manifest.json"
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest["test_split_reserved_for_final_evaluation"] = False
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "reserved for final evaluation"):
                validate_dataset_bundle(
                    root, min_train_examples=1, min_validation_examples=1, min_test_examples=1
                )

    def test_requires_positive_blind_scorecard_with_twenty_pairs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "score.json"
            report = {
                "evidence_status": "positive_quality_signal",
                "paired_source_count": 20,
                "paired_comparison": {
                    "quality_score": {
                        "memory_minus_baseline": 0.4,
                        "bootstrap_95_ci": {"lower_95": 0.1, "upper_95": 0.8},
                    }
                },
            }
            path.write_text(json.dumps(report), encoding="utf-8")
            gate = validate_quality_gate(path)
            self.assertEqual(gate["paired_source_count"], 20)
            self.assertEqual(gate["quality_score_ci_lower_95"], 0.1)
            report["evidence_status"] = "no_demonstrated_quality_improvement"
            path.write_text(json.dumps(report), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "not positive_quality_signal"):
                validate_quality_gate(path)

    def test_rejects_small_sample_and_nonpositive_confidence_bound(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "score.json"
            report = {
                "evidence_status": "positive_quality_signal",
                "paired_source_count": 19,
                "paired_comparison": {
                    "quality_score": {
                        "memory_minus_baseline": 0.4,
                        "bootstrap_95_ci": {"lower_95": 0.1, "upper_95": 0.8},
                    }
                },
            }
            path.write_text(json.dumps(report), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "at least 20"):
                validate_quality_gate(path)
            report["paired_source_count"] = 20
            report["paired_comparison"]["quality_score"]["bootstrap_95_ci"]["lower_95"] = -0.1
            path.write_text(json.dumps(report), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "lower 95% confidence bound"):
                validate_quality_gate(path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
