import gzip
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from verify_blind_split_isolation import (
    IsolationAuditError, audit_blind_split_isolation, consonantal_sha256,
    read_candidates, reference_key, text_sha256,
)


class BlindSplitIsolationTests(unittest.TestCase):
    def make_artifact(self, root, train_rows, validation_rows=None):
        validation_rows = validation_rows or []
        inner = root / "inner.zip"
        manifest = {
            "schema_version": "torah-source-corpus-split-v1",
            "split_record_counts": {"train": len(train_rows), "validation": len(validation_rows), "test": 7},
        }
        with zipfile.ZipFile(inner, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("manifest.json", json.dumps(manifest))
            archive.writestr("train.jsonl.gz", gzip.compress("".join(
                json.dumps(row, ensure_ascii=False) + "\n" for row in train_rows).encode()))
            archive.writestr("validation.jsonl.gz", gzip.compress("".join(
                json.dumps(row, ensure_ascii=False) + "\n" for row in validation_rows).encode()))
            archive.writestr("test.jsonl.gz", b"NOT A GZIP - MUST NOT OPEN")
            archive.writestr("answer_key.jsonl", b"NOT JSON - MUST NOT OPEN")
        outer = root / "outer.zip"
        with zipfile.ZipFile(outer, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.write(inner, "torah-training-validation.zip")
        return outer

    def test_reference_normalization_handles_dot_and_colon(self):
        self.assertEqual(reference_key("Bava Metzia 27a.1"), reference_key("Bava Metzia 27a:1"))

    def test_text_hash_normalizes_nfc_and_whitespace(self):
        self.assertEqual(text_sha256("אָב  ג"), text_sha256("אָב\u00a0ג"))

    def test_consonantal_fingerprint_ignores_niqqud_and_punctuation(self):
        self.assertEqual(consonantal_sha256("רִבִּי. אִילָא"), consonantal_sha256("רבי אילא"))

    def test_train_reference_collision_blocks_candidate_even_if_text_differs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            artifact = self.make_artifact(root, [{
                "reference": "Exodus 20.1", "text": "different edition",
                "text_sha256": "x", "source_text_sha256": "x",
            }])
            result = audit_blind_split_isolation(artifact, [{
                "candidate_id": "C1", "reference": "Exodus 20:1", "source_text": "another text",
            }])
            row = result["candidates"]["C1"]
            self.assertTrue(row["train_validation_overlap"])
            self.assertIn("exact_reference", row["matches"][0]["match_reasons"])
            self.assertFalse(result["test_split_content_opened"])
            self.assertFalse(result["blind_answer_key_opened"])

    def test_sha_collision_detected_without_reference_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = "source text"
            artifact = self.make_artifact(root, [{
                "reference": "Other 1.1", "text": source, "text_sha256": text_sha256(source),
            }])
            result = audit_blind_split_isolation(artifact, [{
                "candidate_id": "C2", "reference": "Candidate 1.1", "source_text_sha256": text_sha256(source),
            }])
            self.assertIn("source_text_sha256", result["candidates"]["C2"]["matches"][0]["match_reasons"])

    def test_consonantal_collision_detected_when_diacritics_differ(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            artifact = self.make_artifact(root, [{
                "reference": "Other 1.1.1", "text": "רבי אילא",
                "text_sha256": "0", "source_text_sha256": "0",
            }])
            result = audit_blind_split_isolation(artifact, [{
                "candidate_id": "C3", "reference": "Candidate 1.1.1", "source_text": "רִבִּי אִילָא",
            }])
            self.assertIn("consonantal_text", result["candidates"]["C3"]["matches"][0]["match_reasons"])

    def test_validation_split_collision_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            artifact = self.make_artifact(root, [], [{"reference": "Bava Metzia 27a.1", "text": "x"}])
            result = audit_blind_split_isolation(artifact, [{
                "candidate_id": "C4", "reference": "Bava Metzia 27a:1",
            }])
            self.assertEqual(result["candidates"]["C4"]["matches"][0]["split"], "validation")

    def test_missing_validation_member_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inner = root / "inner.zip"
            with zipfile.ZipFile(inner, "w") as archive:
                archive.writestr("manifest.json", json.dumps({"schema_version": "torah-source-corpus-split-v1"}))
                archive.writestr("train.jsonl.gz", gzip.compress(b""))
            outer = root / "broken.zip"
            with zipfile.ZipFile(outer, "w") as archive:
                archive.write(inner, "torah-training-validation.zip")
            with self.assertRaises(IsolationAuditError):
                audit_blind_split_isolation(outer, [{"candidate_id": "C5", "reference": "X 1:1"}])

    def test_duplicate_candidate_ids_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "candidates.json"
            path.write_text(json.dumps({"candidates": [
                {"candidate_id": "D", "reference": "A 1:1"},
                {"candidate_id": "D", "reference": "B 1:1"},
            ]}))
            with self.assertRaises(IsolationAuditError):
                read_candidates(path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
