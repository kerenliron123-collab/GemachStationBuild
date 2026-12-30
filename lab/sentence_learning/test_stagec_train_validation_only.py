import gzip
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from build_torah_corpora import build, normalized_content_for_split, sha256


def source_row(domain, work, text, index):
    if domain == "Tanakh":
        structure = {"schema_status": "single_jagged_array_node", "jagged_array_nodes": [{"depth": 2, "section_names": ["Chapter", "Verse"], "address_types": ["Perek", "Pasuk"]}]}
    elif domain == "Gemara Bavli":
        structure = {"schema_status": "single_jagged_array_node", "jagged_array_nodes": [{"depth": 2, "section_names": ["Daf", "Line"], "address_types": ["Talmud", "Integer"]}]}
    else:
        structure = {"schema_status": "single_jagged_array_node", "jagged_array_nodes": [{"depth": 2, "section_names": ["Siman", "Seif"], "address_types": ["Siman", "Seif"]}]}
    return {
        "domain": domain,
        "work": work,
        "text": text,
        "segment_path": [index, 0],
        "source_structure": structure,
        "version_title": "Synthetic test edition",
        "license": "CC-BY-SA",
        "version_source": "https://example.org/attribution",
        "source_url": "https://example.org/source",
        "segment_index": index,
    }


def gram_hashes(value):
    normalized = normalized_content_for_split(value)
    return sorted({sha256(normalized[i:i + 24]) for i in range(len(normalized) - 23)})


def manifest_for(reserved, excerpt):
    return {
        "schema_version": 1,
        "manifest_id": "synthetic-train-validation-only",
        "scope": "stage_c_builder_plan_only",
        "counts": {
            "global_approved_sources": 2,
            "global_independent_metric_eligible_sources": 2,
            "global_public_overlap_exclusions": 0,
            "stagec_independent_metric_eligible_sources": 1,
            "stagec_source_reservations": 1,
            "out_of_scope_rambam_independent_sources": 1,
            "legacy_excerpt_reservations": 1,
        },
        "sources": [{
            "source_id": "synthetic-approved-source",
            "domain": "tanakh",
            "reference": "Genesis 1:1",
            "source_text_sha256": sha256(reserved),
            "permission_status": "approved",
            "usage_scope": "private_blind_evaluation_only",
            "private_blind_holdout_eligible": True,
            "independent_metric_eligible": True,
            "public_test_overlap": False,
            "runtime_retrieval_allowed": False,
            "sft_eligible": False,
            "lora_eligible": False,
            "model_rewrite_allowed": False,
            "model_weights_update_allowed": False,
            "normalized_24gram_sha256s": gram_hashes(reserved),
        }],
        "out_of_scope_sources": [{
            "source_id": "synthetic-rambam-source",
            "domain": "rambam",
            "reference": "Mishneh Torah, Synthetic 1:1",
            "source_text_sha256": sha256("קטע רמבם ייחודי מחוץ לקורפוס Stage C"),
            "permission_status": "approved",
            "usage_scope": "private_blind_evaluation_only",
            "private_blind_holdout_eligible": True,
            "independent_metric_eligible": True,
            "public_test_overlap": False,
            "runtime_retrieval_allowed": False,
            "sft_eligible": False,
            "lora_eligible": False,
            "model_rewrite_allowed": False,
            "model_weights_update_allowed": False,
            "normalized_24gram_sha256s": gram_hashes("קטע רמבם ייחודי מחוץ לקורפוס Stage C"),
        }],
        "legacy_public_excerpt_reservations": [{
            "question_id": "synthetic-public-excerpt",
            "normalized_text_sha256": sha256(normalized_content_for_split(excerpt)),
        }],
        "policy": {
            "plan_only_required": True,
            "emit_public_blind_questions": False,
            "emit_answer_key": False,
            "answer_key_opened": False,
            "training_authorized": False,
            "weights_update_authorized": False,
        },
    }


class StageCTrainValidationOnlyTests(unittest.TestCase):
    def make_input(self, root):
        reserved = "בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃"
        same_after_normalization = "בראשית ברא אלהים את השמים ואת הארץ"
        excerpt = "קטע ציטוט ציבורי ישן ייחודי"
        rows = [
            source_row("Tanakh", "Genesis", reserved, 0),
            source_row("Gemara Bavli", "Yoma", same_after_normalization, 0),
            source_row("Shulchan Aruch", "Shulchan Arukh, Orach Chayim", excerpt, 0),
        ]
        for index, shared_text in (
            (20, "תוכן חוצה תחומים סינתטי אלף ייחודי"),
            (21, "תוכן חוצה תחומים סינתטי בית ייחודי"),
        ):
            rows.extend([
                source_row("Tanakh", "Genesis", shared_text, index),
                source_row("Shulchan Aruch", "Shulchan Arukh, Orach Chayim", shared_text, index),
            ])
        for index in range(1, 10):
            rows.extend([
                source_row("Tanakh", "Genesis", f"פסוק סינתטי ייחודי {index}", index),
                source_row("Gemara Bavli", "Yoma", f"קטע סינתטי ייחודי {index}", index),
                source_row("Shulchan Aruch", "Shulchan Arukh, Orach Chayim", f"סעיף סינתטי ייחודי {index}", index),
            ])
        input_path = root / "synthetic-input.jsonl"
        input_path.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
            encoding="utf-8",
        )
        return input_path, reserved, excerpt

    def test_build_writes_only_train_validation_and_hash_only_audits(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, reserved, excerpt = self.make_input(root)
            manifest_path = root / "holdout.json"
            manifest_path.write_text(json.dumps(manifest_for(reserved, excerpt), ensure_ascii=False), encoding="utf-8")
            output = root / "train-validation"
            manifest = build(
                input_path,
                output,
                seed=17,
                reserved_holdout_manifest=manifest_path,
                train_validation_only=True,
            )
            self.assertEqual(
                sorted(p.name for p in output.iterdir()),
                ["cross_corpus_split_hashes.json.gz", "manifest.json", "reserved_component_audit.json", "train.jsonl.gz", "validation.jsonl.gz"],
            )
            self.assertTrue(manifest["test_partition_reserved"])
            self.assertFalse(manifest["test_partition_emitted"])
            self.assertGreater(manifest["test_records_withheld"], 0)
            self.assertGreater(manifest["reserved_holdout_records_withheld"], 0)
            self.assertEqual(manifest["reserved_public_excerpt_question_count"], 1)
            self.assertEqual(manifest["split_text_leakage_counts"], {
                "train_validation": 0, "train_test": 0, "validation_test": 0,
            })
            self.assertEqual(manifest["private_source_hash_leakage_counts"], {
                "train": 0, "validation": 0, "test": 0,
            })
            self.assertEqual(manifest["private_source_component_leakage_counts"], {
                "train": 0, "validation": 0, "test": 0,
            })
            self.assertEqual(manifest["reserved_excerpt_hash_leakage_counts"], {
                "train": 0, "validation": 0, "test": 0,
            })
            self.assertFalse(manifest["blind_questions_created"])
            self.assertFalse(manifest["answer_key_created"])
            self.assertFalse(manifest["packet_created"])
            self.assertFalse(manifest["training_started"])
            self.assertFalse(manifest["model_weights_changed"])
            self.assertFalse(manifest["source_texts_in_manifest"])
            audit = json.loads((output / "reserved_component_audit.json").read_text(encoding="utf-8"))
            with gzip.open(output / "cross_corpus_split_hashes.json.gz", "rt", encoding="utf-8") as handle:
                cross = json.load(handle)
            self.assertEqual(
                set(cross["split_hashes"]),
                {"train", "validation", "test", "reserved_holdout"},
            )
            self.assertEqual(
                cross["split_hash_counts"],
                {split: len(values) for split, values in cross["split_hashes"].items()},
            )
            self.assertFalse(cross["source_texts_included"])
            self.assertFalse(cross["blind_questions_included"])
            self.assertFalse(cross["answer_key_included"])
            self.assertFalse(audit["source_texts_in_audit"])
            self.assertFalse(audit["excerpt_texts_in_audit"])
            self.assertEqual(audit["reserved_public_excerpt_question_ids"], ["synthetic-public-excerpt"])

            seen_ids = set()
            normalized_by_split = {}
            for split in ("train", "validation"):
                with gzip.open(output / f"{split}.jsonl.gz", "rt", encoding="utf-8") as handle:
                    rows = [json.loads(line) for line in handle if line.strip()]
                self.assertEqual(len(rows), manifest["train_records" if split == "train" else "validation_records"])
                self.assertTrue(rows)
                self.assertTrue(all(row["split"] == split for row in rows))
                for row in rows:
                    self.assertEqual(hashlib.sha256(row["text"].encode("utf-8")).hexdigest(), row["text_sha256"])
                    self.assertEqual(len(row["source_text_sha256"]), 64)
                    self.assertNotIn(row["record_id"], seen_ids)
                    seen_ids.add(row["record_id"])
                normalized_by_split[split] = {normalized_content_for_split(row["text"]) for row in rows}
            self.assertFalse(normalized_by_split["train"] & normalized_by_split["validation"])
            all_output_texts = normalized_by_split["train"] | normalized_by_split["validation"]
            self.assertNotIn(normalized_content_for_split(reserved), all_output_texts)
            self.assertNotIn(normalized_content_for_split(excerpt), all_output_texts)

    def test_mode_selection_is_explicit_and_mutually_exclusive(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, reserved, excerpt = self.make_input(root)
            manifest_path = root / "holdout.json"
            manifest_path.write_text(json.dumps(manifest_for(reserved, excerpt), ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "exactly one safe output mode"):
                build(input_path, root / "both", reserved_holdout_manifest=manifest_path, plan_only=True, train_validation_only=True)
            with self.assertRaisesRegex(ValueError, "exactly one safe output mode"):
                build(input_path, root / "none", reserved_holdout_manifest=manifest_path, plan_only=False, train_validation_only=False)

    def test_train_validation_mode_refuses_nonempty_output_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, reserved, excerpt = self.make_input(root)
            manifest_path = root / "holdout.json"
            manifest_path.write_text(json.dumps(manifest_for(reserved, excerpt), ensure_ascii=False), encoding="utf-8")
            output = root / "existing"
            output.mkdir()
            (output / "do-not-overwrite.txt").write_text("preserve", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "absent or empty"):
                build(input_path, output, reserved_holdout_manifest=manifest_path, train_validation_only=True)
            self.assertEqual((output / "do-not-overwrite.txt").read_text(encoding="utf-8"), "preserve")


if __name__ == "__main__":
    unittest.main(verbosity=2)
