import json
import tempfile
import unittest
from pathlib import Path

from protect_blind_mapping import decrypt_mapping, encrypt_mapping


class ProtectBlindMappingTests(unittest.TestCase):
    def sample_mapping(self):
        return {
            "study_id": "private-blind-study-test",
            "source_count": 1,
            "rating_count": 2,
            "blind_mapping": [
                {"blind_id": "BLIND-0001", "pair_code": "PAIR-001", "candidate_label": "A", "arm": "baseline"},
                {"blind_id": "BLIND-0002", "pair_code": "PAIR-001", "candidate_label": "B", "arm": "memory"},
            ],
        }

    def test_mapping_is_encrypted_and_recovers_only_with_owner_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "mapping.json"
            encrypted = root / "mapping.encrypted.json"
            recovered = root / "mapping.recovered.json"
            payload = self.sample_mapping()
            source.write_text(json.dumps(payload), encoding="utf-8")
            result = encrypt_mapping(source, encrypted, "owner-only-test-passphrase-long-enough")
            self.assertEqual(result["status"], "encrypted")
            self.assertFalse(result["plaintext_in_output"])
            encrypted_text = encrypted.read_text(encoding="utf-8")
            self.assertNotIn("baseline", encrypted_text)
            self.assertNotIn("memory", encrypted_text)
            decrypted = decrypt_mapping(
                encrypted, recovered, "owner-only-test-passphrase-long-enough"
            )
            self.assertEqual(decrypted["entries"], 2)
            self.assertEqual(json.loads(recovered.read_text(encoding="utf-8")), payload)

    def test_wrong_owner_key_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "mapping.json"
            encrypted = root / "mapping.encrypted.json"
            recovered = root / "mapping.recovered.json"
            source.write_text(json.dumps(self.sample_mapping()), encoding="utf-8")
            encrypt_mapping(source, encrypted, "owner-only-test-passphrase-long-enough")
            with self.assertRaisesRegex(ValueError, "authentication failed"):
                decrypt_mapping(encrypted, recovered, "another-wrong-passphrase-long-enough")

    def test_encrypt_rejects_non_mapping_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "not-a-mapping.json"
            encrypted = root / "mapping.encrypted.json"
            source.write_text(json.dumps({"source_count": 0}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "blind_mapping"):
                encrypt_mapping(source, encrypted, "owner-only-test-passphrase-long-enough")


if __name__ == "__main__":
    unittest.main(verbosity=2)
