import gzip
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from build_rambam_train_validation_only import (
    flatten_with_paths,
    align_public_groups_to_stagec,
    load_public_excerpt_reservations,
    load_stagec_split_hashes,
    make_record,
    normalize_public_excerpt,
    write_train_validation_artifact,
)


class RambamTrainValidationOnlyTests(unittest.TestCase):
    def setUp(self):
        self.file_entry = {
            "path": "json/Halakhah/Mishneh Torah/Sefer Ahavah/Mishneh Torah, Blessings/Hebrew/Wikisource Mishneh Torah.json",
            "oid": "a" * 40,
            "size": 100,
        }
        self.text = "טקסט מדויק לבדיקה עם מילים ייחודיות ושמירת מקור."
        self.chapters = [
            f"{self.file_entry['path']}#chapter=1",
            f"{self.file_entry['path']}#chapter=2",
        ]
        self.record_train = make_record(
            file_entry=self.file_entry,
            work="Mishneh Torah, Blessings",
            sefer="Sefer Ahavah",
            chapter_index=1,
            nested_path=(0, 1),
            text=self.text,
            split="train",
            component_chapters=self.chapters,
            segment_index=1,
        )
        self.record_validation = make_record(
            file_entry=self.file_entry,
            work="Mishneh Torah, Blessings",
            sefer="Sefer Ahavah",
            chapter_index=3,
            nested_path=(1,),
            text="טקסט אחר ונפרד לחלוטין עבור בדיקת האימות.",
            split="validation",
            component_chapters=[f"{self.file_entry['path']}#chapter=3"],
            segment_index=2,
        )

    def test_flatten_with_paths_preserves_nested_indices_and_text(self):
        node = [
            ["טקסט ראשון", "", " טקסט שני "],
            "טקסט שלישי",
            [None, ["טקסט רביעי"]],
        ]
        self.assertEqual(
            list(flatten_with_paths(node)),
            [
                ((0, 0), "טקסט ראשון"),
                ((0, 2), " טקסט שני "),
                ((1,), "טקסט שלישי"),
                ((2, 1, 0), "טקסט רביעי"),
            ],
        )

    def test_public_excerpt_normalization_matches_stagec_unicode_and_html_rules(self):
        self.assertEqual(
            normalize_public_excerpt("בְּרֵאשִׁ֖ית&nbsp;בָּרָא׃"),
            "בראשית ברא",
        )

    def test_stagec_split_hash_manifest_is_hash_only_and_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "stagec-hashes.json.gz"
            train_hash = hashlib.sha256(b"stagec train").hexdigest()
            validation_hash = hashlib.sha256(b"stagec validation").hexdigest()
            test_hash = hashlib.sha256(b"stagec test").hexdigest()
            reserved_hash = hashlib.sha256(b"stagec reserved").hexdigest()
            doc = {
                "schema_version": "cross-corpus-normalized-split-hashes-v1",
                "normalization_algorithm": "NFKC; HTML entity decode; lowercase; remove Unicode Mark; punctuation/symbols to spaces; collapse whitespace; SHA-256",
                "source_texts_included": False,
                "blind_questions_included": False,
                "answer_key_included": False,
                "answer_key_opened": False,
                "split_hashes": {
                    "train": [train_hash],
                    "validation": [validation_hash],
                    "test": [test_hash],
                    "reserved_holdout": [reserved_hash],
                },
                "split_hash_counts": {
                    "train": 1, "validation": 1, "test": 1, "reserved_holdout": 1,
                },
            }
            with gzip.open(path, "wt", encoding="utf-8") as handle:
                json.dump(doc, handle)
            result = load_stagec_split_hashes(path)
            self.assertEqual(result["train"], {train_hash})
            self.assertEqual(result["validation"], {validation_hash})
            bad = dict(doc)
            bad["split_hashes"] = dict(doc["split_hashes"])
            bad["split_hashes"]["validation"] = [train_hash]
            with gzip.open(path, "wt", encoding="utf-8") as handle:
                json.dump(bad, handle)
            with self.assertRaisesRegex(ValueError, "both train and validation"):
                load_stagec_split_hashes(path)

    def test_stagec_alignment_forces_same_split_and_reserves_conflicts(self):
        groups = [
            {"split": "validation", "stagec_split_labels": {"train"}, "name": "force-train"},
            {"split": "train", "stagec_split_labels": {"validation"}, "name": "force-validation"},
            {"split": "train", "stagec_split_labels": {"train", "validation"}, "name": "conflict"},
            {"split": "validation", "stagec_split_labels": {"test"}, "name": "stagec-test"},
            {"split": "train", "stagec_split_labels": set(), "name": "unmatched"},
        ]
        public, reserved, counts = align_public_groups_to_stagec(groups)
        by_name = {row["name"]: row for row in public + reserved}
        self.assertEqual(by_name["force-train"]["split"], "train")
        self.assertEqual(by_name["force-validation"]["split"], "validation")
        self.assertEqual(by_name["conflict"]["split"], "reserved_holdout")
        self.assertEqual(by_name["stagec-test"]["split"], "reserved_holdout")
        self.assertEqual(by_name["unmatched"]["split"], "train")
        self.assertEqual({row["name"] for row in reserved}, {"conflict", "stagec-test"})
        self.assertEqual(counts["forced_train_groups"], 1)
        self.assertEqual(counts["forced_validation_groups"], 1)
        self.assertEqual(counts["reserved_cross_train_validation_conflict_groups"], 1)
        self.assertEqual(counts["reserved_stagec_test_or_holdout_groups"], 1)

    def test_record_keeps_exact_text_and_unverified_file_locator(self):
        row = self.record_train
        self.assertEqual(row["text"], self.text)
        self.assertEqual(row["text_sha256"], hashlib.sha256(self.text.encode()).hexdigest())
        self.assertEqual(row["source_text_sha256"], row["text_sha256"])
        self.assertEqual(row["segment_path"], [0, 0, 1])
        self.assertEqual(row["locator_type"], "source_json_nested_path")
        self.assertFalse(row["canonical_ref_verified"])
        self.assertFalse(row["formal_reference_available"])
        self.assertIn("#text/0/0/1", row["reference"])
        self.assertEqual(row["source_structure"]["source_git_blob_sha1"], "a" * 40)
        self.assertEqual(row["duplicate_source_group_keys"], self.chapters)
        self.assertEqual(len(row["split_component_id"]), 20)

    def test_public_excerpt_registry_fails_closed(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "excerpt.json"
            questions = [
                {"question_id": f"q{i}", "normalized_text_sha256": hashlib.sha256(f"hash{i}".encode()).hexdigest()}
                for i in range(15)
            ]
            path.write_text(json.dumps({
                "schema_version": 1,
                "answer_key_opened": False,
                "answer_key_downloaded": False,
                "questions": questions,
            }), encoding="utf-8")
            self.assertEqual(len(load_public_excerpt_reservations(path)), 15)
            doc = json.loads(path.read_text(encoding="utf-8"))
            doc["questions"].pop()
            path.write_text(json.dumps(doc), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "exactly the 15"):
                load_public_excerpt_reservations(path)

    def test_writer_emits_only_train_validation_and_hash_only_audits(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "dataset"
            sources = [
                {"source_id": f"src{i}", "source_text_sha256": hashlib.sha256(f"protected{i}".encode()).hexdigest()}
                for i in range(9)
            ]
            source_report = [
                {
                    "source_id": f"src{i}",
                    "reference": f"Mishneh Torah, Synthetic {i}:1",
                    "metric_eligible": i < 7,
                    "public_overlap_excluded": i >= 7,
                }
                for i in range(9)
            ]
            questions = [
                {"question_id": f"q{i}", "normalized_text_sha256": hashlib.sha256(f"excerpt{i}".encode()).hexdigest()}
                for i in range(15)
            ]
            excerpt_matches = {"q0": [self.chapters[0]], **{f"q{i}": [] for i in range(1, 15)}}
            reserved_groups = [{"chapters": [self.chapters[0]], "records": 4}]
            manifest = write_train_validation_artifact(
                output_dir=out,
                rows_by_split={"train": [self.record_train], "validation": [self.record_validation]},
                source={
                    "repository": "Sefaria/database_export",
                    "revision": "pinned-test-revision",
                    "version_title": "Wikisource Mishneh Torah",
                    "license": "CC-BY-SA",
                    "main_text_file_count": 84,
                },
                split_counts={
                    "train": {"records": 1, "chapters": 1, "groups": 1},
                    "validation": {"records": 1, "chapters": 1, "groups": 1},
                    "test": {"records": 2, "chapters": 1, "groups": 1},
                },
                reserved_groups=reserved_groups,
                source_report=source_report,
                protected_sources=sources,
                public_excerpt_reservations=questions,
                public_excerpt_matches=excerpt_matches,
                cross_corpus_alignment={
                    "stagec_split_hash_counts": {"train": 1, "validation": 1, "test": 1, "reserved_holdout": 1},
                    "rambam_groups_forced_or_reserved_by_stagec": {},
                    "cross_corpus_public_split_leakage_counts": {},
                },
                leakage={
                    "protected_source_chapters_in_public_splits": {"train": 0, "validation": 0, "test": 0},
                    "normalized_segment_collisions_across_public_splits": {
                        "train_validation": 0, "train_test": 0, "validation_test": 0,
                    },
                    "public_excerpt_hash_leakage_counts": {"train": 0, "validation": 0, "test": 0},
                    "cross_corpus_public_split_leakage_counts": {},
                },
            )
            self.assertEqual(
                sorted(p.name for p in out.iterdir()),
                ["manifest.json", "reserved_component_audit.json", "train.jsonl.gz", "validation.jsonl.gz"],
            )
            self.assertTrue(manifest["test_partition_reserved"])
            self.assertFalse(manifest["test_partition_emitted"])
            self.assertEqual(manifest["test_records_withheld"], 2)
            self.assertEqual(manifest["private_source_count"], 9)
            self.assertEqual(manifest["metric_eligible_private_source_count"], 7)
            self.assertEqual(manifest["public_overlap_excluded_private_source_count"], 2)
            self.assertEqual(manifest["public_excerpt_question_reservations_total"], 15)
            self.assertEqual(manifest["public_excerpt_question_matches_found"], 1)
            self.assertEqual(manifest["cross_corpus_alignment"]["stagec_split_hash_counts"]["train"], 1)
            self.assertEqual(manifest["cross_corpus_public_split_leakage_counts"], {})
            for key in (
                "blind_questions_created", "answer_key_created", "answer_key_opened",
                "answer_key_downloaded", "packet_created", "inference_run",
                "scoring_run", "training_started", "model_weights_changed",
                "runtime_retrieval_allowed", "model_rewrite_allowed", "sft_eligible", "lora_eligible",
            ):
                self.assertFalse(manifest[key])
            audit = json.loads((out / "reserved_component_audit.json").read_text(encoding="utf-8"))
            self.assertFalse(audit["source_texts_in_audit"])
            self.assertEqual(len(audit["reserved_source_ids"]), 9)
            self.assertEqual(len(audit["reserved_public_excerpt_question_ids"]), 15)
            self.assertEqual(audit["matched_public_excerpt_question_ids"], ["q0"])
            with gzip.open(out / "train.jsonl.gz", "rt", encoding="utf-8") as handle:
                train = [json.loads(line) for line in handle if line.strip()]
            with gzip.open(out / "validation.jsonl.gz", "rt", encoding="utf-8") as handle:
                validation = [json.loads(line) for line in handle if line.strip()]
            self.assertEqual(train[0]["split"], "train")
            self.assertEqual(validation[0]["split"], "validation")

    def test_writer_refuses_nonempty_directory_and_test_split_input(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "existing"
            out.mkdir()
            (out / "keep.txt").write_text("keep", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "absent or empty"):
                write_train_validation_artifact(
                    output_dir=out,
                    rows_by_split={"train": [], "validation": []},
                    source={}, split_counts={}, reserved_groups=[], source_report=[],
                    protected_sources=[], public_excerpt_reservations=[],
                    public_excerpt_matches={}, cross_corpus_alignment={},
                    leakage={"cross_corpus_public_split_leakage_counts": {}},
                )
            self.assertEqual((out / "keep.txt").read_text(encoding="utf-8"), "keep")

            with self.assertRaisesRegex(ValueError, "Only Train and Validation"):
                write_train_validation_artifact(
                    output_dir=Path(td) / "not-used",
                    rows_by_split={"train": [], "validation": [], "test": []},
                    source={}, split_counts={}, reserved_groups=[], source_report=[],
                    protected_sources=[], public_excerpt_reservations=[],
                    public_excerpt_matches={}, cross_corpus_alignment={},
                    leakage={"cross_corpus_public_split_leakage_counts": {}},
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
