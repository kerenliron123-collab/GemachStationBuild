import gzip
import json
import tempfile
import unittest
from pathlib import Path

from build_torah_corpora import build, normalized_content_for_split, sha256
from test_stagec_reserved_holdout_plan import StageCReservedHoldoutPlanTests, manifest_for, source_row


PENDING_312 = "קטע בדיקה ייחודי עבור חושן משפט שי״ב י״ד לצורך quarantine ללא אישור."
PENDING_34 = "קטע בדיקה ייחודי עבור חושן משפט ל״ד ל״ד לצורך quarantine ללא אישור."


def pending_manifest_for():
    def source(quarantine_id, reference, text, expected_variants):
        normalized = normalized_content_for_split(text)
        return {
            "quarantine_id": quarantine_id,
            "reference": reference,
            "record_id": "synthetic-" + quarantine_id,
            "source_group_key": "",
            "source_text_sha256": sha256(text),
            "normalized_24gram_sha256s": sorted({
                sha256(normalized[index:index + 24])
                for index in range(len(normalized) - 23)
            }),
            "version_title": "Wikisource transcription (CC BY-SA 4.0; page marked unchecked)",
            "license": "CC-BY-SA-4.0",
            "source_page_status": "unchecked",
            "canonical_ref_verified": False,
            "permission_status": "pending",
            "private_blind_permission": False,
            "metric_eligible": False,
            "expected_variant_groups": expected_variants,
        }

    return {
        "schema_version": "pending-source-quarantine-v1",
        "status": "pending_only_not_permissioned",
        "source_count": 2,
        "sources": [
            source("pending-chm-312-14", "Shulchan Arukh, Choshen Mishpat 312:14", PENDING_312, []),
            source("pending-chm-34-34", "Shulchan Arukh, Choshen Mishpat 34:34", PENDING_34, []),
        ],
        "expected_quarantine_result": {
            "expected_pending_quarantine_records": 4,
            "expected_pending_quarantine_source_groups": 4,
        },
        "policy": {
            "source_text_in_manifest": False,
            "blind_evaluation_permission": False,
            "metric_eligible": False,
        },
    }


class StageCPublicSplitsOnlyTests(unittest.TestCase):
    def make_inputs(self, root: Path):
        input_path, protected_source, legacy_excerpt = StageCReservedHoldoutPlanTests().make_input(root)
        rows = [
            source_row("Shulchan Aruch", "Shulchan Arukh, Choshen Mishpat", PENDING_312, 311),
            source_row("Shulchan Aruch", "Shulchan Arukh, Choshen Mishpat", PENDING_34, 33),
            source_row("Gemara Bavli", "Kiddushin", "ציטוט מקדים " + PENDING_34 + " המשך קטע", 77),
            source_row("Gemara Bavli", "Sanhedrin", "ציטוט מקדים נוסף " + PENDING_34 + " המשך קטע", 47),
        ]
        with input_path.open("a", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")

        manifest_path = root / "holdout.json"
        manifest_path.write_text(
            json.dumps(manifest_for(protected_source, legacy_excerpt), ensure_ascii=False),
            encoding="utf-8",
        )
        pending_path = root / "pending-quarantine.json"
        pending_path.write_text(
            json.dumps(pending_manifest_for(), ensure_ascii=False),
            encoding="utf-8",
        )
        return input_path, manifest_path, pending_path, protected_source, legacy_excerpt

    def test_public_splits_only_writes_train_validation_and_manifest_only(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, manifest_path, pending_path, protected_source, legacy_excerpt = self.make_inputs(root)
            output = root / "public-output"

            manifest = build(
                input_path,
                output,
                seed=17,
                reserved_holdout_manifest=manifest_path,
                public_splits_only=True,
                pending_quarantine_manifest=pending_path,
            )

            self.assertEqual(
                sorted(p.name for p in output.iterdir()),
                ["public-splits-manifest.json", "train.jsonl.gz", "validation.jsonl.gz"],
            )
            self.assertFalse((output / "blind_test_questions").exists())
            self.assertFalse((output / "blind_test_answer_key").exists())
            self.assertFalse((output / "answer-key.json").exists())
            self.assertFalse((output / "blind-packet.json").exists())

            for split in ("train", "validation"):
                with gzip.open(output / f"{split}.jsonl.gz", "rt", encoding="utf-8") as handle:
                    rows = [json.loads(line) for line in handle if line.strip()]
                self.assertGreater(len(rows), 0)
                self.assertTrue(all(row["split"] == split for row in rows))
                self.assertTrue(all(row["text"] not in {protected_source, legacy_excerpt, PENDING_312, PENDING_34} for row in rows))
                self.assertFalse(any(PENDING_34 in row["text"] for row in rows))
                self.assertEqual(len({row["record_id"] for row in rows}), len(rows))

            disk_manifest = json.loads((output / "public-splits-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(disk_manifest["mode"], "public_splits_only")
            self.assertEqual(disk_manifest["train"]["records"], manifest["train"]["records"])
            self.assertEqual(disk_manifest["validation"]["records"], manifest["validation"]["records"])
            self.assertEqual(disk_manifest["reserved_holdout"]["source_count"], 2)
            self.assertEqual(disk_manifest["reserved_holdout"]["record_count"], manifest["reserved_holdout"]["record_count"])
            pending = disk_manifest["pending_source_quarantine"]
            self.assertEqual(pending["source_count"], 2)
            self.assertEqual(pending["record_count"], 4)
            self.assertEqual(pending["component_count"], 4)
            self.assertEqual(pending["matched_source_group_key_count"], 4)
            self.assertEqual(sum(pending["public_records_removed_by_split"].values()), 4)
            self.assertFalse(pending["metric_eligible"])
            self.assertFalse(pending["private_blind_permission"])
            self.assertFalse(disk_manifest["forbidden_outputs"]["test_split_written"])
            self.assertFalse(disk_manifest["forbidden_outputs"]["blind_questions_created"])
            self.assertFalse(disk_manifest["forbidden_outputs"]["answer_key_created"])
            self.assertFalse(disk_manifest["forbidden_outputs"]["blind_packet_created"])
            self.assertFalse(disk_manifest["forbidden_outputs"]["training_started"])
            self.assertFalse(disk_manifest["forbidden_outputs"]["model_weights_changed"])
            self.assertFalse(disk_manifest["source_texts_in_manifest"])

    def test_pending_quarantine_manifest_is_required_for_public_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, manifest_path, _, _, _ = self.make_inputs(root)
            with self.assertRaisesRegex(ValueError, "separate pending-source quarantine manifest is required"):
                build(
                    input_path,
                    root / "out",
                    reserved_holdout_manifest=manifest_path,
                    public_splits_only=True,
                )
            self.assertFalse((root / "out").exists())

    def test_safe_modes_are_mutually_exclusive_and_required(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, manifest_path, pending_path, _, _ = self.make_inputs(root)

            with self.assertRaisesRegex(ValueError, "Select exactly one safe mode"):
                build(input_path, root / "none", reserved_holdout_manifest=manifest_path)

            with self.assertRaisesRegex(ValueError, "Select exactly one safe mode"):
                build(
                    input_path,
                    root / "both",
                    reserved_holdout_manifest=manifest_path,
                    plan_only=True,
                    public_splits_only=True,
                    pending_quarantine_manifest=pending_path,
                )

            self.assertFalse((root / "none").exists())
            self.assertFalse((root / "both").exists())

    def test_public_splits_only_requires_hash_only_holdout_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, _, pending_path, _, _ = self.make_inputs(root)
            with self.assertRaisesRegex(ValueError, "hash-only reserved-holdout manifest is required"):
                build(
                    input_path,
                    root / "out",
                    public_splits_only=True,
                    pending_quarantine_manifest=pending_path,
                )
            self.assertFalse((root / "out").exists())

    def test_public_splits_only_refuses_nonempty_output_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, manifest_path, pending_path, _, _ = self.make_inputs(root)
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
                    pending_quarantine_manifest=pending_path,
                )
            self.assertEqual(marker.read_text(encoding="utf-8"), "do not overwrite")
            self.assertEqual(sorted(p.name for p in output.iterdir()), ["existing.txt"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
