import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from apply_blind_reviews import apply_blind_key
from prepare_blind_review import build_blind_packet, load_blind_source_permissions


def sample_report(source_id="source-1", source_text="טקסט מקור לבדיקה"):
    return {
        "status": "approved_memory_comparison_completed",
        "experiment_id": "single-source-experiment",
        "approval_id": f"approval-{source_id}",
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


def permission_for_report(report):
    source = report["source"]
    source_text = source["text"]
    source_id = report["baseline"]["source_fingerprint"]
    digest = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
    return {
        "source_id": source_id,
        "source_text_sha256": digest,
        "work": source["work"],
        "reference": source["reference"],
        "version_title": "מהדורת בדיקה",
        "license": "CC-BY-SA",
        "source_url": "https://example.org/source.json",
        "attribution_url": "https://example.org/attribution",
        "rights_evidence_urls": [
            "https://example.org/source.json",
            "https://example.org/attribution",
        ],
        "permission_status": "approved",
        "usage_scope": "private_blind_evaluation_only",
        "blind_evaluation_allowed": True,
        "sft_eligible": False,
        "lora_eligible": False,
        "model_rewrite_allowed": False,
        "model_weights_update_allowed": False,
        "_source_id": source_id,
        "_source_text_sha256": digest,
        "_work": source["work"],
        "_reference": source["reference"],
        "source_edition": "מהדורת בדיקה",
        "source_license": "CC-BY-SA",
        "license_version_note": "הערת רישוי לדוגמה",
        "license_reference_urls": [
            {"label": "מדיניות רישוי", "url": "https://example.org/license"},
        ],
        "license_evidence_urls": [
            "https://example.org/source.json",
            "https://example.org/attribution",
        ],
    }


def build_test_packet(input_paths, study_id, seed=42):
    source_permissions = {}
    for path in input_paths:
        outer = json.loads(Path(path).read_text(encoding="utf-8"))
        reports = (
            outer.get("reports", [])
            if str(outer.get("status", "")).startswith("multi_source_memory_comparison")
            else [outer]
        )
        for report in reports:
            source_permissions[report["approval_id"]] = permission_for_report(report)
    return build_blind_packet(
        input_paths, study_id, seed, source_permissions=source_permissions
    )


class BlindReviewTests(unittest.TestCase):
    def test_current_registry_has_20_eligible_sources_and_excludes_prior_blind_use(self):
        permissions = load_blind_source_permissions()
        self.assertEqual(len(permissions), 20)
        self.assertNotIn("human-source-preservation-source-preservation-tanakh-d898ea63697883bb", permissions)
        approved_rambam_ids = {
            "human-source-preservation-rambam-98766ba89f5e6384fad2",
            "human-source-preservation-rambam-12ba488370b34dfbb4e4",
            "human-source-preservation-rambam-9e06d101e394534c5d28",
        }
        self.assertTrue(approved_rambam_ids.issubset(set(permissions)))
        for approval_id in approved_rambam_ids:
            row = permissions[approval_id]
            self.assertEqual(row["source_license"], "CC-BY-SA 4.0")
            self.assertIn("oldid=", row["source_url"])
            self.assertTrue(row["attribution_url"].startswith("https://"))
        for approval_id, row in permissions.items():
            self.assertTrue(approval_id)
            self.assertTrue(row["source_edition"])
            self.assertTrue(row["source_license"])
            self.assertTrue(row["source_url"].startswith("https://"))
            self.assertTrue(row["attribution_url"].startswith("https://"))
            self.assertTrue(row["license_reference_urls"])
            self.assertTrue(row["license_evidence_urls"])
            if row["source_license"].casefold() == "cc-by-sa":
                urls = {link["url"] for link in row["license_reference_urls"]}
                self.assertIn("https://creativecommons.org/cc-licenses/", urls)
                self.assertFalse(any("/licenses/by-sa/4.0" in url for url in urls))

    def test_permission_loader_fails_closed_when_full_chain_validation_fails(self):
        with patch(
            "prepare_blind_review.validate_blind_evaluation_source_permissions",
            side_effect=ValueError("stale source-registry Git blob SHA"),
        ) as validate:
            with self.assertRaisesRegex(ValueError, "stale source-registry Git blob SHA"):
                load_blind_source_permissions()
            validate.assert_called_once()

    def test_exact_cc_by_sa_40_version_is_rendered_without_downgrading_to_generic(self):
        row = {
            "source_approval_id": "human-source-preservation-source-preservation-rambam-test",
            "source_id": "rambam-test",
            "source_text_sha256": "a" * 64,
            "work": "Mishneh Torah",
            "reference": "Mishneh Torah, Test 1:1",
            "version_title": "Wikisource Mishneh Torah (דפוס; pinned page revision)",
            "license": "CC-BY-SA 4.0",
            "source_url": "https://example.org/exact-source?oldid=123",
            "attribution_url": "https://example.org/attribution",
            "rights_evidence_urls": [
                "https://example.org/exact-source?oldid=123",
                "https://example.org/attribution",
                "https://creativecommons.org/licenses/by-sa/4.0/",
            ],
            "rights_status": "verified",
            "source_checks": {
                "reference_checked": True, "edition_checked": True,
                "source_text_checked": True, "license_checked": True,
                "attribution_checked": True,
            },
            "private_blind_holdout_eligible": True,
            "public_test_overlap": False,
            "permission_status": "approved",
            "usage_scope": "private_blind_evaluation_only",
            "blind_evaluation_allowed": True,
            "sft_eligible": False, "lora_eligible": False,
            "model_rewrite_allowed": False, "model_weights_update_allowed": False,
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "permissions.json"
            path.write_text(json.dumps({
                "schema_version": 1,
                "approval_scope": "private_blind_evaluation_only",
                "permissions": [row],
            }, ensure_ascii=False), encoding="utf-8")
            with patch(
                "prepare_blind_review.validate_blind_evaluation_source_permissions",
                return_value={"status": "validated"},
            ):
                loaded = load_blind_source_permissions(path)
        metadata = loaded[row["source_approval_id"]]
        self.assertIn("4.0", metadata["license_version_note"])
        self.assertIn(
            "https://creativecommons.org/licenses/by-sa/4.0/",
            {item["url"] for item in metadata["license_reference_urls"]},
        )

    def test_packet_hides_arm_and_model_mapping(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "experiment.json"
            import json
            path.write_text(json.dumps(sample_report(), ensure_ascii=False), encoding="utf-8")
            packet, key = build_test_packet([path], "study-001", seed=17)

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
                    "source_edition", "source_license", "source_url",
                    "attribution_url", "license_version_note",
                    "license_reference_urls", "license_evidence_urls",
                })
                self.assertEqual(row["source_edition"], "מהדורת בדיקה")
                self.assertEqual(row["source_license"], "CC-BY-SA")
                self.assertTrue(row["attribution_url"].startswith("https://"))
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
                build_test_packet([path], "study-old")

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
            packet_a, key_a = build_test_packet([path], "study-001", seed=9)
            packet_b, key_b = build_test_packet([path], "study-001", seed=9)
            self.assertEqual(packet_a, packet_b)
            self.assertEqual(key_a, key_b)
            self.assertNotIn("cannot_rewrite", [row["candidate_text"] for row in packet_a])

    def test_apply_key_produces_scorecard_ready_rows(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "experiment.json"
            import json
            path.write_text(json.dumps(sample_report(), ensure_ascii=False), encoding="utf-8")
            packet, key = build_test_packet([path], "study-001", seed=17)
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
            packet, key = build_test_packet([path], "study-multi", seed=23)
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
            packet, key = build_test_packet([path], "study-partial", seed=31)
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
                build_test_packet([first, second], "study-001")

    def test_rejects_missing_or_mismatched_source_permission(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "experiment.json"
            path.write_text(json.dumps(sample_report(), ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "validated source-permission map"):
                build_blind_packet([path], "study-no-permission", seed=4, source_permissions={})

            wrong = permission_for_report(sample_report())
            wrong["_source_text_sha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                build_blind_packet(
                    [path], "study-wrong-permission", seed=4,
                    source_permissions={"approval-source-1": wrong},
                )

    def test_duplicate_reviewer_rating_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            import json
            path = Path(temp) / "experiment.json"
            path.write_text(json.dumps(sample_report(), ensure_ascii=False), encoding="utf-8")
            packet, key = build_test_packet([path], "study-001")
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
