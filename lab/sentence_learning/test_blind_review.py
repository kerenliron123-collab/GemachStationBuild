import json
import tempfile
import unittest
from pathlib import Path

from apply_blind_reviews import apply_blind_key
import hashlib
from prepare_blind_review import build_blind_packet as _build_blind_packet, read_reports

def _test_permissions_for(paths):
    permissions = {}
    for path in paths:
        for report in read_reports(path):
            source = report["source"]
            source_id = report["test_source_id"]
            permissions[report["approval_id"]] = {
                "evaluation_permission_id": "blind-permission-" + source_id,
                "source_approval_id": report["approval_id"],
                "source_id": source_id,
                "source_text_sha256": hashlib.sha256(source["text"].encode("utf-8")).hexdigest(),
                "work": source["work"], "reference": source["reference"],
                "permission_status": "approved",
                "approved_by": "user_explicit_blind_evaluation_approval",
                "usage_scope": "private_blind_evaluation_only",
                "blind_evaluation_allowed": True,
                "private_blind_holdout_eligible": True,
                "public_test_overlap": False,
                "runtime_retrieval_allowed": False, "sft_eligible": False,
                "lora_eligible": False, "model_rewrite_allowed": False,
                "model_weights_update_allowed": False, "rights_status": "verified",
            }
    return permissions

def build_blind_packet(paths, study_id, seed=42):
    permissions = _test_permissions_for(paths)
    clean_rows = []
    for path in paths:
        for report in read_reports(path):
            permission = permissions[report["approval_id"]]
            clean_rows.append({
                "source_id": permission["source_id"],
                "source_approval_id": permission["source_approval_id"],
                "source_text_sha256": permission["source_text_sha256"],
                "reference": permission["reference"],
                "split_clean": True,
                "max_train_shared_chars": 0,
                "max_validation_shared_chars": 0,
                "max_public_question_shared_chars": 0,
            })
    manifest = {
        "schema_version": 1,
        "current_permissions_review": {
            "approved_permission_records": len(clean_rows),
            "split_clean_permission_records": len(clean_rows),
            "split_blocked_permission_records": 0,
            "clean_existing_permissions": clean_rows,
            "blocked_existing_permissions": [],
        },
    }
    with tempfile.TemporaryDirectory() as split_temp:
        split_path = Path(split_temp) / "blind_evaluation_split_isolation.json"
        split_path.write_text(json.dumps(manifest), encoding="utf-8")
        return _build_blind_packet(
            paths, study_id, seed,
            blind_permissions=permissions,
            split_isolation_path=split_path,
        )


def sample_report(source_id="source-1", source_text="טקסט מקור לבדיקה"):
    return {
        "status": "approved_memory_comparison_completed",
        "experiment_id": "single-source-experiment",
        "approval_id": "approval-" + source_id,
        "test_source_id": "source-id-" + source_id,
        "source": {
            "work": "מקור",
            "reference": "מקום לדוגמה",
            "text": source_text,
        },
        "controls": {
            "same_source_fingerprint": True,
            "same_generator_model": True,
            "same_prompt_version": True,
            "same_generation_temperature": True,
            "memory_injection_verified": True,
            "strict_source_fidelity_enabled_in_both_arms": True,
        },
        "baseline": {
            "source_fingerprint": source_id,
            "generator_model": "dicta-test",
            "prompt_version": "sentence-lab-v3",
            "strict_source_fidelity": True,
            "approved_memory_examples_in_prompt": 0,
            "model_generated_candidates": [{"text": "נוסח בסיס"}],
        },
        "memory": {
            "source_fingerprint": source_id,
            "generator_model": "dicta-test",
            "prompt_version": "sentence-lab-v3",
            "strict_source_fidelity": True,
            "approved_memory_examples_in_prompt": 1,
            "model_generated_candidates": [{"text": "נוסח זיכרון"}],
        },
    }


class BlindReviewTests(unittest.TestCase):
    def test_packet_hides_arm_and_model_mapping(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "experiment.json"
            import json
            path.write_text(json.dumps(sample_report(), ensure_ascii=False), encoding="utf-8")
            packet, key = build_blind_packet([path], "study-001", seed=17)

            self.assertEqual(len(packet), 2)
            self.assertEqual(key["source_count"], 1)
            self.assertEqual(key["rating_count"], 2)
            self.assertEqual(
                {row["arm"] for row in key["blind_mapping"]},
                {"baseline", "memory"},
            )
            for row in packet:
                self.assertEqual(set(row), {
                    "blind_id", "pair_code", "candidate_label",
                    "source_reference", "source_text", "candidate_text",
                })
                self.assertNotIn("arm", row)
                self.assertNotIn("generator_model", row)
                self.assertNotIn("prompt_version", row)
            self.assertEqual({row["candidate_label"] for row in packet}, {"A", "B"})
            self.assertEqual({row["pair_code"] for row in packet}, {"PAIR-001"})

    def test_non_strict_or_uncontrolled_experiments_are_rejected(self):
        import json
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "old-non-strict.json"
            report = sample_report()
            report["controls"]["strict_source_fidelity_enabled_in_both_arms"] = False
            report["baseline"]["strict_source_fidelity"] = False
            path.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "strict-fidelity paired experiments"):
                build_blind_packet([path], "study-old")

    def test_packet_is_reproducible_and_discards_control_sentinels(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "experiment.json"
            import json
            report = sample_report()
            report["baseline"]["model_generated_candidates"] = [
                {"text": "cannot_rewrite"},
                {"text": "נוסח בסיס"},
            ]
            path.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
            packet_a, key_a = build_blind_packet([path], "study-001", seed=9)
            packet_b, key_b = build_blind_packet([path], "study-001", seed=9)
            self.assertEqual(packet_a, packet_b)
            self.assertEqual(key_a, key_b)
            self.assertNotIn("cannot_rewrite", [row["candidate_text"] for row in packet_a])

    def test_apply_key_produces_scorecard_ready_rows(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "experiment.json"
            import json
            path.write_text(json.dumps(sample_report(), ensure_ascii=False), encoding="utf-8")
            packet, key = build_blind_packet([path], "study-001", seed=17)
            ratings = [
                {
                    "blind_id": row["blind_id"],
                    "reviewer_id": "reviewer-1",
                    "faithfulness": 5,
                    "clarity": 4,
                    "terminology": 5,
                    "approved": True,
                    "edits_required": 0,
                }
                for row in packet
            ]
            mapped = apply_blind_key(ratings, key)
            self.assertEqual(len(mapped), 2)
            self.assertEqual({row["experiment_id"] for row in mapped}, {"study-001"})
            self.assertEqual({row["arm"] for row in mapped}, {"baseline", "memory"})
            self.assertTrue(all(row["prompt_version"] == "sentence-lab-v3" for row in mapped))

    def test_blind_packet_accepts_multi_source_experiment_bundle(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "multi-source.json"
            import json
            first = sample_report("source-1", "טקסט מקור ראשון")
            second = sample_report("source-2", "טקסט מקור שני")
            bundle = {
                "status": "multi_source_memory_comparison_completed",
                "study_id": "study-multi",
                "reports": [first, second],
            }
            path.write_text(json.dumps(bundle, ensure_ascii=False), encoding="utf-8")
            packet, key = build_blind_packet([path], "study-multi", seed=23)
            self.assertEqual(len(packet), 4)
            self.assertEqual(key["source_count"], 2)
            self.assertEqual(key["rating_count"], 4)
            self.assertEqual(
                {row["pair_code"] for row in packet},
                {"PAIR-001", "PAIR-002"},
            )
            self.assertTrue(all("arm" not in row for row in packet))
            self.assertEqual(
                {row["candidate_label"] for row in packet},
                {"A", "B"},
            )
            self.assertEqual(
                {row["pair_code"] for row in packet},
                {"PAIR-001", "PAIR-002"},
            )

    def test_blind_packet_accepts_completed_pairs_from_partial_multi_source_bundle(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "partial-multi-source.json"
            import json
            first = sample_report("source-1", "טקסט מקור ראשון")
            second = sample_report("source-2", "טקסט מקור שני")
            bundle = {
                "status": "multi_source_memory_comparison_partial",
                "study_id": "study-partial",
                "selected_source_count": 3,
                "attempted_source_count": 3,
                "completed_source_count": 2,
                "failed_source_count": 1,
                "reports": [first, second],
                "failures": [{
                    "approval_id": "approval-failed",
                    "status": "failed",
                    "error": "malformed JSON after retry",
                }],
            }
            path.write_text(json.dumps(bundle, ensure_ascii=False), encoding="utf-8")
            packet, key = build_blind_packet([path], "study-partial", seed=31)
            self.assertEqual(key["source_count"], 2)
            self.assertEqual(len(packet), 4)
            self.assertEqual(key["excluded_sources"][0]["source_id"], "approval-failed")
            self.assertEqual(key["input_coverage"][0]["status"], "multi_source_memory_comparison_partial")
            self.assertFalse(key["quality_claim_gate"]["enough_sources_for_positive_quality_claim"])
            self.assertEqual(
                {row["pair_code"] for row in packet},
                {"PAIR-001", "PAIR-002"},
            )

    def test_mismatched_source_or_model_controls_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            import json
            first = Path(temp) / "first.json"
            second = Path(temp) / "second.json"
            first.write_text(json.dumps(sample_report("source-1"), ensure_ascii=False), encoding="utf-8")
            wrong = sample_report("source-2")
            wrong["memory"]["generator_model"] = "other-model"
            second.write_text(json.dumps(wrong, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(ValueError):
                build_blind_packet([first, second], "study-001")

    def test_duplicate_reviewer_rating_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            import json
            path = Path(temp) / "experiment.json"
            path.write_text(json.dumps(sample_report(), ensure_ascii=False), encoding="utf-8")
            packet, key = build_blind_packet([path], "study-001")
            row = {
                "blind_id": packet[0]["blind_id"],
                "reviewer_id": "reviewer-1",
                "faithfulness": 5,
                "clarity": 5,
                "terminology": 5,
                "approved": True,
                "edits_required": 0,
            }
            with self.assertRaisesRegex(ValueError, "rated"):
                apply_blind_key([row, row], key)


    def test_apply_key_rejects_incomplete_review_packet(self):
        with tempfile.TemporaryDirectory() as temp:
            import json
            path = Path(temp) / "experiment.json"
            path.write_text(json.dumps(sample_report(), ensure_ascii=False), encoding="utf-8")
            packet, key = build_blind_packet([path], "study-complete")
            one_rating = {
                "blind_id": packet[0]["blind_id"],
                "reviewer_id": "reviewer-1",
                "faithfulness": 5,
                "clarity": 5,
                "terminology": 5,
                "approved": True,
                "edits_required": 0,
            }
            with self.assertRaisesRegex(ValueError, "incomplete blind packet"):
                apply_blind_key([one_rating], key)

if __name__ == "__main__":
    unittest.main(verbosity=2)
