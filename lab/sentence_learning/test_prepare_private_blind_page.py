import base64, hashlib, hmac, json, subprocess, tempfile, unittest
from pathlib import Path
from prepare_private_blind_page import CONTEXT, MAPPING_CONTEXT, KDF_ITERATIONS, _derive_keys, create_locked_page, decrypt_private_file, encrypt_private_file, encrypt_payload, render_locked_html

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
    def test_webcrypto_source_uses_the_same_null_terminated_context(self):
        page = render_locked_html(encrypt_payload(b'<html>test</html>', 'a-secure-reviewer-passphrase-2026'))
        self.assertIn("String.fromCharCode(0)", page)
        self.assertEqual(CONTEXT, b"TORAH-BLIND-REVIEW-V1" + bytes([0]))

    def test_private_mapping_file_round_trips_with_hmac_authentication(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); source=root/"mapping.json"; encrypted=root/"mapping.enc"; restored=root/"restored.json"
            original=b'{"blind_mapping":[{"blind_id":"BLIND-1","arm":"memory"}],"seed":123456789}'
            source.write_bytes(original)
            report=encrypt_private_file(source,encrypted,"a-secure-owner-mapping-passphrase-2026")
            blob=encrypted.read_bytes()
            self.assertNotIn(b'"blind_mapping"',blob);self.assertFalse(report["plaintext_in_output"])
            self.assertEqual(json.loads(blob)["format"],"torah-private-mapping-envelope-v1")
            result=decrypt_private_file(encrypted,restored,"a-secure-owner-mapping-passphrase-2026")
            self.assertEqual(restored.read_bytes(),original)
            self.assertEqual(result["authentication"],"verified-before-decryption")

    def test_tampered_private_mapping_is_rejected_before_plaintext_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); source=root/"mapping.json"; encrypted=root/"mapping.enc"; restored=root/"restored.json"
            source.write_text('{"blind_mapping":[]}',encoding="utf-8")
            encrypt_private_file(source,encrypted,"a-secure-owner-mapping-passphrase-2026")
            envelope=json.loads(encrypted.read_text(encoding="utf-8"))
            tag=bytearray(base64.b64decode(envelope["payload"]["tag"]));tag[0]^=1
            envelope["payload"]["tag"]=base64.b64encode(tag).decode("ascii")
            encrypted.write_text(json.dumps(envelope),encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"authentication failed"):
                decrypt_private_file(encrypted,restored,"a-secure-owner-mapping-passphrase-2026")
            self.assertFalse(restored.exists())

    def test_wrong_private_mapping_passphrase_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);source=root/"mapping.json";encrypted=root/"mapping.enc";restored=root/"restored.json"
            source.write_text('{"seed":987654321}',encoding="utf-8")
            encrypt_private_file(source,encrypted,"a-secure-owner-mapping-passphrase-2026")
            with self.assertRaisesRegex(ValueError,"authentication failed"):
                decrypt_private_file(encrypted,restored,"a-different-owner-passphrase-2026")
            self.assertFalse(restored.exists())

    def test_review_and_mapping_payload_contexts_are_not_interchangeable(self):
        raw=b'{"seed":42}'
        review_payload=encrypt_payload(raw,"a-secure-owner-mapping-passphrase-2026",context=CONTEXT)
        with self.assertRaisesRegex(ValueError,"authentication failed"):
            from prepare_private_blind_page import decrypt_payload
            decrypt_payload(review_payload,"a-secure-owner-mapping-passphrase-2026",context=MAPPING_CONTEXT)

if __name__=="__main__": unittest.main(verbosity=2)
# Re-run the security suite after syncing the blind-evaluation branch to the latest research base.
