"""Tests for the read-only permission preflight CLI."""
from __future__ import annotations

from pathlib import Path
import unittest

from dictalm_research_gate_preflight import build_read_only_preflight_report


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


class DictaLMResearchGatePreflightTests(unittest.TestCase):
    def test_current_preflight_reports_all_sources_blocked_without_execution(self):
        report = build_read_only_preflight_report(REPOSITORY_ROOT)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertEqual(report["source_count"], 13)
        self.assertEqual(report["authorized_source_count"], 0)
        self.assertEqual(report["denied_source_count"], 13)
        self.assertEqual(report["active_inference_execution_count_in_registry"], 0)
        self.assertFalse(report["final_split_manifest_loaded"])
        self.assertFalse(report["model_loaded"])
        self.assertFalse(report["inference_invoked"])
        self.assertFalse(report["blind_key_opened"])
        self.assertFalse(report["weights_changed"])
        for source in report["sources"]:
            self.assertFalse(source["authorization_allowed_by_gate"])
            self.assertEqual(
                list(source["gate_state"].values()),
                [False, False, False, False, False],
            )

    def test_preflight_exposes_only_a_sha_prefix_not_source_text_or_full_hash(self):
        report = build_read_only_preflight_report(REPOSITORY_ROOT)
        for source in report["sources"]:
            self.assertEqual(len(source["source_text_sha256_prefix"]), 12)
            self.assertNotIn("source_text", source)
            self.assertNotIn("source_text_sha256", source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
