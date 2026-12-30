import gzip
import json
import tempfile
import unittest
from pathlib import Path

from build_torah_corpora import build
from test_stagec_reserved_holdout_plan import StageCReservedHoldoutPlanTests, manifest_for


class StageCPublicSplitsOnlyTests(unittest.TestCase):
    def make_inputs(self, root: Path):
        input_path, protected_source, legacy_excerpt = StageCReservedHoldoutPlanTests().make_input(root)
        manifest_path = root / "holdout.json"
        manifest_path.write_text(
            json.dumps(manifest_for(protected_source, legacy_excerpt), ensure_ascii=False),
            encoding="utf-8",
        )
        return input_path, manifest_path, protected_source, legacy_excerpt

    def test_public_splits_only_writes_train_validation_and_manifest_only(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, manifest_path, protected_source, legacy_excerpt = self.make_inputs(root)
            output = root / "public-output"

            manifest = build(
                input_path,
                output,
                seed=17,
                reserved_holdout_manifest=manifest_path,
                public_splits_only=True,
            )

            self.assertEqual(
                sorted(p.name for p in output.iterdir()),
                ["public-splits-manifest.json", "train.jsonl.gz", "validation.jsonl.gz"],
            )
            self.assertNotIn("test", [p.name for p in output.iterdir()])
            self.assertFalse((output / "blind_test_questions").exists())
            self.assertFalse((output / "blind_test_answer_key").exists())
            self.assertFalse((output / "answer-key.json").exists())
            self.assertFalse((output / "blind-packet.json").exists())

            for split in ("train", "validation"):
                rows = []
                with gzip.open(output / f"{split}.jsonl.gz", "rt", encoding="utf-8") as handle:
                    rows = [json.loads(line) for line in handle if line.strip()]
                self.assertGreater(len(rows), 0)
                self.assertTrue(all(row["split"] == split for row in rows))
                self.assertTrue(all(row["text"] not in {protected_source, legacy_excerpt} for row in rows))
                self.assertEqual(len({row["record_id"] for row in rows}), len(rows))

            disk_manifest = json.loads((output / "public-splits-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(disk_manifest["mode"], "public_splits_only")
            self.assertEqual(disk_manifest["train"]["records"], manifest["train"]["records"])
            self.assertEqual(disk_manifest["validation"]["records"], manifest["validation"]["records"])
            self.assertEqual(disk_manifest["reserved_holdout"]["source_count"], 2)
            self.assertEqual(disk_manifest["reserved_holdout"]["record_count"], manifest["reserved_holdout"]["record_count"])
            self.assertFalse(disk_manifest["forbidden_outputs"]["test_split_written"])
            self.assertFalse(disk_manifest["forbidden_outputs"]["blind_questions_created"])
            self.assertFalse(disk_manifest["forbidden_outputs"]["answer_key_created"])
            self.assertFalse(disk_manifest["forbidden_outputs"]["blind_packet_created"])
            self.assertFalse(disk_manifest["forbidden_outputs"]["training_started"])
            self.assertFalse(disk_manifest["forbidden_outputs"]["model_weights_changed"])
            self.assertFalse(disk_manifest["source_texts_in_manifest"])

    def test_safe_modes_are_mutually_exclusive_and_required(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, manifest_path, _, _ = self.make_inputs(root)

            with self.assertRaisesRegex(ValueError, "Select exactly one safe mode"):
                build(input_path, root / "none", reserved_holdout_manifest=manifest_path)

            with self.assertRaisesRegex(ValueError, "Select exactly one safe mode"):
                build(
                    input_path,
                    root / "both",
                    reserved_holdout_manifest=manifest_path,
                    plan_only=True,
                    public_splits_only=True,
                )

            self.assertFalse((root / "none").exists())
            self.assertFalse((root / "both").exists())

    def test_public_splits_only_requires_hash_only_holdout_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, _, _, _ = self.make_inputs(root)
            with self.assertRaisesRegex(ValueError, "hash-only reserved-holdout manifest is required"):
                build(input_path, root / "out", public_splits_only=True)
            self.assertFalse((root / "out").exists())

    def test_public_splits_only_refuses_nonempty_output_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, manifest_path, _, _ = self.make_inputs(root)
            output = root / "out"
            output.mkdir()
            marker = output / "existing.txt"
            marker.write_text("do not overwrite", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "must be absent or empty"):
                build(
                    input_path,
                    output,
                    reserved_holdout_manifest=manifest_path,
                    public_splits_only=True,
                )
            self.assertEqual(marker.read_text(encoding="utf-8"), "do not overwrite")
            self.assertEqual(sorted(p.name for p in output.iterdir()), ["existing.txt"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
