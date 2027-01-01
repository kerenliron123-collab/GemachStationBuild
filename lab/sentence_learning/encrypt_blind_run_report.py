#!/usr/bin/env python3
"""Encrypt/decrypt sensitive paired-experiment reports for private blind review."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
from typing import Any

from prepare_private_blind_page import decrypt_payload, encrypt_payload

CONTEXT = b"TORAH-BLIND-RUN-REPORT-V1\x00"
SCHEMA = "torah-blind-run-report-envelope-v1"


def encrypt_report(input_path: Path, output_path: Path, passphrase: str, metadata_path: Path | None = None) -> dict[str, Any]:
    raw = input_path.read_bytes()
    if not raw:
        raise ValueError("Experiment report is empty.")
    report = json.loads(raw.decode("utf-8"))
    if not isinstance(report, dict):
        raise ValueError("Experiment report must be a JSON object.")
    if report.get("model_weights_changed") is not False:
        raise ValueError("Report must explicitly certify that model weights did not change.")
    if report.get("human_blind_ratings_collected") is not False:
        raise ValueError("Raw paired outputs cannot claim human ratings.")
    payload = encrypt_payload(raw, passphrase, context=CONTEXT)
    if decrypt_payload(payload, passphrase, context=CONTEXT) != raw:
        raise RuntimeError("Encrypted report failed authenticated round-trip verification.")
    envelope = {
        "schema_version": SCHEMA,
        "encryption_context": "TORAH-BLIND-RUN-REPORT-V1",
        "plaintext_sha256": hashlib.sha256(raw).hexdigest(),
        "plaintext_bytes": len(raw),
        "encrypted_payload": payload,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(envelope, separators=(",", ":")), encoding="utf-8")
    result = {
        "status": "encrypted_and_roundtrip_verified",
        "plaintext_sha256": envelope["plaintext_sha256"],
        "plaintext_bytes": len(raw),
        "encrypted_bytes": output_path.stat().st_size,
        "source_count": report.get("source_count"),
        "selected_source_count": report.get("selected_source_count"),
        "attempted_source_count": report.get("attempted_source_count"),
        "completed_source_count": report.get("completed_source_count"),
        "failed_source_count": report.get("failed_source_count"),
        "model": report.get("generator_model"),
        "prompt_version": report.get("prompt_version"),
        "model_weights_changed": False,
        "human_blind_ratings_collected": False,
        "quality_claim": "not evaluated; no human blind ratings collected",
    }
    if metadata_path:
        metadata_path.parent.mkdir(parents=True, exist_ok=True)
        metadata_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def decrypt_report(input_path: Path, output_path: Path, passphrase: str) -> dict[str, Any]:
    envelope = json.loads(input_path.read_text(encoding="utf-8"))
    if not isinstance(envelope, dict) or envelope.get("schema_version") != SCHEMA:
        raise ValueError("Unsupported encrypted blind report envelope.")
    if envelope.get("encryption_context") != "TORAH-BLIND-RUN-REPORT-V1":
        raise ValueError("Encrypted report context mismatch.")
    plaintext = decrypt_payload(envelope.get("encrypted_payload"), passphrase, context=CONTEXT)
    digest = hashlib.sha256(plaintext).hexdigest()
    if digest != envelope.get("plaintext_sha256"):
        raise ValueError("Decrypted report SHA-256 does not match the authenticated envelope.")
    if len(plaintext) != envelope.get("plaintext_bytes"):
        raise ValueError("Decrypted report size does not match the authenticated envelope.")
    report = json.loads(plaintext.decode("utf-8"))
    if not isinstance(report, dict):
        raise ValueError("Decrypted experiment report is not a JSON object.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(plaintext)
    return {
        "status": "decrypted_and_hash_verified",
        "plaintext_sha256": digest,
        "plaintext_bytes": len(plaintext),
        "source_count": report.get("source_count"),
        "completed_source_count": report.get("completed_source_count"),
        "failed_source_count": report.get("failed_source_count"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("encrypt", "decrypt"))
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--metadata", type=Path)
    parser.add_argument("--passphrase-env", default="TORAH_BLIND_MAPPING_PASSPHRASE")
    args = parser.parse_args()
    passphrase = os.environ.get(args.passphrase_env, "")
    if len(passphrase) < 20:
        raise SystemExit("Owner encryption passphrase is missing or shorter than 20 characters.")
    if args.operation == "encrypt":
        result = encrypt_report(args.input, args.output, passphrase, args.metadata)
    else:
        result = decrypt_report(args.input, args.output, passphrase)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
