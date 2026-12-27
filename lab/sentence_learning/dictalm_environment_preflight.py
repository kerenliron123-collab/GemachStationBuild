#!/usr/bin/env python3
"""Preflight the DictaLM LoRA environment without loading model weights."""
from __future__ import annotations

import argparse
import importlib
import importlib.metadata
import inspect
import json
import os
import platform
import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

MODEL_ID = "dicta-il/DictaLM-3.0-1.7B-Instruct"
REQUIRED_DISTRIBUTIONS = (
    "torch",
    "transformers",
    "datasets",
    "peft",
    "trl",
    "accelerate",
    "safetensors",
    "huggingface-hub",
)
SFT_CONFIG_REQUIRED = {
    "output_dir",
    "num_train_epochs",
    "per_device_train_batch_size",
    "per_device_eval_batch_size",
    "gradient_accumulation_steps",
    "learning_rate",
    "weight_decay",
    "warmup_ratio",
    "logging_steps",
    "eval_strategy",
    "save_strategy",
    "load_best_model_at_end",
    "metric_for_best_model",
    "greater_is_better",
    "bf16",
    "fp16",
    "gradient_checkpointing",
    "max_length",
    "packing",
    "completion_only_loss",
    "report_to",
    "save_total_limit",
}
SFT_TRAINER_REQUIRED = {
    "model",
    "args",
    "train_dataset",
    "eval_dataset",
    "processing_class",
    "peft_config",
}


def resolve_model_revision(model_id: str = MODEL_ID) -> str:
    try:
        from huggingface_hub import HfApi
    except ImportError as exc:
        raise RuntimeError("huggingface-hub is required to resolve the model revision.") from exc
    info = HfApi().model_info(model_id)
    sha = getattr(info, "sha", None)
    if not isinstance(sha, str) or not re.fullmatch(r"[0-9a-fA-F]{40}", sha):
        raise RuntimeError(f"Model repository did not return a valid immutable commit SHA: {sha!r}")
    return sha.lower()


def _check_output_directory(path: Path) -> dict[str, Any]:
    path.mkdir(parents=True, exist_ok=True)
    probe_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", prefix=".dictalm-preflight-", suffix=".tmp",
            dir=path, delete=False,
        ) as handle:
            probe_path = Path(handle.name)
            handle.write("preflight")
            handle.flush()
            os.fsync(handle.fileno())
        disk = shutil.disk_usage(path)
        return {
            "path": str(path.resolve()),
            "writable": True,
            "free_bytes": disk.free,
            "total_bytes": disk.total,
        }
    finally:
        if probe_path is not None:
            probe_path.unlink(missing_ok=True)


def _library_contract() -> dict[str, Any]:
    issues: list[str] = []
    versions: dict[str, str] = {}
    for distribution in REQUIRED_DISTRIBUTIONS:
        try:
            versions[distribution] = importlib.metadata.version(distribution)
        except importlib.metadata.PackageNotFoundError:
            issues.append(f"missing_python_package:{distribution}")

    api: dict[str, Any] = {"checked": False, "issues": []}
    required_modules = ("torch", "transformers", "datasets", "peft", "trl")
    if not any(f"missing_python_package:{name}" in issues for name in required_modules):
        try:
            torch = importlib.import_module("torch")
            transformers = importlib.import_module("transformers")
            datasets = importlib.import_module("datasets")
            peft = importlib.import_module("peft")
            trl = importlib.import_module("trl")

            for name in ("AutoTokenizer", "AutoModelForCausalLM"):
                if not hasattr(transformers, name):
                    api["issues"].append(f"transformers_missing:{name}")
            if not hasattr(datasets, "Dataset") or not hasattr(datasets.Dataset, "from_list"):
                api["issues"].append("datasets_missing:Dataset.from_list")
            for name in ("LoraConfig", "TaskType"):
                if not hasattr(peft, name):
                    api["issues"].append(f"peft_missing:{name}")
            for name in ("SFTConfig", "SFTTrainer"):
                if not hasattr(trl, name):
                    api["issues"].append(f"trl_missing:{name}")

            config_cls = getattr(trl, "SFTConfig", None)
            trainer_cls = getattr(trl, "SFTTrainer", None)
            if config_cls is not None:
                config_signature = inspect.signature(config_cls)
                supported = set(config_signature.parameters)
                missing = sorted(SFT_CONFIG_REQUIRED - supported)
                if missing and not any(
                    p.kind == inspect.Parameter.VAR_KEYWORD
                    for p in config_signature.parameters.values()
                ):
                    api["issues"].append("trl_SFTConfig_missing_parameters:" + ",".join(missing))
            if trainer_cls is not None:
                trainer_signature = inspect.signature(trainer_cls)
                supported = set(trainer_signature.parameters)
                missing = sorted(SFT_TRAINER_REQUIRED - supported)
                if missing and not any(
                    p.kind == inspect.Parameter.VAR_KEYWORD
                    for p in trainer_signature.parameters.values()
                ):
                    api["issues"].append("trl_SFTTrainer_missing_parameters:" + ",".join(missing))

            api["checked"] = True
            api["torch_imported"] = torch is not None
        except Exception as exc:
            api["issues"].append(f"library_import_or_api_check_failed:{type(exc).__name__}:{exc}")

    issues.extend(api["issues"])
    return {
        "versions": versions,
        "missing_or_incompatible": issues,
        "api_contract": api,
    }


def run_environment_preflight(
    output_dir: Path | str,
    *,
    min_free_vram_gb: float = 8.0,
    require_cuda: bool = False,
    model_revision: str | None = None,
    resolve_model_revision: bool = False,
    require_model_revision: bool = False,
) -> dict[str, Any]:
    if min_free_vram_gb <= 0:
        raise ValueError("min_free_vram_gb must be greater than zero.")

    errors: list[str] = []
    warnings: list[str] = []
    if sys.version_info < (3, 10):
        errors.append("python_3_10_or_newer_required")

    revision = model_revision
    if resolve_model_revision:
        try:
            revision = resolve_model_revision(MODEL_ID)
        except Exception as exc:
            errors.append(f"model_revision_resolution_failed:{type(exc).__name__}:{exc}")
    if revision is not None and not re.fullmatch(r"[0-9a-fA-F]{40}", revision):
        errors.append("model_revision_must_be_a_40_character_commit_SHA")
    elif revision is not None:
        revision = revision.lower()
    elif require_model_revision:
        errors.append("immutable_model_revision_required")
    else:
        warnings.append("model_revision_not_pinned")

    libraries = _library_contract()
    errors.extend(libraries["missing_or_incompatible"])

    gpu: dict[str, Any] = {
        "available": False,
        "device_count": 0,
        "device": None,
        "total_vram_bytes": None,
        "free_vram_bytes": None,
        "cuda_build": None,
        "bf16_supported": False,
    }
    try:
        torch = importlib.import_module("torch")
        gpu["torch_version"] = getattr(torch, "__version__", None)
        gpu["cuda_build"] = getattr(getattr(torch, "version", None), "cuda", None)
        gpu["available"] = bool(torch.cuda.is_available())
        if gpu["available"]:
            count = int(torch.cuda.device_count())
            gpu["device_count"] = count
            if count < 1:
                errors.append("cuda_available_but_no_devices_reported")
            else:
                index = int(torch.cuda.current_device())
                props = torch.cuda.get_device_properties(index)
                free_bytes, total_bytes = torch.cuda.mem_get_info(index)
                gpu.update({
                    "device_index": index,
                    "device": props.name,
                    "total_vram_bytes": int(total_bytes),
                    "free_vram_bytes": int(free_bytes),
                    "compute_capability": [
                        int(props.major), int(props.minor)
                    ] if hasattr(props, "major") and hasattr(props, "minor") else None,
                    "bf16_supported": bool(torch.cuda.is_bf16_supported()),
                })
                minimum_bytes = int(min_free_vram_gb * (1024 ** 3))
                if free_bytes < minimum_bytes:
                    errors.append(
                        f"insufficient_free_vram:{free_bytes / (1024 ** 3):.2f}GiB"
                        f"<{min_free_vram_gb:.2f}GiB"
                    )
        elif require_cuda:
            errors.append("cuda_gpu_required_but_unavailable")
        else:
            warnings.append("cuda_gpu_not_available_on_this_preflight_host")
    except Exception as exc:
        errors.append(f"gpu_probe_failed:{type(exc).__name__}:{exc}")

    output = _check_output_directory(Path(output_dir))
    if not output["writable"]:
        errors.append("output_directory_not_writable")

    report = {
        "schema_version": "dictalm-environment-preflight-v1",
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "model_id": MODEL_ID,
        "model_revision": revision,
        "model_revision_pinned": revision is not None,
        "python": sys.version,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "libraries": libraries,
        "gpu": gpu,
        "output_storage": output,
        "minimum_free_vram_gb": min_free_vram_gb,
        "cuda_required": require_cuda,
        "training_started": False,
        "model_weights_changed": False,
        "errors": errors,
        "warnings": warnings,
        "ready_for_training": not errors and gpu["available"] and revision is not None,
        "note": (
            "Environment inspection only. No model weights were downloaded or changed. "
            "Training still requires a separately authorized SFT dataset and a passing quality gate."
        ),
    }
    report_path = Path(output_dir) / "environment-preflight.json"
    report["report_path"] = str(report_path.resolve())
    temporary_path = report_path.with_suffix(".json.tmp")
    temporary_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    temporary_path.replace(report_path)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--min-free-vram-gb", type=float, default=8.0)
    parser.add_argument("--require-cuda", action="store_true")
    parser.add_argument("--model-revision")
    parser.add_argument("--resolve-model-revision", action="store_true")
    parser.add_argument("--require-model-revision", action="store_true")
    args = parser.parse_args()
    try:
        report = run_environment_preflight(
            args.output_dir,
            min_free_vram_gb=args.min_free_vram_gb,
            require_cuda=args.require_cuda,
            model_revision=args.model_revision,
            resolve_model_revision=args.resolve_model_revision,
            require_model_revision=args.require_model_revision,
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report["ready_for_training"] else 2
    except Exception as exc:
        print(json.dumps({
            "status": "preflight_failed",
            "error": f"{type(exc).__name__}: {exc}",
            "training_started": False,
            "model_weights_changed": False,
        }, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
