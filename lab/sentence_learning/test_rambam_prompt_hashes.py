import unittest

from prepare_rambam_prompt_hashes import build_arm_hashes, build_report, load_inputs


class RambamPromptHashPreparationTests(unittest.TestCase):
    def test_report_contains_13_sources_and_two_hashes_per_source_without_inference(self):
        report = build_report()
        self.assertEqual(report["source_count"], 13)
        self.assertEqual(report["status"], "source_specific_prompt_hashes_prepared_no_inference")
        self.assertFalse(report["inference_started"])
        self.assertFalse(report["blind_packet_created"])
        self.assertFalse(report["model_weights_changed"])
        self.assertEqual(len(report["source_reports"]), 13)
        for row in report["source_reports"]:
            self.assertEqual(row["baseline"]["approved_memory_examples"], 0)
            self.assertEqual(row["memory"]["approved_memory_examples"], 1)
            self.assertNotEqual(row["baseline"]["user_prompt_sha256"], row["memory"]["user_prompt_sha256"])
            self.assertNotEqual(row["baseline"]["request_body_sha256"], row["memory"]["request_body_sha256"])
            self.assertFalse(row["baseline"]["network_request_made"])
            self.assertFalse(row["memory"]["network_request_made"])

    def test_source_registry_is_exactly_13_and_model_is_pinned(self):
        lock, approvals = load_inputs()
        self.assertEqual(len(approvals), 13)
        self.assertEqual(lock["model"]["revision"], "5add44d6941d6ffb9eb6cc6b516f9fb4fd472494")
        self.assertFalse(lock["inference_execution_allowed"])

    def test_arm_hashes_record_current_client_parameters_and_omitted_sampling_fields(self):
        _, approvals = load_inputs()
        approval = approvals[0]
        base = build_arm_hashes(approval, include_memory=False, model_id="dicta-il/DictaLM-3.0-1.7B-Instruct")
        mem = build_arm_hashes(approval, include_memory=True, model_id="dicta-il/DictaLM-3.0-1.7B-Instruct")
        for row in (base, mem):
            self.assertEqual(row["request_parameters"]["temperature"], 0.45)
            self.assertEqual(row["request_parameters"]["max_tokens"], 1800)
            self.assertEqual(row["request_parameters"]["response_format"], {"type": "json_object"})
            self.assertEqual(row["not_sent_by_current_client"], ["top_p", "top_k", "seed"])
            self.assertIsNone(row["request_parameters"]["top_p"])
            self.assertIsNone(row["request_parameters"]["top_k"])
            self.assertIsNone(row["request_parameters"]["seed"])

    def test_committed_manifest_matches_fresh_prompt_builder_hashes_and_blocked_permissions(self):
        import json
        from pathlib import Path

        root = Path(__file__).resolve().parent
        stored = json.loads((root / "rambam_13_prompt_hashes_2026-12-31.json").read_text(encoding="utf-8"))
        fresh = build_report()
        self.assertEqual(stored["model_revision"], fresh["model_revision"])
        self.assertEqual(stored["prompt_version"], fresh["prompt_version"])
        self.assertEqual(stored["generation_system_sha256"], fresh["generation_system_sha256"])
        self.assertEqual(stored["experiment_context_sha256"], fresh["experiment_context_sha256"])
        self.assertEqual(stored["source_reports"], fresh["source_reports"])
        self.assertFalse(stored["inference_started"])
        self.assertFalse(stored["blind_packet_created"])
        self.assertFalse(stored["model_weights_changed"])
        permissions = json.loads((root / "rambam_13_inference_permissions.json").read_text(encoding="utf-8"))
        by_source = {row["source_id"]: row for row in permissions["permissions"]}
        self.assertEqual(len(by_source), 13)
        for source in stored["source_reports"]:
            permission = by_source[source["source_id"]]
            self.assertEqual(permission["source_text_sha256"], source["source_text_sha256"])
            self.assertEqual(permission["prompt_payload_sha256_by_arm"]["baseline"], source["baseline"]["user_prompt_sha256"])
            self.assertEqual(permission["prompt_payload_sha256_by_arm"]["memory"], source["memory"]["user_prompt_sha256"])
            self.assertEqual(permission["request_body_sha256_by_arm"]["baseline"], source["baseline"]["request_body_sha256"])
            self.assertEqual(permission["request_body_sha256_by_arm"]["memory"], source["memory"]["request_body_sha256"])
            self.assertFalse(permission["inference_execution_allowed"])
            self.assertFalse(permission["sft_eligible"])
            self.assertFalse(permission["lora_eligible"])
            self.assertFalse(permission["model_weights_update_allowed"])

    def test_memory_arm_uses_only_the_exact_approved_source_copy(self):
        _, approvals = load_inputs()
        approval = approvals[0]
        mem = build_arm_hashes(approval, include_memory=True, model_id="dicta-il/DictaLM-3.0-1.7B-Instruct")
        self.assertEqual(mem["approved_memory_examples"], 1)
        self.assertEqual(mem["memory_example_source_sha256"], approval["source_text_sha256"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
