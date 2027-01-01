import hashlib
import unittest
from pathlib import Path

from build_nli_slavuta_mixed_sft_dataset import (
    NLI_SOURCE_ID,
    NLI_TRANSCRIPTION_SHA256,
    build_nli_example,
    load_json,
    source_group_sha256,
    CANONICAL_MANIFEST_SHA256,
)

ROOT = Path(__file__).resolve().parents[2]
APPROVAL = ROOT / "lab/training_data/NLI_SLAVUTA_BAVA_METZIA_27A1_TRAINING_AUTHORIZATION_2027-01-01.json"
PROJECT_AUTH = ROOT / "lab/training_data/SFT_PROJECT_EXECUTION_AUTHORIZATION_2026-12-31.json"


class NliSlavutaMixedDatasetTests(unittest.TestCase):
    def test_exact_source_approval_is_accepted_and_remains_single_scope(self):
        from train_dictalm_lora import validate_additional_project_source_scopes
        authorization = load_json(PROJECT_AUTH)
        self.assertEqual(
            validate_additional_project_source_scopes(authorization),
            [NLI_SOURCE_ID],
        )

    def test_builds_one_exact_125_character_passage_row(self):
        approval = load_json(APPROVAL)
        row = build_nli_example(approval)
        content = row["completion"][0]["content"]
        self.assertEqual(len(content), 125)
        self.assertEqual(hashlib.sha256(content.encode("utf-8")).hexdigest(), NLI_TRANSCRIPTION_SHA256)
        self.assertEqual(row["prompt"][0]["role"], "system")
        self.assertEqual(row["prompt"][1]["role"], "user")
        self.assertEqual(row["completion"][0]["role"], "assistant")
        self.assertIn("Bava Metzia 27a:1", row["prompt"][1]["content"])

    def test_rejects_modified_transcription_even_with_approved_record(self):
        approval = load_json(APPROVAL)
        approval["text_provenance"]["transcription_text"] += " "
        with self.assertRaisesRegex(ValueError, "transcription failed validation"):
            build_nli_example(approval)

    def test_rejects_wrong_source_identity(self):
        approval = load_json(APPROVAL)
        approval["source_identity"]["catalog_record_id"] = "different-record"
        with self.assertRaisesRegex(ValueError, "transcription failed validation"):
            build_nli_example(approval)

    def test_source_group_fingerprint_is_stable_and_nonempty(self):
        first = source_group_sha256()
        second = source_group_sha256()
        self.assertEqual(first, second)
        self.assertEqual(len(first), 64)
        self.assertEqual(first, first.lower())

    def test_canonical_parent_manifest_pin_is_explicit(self):
        self.assertEqual(CANONICAL_MANIFEST_SHA256, "70b474651e953a17c350d8b5462508fb242bfb24462740823ba4c9359cfe50f5")


if __name__ == "__main__":
    unittest.main()
