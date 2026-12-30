import json
import os
import shutil
import subprocess
import unittest

from prepare_private_blind_page import encrypt_payload, render_locked_html


class BrowserWebCryptoInteropTests(unittest.TestCase):
    def test_node_webcrypto_authenticates_and_decrypts_browser_payload(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("Node.js is not available in this test environment.")

        passphrase = "a-distinct-reviewer-passphrase-2026"
        plaintext = "<!doctype html><html lang='he'><body>עברית 123</body></html>".encode("utf-8")
        payload = encrypt_payload(plaintext, passphrase)
        wrapper = render_locked_html(payload)

        # The wrapper must use the exact NUL-terminated domain-separation context
        # that the Python implementation authenticates.
        self.assertIn(
            r'const context=new TextEncoder().encode("TORAH-BLIND-REVIEW-V1\0");',
            wrapper,
        )

        script = r"""
const { webcrypto } = require("node:crypto");
const payload = JSON.parse(process.env.PAYLOAD_JSON);
const passphrase = process.env.PASSPHRASE;
const encoder = new TextEncoder();
const context = encoder.encode("TORAH-BLIND-REVIEW-V1\0");
const bytes = value => Uint8Array.from(Buffer.from(value, "base64"));
const join = parts => {
  const size = parts.reduce((total, part) => total + part.length, 0);
  const output = new Uint8Array(size);
  let offset = 0;
  for (const part of parts) { output.set(part, offset); offset += part.length; }
  return output;
};
(async () => {
  const salt = bytes(payload.salt);
  const iv = bytes(payload.iv);
  const ciphertext = bytes(payload.ciphertext);
  const tag = bytes(payload.tag);
  const material = await webcrypto.subtle.importKey(
    "raw", encoder.encode(passphrase), "PBKDF2", false, ["deriveBits"]
  );
  const bits = new Uint8Array(await webcrypto.subtle.deriveBits({
    name: "PBKDF2", salt, iterations: payload.iterations, hash: "SHA-256"
  }, material, 512));
  const aesKey = await webcrypto.subtle.importKey(
    "raw", bits.slice(0, 32), "AES-CBC", false, ["decrypt"]
  );
  const macKey = await webcrypto.subtle.importKey(
    "raw", bits.slice(32, 64), { name: "HMAC", hash: "SHA-256" }, false, ["verify"]
  );
  const authentic = await webcrypto.subtle.verify(
    "HMAC", macKey, tag, join([context, salt, iv, ciphertext])
  );
  if (!authentic) throw new Error("WebCrypto HMAC verification failed.");
  const decrypted = await webcrypto.subtle.decrypt({ name: "AES-CBC", iv }, aesKey, ciphertext);
  const text = new TextDecoder("utf-8", { fatal: true }).decode(decrypted);
  if (text !== process.env.EXPECTED_PLAINTEXT) throw new Error("WebCrypto plaintext mismatch.");
  process.stdout.write("WEBCRYPTO_ROUND_TRIP_OK");
})().catch(error => { process.stderr.write(String(error)); process.exit(1); });
"""
        env = dict(os.environ)
        env.update({
            "PAYLOAD_JSON": json.dumps(payload, separators=(",", ":")),
            "PASSPHRASE": passphrase,
            "EXPECTED_PLAINTEXT": plaintext.decode("utf-8"),
        })
        completed = subprocess.run(
            [node, "-e", script],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
            timeout=90,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("WEBCRYPTO_ROUND_TRIP_OK", completed.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
