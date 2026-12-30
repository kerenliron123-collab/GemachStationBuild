import hashlib
import json
import subprocess
import sys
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


def normalized_gram_hashes(source_text):
    normalized = normalized_content_for_split(source_text)
    return sorted({sha256(normalized[index:index + 24]) for index in range(len(normalized) - 23)})


def manifest_for(source_text, excerpt_text):
    return {
        "schema_version": 1,
        "manifest_id": "synthetic-reserved-holdout-test",
        "scope": "stage_c_builder_plan_only",
        "counts": {
            "global_approved_sources": 22,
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
            "source_text_sha256": sha256(source_text),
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
            "normalized_24gram_sha256s": normalized_gram_hashes(source_text),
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
            "normalized_24gram_sha256s": normalized_gram_hashes("קטע רמבם ייחודי מחוץ לקורפוס Stage C"),
        }],
        "legacy_public_excerpt_reservations": [{
            "question_id": "synthetic-legacy-question",
            "normalized_text_sha256": sha256(normalized_content_for_split(excerpt_text)),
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


class StageCReservedHoldoutPlanTests(unittest.TestCase):
    def make_input(self, root):
        reserved = "בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃"
        same_after_normalization = "בראשית ברא אלהים את השמים ואת הארץ"
        legacy_excerpt = "קטע ציטוט ציבורי ישן ייחודי"
        rows = [
            source_row("Tanakh", "Genesis", reserved, 0),
            source_row("Gemara Bavli", "Yoma", same_after_normalization, 0),
            source_row("Shulchan Aruch", "Shulchan Arukh, Orach Chayim", legacy_excerpt, 0),
        ]
        # Two unreserved Tanakh/Shulchan Aruch duplicates form a sparse
        # mixed-domain stratum; both components must stay together in Train.
        for index, shared_text in (
            (10, "תוכן חוצה תחומים סינתטי אלף ייחודי"),
            (11, "תוכן חוצה תחומים סינתטי בית ייחודי"),
        ):
            rows.extend([
                source_row("Tanakh", "Genesis", shared_text, index),
                source_row("Shulchan Aruch", "Shulchan Arukh, Orach Chayim", shared_text, index),
            ])
        # Two unreserved Tanakh/Shulchan Aruch components form a sparse
        # mixed-domain stratum and must remain together in Train.
        for index, shared_text in (
            (10, "תוכן חוצה תחומים סינתטי אלף ייחודי"),
            (11, "תוכן חוצה תחומים סינתטי בית ייחודי"),
        ):
            rows.extend([
                source_row("Tanakh", "Genesis", shared_text, index),
                source_row("Shulchan Aruch", "Shulchan Arukh, Orach Chayim", shared_text, index),
            ])
        for index in range(1, 7):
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
        return input_path, reserved, legacy_excerpt

    def test_reserved_sources_and_legacy_excerpt_never_enter_public_splits(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, reserved, excerpt = self.make_input(root)
            manifest_path = root / "holdout.json"
            manifest_path.write_text(
                json.dumps(manifest_for(reserved, excerpt), ensure_ascii=False),
                encoding="utf-8",
            )
            output = root / "plan-output"
            plan = build(
                input_path,
                output,
                seed=17,
                reserved_holdout_manifest=manifest_path,
                plan_only=True,
            )

            # The reserved mixed-domain duplicate pair would otherwise fall into
            # the sparse mixed-domain Train fallback. Reservation must override it.
            self.assertEqual(plan["reserved_holdout_record_count"], 3)

            strata = plan["domain_set_strata"]
            sparse = next(
                row for row in strata
                if set(row["domains"]) == {"Shulchan Aruch", "Torah"}
            )
            self.assertEqual(sparse["stratum_key"], "Shulchan Aruch+Torah")
            self.assertEqual(sparse["component_count"], 2)
            self.assertEqual(sparse["deduplicated_record_count"], 4)
            self.assertTrue(sparse["sparse_mixed_domain_fallback_applies"])
            self.assertEqual(
                sparse["components_by_final_split"],
                {"train": 2, "validation": 0, "test": 0, "reserved_holdout": 0},
            )
            self.assertEqual(
                sparse["records_by_final_split"],
                {"train": 4, "validation": 0, "test": 0, "reserved_holdout": 0},
            )
            self.assertEqual(sparse["sparse_mixed_domain_fallback_train_component_count"], 2)
            self.assertEqual(sparse["sparse_mixed_domain_fallback_train_record_count"], 4)
            self.assertEqual(
                plan["sparse_mixed_domain_fallback_summary"],
                {
                    "strata_count": 2,
                    "candidate_component_count": 3,
                    "candidate_record_count": 6,
                    "fallback_train_component_count": 2,
                    "fallback_train_record_count": 4,
                    "reserved_component_count": 1,
                    "explicit_forced_component_count": 0,
                },
            )
            self.assertFalse(plan["source_texts_in_plan"])
            self.assertEqual(plan["reserved_holdout_source_count"], 2)
            self.assertEqual(plan["stagec_reserved_source_count"], 1)
            self.assertEqual(plan["out_of_scope_rambam_source_count"], 1)
            self.assertEqual(plan["out_of_scope_rambam_sources_present_in_stagec_corpus"], 0)
            self.assertEqual(plan["reserved_source_component_count"], 1)
            self.assertEqual(plan["reserved_excerpt_component_count"], 1)
            self.assertEqual(plan["reserved_holdout_component_count"], 2)
            self.assertEqual(plan["split_record_counts"]["reserved_holdout"], 3)
            self.assertEqual(
                plan["public_split_reserved_source_hash_leakage"],
                {"train": 0, "validation": 0, "test": 0},
            )
            self.assertEqual(
                plan["public_split_reserved_source_component_leakage"],
                {"train": 0, "validation": 0, "test": 0},
            )
            self.assertEqual(
                plan["public_split_legacy_excerpt_hash_leakage"],
                {"train": 0, "validation": 0, "test": 0},
            )
            self.assertEqual(
                plan["public_split_normalized_content_leakage"],
                {"train_validation": 0, "train_test": 0, "validation_test": 0},
            )
            self.assertFalse(plan["public_blind_questions_created"])
            self.assertFalse(plan["answer_key_created"])
            self.assertFalse(plan["packet_created"])
            self.assertFalse(plan["source_texts_in_plan"])
            self.assertEqual(
                sorted(p.name for p in output.iterdir()),
                ["reserved-holdout-plan.json"],
            )
            self.assertFalse((output / "blind_test_questions").exists())
            self.assertFalse((output / "blind_test_answer_key").exists())

    def test_missing_approved_source_hash_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, reserved, excerpt = self.make_input(root)
            manifest = manifest_for(reserved, excerpt)
            manifest["sources"][0]["source_text_sha256"] = "0" * 64
            manifest["sources"][0]["normalized_24gram_sha256s"] = ["0" * 64]
            manifest_path = root / "holdout.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no exact or normalized 24-gram match"):
                build(
                    input_path,
                    root / "out",
                    reserved_holdout_manifest=manifest_path,
                    plan_only=True,
                )

    def test_source_variant_is_reserved_by_24grams_even_without_exact_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, reserved, excerpt = self.make_input(root)
            rows = [json.loads(line) for line in input_path.read_text(encoding="utf-8").splitlines() if line.strip()]
            variant = next(
                row for row in rows
                if row["text"] != reserved
                and normalized_content_for_split(row["text"]) == normalized_content_for_split(reserved)
            )
            rows = [row for row in rows if row["text"] != reserved]
            input_path.write_text(
                "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
                encoding="utf-8",
            )
            manifest = manifest_for(reserved, excerpt)
            manifest["sources"][0]["source_text_sha256"] = "0" * 64
            manifest_path = root / "holdout.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            plan = build(
                input_path,
                root / "out",
                reserved_holdout_manifest=manifest_path,
                plan_only=True,
            )
            match = plan["source_reservation_matches"][0]
            self.assertFalse(match["exact_sha256_matched"])
            self.assertGreater(match["normalized_24gram_match_count"], 0)
            self.assertEqual(match["matched_source_group_count"], 1)
            self.assertEqual(
                plan["public_split_reserved_source_component_leakage"],
                {"train": 0, "validation": 0, "test": 0},
            )
            self.assertEqual(plan["public_split_reserved_source_component_leakage"], {
                "train": 0, "validation": 0, "test": 0,
            })
            self.assertTrue((root / "out" / "reserved-holdout-plan.json").is_file())

    def test_missing_legacy_excerpt_hash_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, reserved, excerpt = self.make_input(root)
            manifest = manifest_for(reserved, excerpt)
            manifest["legacy_public_excerpt_reservations"][0]["normalized_text_sha256"] = "f" * 64
            manifest_path = root / "holdout.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "excerpt hash.*missing"):
                build(
                    input_path,
                    root / "out",
                    reserved_holdout_manifest=manifest_path,
                    plan_only=True,
                )

    def test_non_plan_mode_is_disabled(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, reserved, excerpt = self.make_input(root)
            manifest_path = root / "holdout.json"
            manifest_path.write_text(json.dumps(manifest_for(reserved, excerpt)), encoding="utf-8")
            output = root / "out"
            with self.assertRaisesRegex(ValueError, "plan-only"):
                build(input_path, output, reserved_holdout_manifest=manifest_path, plan_only=False)
            self.assertFalse(output.exists())

    def test_cli_plan_only_writes_a_summary_and_no_blind_artifacts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, reserved, excerpt = self.make_input(root)
            manifest_path = root / "holdout.json"
            manifest_path.write_text(json.dumps(manifest_for(reserved, excerpt)), encoding="utf-8")
            output = root / "cli-plan"
            result = subprocess.run(
                [
                    sys.executable,
                    str(Path(__import__("build_torah_corpora").__file__)),
                    "--input", str(input_path),
                    "--output", str(output),
                    "--reserved-holdout-manifest", str(manifest_path),
                    "--plan-only",
                ],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            summary = json.loads(result.stdout)
            self.assertEqual(summary["status"], "plan_only")
            self.assertEqual(summary["reserved_holdout_source_count"], 2)
            self.assertFalse(summary["public_blind_questions_created"])
            self.assertFalse(summary["answer_key_created"])
            self.assertEqual(sorted(p.name for p in output.iterdir()), ["reserved-holdout-plan.json"])

    def test_manifest_cannot_grant_runtime_or_training_permissions(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, reserved, excerpt = self.make_input(root)
            manifest = manifest_for(reserved, excerpt)
            manifest["sources"][0]["runtime_retrieval_allowed"] = True
            manifest_path = root / "holdout.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "runtime_retrieval_allowed"):
                build(
                    input_path,
                    root / "out",
                    reserved_holdout_manifest=manifest_path,
                    plan_only=True,
                )

    def test_plan_only_refuses_nonempty_output_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            input_path, reserved, excerpt = self.make_input(root)
            manifest_path = root / "holdout.json"
            manifest_path.write_text(json.dumps(manifest_for(reserved, excerpt)), encoding="utf-8")
            output = root / "out"
            output.mkdir()
            (output / "existing.txt").write_text("do not overwrite", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "must be absent or empty"):
                build(
                    input_path,
                    output,
                    reserved_holdout_manifest=manifest_path,
                    plan_only=True,
                )
            self.assertEqual((output / "existing.txt").read_text(encoding="utf-8"), "do not overwrite")


if __name__ == "__main__":
    unittest.main(verbosity=2)
