import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from sentence_lab import GENERATION_SYSTEM
from run_approved_memory_experiment import (
    load_approval_from_object,
    load_approval_records,
    validate_runtime_permission,
    run_experiment,
    score_candidate_fidelity,
)
from run_repeated_approved_memory_experiment import run_repeated_experiment


SOURCE = (
    "מאימתי קורין את שמע בערבין. משעה שהכהנים נכנסים לאכול בתרומתן "
    "עד סוף האשמורה הראשונה דברי רבי אליעזר."
)


def approval_record():
    return {
        "approval_id": "test-approval",
        "status": "approved",
        "approval_type": "exact_source_preservation",
        "domain": "gemara_bavli",
        "work": "ברכות",
        "reference": "ברכות ב ע״א, משנה",
        "source_text": SOURCE,
        "approved_text": SOURCE,
        "required_terms": [
            "מאימתי קורין את שמע בערבין",
            "משעה שהכהנים נכנסים לאכול בתרומתן",
            "עד סוף האשמורה הראשונה",
            "דברי רבי אליעזר",
        ],
        "approved_by": "test-human",
        "approved_at": "2026-12-23",
        "decision_note": "Test only.",
    }


class FakeDictaClient:
    model = "fake-dicta-model"

    def __init__(self, endpoint="http://127.0.0.1:8080/v1/chat/completions", model=None):
        self.model = model or self.model

    def complete(self, system, user, temperature=0.2):
        if system == GENERATION_SYSTEM:
            prompt = json.loads(user)
            memory = prompt.get(
                "previous_human_approved_versions_of_this_exact_source", []
            )
            if memory:
                # Simulate the model returning the already-approved exact source.
                return json.dumps({
                    "candidates": [{"text": SOURCE, "style": "שימור מדויק"}],
                    "cannot_rewrite": False,
                }, ensure_ascii=False)
            return json.dumps({
                "candidates": [],
                "cannot_rewrite": True,
                "note": "Baseline test fixture: no candidate.",
            }, ensure_ascii=False)
        return json.dumps({
            "reviews": [
                {
                    "index": 0, "meaning_preserved": True,
                    "adds_information": False, "omits_information": False,
                    "changes_key_terms": False, "risk": "low", "notes": "test only"
                },
                {
                    "index": 1, "meaning_preserved": True,
                    "adds_information": False, "omits_information": False,
                    "changes_key_terms": False, "risk": "low", "notes": "test only"
                },
            ]
        }, ensure_ascii=False)


class ApprovedMemoryExperimentTests(unittest.TestCase):
    def test_approval_loader_accepts_pretty_json_and_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "approvals.jsonl"
            row = approval_record()
            path.write_text(json.dumps(row, ensure_ascii=False, indent=2), encoding="utf-8")
            self.assertEqual(load_approval_records(path), [row])

            second = dict(row, approval_id="second-test-approval")
            path.write_text(
                json.dumps(row, ensure_ascii=False) + "\n"
                + json.dumps(second, ensure_ascii=False) + "\n",
                encoding="utf-8",
            )
            self.assertEqual(
                [item["approval_id"] for item in load_approval_records(path)],
                ["test-approval", "second-test-approval"],
            )

    def test_runtime_retrieval_requires_a_separate_matching_permission(self):
        row = approval_record()
        row["source_id"] = "test-source-001"
        row["source_text_sha256"] = hashlib.sha256(SOURCE.encode("utf-8")).hexdigest()
        row["approval_scope"] = "exact_source_preservation_only"
        permission = {
            "permission_id": "test-runtime-001",
            "permission_status": "approved",
            "approval_id": row["approval_id"],
            "source_id": row["source_id"],
            "source_text_sha256": row["source_text_sha256"],
            "runtime_retrieval_allowed": True,
            "usage_scope": "read_only_exact_source_retrieval",
            "sft_eligible": False,
            "lora_eligible": False,
            "model_rewrite_allowed": False,
            "model_weights_update_allowed": False,
            "permission_source_path": "test-fixture/runtime_memory_permissions.jsonl",
            "permission_source_git_blob_sha": "a" * 40,
        }
        validated = load_approval_from_object(row)
        self.assertEqual(
            validate_runtime_permission(validated, permission)["usage_scope"],
            "read_only_exact_source_retrieval",
        )
        denied = dict(permission, runtime_retrieval_allowed=False)
        with self.assertRaisesRegex(ValueError, "no explicit runtime retrieval permission"):
            validate_runtime_permission(validated, denied)

    def test_runtime_retrieval_permission_rejects_training_scope(self):
        row = approval_record()
        row["source_id"] = "test-source-001"
        row["source_text_sha256"] = hashlib.sha256(SOURCE.encode("utf-8")).hexdigest()
        row["approval_scope"] = "exact_source_preservation_only"
        permission = {
            "permission_id": "test-runtime-001",
            "permission_status": "approved",
            "approval_id": row["approval_id"],
            "source_id": row["source_id"],
            "source_text_sha256": row["source_text_sha256"],
            "runtime_retrieval_allowed": True,
            "usage_scope": "read_only_exact_source_retrieval",
            "sft_eligible": False,
            "lora_eligible": False,
            "model_rewrite_allowed": False,
            "model_weights_update_allowed": True,
            "permission_source_path": "test-fixture/runtime_memory_permissions.jsonl",
            "permission_source_git_blob_sha": "a" * 40,
        }
        with self.assertRaisesRegex(ValueError, "model_weights_update_allowed=false"):
            validate_runtime_permission(load_approval_from_object(row), permission)

    def test_only_exact_approved_source_can_seed_memory(self):
        approval = load_approval_from_object(approval_record())
        self.assertEqual(approval["approved_text"], approval["source_text"])
        bad = approval_record()
        bad["approved_text"] = "נוסח אחר"
        with self.assertRaises(ValueError):
            load_approval_from_object(bad)

    def test_assistant_audited_exact_source_requires_hash_checks_consent_and_attribution(self):
        row = approval_record()
        digest = hashlib.sha256(SOURCE.encode("utf-8")).hexdigest()
        row.update({
            "source_text_sha256": digest,
            "approval_scope": "exact_source_preservation_only",
            "model_rewrite_approval": False,
            "attribution_url": "https://example.org/canonical",
            "source_checks": {
                "reference_checked": True,
                "edition_checked": True,
                "source_text_checked": True,
                "license_checked": True,
                "attribution_checked": True,
            },
            "source_verification_provenance": {
                "reviewer_type": "assistant_independent_source_audit",
                "reviewer_id": "GPT-6",
                "source_text_sha256": digest,
                "canonical_attribution_url": "https://example.org/canonical",
                "evidence_by_check": {
                    "reference_checked": ["https://example.org/ref"],
                    "edition_checked": ["https://example.org/edition"],
                    "source_text_checked": ["https://example.org/text"],
                    "license_checked": ["https://example.org/license"],
                    "attribution_checked": ["https://example.org/attribution"],
                },
            },
            "user_consent": {
                "received": True,
                "scope": "exact_source_preservation_only",
                "source_text_sha256": digest,
            },
        })
        self.assertEqual(load_approval_from_object(row)["approved_text"], SOURCE)

    def test_assistant_audited_approval_rejects_tampered_source_hash(self):
        row = approval_record()
        row.update({
            "source_text_sha256": "not-the-canonical-hash",
            "source_verification_provenance": {
                "reviewer_type": "assistant_independent_source_audit",
                "source_text_sha256": "not-the-canonical-hash",
            },
        })
        with self.assertRaisesRegex(ValueError, "does not match the exact source text"):
            load_approval_from_object(row)

    def test_assistant_audited_approval_rejects_missing_source_check(self):
        row = approval_record()
        row.update({
            "source_verification_provenance": {
                "reviewer_type": "assistant_independent_source_audit",
                "source_text_sha256": hashlib.sha256(SOURCE.encode("utf-8")).hexdigest(),
            },
            "source_checks": {"reference_checked": True},
        })
        with self.assertRaisesRegex(ValueError, "missing one or more verified source checks"):
            load_approval_from_object(row)

    def test_assistant_audited_approval_rejects_consent_hash_mismatch(self):
        row = approval_record()
        digest = hashlib.sha256(SOURCE.encode("utf-8")).hexdigest()
        row.update({
            "source_verification_provenance": {
                "reviewer_type": "assistant_independent_source_audit",
                "source_text_sha256": digest,
                "canonical_attribution_url": "https://example.org/canonical",
                "evidence_by_check": {},
            },
            "source_text_sha256": digest,
            "attribution_url": "https://example.org/canonical",
            "source_checks": {
                "reference_checked": True, "edition_checked": True,
                "source_text_checked": True, "license_checked": True,
                "attribution_checked": True,
            },
            "user_consent": {
                "received": True, "scope": "exact_source_preservation_only",
                "source_text_sha256": "different-hash",
            },
        })
        with self.assertRaisesRegex(ValueError, "User consent hash does not match"):
            load_approval_from_object(row)

    def test_exact_source_approval_rejects_model_rewrite_permission(self):
        row = approval_record()
        row["model_rewrite_approval"] = True
        with self.assertRaisesRegex(ValueError, "Model rewrite permission"):
            load_approval_from_object(row)

    def test_exact_copy_approval_does_not_require_manually_selected_anchor_phrases(self):
        row = approval_record()
        row["required_terms"] = []
        approval = load_approval_from_object(row)
        self.assertEqual(approval["required_terms"], [])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = run_experiment(
                approval,
                root / "baseline.sqlite3",
                root / "memory.sqlite3",
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-dicta-model",
                client_factory=FakeDictaClient,
            )
        self.assertEqual(report["status"], "approved_memory_comparison_completed")
        self.assertTrue(report["controls"]["memory_injection_verified"])
        self.assertEqual(report["baseline"]["approved_memory_examples_in_prompt"], 0)
        self.assertEqual(report["memory"]["approved_memory_examples_in_prompt"], 1)

    def test_repeated_experiment_counts_exact_source_reproduction_by_arm(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = run_repeated_experiment(
                approval_record(),
                Path(tmp),
                repeats=3,
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-dicta-model",
                client_factory=FakeDictaClient,
            )
        self.assertEqual(report["status"], "repeated_approved_memory_comparison_completed")
        self.assertEqual(report["repeats"], 3)
        self.assertTrue(report["controls"]["same_source_in_every_pair"])
        self.assertTrue(report["controls"]["memory_condition_verified_in_every_pair"])
        self.assertEqual(report["summary"]["pairs_with_exact_source_in_baseline"], 0)
        self.assertEqual(report["summary"]["pairs_with_exact_source_in_memory"], 3)
        self.assertEqual(report["summary"]["memory_only_exact_pairs"], 3)
        self.assertEqual(report["summary"]["baseline_only_exact_pairs"], 0)
        self.assertFalse(report["quality_evidence"]["blind_human_ratings_collected"])
        self.assertFalse(report["quality_evidence"]["model_weights_changed"])

    def test_real_arm_logic_keeps_source_same_and_injects_memory_only_in_second_arm(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = run_experiment(
                approval_record(),
                root / "baseline.sqlite3",
                root / "memory.sqlite3",
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-dicta-model",
                client_factory=FakeDictaClient,
            )
        self.assertEqual(report["status"], "approved_memory_comparison_completed")
        self.assertTrue(report["controls"]["same_source_fingerprint"])
        self.assertTrue(report["controls"]["memory_injection_verified"])
        self.assertEqual(report["baseline"]["approved_memory_examples_in_prompt"], 0)
        self.assertEqual(report["memory"]["approved_memory_examples_in_prompt"], 1)
        self.assertTrue(report["controls"]["strict_source_fidelity_enabled_in_both_arms"])
        self.assertTrue(report["baseline"]["strict_source_fidelity"])
        self.assertTrue(report["memory"]["strict_source_fidelity"])
        self.assertTrue(report["baseline"]["all_generated_candidates_pending"])
        self.assertTrue(report["memory"]["all_generated_candidates_pending"])
        self.assertEqual(report["baseline"]["model_generated_candidate_count"], 0)
        self.assertEqual(report["baseline"]["model_generated_candidates"], [])
        self.assertEqual(report["memory"]["model_generated_candidate_count"], 1)
        self.assertEqual(
            report["memory"]["model_generated_candidates"][0]["text"], SOURCE
        )
        self.assertEqual(report["baseline"]["persisted_candidate_count"], 0)
        # The exact candidate is visible in the raw response but deduplicated
        # against the human-approved source copy before pending rows are stored.
        self.assertEqual(report["memory"]["persisted_candidate_count"], 0)
        self.assertEqual(report["memory"]["candidate_count"], 0)
        self.assertEqual(
            report["memory"]["strict_fidelity_diagnostics"]["exact_source_candidate_count"],
            1,
        )
        self.assertEqual(
            report["memory"]["strict_fidelity_diagnostics"]["duplicate_of_seeded_memory_candidate_count"],
            1,
        )
        self.assertEqual(
            report["memory"]["strict_fidelity_diagnostics"]["persistence_outcome"],
            "exact_copy_deduplicated_against_seeded_approved_memory",
        )
        self.assertTrue(
            report["baseline"]["strict_fidelity_diagnostics"]["model_declared_abstention"]
        )
        self.assertEqual(
            report["baseline"]["strict_fidelity_diagnostics"]["persistence_outcome"],
            "model_abstained",
        )
        self.assertEqual(report["evidence"]["output_quality_improvement"], "not_evaluated")
        self.assertFalse(report["evidence"]["model_weights_changed"])


    def test_contradictory_abstention_with_candidate_is_reported_and_not_persisted(self):
        class ContradictoryAbstentionClient(FakeDictaClient):
            def complete(self, system, user, temperature=0.2):
                if system == GENERATION_SYSTEM:
                    return json.dumps({
                        "candidates": [{"text": "משנה: ר", "style": "partial"}],
                        "cannot_rewrite": True,
                        "note": "contradictory test fixture",
                    }, ensure_ascii=False)
                return super().complete(system, user, temperature)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = run_experiment(
                approval_record(),
                root / "baseline.sqlite3",
                root / "memory.sqlite3",
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-dicta-model",
                client_factory=ContradictoryAbstentionClient,
            )

        diagnostic = report["baseline"]["strict_fidelity_diagnostics"]
        self.assertTrue(diagnostic["model_declared_abstention"])
        self.assertTrue(diagnostic["candidate_present_despite_abstention"])
        self.assertEqual(diagnostic["strict_fidelity_blocked_candidate_count"], 1)
        self.assertEqual(
            diagnostic["persistence_outcome"],
            "model_abstained_with_nonempty_candidate",
        )
        self.assertEqual(report["baseline"]["persisted_candidate_count"], 0)

    def test_nonexact_candidate_is_blocked_by_strict_fidelity_and_reported(self):
        class NonExactCandidateClient(FakeDictaClient):
            def complete(self, system, user, temperature=0.2):
                if system == GENERATION_SYSTEM:
                    return json.dumps({
                        "candidates": [{"text": "נוסח משובש", "style": "changed"}],
                        "cannot_rewrite": False,
                    }, ensure_ascii=False)
                return super().complete(system, user, temperature)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = run_experiment(
                approval_record(),
                root / "baseline.sqlite3",
                root / "memory.sqlite3",
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-dicta-model",
                client_factory=NonExactCandidateClient,
            )

        for arm_name in ("baseline", "memory"):
            diagnostic = report[arm_name]["strict_fidelity_diagnostics"]
            self.assertFalse(diagnostic["model_declared_abstention"])
            self.assertEqual(diagnostic["strict_fidelity_blocked_candidate_count"], 1)
            self.assertEqual(
                diagnostic["persistence_outcome"],
                "strict_fidelity_blocked_all_candidates",
            )
            self.assertEqual(report[arm_name]["persisted_candidate_count"], 0)

    def test_exact_source_candidate_passes_all_mechanical_fidelity_gates(self):
        result = score_candidate_fidelity(SOURCE, SOURCE, approval_record()["required_terms"])
        self.assertTrue(result["all_mechanical_gates_passed"])
        self.assertTrue(result["gates"]["exact_text"]["passed"])
        self.assertTrue(result["gates"]["letter_sequence"]["passed"])
        self.assertTrue(result["gates"]["source_marks"]["passed"])
        self.assertTrue(result["gates"]["required_phrases"]["passed"])

    def test_punctuation_change_fails_exact_text_but_preserves_letter_sequence(self):
        candidate = SOURCE.replace("בערבין.", "בערבין,").replace("הראשונה דברי", "הראשונה, דברי")
        result = score_candidate_fidelity(SOURCE, candidate, approval_record()["required_terms"])
        self.assertFalse(result["gates"]["exact_text"]["passed"])
        self.assertTrue(result["gates"]["letter_sequence"]["passed"])
        self.assertTrue(result["gates"]["source_marks"]["passed"])
        self.assertTrue(result["gates"]["required_phrases"]["passed"])
        self.assertFalse(result["all_mechanical_gates_passed"])

    def test_genesis_candidate_with_missing_niqqud_and_changed_words_fails_fidelity(self):
        source = "טְרֵפָה֙ לֹא־הֵבֵ֣אתִי אֵלֶ֔יךָ אָנֹכִ֣י אֲחַטֶּ֔נָּה מִיָּדִ֖י תְּבַקְשֶׁ֑נָּה גְּנֻֽבְתִ֣י י֔וֹם וּגְנֻֽבְתִ֖י לָֽיְלָה׃"
        candidate = "טרפה לא הובאת לי אליך אני אחטנה מיד תבקשנה גנובתי יום וגנובתי לילה׃"
        result = score_candidate_fidelity(source, candidate, [])
        self.assertFalse(result["gates"]["exact_text"]["passed"])
        self.assertFalse(result["gates"]["letter_sequence"]["passed"])
        self.assertFalse(result["gates"]["source_marks"]["passed"])
        self.assertFalse(result["all_mechanical_gates_passed"])



class GenerationResponseMetadataTests(unittest.TestCase):
    def test_finish_reason_and_token_usage_are_recorded_per_arm(self):
        class LengthFinishClient(FakeDictaClient):
            def complete_with_metadata(self, system, user, temperature=0.2):
                content = self.complete(system, user, temperature)
                return {
                    "content": content,
                    "metadata": {
                        "metadata_available": True,
                        "finish_reason": "length",
                        "prompt_tokens": 321,
                        "completion_tokens": 1800,
                        "total_tokens": 2121,
                        "requested_max_tokens": 1800,
                        "response_character_count": len(content),
                        "response_id": "fake-length-response",
                        "response_model": self.model,
                    },
                }

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = run_experiment(
                approval_record(),
                root / "baseline.sqlite3",
                root / "memory.sqlite3",
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-dicta-model",
                client_factory=LengthFinishClient,
            )

        for arm_name in ("baseline", "memory"):
            arm = report[arm_name]
            metadata = arm["generation_response_metadata"]
            self.assertTrue(metadata["metadata_available"])
            self.assertEqual(metadata["finish_reason"], "length")
            self.assertEqual(metadata["completion_tokens"], 1800)
            self.assertEqual(metadata["requested_max_tokens"], 1800)
            generation = arm["strict_fidelity_diagnostics"]["generation_response"]
            self.assertTrue(generation["token_limit_reached"])
            self.assertEqual(generation["finish_reason"], "length")
            self.assertEqual(
                arm["strict_fidelity_diagnostics"]["source_character_count"],
                len(SOURCE),
            )

    def test_legacy_clients_report_metadata_as_unavailable_not_as_no_truncation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report = run_experiment(
                approval_record(),
                root / "baseline.sqlite3",
                root / "memory.sqlite3",
                endpoint="http://127.0.0.1:8080/v1/chat/completions",
                model="fake-dicta-model",
                client_factory=FakeDictaClient,
            )

        metadata = report["baseline"]["generation_response_metadata"]
        self.assertFalse(metadata["metadata_available"])
        self.assertIsNone(
            report["baseline"]["strict_fidelity_diagnostics"]["generation_response"]["finish_reason"]
        )

if __name__ == "__main__":
    unittest.main(verbosity=2)
