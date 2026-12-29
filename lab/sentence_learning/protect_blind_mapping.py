#!/usr/bin/env python3
"""Encrypt/decrypt the private owner mapping with a key separate from the reviewer key."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any

from prepare_private_blind_page import (
    MAPPING_CONTEXT,
    MIN_PASSPHRASE_LENGTH,
    decrypt_payload,
    encrypt_payload,
)


def _read_mapping(path: Path) -> bytes:
    raw = path.read_bytes()
    try:
        value = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("Mapping input must be valid UTF-8 JSON.") from exc
    if not isinstance(value, dict) or not isinstance(value.get("blind_mapping"), list):
        raise ValueError("Mapping input must contain a blind_mapping array.")
    if not value["blind_mapping"]:
        raise ValueError("Private mapping must not be empty.")
    return raw


def encrypt_mapping(input_path: Path, output_path: Path, passphrase: str) -> dict[str, Any]:
    plaintext = _read_mapping(input_path)
    payload = encrypt_payload(plaintext, passphrase, context=MAPPING_CONTEXT)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_name(output_path.name + ".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        os.chmod(temporary, 0o600)
    except OSError:
        pass
    temporary.replace(output_path)
    return {
        "status": "encrypted",
        "output": str(output_path),
        "plaintext_in_output": False,
        "cipher": payload["cipher"],
        "kdf": payload["kdf"],
        "iterations": payload["iterations"],
        "authentication": payload["mac"],
    }


def decrypt_mapping(input_path: Path, output_path: Path, passphrase: str) -> dict[str, Any]:
    try:
        payload = json.loads(input_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("Encrypted mapping file must be valid UTF-8 JSON.") from exc
    plaintext = decrypt_payload(payload, passphrase, context=MAPPING_CONTEXT)
    try:
        value = json.loads(plaintext.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("Decrypted mapping is not valid UTF-8 JSON.") from exc
    if not isinstance(value, dict) or not isinstance(value.get("blind_mapping"), list):
        raise ValueError("Decrypted mapping is missing blind_mapping.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_name(output_path.name + ".tmp")
    temporary.write_bytes(plaintext)
    try:
        os.chmod(temporary, 0o600)
    except OSError:
        pass
    temporary.replace(output_path)
    return {"status": "decrypted", "output": str(output_path), "entries": len(value["blind_mapping"])}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("encrypt", "decrypt"))
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--passphrase-env",
        default="TORAH_BLIND_MAPPING_PASSPHRASE",
        help="Environment variable containing the owner-only mapping passphrase; never pass it as a CLI argument.",
    )
    args = parser.parse_args(argv)
    try:
        passphrase = os.environ.get(args.passphrase_env, "")
        if len(passphrase) < MIN_PASSPHRASE_LENGTH:
            raise ValueError(
                f"Environment variable {args.passphrase_env} must contain at least {MIN_PASSPHRASE_LENGTH} characters."
            )
        result = (
            encrypt_mapping(args.input, args.output, passphrase)
            if args.mode == "encrypt"
            else decrypt_mapping(args.input, args.output, passphrase)
        )
    except Exception as exc:
        print(json.dumps({"status": "failed", "error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
