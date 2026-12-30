import gzip
import json
import tempfile
import unittest
from pathlib import Path

from build_torah_corpora import build, normalized_content_for_split, sha256
from test_stagec_reserved_holdout_plan import StageCReservedHoldoutPlanTests, manifest_for, source_row


PENDING_312 = "קטע בדיקה ייחודי עבור חושן משפט שי״ב י״ד לצורך quarantine ללא אישור."
PENDING_34 = "קטע בדיקה ייחודי עבור חושן משפט ל״ד ל״ד לצורך quarantine ללא אישור."

GROUPS = [
    ("Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|312", "Shulchan Aruch", "Shulchan Arukh, Choshen Mishpat", 311, "312"),
    ("Gemara|Kiddushin|78", "Gemara Bavli", "Kiddushin", 78, "34"),
    ("Gemara|Sanhedrin|48", "Gemara Bavli", "Sanhedrin", 48, "34"),
    ("Rambam|Mishneh Torah, Ritual Slaughter|10", "Rambam", "Mishneh Torah, Ritual Slaughter", 9, "34"),
    ("Rambam|Mishneh Torah, Testimony|12", "Rambam", "Mishneh Torah, Testimony", 11, "34"),
    ("Shulchan Arukh|Shulchan Arukh, Choshen Mishpat|34", "Shulchan Aruch", "Shulchan Arukh, Choshen Mishpat", 33, "34"),
]


def pending_manifest_for():
    def grams(value):
        normalized = normalized_content_for_split(value)
        return sorted({
            sha256(normalized[index:index + 24])
            for index in range(len(normalized) - 23)
        })

    g312 = grams(PENDING_312)
    g34 = grams(PENDING_34)
    keys_312 = [GROUPS[0][0]]
    keys_34 = [entry[0] for entry in GROUPS[1:]]

    def source(qid, reference, text, group_keys, match_segments):
        return {
            "quarantine_id": qid,
            "reference": reference,
            "record_id": "prior-artifact-" + qid,
            "source_text_sha256": sha256(text),
            "normalized_24gram_sha256s": grams(text),
            "prior_split": "train" if "312" in qid else "validation",
            "source_page_status": "unchecked",
            "canonical_ref_verified": False,
            "permission_status": "pending",
            "private_blind_permission": False,
            "metric_eligible": False,
            "license": "CC-BY-SA-4.0",
            "version_title": "Wikisource transcription (CC BY-SA 4.0; page marked unchecked)",
            "exact_source_record_present_in_current_corpus": False,
            "normalized_24gram_match_count": len(g312 if "312" in qid else g34),
            "matched_segment_count": match_segments,
            "matched_source_group_keys": group_keys,
        }

    group_counts = {entry[0]: 1 for entry in GROUPS}
    return {
        "schema_version": "pending-source-quarantine-v1",
        "status": "pending_only_not_permissioned",
        "source_count": 2,
        "sources": [
            source("pending-chm-312-14", "Shulchan Arukh, Choshen Mishpat 312:14", PENDING_312, keys_312, 1),
            source("pending-chm-34-34", "Shulchan Arukh, Choshen Mishpat 34:34", PENDING_34, keys_34, 5),
        ],
        "expected_quarantine_result": {
            "matched_source_group_keys": [entry[0] for entry in GROUPS],
            "group_record_counts": group_counts,
            "expected_pending_quarantine_records": 6,
            "expected_pending_quarantine_source_groups": 6,
            "total_normalized_24gram_matches": len(g312) + len(g34),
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
        rows = []
        for group_key, domain, work, page_index, source_kind in GROUPS:
            pending_text = PENDING_312 if source_kind == "312" else PENDING_34
            rows.append(source_row(
                domain,
                work,
                f"נוסח מקביל {group_key} {pending_text} סוף קטע נוסף",
                page_index,
            ))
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
                self.assertFalse(any(PENDING_312 in row["text"] or PENDING_34 in row["text"] for row in rows))
                self.assertEqual(len({row["record_id"] for row in rows}), len(rows))

            disk_manifest = json.loads((output / "public-splits-manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(disk_manifest["mode"], "public_splits_only")
            pending = disk_manifest["pending_source_quarantine"]
            self.assertEqual(pending["source_count"], 2)
            self.assertEqual(pending["source_group_record_count"], 6)
            self.assertEqual(pending["component_count"], 6)
            self.assertEqual(pending["source_group_keys"], [entry[0] for entry in GROUPS])
            self.assertEqual(sum(pending["source_group_record_counts"].values()), 6)
            self.assertEqual(sum(pending["public_records_removed_by_split"].values()), 6)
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
            with self.assertRaisesRegex(ValueError, "separate pending-source quotation quarantine manifest is required"):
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
