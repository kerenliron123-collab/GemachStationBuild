#!/usr/bin/env python3
"""Read-only DictaLM checkpoint load smoke for the verified Kaggle T4x2 runtime.

This script intentionally has no dataset arguments and never creates a Trainer,
optimizer, training step, adapter, or checkpoint. It loads the pinned base
checkpoint onto each visible T4, one card at a time, then releases it.
"""
from __future__ import annotations

import argparse
import gc
import hashlib
import importlib.metadata
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dictalm_precision import supports_native_bf16

MODEL_ID = "dicta-il/DictaLM-3.0-1.7B-Instruct"
MODEL_REVISION = "5add44d6941d6ffb9eb6cc6b516f9fb4fd472494"
EXPECTED_CHAT_TEMPLATE_SHA256 = "00d3026f698ff7f844f9b489b1491b5423ed872b2e5bd7e68b0596c53f7ed784"
EXPECTED_CUDA_BUILD = "13.0"
EXPECTED_PACKAGES = {
    "transformers": "5.27.1",
    "datasets": "5.2.0",
    "peft": "0.22.0",
    "trl": "1.20.0",
    "accelerate": "1.16.0",
    "safetensors": "0.8.0",
    "huggingface-hub": "2.8.0",
    "sentencepiece": "0.2.1",
    "protobuf": "6.33.6",
    "tokenizers": "0.23.3",
}


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def package_versions() -> dict[str, str]:
    versions = {"torch": importlib.metadata.version("torch")}
    for name in EXPECTED_PACKAGES:
        versions[name] = importlib.metadata.version(name)
    return versions


def hf_cache_path() -> Path:
    explicit = os.environ.get("HF_HUB_CACHE")
    if explicit:
        return Path(explicit).expanduser()
    hf_home = os.environ.get("HF_HOME")
    if hf_home:
        return Path(hf_home).expanduser() / "hub"
    return Path.home() / ".cache" / "huggingface" / "hub"


def verify_packages(torch: Any) -> dict[str, str]:
    versions = package_versions()
    torch_version = versions["torch"].split("+", 1)[0]
    if torch_version != "2.14.1":
        raise RuntimeError(f"Expected torch 2.14.1, found {versions['torch']}.")
    for name, expected in EXPECTED_PACKAGES.items():
        if versions[name] != expected:
            raise RuntimeError(f"Expected {name}=={expected}, found {versions[name]}.")
    if str(torch.version.cuda) != EXPECTED_CUDA_BUILD:
        raise RuntimeError(
            f"Expected PyTorch CUDA build {EXPECTED_CUDA_BUILD}, found {torch.version.cuda!r}."
        )
    return versions


def write_report(path: Path, report: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    os.replace(temporary, path)


def run_load_smoke(
    *,
    output_dir: Path,
    min_free_vram_gb: float = 8.0,
    min_free_disk_gb: float = 8.0,
) -> dict[str, Any]:
    if sys.version_info < (3, 11):
        raise RuntimeError("Python 3.11 or newer is required by the pinned Hugging Face stack.")

    import torch
    from transformers import AutoConfig, AutoModelForCausalLM, AutoTokenizer
    from peft import LoraConfig, TaskType
    from trl import SFTConfig, SFTTrainer

    versions = verify_packages(torch)

    # Import/API availability only. No Trainer or LoRA adapter is instantiated here.
    for obj, name in (
        (AutoConfig, "AutoConfig"),
        (AutoTokenizer, "AutoTokenizer"),
        (AutoModelForCausalLM, "AutoModelForCausalLM"),
        (LoraConfig, "LoraConfig"),
        (TaskType, "TaskType"),
        (SFTConfig, "SFTConfig"),
        (SFTTrainer, "SFTTrainer"),
    ):
        if obj is None:
            raise RuntimeError(f"Required library API missing: {name}.")

    if not torch.cuda.is_available():
        raise RuntimeError("PyTorch reports CUDA unavailable.")
    if torch.cuda.device_count() < 2:
        raise RuntimeError(
            f"Expected two visible T4 GPUs, found {torch.cuda.device_count()}."
        )

    cache = hf_cache_path()
    cache.mkdir(parents=True, exist_ok=True)
    disk = shutil.disk_usage(cache)
    free_disk_gb = disk.free / (1024 ** 3)
    if free_disk_gb < min_free_disk_gb:
        raise RuntimeError(
            f"Only {free_disk_gb:.2f} GiB free at Hugging Face cache; "
            f"need at least {min_free_disk_gb:.2f} GiB before downloading the 3.44 GB checkpoint."
        )

    model_config = AutoConfig.from_pretrained(
        MODEL_ID, revision=MODEL_REVISION, trust_remote_code=False
    )
    config_revision = getattr(model_config, "_commit_hash", None)
    if config_revision and config_revision.lower() != MODEL_REVISION:
        raise RuntimeError("Config resolved to a different model revision.")
    if getattr(model_config, "model_type", None) != "qwen3":
        raise RuntimeError(f"Expected Qwen3 config, found {getattr(model_config, 'model_type', None)!r}.")
    architectures = getattr(model_config, "architectures", None) or []
    if "Qwen3ForCausalLM" not in architectures:
        raise RuntimeError(f"Unexpected model architecture: {architectures!r}.")

    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_ID, revision=MODEL_REVISION, trust_remote_code=False
    )
    template = getattr(tokenizer, "chat_template", None)
    if not isinstance(template, str) or not template.strip():
        raise RuntimeError("Pinned tokenizer has no usable chat template.")
    template_sha = sha256_text(template)
    if template_sha != EXPECTED_CHAT_TEMPLATE_SHA256:
        raise RuntimeError("Tokenizer chat-template SHA-256 differs from the approved software preflight.")

    min_free_vram_bytes = int(min_free_vram_gb * (1024 ** 3))
    devices: list[dict[str, Any]] = []
    for index in range(torch.cuda.device_count()):
        device = torch.device(f"cuda:{index}")
        torch.cuda.set_device(device)
        torch.cuda.empty_cache()
        free_before, total = torch.cuda.mem_get_info(device)
        props = torch.cuda.get_device_properties(device)
        capability = (int(props.major), int(props.minor))
        if "T4" not in props.name.upper():
            raise RuntimeError(f"GPU {index} is not an NVIDIA T4: {props.name}.")
        if capability != (7, 5):
            raise RuntimeError(f"GPU {index} has unexpected compute capability {capability}; expected 7.5.")
        if free_before < min_free_vram_bytes:
            raise RuntimeError(
                f"GPU {index} has only {free_before / (1024 ** 3):.2f} GiB free; "
                f"need {min_free_vram_gb:.2f} GiB."
            )

        # PyTorch's default BF16 probe includes emulation; select only native BF16.
        bf16_emulation_reported = bool(torch.cuda.is_bf16_supported())
        bf16_native_supported = supports_native_bf16(capability)
        load_dtype = torch.bfloat16 if bf16_native_supported else torch.float16
        torch.cuda.reset_peak_memory_stats(device)
        model = None
        try:
            # Deliberately matches the current trainer's CPU-load then single-GPU move.
            model, loading_info = AutoModelForCausalLM.from_pretrained(
                MODEL_ID,
                revision=MODEL_REVISION,
                torch_dtype=load_dtype,
                trust_remote_code=False,
                low_cpu_mem_usage=True,
                output_loading_info=True,
            )
            issue_keys = ("missing_keys", "unexpected_keys", "mismatched_keys", "error_msgs")
            loading_issue_counts = {
                key: len(loading_info.get(key) or []) for key in issue_keys
            }
            if any(loading_issue_counts.values()):
                raise RuntimeError(
                    "Checkpoint load reported incomplete or mismatched weights: "
                    + json.dumps(loading_issue_counts, sort_keys=True)
                )
            loaded_revision = getattr(model.config, "_commit_hash", None)
            if loaded_revision and loaded_revision.lower() != MODEL_REVISION:
                raise RuntimeError("Loaded model weights do not match the pinned revision.")
            model.to(device)
            model.eval()
            model.requires_grad_(False)
            torch.cuda.synchronize(device)

            wrong_device = [
                name for name, parameter in model.named_parameters()
                if parameter.device != device
            ]
            if wrong_device:
                raise RuntimeError(
                    f"Some model parameters were not placed on GPU {index}: {wrong_device[:5]!r}."
                )
            trainable_count = sum(
                parameter.numel() for parameter in model.parameters() if parameter.requires_grad
            )
            if trainable_count != 0:
                raise RuntimeError("Base model is not fully frozen in the read-only load test.")

            allocated = int(torch.cuda.memory_allocated(device))
            peak_allocated = int(torch.cuda.max_memory_allocated(device))
            free_after_load, total_after_load = torch.cuda.mem_get_info(device)
            parameter_count = sum(parameter.numel() for parameter in model.parameters())
            dtype_counts: dict[str, int] = {}
            for parameter in model.parameters():
                key = str(parameter.dtype)
                dtype_counts[key] = dtype_counts.get(key, 0) + parameter.numel()

            devices.append({
                "index": index,
                "name": props.name,
                "compute_capability": list(capability),
                "total_vram_bytes": int(total),
                "free_vram_before_load_bytes": int(free_before),
                "free_vram_after_load_bytes": int(free_after_load),
                "model_allocated_bytes": allocated,
                "peak_allocated_bytes": peak_allocated,
                "parameter_count": int(parameter_count),
                "parameter_dtypes": dtype_counts,
                "load_dtype": str(load_dtype),
                "bf16_supported": bf16_native_supported,
                "bf16_native_supported": bf16_native_supported,
                "bf16_emulation_reported": bf16_emulation_reported,
                "loaded_revision": loaded_revision or MODEL_REVISION,
                "checkpoint_keys_all_loaded": True,
                "loading_info_issue_counts": loading_issue_counts,
                "base_model_frozen": True,
                "all_parameters_on_target_gpu": True,
                "load_only": True,
            })
        finally:
            if model is not None:
                del model
            gc.collect()
            torch.cuda.empty_cache()
            torch.cuda.synchronize(device)

    return {
        "schema_version": "dictalm-t4x2-readonly-load-smoke-v1",
        "status": "passed",
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "model_id": MODEL_ID,
        "model_revision": MODEL_REVISION,
        "model_type": model_config.model_type,
        "architectures": architectures,
        "config_max_position_embeddings": getattr(model_config, "max_position_embeddings", None),
        "tokenizer_class": type(tokenizer).__name__,
        "tokenizer_vocab_size": len(tokenizer),
        "chat_template_sha256": template_sha,
        "python": sys.version,
        "packages": versions,
        "torch_cuda_build": torch.version.cuda,
        "precision_policy": "native_bf16_on_compute_capability_8_or_newer_else_fp16",
        "repository_commit": os.environ.get("TORAH_REPO_COMMIT"),
        "device_count": len(devices),
        "devices": devices,
        "hf_cache_path": str(cache.resolve()),
        "free_disk_bytes_before_model_download": int(disk.free),
        "required_free_vram_gb_per_gpu": min_free_vram_gb,
        "required_free_disk_gb": min_free_disk_gb,
        "read_only_guards": {
            "datasets_loaded": False,
            "training_split_loaded": False,
            "validation_split_loaded": False,
            "blind_test_loaded": False,
            "trainer_instantiated": False,
            "trainer_train_called": False,
            "optimizer_created": False,
            "adapter_created": False,
            "base_weights_changed": False,
            "model_weights_changed": False,
            "training_started": False,
        },
        "note": "The base checkpoint was loaded read-only and freed after each GPU check; no forward pass or training was run.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path("artifacts/dictalm-t4x2-load-smoke"))
    parser.add_argument("--min-free-vram-gb", type=float, default=8.0)
    parser.add_argument("--min-free-disk-gb", type=float, default=8.0)
    args = parser.parse_args()

    report_path = args.output_dir / "dictalm-t4x2-model-load-smoke.json"
    try:
        report = run_load_smoke(
            output_dir=args.output_dir,
            min_free_vram_gb=args.min_free_vram_gb,
            min_free_disk_gb=args.min_free_disk_gb,
        )
        write_report(report_path, report)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        failure = {
            "schema_version": "dictalm-t4x2-readonly-load-smoke-v1",
            "status": "failed",
            "checked_at_utc": datetime.now(timezone.utc).isoformat(),
            "error": f"{type(exc).__name__}: {exc}",
            "training_started": False,
            "model_weights_changed": False,
            "blind_test_loaded": False,
            "datasets_loaded": False,
        }
        write_report(report_path, failure)
        print(json.dumps(failure, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
