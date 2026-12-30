import gzip
import json
import tempfile
import unittest
from pathlib import Path

from build_torah_corpora import build, normalized_content_for_split, sha256, WIKISOURCE_CHOSHEN
from test_stagec_reserved_holdout_plan import StageCReservedHoldoutPlanTests, manifest_for, source_row


PENDING_ROWS = {
    row["reference"]: row
    for row in WIKISOURCE_CHOSHEN
    if row.get("reference") in {
        "Shulchan Arukh, Choshen Mishpat 312:14",
        "Shulchan Arukh, Choshen Mishpat 34:34",
    }
}
PENDING_312 = PENDING_ROWS["Shulchan Arukh, Choshen Mishpat 312:14"]["text"]
PENDING_34 = PENDING_ROWS["Shulchan Arukh, Choshen Mishpat 34:34"]["text"]


def pending_manifest_for(variant_rows):
    pending_sources = []
    matched_by_source_group = {}
    for row in variant_rows:
        normalized = normalized_content_for_split(row["text"])
        group_key = f"Gemara|{row['work']}|{row['segment_path'][0]}"
        matched_by_source_group[group_key] = {
            sha256(normalized[index:index + 24])
            for index in range(len(normalized) - 23)
        }

    for reference in sorted(PENDING_ROWS):
        source_row_value = PENDING_ROWS[reference]
        normalized = normalized_content_for_split(source_row_value["text"])
        grams = sorted({
            sha256(normalized[index:index + 24])
            for index in range(len(normalized) - 23)
        })
        expected_variants = []
        if reference == "Shulchan Arukh, Choshen Mishpat 34:34":
            for group_key, group_text_hashes in sorted(matched_by_source_group.items()):
                matched = set(grams) & group_text_hashes
                if matched:
                    expected_variants.append({
                        "source_group_key": group_key,
                        "matched_24gram_count": len(matched),
                    })
        pending_sources.append({
            "quarantine_id": "pending-chm-312-14" if reference.endswith("312:14") else "pending-chm-34-34",
            "reference": reference,
            "source_group_key": source_row_value["reference_group"],
            "source_text_sha256": sha256(source_row_value["text"]),
            "normalized_24gram_sha256s": grams,
            "source_record_present_in_pinned_builder": True,
            "source_record_present_in_pinned_input_jsonl": False,
            "source_text_present_in_manifest": False,
            "version_title": "Wikisource transcription (CC BY-SA 4.0; page marked unchecked)",
            "license": "CC-BY-SA-4.0",
            "source_url": source_row_value["source_url"],
            "source_page_status": "unchecked",
            "canonical_ref_verified": False,
            "permission_status": "pending",
            "private_blind_permission": False,
            "metric_eligible": False,
            "sft_eligible": False,
            "lora_eligible": False,
            "expected_variant_groups": expected_variants,
        })

    return {
        "schema_version": "pending-source-quarantine-v2",
        "status": "pending_only_not_permissioned",
        "source_count": 2,
        "sources": pending_sources,
        "source_records_found_by_exact_sha256_in_input_jsonl": 0,
        "related_source_groups": [
            {
                "source_group_key": "Gemara|Kiddushin|78",
                "prior_and_current_24gram_match_count": 5,
                "pinned_input_record_count": 1,
            },
            {
                "source_group_key": "Gemara|Sanhedrin|48",
                "prior_and_current_24gram_match_count": 17,
                "pinned_input_record_count": 1,
            },
        ],
        "expected_quarantine_result": {
            "matched_group_key_count": 4,
            "minimum_matched_group_key_count": 4,
            "required_related_source_groups": [
                {"source_group_key": "Gemara|Kiddushin|78", "matched_24gram_count": 5},
                {"source_group_key": "Gemara|Sanhedrin|48", "matched_24gram_count": 17},
            ],
        },
        "policy": {
            "source_text_in_manifest": False,
            "blind_evaluation_permission": False,
            "metric_eligible": False,
            "train_or_validation_allowed": False,
            "runtime_retrieval_allowed": False,
            "sft_allowed": False,
            "lora_allowed": False,
            "model_weights_update_allowed": False,
            "related_groups_are_withheld_whole": True,
            "prior_24gram_matches_recomputed_in_this_run": True,
            "extra_related_groups_must_also_be_withheld": True,
        },
    }


class StageCPublicSplitsOnlyTests(unittest.TestCase):
    def make_inputs(self, root: Path):
        input_path, protected_source, legacy_excerpt = StageCReservedHoldoutPlanTests().make_input(root)
        rows = [
            source_row("Gemara Bavli", "Kiddushin", "ציטוט מקדים " + PENDING_34 + " המשך קטע", 78),
            source_row("Gemara Bavli", "Sanhedrin", "ציטוט מקדים נוסף " + PENDING_34 + " המשך קטע", 48),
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
            json.dumps(pending_manifest_for(rows), ensure_ascii=False),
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
            self.assertEqual(pending["minimum_matched_source_group_key_count"], 4)
            self.assertEqual(
                set(pending["matched_source_group_keys"]),
                {
                    "Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|312",
                    "Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|34",
                    "Gemara|Kiddushin|78",
                    "Gemara|Sanhedrin|48",
                },
            )
            self.assertTrue(pending["prior_24gram_matches_recomputed_in_this_run"])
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
