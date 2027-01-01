import json
import tempfile
import unittest
from pathlib import Path

from encrypt_blind_run_report import decrypt_report, encrypt_report


class BlindRunReportEncryptionTests(unittest.TestCase):
    def test_encrypted_report_round_trip_and_metadata(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, encrypted, decrypted = root / "report.json", root / "report.enc.json", root / "decrypted.json"
            metadata = root / "metadata.json"
            report = {
                "status": "multi_source_memory_comparison_partial",
                "source_count": 1, "selected_source_count": 1, "attempted_source_count": 1,
                "completed_source_count": 1, "failed_source_count": 0,
                "generator_model": "dicta-test", "prompt_version": "sentence-lab-v3",
                "model_weights_changed": False, "human_blind_ratings_collected": False,
                "reports": [{"private_text": "מחרוזת פרטית שאסור לחשוף"}],
            }
            source.write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
            result = encrypt_report(source, encrypted, "owner-passphrase-long-enough", metadata)
            self.assertEqual(result["status"], "encrypted_and_roundtrip_verified")
            self.assertNotIn("מחרוזת פרטית", encrypted.read_text(encoding="utf-8"))
            restored = decrypt_report(encrypted, decrypted, "owner-passphrase-long-enough")
            self.assertEqual(restored["status"], "decrypted_and_hash_verified")
            self.assertEqual(source.read_bytes(), decrypted.read_bytes())
            safe_metadata = json.loads(metadata.read_text(encoding="utf-8"))
            self.assertNotIn("private_text", json.dumps(safe_metadata))

    def test_wrong_passphrase_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source, encrypted, decrypted = root / "a.json", root / "a.enc.json", root / "b.json"
            source.write_text(json.dumps({"model_weights_changed": False, "human_blind_ratings_collected": False, "reports": []}), encoding="utf-8")
            encrypt_report(source, encrypted, "owner-passphrase-long-enough")
            with self.assertRaises(ValueError):
                decrypt_report(encrypted, decrypted, "wrong-passphrase-long-enough")

    def test_refuses_report_with_weight_changes_or_ratings_claim(self):
        for field, value in (("model_weights_changed", True), ("human_blind_ratings_collected", True)):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as temp:
                source = Path(temp) / "report.json"
                encrypted = Path(temp) / "report.enc.json"
                report = {"model_weights_changed": False, "human_blind_ratings_collected": False}
                report[field] = value
                source.write_text(json.dumps(report), encoding="utf-8")
                with self.assertRaises(ValueError):
                    encrypt_report(source, encrypted, "owner-passphrase-long-enough")


if __name__ == "__main__":
    unittest.main()
