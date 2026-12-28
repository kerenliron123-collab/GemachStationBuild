#!/usr/bin/env python3
"""Encrypt a self-contained blind-review HTML page for offline local use."""
from __future__ import annotations
import argparse, base64, hashlib, hmac, json, os, secrets, subprocess
from pathlib import Path
from typing import Any

KDF_ITERATIONS = 600_000
MIN_PASSPHRASE_LENGTH = 20
CONTEXT = b"TORAH-BLIND-REVIEW-V1\x00"
MAPPING_CONTEXT = b"TORAH-BLIND-MAPPING-V1\x00"

def _derive_keys(passphrase: str, salt: bytes) -> tuple[bytes, bytes]:
    if not isinstance(passphrase, str) or len(passphrase) < MIN_PASSPHRASE_LENGTH:
        raise ValueError(f"Passphrase must contain at least {MIN_PASSPHRASE_LENGTH} characters.")
    material = hashlib.pbkdf2_hmac("sha256", passphrase.encode("utf-8"), salt, KDF_ITERATIONS, dklen=64)
    return material[:32], material[32:]

def encrypt_payload(plaintext: bytes, passphrase: str, *, salt: bytes | None = None, iv: bytes | None = None, context: bytes = CONTEXT) -> dict[str, Any]:
    if not isinstance(plaintext, bytes) or not plaintext:
        raise ValueError("The review page must be non-empty bytes.")
    salt = salt or secrets.token_bytes(16)
    iv = iv or secrets.token_bytes(16)
    if len(salt) != 16 or len(iv) != 16:
        raise ValueError("Salt and IV must each contain exactly 16 bytes.")
    aes_key, mac_key = _derive_keys(passphrase, salt)
    try:
        encrypted = subprocess.run(
            ["openssl", "enc", "-e", "-aes-256-cbc", "-nosalt", "-K", aes_key.hex(), "-iv", iv.hex()],
            input=plaintext, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        )
    except FileNotFoundError as exc:
        raise RuntimeError("OpenSSL is required to encrypt the reviewer page.") from exc
    if encrypted.returncode != 0 or not encrypted.stdout:
        raise RuntimeError("OpenSSL failed to encrypt the reviewer page.")
    tag = hmac.new(mac_key, context + salt + iv + encrypted.stdout, hashlib.sha256).digest()
    return {
        "version": 1, "kdf": "PBKDF2-HMAC-SHA256", "iterations": KDF_ITERATIONS,
        "cipher": "AES-256-CBC", "mac": "HMAC-SHA256",
        "salt": base64.b64encode(salt).decode("ascii"),
        "iv": base64.b64encode(iv).decode("ascii"),
        "ciphertext": base64.b64encode(encrypted.stdout).decode("ascii"),
        "tag": base64.b64encode(tag).decode("ascii"),
    }

def decrypt_payload(payload: dict[str, Any], passphrase: str, *, context: bytes = CONTEXT) -> bytes:
    if not isinstance(payload, dict) or payload.get("version") != 1:
        raise ValueError("Unsupported encrypted payload envelope.")
    if (payload.get("kdf") != "PBKDF2-HMAC-SHA256" or
        payload.get("iterations") != KDF_ITERATIONS or
        payload.get("cipher") != "AES-256-CBC" or
        payload.get("mac") != "HMAC-SHA256"):
        raise ValueError("Encrypted payload metadata does not match the required security profile.")
    try:
        salt = base64.b64decode(payload["salt"], validate=True)
        iv = base64.b64decode(payload["iv"], validate=True)
        ciphertext = base64.b64decode(payload["ciphertext"], validate=True)
        tag = base64.b64decode(payload["tag"], validate=True)
    except (KeyError, ValueError, TypeError) as exc:
        raise ValueError("Encrypted payload is malformed.") from exc
    if len(salt) != 16 or len(iv) != 16 or not ciphertext or len(tag) != 32:
        raise ValueError("Encrypted payload has invalid field lengths.")
    aes_key, mac_key = _derive_keys(passphrase, salt)
    expected_tag = hmac.new(mac_key, context + salt + iv + ciphertext, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, expected_tag):
        raise ValueError("Encrypted payload authentication failed; no plaintext was written.")
    try:
        decrypted = subprocess.run(
            ["openssl", "enc", "-d", "-aes-256-cbc", "-nosalt", "-K", aes_key.hex(), "-iv", iv.hex()],
            input=ciphertext, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        )
    except FileNotFoundError as exc:
        raise RuntimeError("OpenSSL is required to decrypt the private file.") from exc
    if decrypted.returncode != 0:
        raise ValueError("Authenticated payload could not be decrypted.")
    return decrypted.stdout

def _atomic_write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(data)
    try:
        os.chmod(temporary, 0o600)
    except OSError:
        pass
    temporary.replace(path)

def encrypt_private_file(input_path: Path, output_path: Path, passphrase: str) -> dict[str, Any]:
    plaintext = input_path.read_bytes()
    if not plaintext:
        raise ValueError("The private file must not be empty.")
    payload = encrypt_payload(plaintext, passphrase, context=MAPPING_CONTEXT)
    envelope = {"format": "torah-private-mapping-envelope-v1", "payload": payload}
    rendered = json.dumps(envelope, sort_keys=True, separators=(",", ":")).encode("utf-8")
    _atomic_write(output_path, rendered)
    return {"status": "encrypted-private-file", "output": str(output_path),
            "bytes": len(rendered), "plaintext_in_output": False,
            "cipher": payload["cipher"], "kdf": payload["kdf"],
            "iterations": payload["iterations"], "authentication": payload["mac"]}

def decrypt_private_file(input_path: Path, output_path: Path, passphrase: str) -> dict[str, Any]:
    try:
        envelope = json.loads(input_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("Encrypted private-file envelope cannot be read.") from exc
    if not isinstance(envelope, dict) or envelope.get("format") != "torah-private-mapping-envelope-v1":
        raise ValueError("Unsupported private-file envelope format.")
    plaintext = decrypt_payload(envelope.get("payload"), passphrase, context=MAPPING_CONTEXT)
    _atomic_write(output_path, plaintext)
    return {"status": "decrypted-private-file", "output": str(output_path),
            "bytes": len(plaintext), "authentication": "verified-before-decryption"}
def render_locked_html(payload: dict[str, Any]) -> str:
    encoded = base64.b64encode(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).decode("ascii")
    return """<!doctype html>
<html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>פתיחת דף הערכה עיוורת</title>
<style>
:root{font-family:Arial,sans-serif;color:#182230;background:#f4f6fa}
*{box-sizing:border-box}body{margin:0;padding:24px;line-height:1.6}
main{max-width:760px;margin:7vh auto;background:#fff;border:1px solid #dce2ea;border-radius:16px;padding:26px}
h1{font-size:1.35rem;margin:0 0 8px}p{color:#526174}
label{display:block;font-weight:700;margin:18px 0 6px}
input{width:100%;font:inherit;padding:12px;border:1px solid #aeb9c7;border-radius:8px}
button{font:inherit;font-weight:700;padding:11px 18px;margin-top:14px;border:0;border-radius:8px;background:#234e70;color:white;cursor:pointer}
button:disabled{opacity:.6;cursor:wait}#status{min-height:1.6em;color:#8b2b25}
iframe{width:100%;height:80vh;border:0;margin-top:18px;background:white}.hidden{display:none}
</style></head><body><main>
<h1>דף הערכה עיוורת — פתיחה מקומית</h1>
<p>הדף מוצפן. יש להזין את הסיסמה שנמסרה למעריך בערוץ נפרד. אין להזין כאן את סוד המיפוי הפרטי של בעל הפרויקט.</p>
<label for="passphrase">סיסמת המעריך</label>
<input id="passphrase" type="password" autocomplete="off" minlength="20" autofocus>
<button id="unlock" type="button">פתיחת דף ההערכה</button>
<p id="status" role="status" aria-live="polite"></p>
<iframe id="review" class="hidden" sandbox="allow-scripts allow-forms allow-downloads" title="דף הערכה עיוורת"></iframe>
</main>
<script id="encrypted-payload" type="application/octet-stream">""" + encoded + """</script>
<script>
"use strict";
const payload=JSON.parse(atob(document.getElementById("encrypted-payload").textContent.trim()));
const statusNode=document.getElementById("status"),button=document.getElementById("unlock");
const input=document.getElementById("passphrase"),frame=document.getElementById("review");
const context=new TextEncoder().encode("TORAH-BLIND-REVIEW-V1" + String.fromCharCode(0));
function bytes(v){return Uint8Array.from(atob(v),c=>c.charCodeAt(0));}
function join(parts){const n=parts.reduce((s,p)=>s+p.length,0),out=new Uint8Array(n);let o=0;for(const p of parts){out.set(p,o);o+=p.length;}return out;}
async function unlock(){
 button.disabled=true;statusNode.textContent="מפענח את הדף במחשב זה…";
 try{
  if(!window.crypto||!crypto.subtle)throw new Error("הדפדפן אינו מאפשר הצפנה מקומית בדף זה.");
  const pass=input.value;if(pass.length<20)throw new Error("הסיסמה שהוזנה אינה תקינה.");
  if(payload.version!==1||payload.iterations!==600000)throw new Error("גרסת קובץ לא נתמכת.");
  const salt=bytes(payload.salt),iv=bytes(payload.iv),ciphertext=bytes(payload.ciphertext),tag=bytes(payload.tag);
  const material=await crypto.subtle.importKey("raw",new TextEncoder().encode(pass),"PBKDF2",false,["deriveBits"]);
  const bits=new Uint8Array(await crypto.subtle.deriveBits({name:"PBKDF2",salt,iterations:payload.iterations,hash:"SHA-256"},material,512));
  const aesKey=await crypto.subtle.importKey("raw",bits.slice(0,32),"AES-CBC",false,["decrypt"]);
  const macKey=await crypto.subtle.importKey("raw",bits.slice(32,64),{name:"HMAC",hash:"SHA-256"},false,["verify"]);
  if(!await crypto.subtle.verify("HMAC",macKey,tag,join([context,salt,iv,ciphertext])))throw new Error("הסיסמה שגויה או שקובץ ההערכה נפגם.");
  const plaintext=await crypto.subtle.decrypt({name:"AES-CBC",iv},aesKey,ciphertext);
  frame.srcdoc=new TextDecoder("utf-8",{fatal:true}).decode(plaintext);
  frame.classList.remove("hidden");input.value="";input.disabled=true;
  statusNode.textContent="הדף נפתח מקומית. שיוך A/B למערכות אינו מוצג.";
 }catch(error){statusNode.textContent=error&&error.message?error.message:"לא ניתן לפתוח את הקובץ.";}
 finally{button.disabled=false;}
}
button.addEventListener("click",unlock);
input.addEventListener("keydown",event=>{if(event.key==="Enter")unlock();});
</script></body></html>
"""

def create_locked_page(input_path: Path, output_path: Path, passphrase: str) -> dict[str, Any]:
    plaintext = input_path.read_bytes()
    plaintext.decode("utf-8", errors="strict")
    if b"<html" not in plaintext[:2048].lower():
        raise ValueError("Input must be a self-contained HTML page.")
    payload = encrypt_payload(plaintext, passphrase)
    rendered = render_locked_html(payload).encode("utf-8")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_name(output_path.name + ".tmp")
    temporary.write_bytes(rendered)
    try: os.chmod(temporary, 0o600)
    except OSError: pass
    temporary.replace(output_path)
    return {"status":"encrypted","output":str(output_path),"bytes":len(rendered),
            "plaintext_in_output":False,"cipher":payload["cipher"],"kdf":payload["kdf"],
            "iterations":payload["iterations"],"authentication":payload["mac"]}

def main(argv: list[str] | None = None) -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--passphrase-env",default="TORAH_BLIND_REVIEWER_PASSPHRASE",
                        help="Environment variable containing the passphrase; never pass it as a CLI argument.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--encrypt-raw",action="store_true",help="Encrypt an arbitrary private file as an authenticated envelope.")
    mode.add_argument("--decrypt-raw",action="store_true",help="Authenticate and decrypt a private-file envelope locally.")
    args=parser.parse_args(argv)
    try:
        passphrase=os.environ.get(args.passphrase_env,"")
        if len(passphrase)<MIN_PASSPHRASE_LENGTH:
            raise ValueError(f"Environment variable {args.passphrase_env} must contain at least {MIN_PASSPHRASE_LENGTH} characters.")
        if args.encrypt_raw:
            report=encrypt_private_file(args.input,args.output,passphrase)
        elif args.decrypt_raw:
            report=decrypt_private_file(args.input,args.output,passphrase)
        else:
            report=create_locked_page(args.input,args.output,passphrase)
    except Exception as exc:
        print(json.dumps({"status":"failed","error":str(exc)},ensure_ascii=False));return 2
    print(json.dumps(report,ensure_ascii=False,indent=2));return 0

if __name__=="__main__":
    raise SystemExit(main())
