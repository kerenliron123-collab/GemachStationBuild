import base64, hashlib, hmac, subprocess, tempfile, unittest
from pathlib import Path
from prepare_private_blind_page import (
    CONTEXT, MAPPING_CONTEXT, KDF_ITERATIONS, _derive_keys, create_locked_page,
    decrypt_payload, encrypt_payload, render_locked_html,
)

class PrivateBlindPageTests(unittest.TestCase):
    def test_encrypt_payload_round_trips_with_openssl_and_authenticates(self):
        plaintext=b"<!doctype html><html lang='he'><body>candidate text</body></html>"
        passphrase="a-secure-reviewer-passphrase-2026"
        salt=bytes(range(16));iv=bytes(range(16,32))
        payload=encrypt_payload(plaintext,passphrase,salt=salt,iv=iv)
        self.assertEqual(payload["iterations"],KDF_ITERATIONS)
        aes_key,mac_key=_derive_keys(passphrase,salt)
        ciphertext=base64.b64decode(payload["ciphertext"]);tag=base64.b64decode(payload["tag"])
        expected=hmac.new(mac_key,CONTEXT+salt+iv+ciphertext,hashlib.sha256).digest()
        self.assertTrue(hmac.compare_digest(tag,expected))
        decrypted=subprocess.run(["openssl","enc","-d","-aes-256-cbc","-nosalt","-K",aes_key.hex(),"-iv",iv.hex()],
                                 input=ciphertext,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
        self.assertEqual(decrypted.returncode,0,decrypted.stderr.decode(errors="replace"))
        self.assertEqual(decrypted.stdout,plaintext)

    def test_owner_mapping_payload_round_trips_with_separate_authenticated_context(self):
        plaintext = b'{"study_id":"private-study","blind_mapping":[]}'
        passphrase = "a-distinct-owner-mapping-passphrase-2026"
        payload = encrypt_payload(plaintext, passphrase, context=MAPPING_CONTEXT)
        self.assertEqual(
            decrypt_payload(payload, passphrase, context=MAPPING_CONTEXT),
            plaintext,
        )
        with self.assertRaisesRegex(ValueError, "authentication failed"):
            decrypt_payload(payload, passphrase + "-wrong", context=MAPPING_CONTEXT)
        with self.assertRaisesRegex(ValueError, "authentication failed"):
            decrypt_payload(payload, passphrase, context=CONTEXT)

    def test_tampered_owner_mapping_ciphertext_is_rejected_before_decryption(self):
        plaintext = b'{"study_id":"private-study","blind_mapping":[]}'
        passphrase = "a-distinct-owner-mapping-passphrase-2026"
        payload = encrypt_payload(plaintext, passphrase, context=MAPPING_CONTEXT)
        tampered = dict(payload)
        ciphertext = bytearray(base64.b64decode(tampered["ciphertext"]))
        ciphertext[-1] ^= 1
        tampered["ciphertext"] = base64.b64encode(ciphertext).decode("ascii")
        with self.assertRaisesRegex(ValueError, "authentication failed"):
            decrypt_payload(tampered, passphrase, context=MAPPING_CONTEXT)

    def test_random_salt_and_iv_are_generated_for_each_encryption(self):
        text=b"<!doctype html><html><body>sample</body></html>"
        first=encrypt_payload(text,"a-secure-reviewer-passphrase-2026")
        second=encrypt_payload(text,"a-secure-reviewer-passphrase-2026")
        self.assertNotEqual(first["salt"],second["salt"]);self.assertNotEqual(first["iv"],second["iv"])

    def test_locked_wrapper_contains_no_plaintext_review_content(self):
        secret=b"<!doctype html><html lang='he'><body>UNIQUE_PRIVATE_SOURCE_9281 UNIQUE_PRIVATE_CANDIDATE_7721</body></html>"
        payload=encrypt_payload(secret,"a-secure-reviewer-passphrase-2026")
        wrapper=render_locked_html(payload)
        self.assertNotIn("UNIQUE_PRIVATE_SOURCE_9281",wrapper);self.assertNotIn("UNIQUE_PRIVATE_CANDIDATE_7721",wrapper)
        self.assertIn("crypto.subtle.deriveBits",wrapper);self.assertIn("crypto.subtle.verify",wrapper)
        self.assertIn('sandbox="allow-scripts allow-forms allow-downloads"',wrapper)

    def test_short_passphrase_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"at least 20 characters"):
            encrypt_payload(b"<!doctype html><html></html>","too-short")

    def test_cli_builder_writes_atomic_locked_html_without_plaintext(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"review.html";output=root/"locked.html"
            source.write_text("<!doctype html><html lang='he'><body>PRIVATE_TEST_PHRASE</body></html>",encoding="utf-8")
            result=create_locked_page(source,output,"a-secure-reviewer-passphrase-2026")
            html=output.read_text(encoding="utf-8")
            self.assertEqual(result["status"],"encrypted");self.assertNotIn("PRIVATE_TEST_PHRASE",html)
            self.assertFalse(output.with_name(output.name+".tmp").exists())

if __name__=="__main__": unittest.main(verbosity=2)
