#!/usr/bin/env python3
"""Prepare a private Kaggle GPU preflight kernel without exposing credentials."""
# User-authorized one-time hardware-only test: target the existing Fresh notebook slug.
# Send the official Kaggle GPU image explicitly; an empty value falls back to CPU.
# Queue guard waits for Fresh Quick Save to finish before scheduling its GPU-only run.
# Trigger this hardware test after updating post-save metadata handling for Kaggle pull responses.
from __future__ import annotations
import argparse, csv, json, os, re, shutil
from pathlib import Path
from typing import Any

USERNAME_KEYS = {"username", "user_name", "owner"}
USERNAME_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{1,49}$")

def walk_usernames(value: Any):
    if isinstance(value, dict):
        for key, item in value.items():
            if str(key).lower() in USERNAME_KEYS and isinstance(item, str):
                yield item
            yield from walk_usernames(item)
    elif isinstance(value, list):
        for item in value:
            yield from walk_usernames(item)

def account_from_cache() -> str | None:
    config_dir = Path(os.environ.get("KAGGLE_CONFIG_DIR", Path.home() / ".kaggle"))
    cache = config_dir / "access_token_cache.json"
    if not cache.is_file():
        return None
    try:
        data = json.loads(cache.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    for candidate in walk_usernames(data):
        candidate = candidate.strip().lower()
        if USERNAME_RE.fullmatch(candidate):
            return candidate
    return None

def account_from_legacy_config(config_dir: Path) -> str | None:
    credentials = config_dir / "kaggle.json"
    if not credentials.is_file():
        return None
    try:
        data = json.loads(credentials.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    if not isinstance(data, dict):
        return None
    candidate = data.get("username")
    if not isinstance(candidate, str):
        return None
    candidate = candidate.strip().lower()
    return candidate if USERNAME_RE.fullmatch(candidate) else None

def account_from_kernel_list(path: Path) -> str | None:
    if not path.is_file():
        return None
    try:
        with path.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                for key in ("ref", "Ref", "kernelRef", "kernel_ref"):
                    ref = row.get(key)
                    if isinstance(ref, str) and "/" in ref:
                        candidate = ref.split("/", 1)[0].strip().lower()
                        if USERNAME_RE.fullmatch(candidate):
                            return candidate
    except (OSError, csv.Error):
        return None
    return None

def kernel_ref_exists(path: Path, expected_ref: str) -> bool:
    """Require the exact existing notebook; never create a second notebook by typo."""
    if not path.is_file():
        return False
    try:
        with path.open(newline="", encoding="utf-8") as handle:
            for row in csv.DictReader(handle):
                ref = next((row.get(key) for key in ("ref", "Ref", "kernelRef", "kernel_ref")
                            if row.get(key)), None)
                if isinstance(ref, str) and ref.strip().lower() == expected_ref.lower():
                    return True
    except (OSError, csv.Error):
        return False
    return False

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--kernel-list", type=Path, required=True)
    parser.add_argument("--github-output", type=Path, required=True)
    parser.add_argument("--notebook", type=Path, required=True)
    args = parser.parse_args()
    config_dir = Path(os.environ.get("KAGGLE_CONFIG_DIR", Path.home() / ".kaggle"))
    has_file_credentials = (config_dir / "kaggle.json").is_file()
    has_token_credentials = bool(os.environ.get("KAGGLE_API_TOKEN"))
    if not (has_file_credentials or has_token_credentials):
        raise SystemExit("Kaggle credentials are missing after the read-only authentication check.")
    username = account_from_cache() or account_from_legacy_config(config_dir) or account_from_kernel_list(args.kernel_list)
    if not username:
        raise SystemExit(
            "Kaggle authentication succeeded, but the CLI did not expose the account handle. "
            "Add KAGGLE_USERNAME as a separate GitHub Actions secret containing your Kaggle profile slug."
        )
    kernel_ref = f"{username}/torah-lab-gpu-preflight-fresh"
    if not kernel_ref_exists(args.kernel_list, kernel_ref):
        raise SystemExit(
            f"Exact existing Kaggle notebook {kernel_ref!r} was not found in the owned-kernel list. "
            "Refusing to create or update a different kernel. Confirm the account/slug and retry."
        )
    args.output_dir.mkdir(parents=True, exist_ok=True)
    notebook_payload = json.loads(args.notebook.read_text(encoding="utf-8"))
    kaggle_metadata = (notebook_payload.get("metadata") or {}).get("kaggle") or {}
    if kaggle_metadata.get("dockerImageVersionId"):
        raise SystemExit(
            "The local notebook contains a pinned Kaggle Docker image; refusing to submit a stale runtime."
        )
    shutil.copy2(args.notebook, args.output_dir / "gpu_preflight.ipynb")
    metadata = {
        "id": kernel_ref,
        "title": "Torah Lab GPU Preflight Fresh",
        "code_file": "gpu_preflight.ipynb",
        "language": "python",
        "kernel_type": "notebook",
        "is_private": "true",
        "enable_gpu": "true",
        "enable_tpu": "false",
        "enable_internet": "false",
        "machine_shape": "NvidiaTeslaT4",
        "docker_image": "gcr.io/kaggle-gpu-images/python",
        "docker_image_pinning_type": "latest",
        "dataset_sources": [],
        "competition_sources": [],
        "kernel_sources": [],
        "model_sources": [],
    }
    if metadata.get("enable_gpu") != "true" or metadata.get("machine_shape") != "NvidiaTeslaT4":
        raise SystemExit("Prepared kernel metadata does not request the NVIDIA T4 accelerator.")
    if metadata.get("docker_image_pinning_type") != "latest":
        raise SystemExit("Prepared kernel must request the latest compatible Kaggle runtime image.")
    (args.output_dir / "kernel-metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    with args.github_output.open("a", encoding="utf-8") as handle:
        handle.write(f"kernel_ref={kernel_ref}\n")
        handle.write(f"kaggle_username={username}\n")
    print(f"Prepared update for existing private Kaggle notebook: {kernel_ref}")
    print("Existing notebook target verified; metadata requests NVIDIA T4x2. No model or training data is included.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
