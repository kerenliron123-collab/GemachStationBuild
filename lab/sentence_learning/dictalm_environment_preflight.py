#!/usr/bin/env python3
"""Preflight the DictaLM LoRA environment without loading model weights."""
from __future__ import annotations

import argparse
import csv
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
import subprocess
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
# TRL 1.20.0 exposes warmup_steps (float); values in [0, 1) are ratios of total steps.\nSFT_CONFIG_REQUIRED = {
    "output_dir",
    "num_train_epochs",
    "per_device_train_batch_size",
    "per_device_eval_batch_size",
    "gradient_accumulation_steps",
    "learning_rate",
    "weight_decay",
    "warmup_steps",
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


def inspect_model_artifacts(model_id: str, revision: str) -> dict[str, Any]:
    """Load only model config/tokenizer metadata, never model weight tensors."""
    if not re.fullmatch(r"[0-9a-fA-F]{40}", revision):
        raise ValueError("Model artifact inspection requires an immutable 40-character commit SHA.")
    try:
        from transformers import AutoConfig, AutoTokenizer
    except ImportError as exc:
        raise RuntimeError("transformers is required for model metadata inspection.") from exc

    config = AutoConfig.from_pretrained(
        model_id, revision=revision, trust_remote_code=False
    )
    config_commit = getattr(config, "_commit_hash", None)
    if config_commit and config_commit.lower() != revision.lower():
        raise RuntimeError(
            f"Model config resolved to {config_commit}, not pinned revision {revision}."
        )
    if bool(getattr(config, "is_encoder_decoder", False)):
        raise RuntimeError("The selected model is encoder-decoder; this trainer requires a causal LM.")
    architectures = getattr(config, "architectures", None) or []
    if not isinstance(architectures, (list, tuple)) or not architectures:
        raise RuntimeError("Model config does not declare a supported architecture.")

    tokenizer = AutoTokenizer.from_pretrained(
        model_id, revision=revision, trust_remote_code=False
    )
    chat_template = getattr(tokenizer, "chat_template", None)
    if not isinstance(chat_template, str) or not chat_template.strip():
        raise RuntimeError("Pinned tokenizer has no chat template; SFTTrainer input cannot be rendered.")

    template_hash = __import__("hashlib").sha256(
        chat_template.encode("utf-8")
    ).hexdigest()
    return {
        "model_id": model_id,
        "revision": revision.lower(),
        "config_revision": config_commit,
        "config_class": type(config).__name__,
        "model_type": getattr(config, "model_type", None),
        "architectures": list(architectures),
        "is_encoder_decoder": bool(getattr(config, "is_encoder_decoder", False)),
        "max_position_embeddings": getattr(config, "max_position_embeddings", None),
        "config_vocab_size": getattr(config, "vocab_size", None),
        "tokenizer_class": type(tokenizer).__name__,
        "tokenizer_vocab_size": len(tokenizer),
        "chat_template_present": True,
        "chat_template_sha256": template_hash,
        "weight_tensors_downloaded": False,
    }


def _probe_nvidia_smi() -> dict[str, Any]:
    executable = shutil.which("nvidia-smi")
    if executable is None and os.name == "nt":
        program_files = Path(
            os.environ.get("ProgramW6432")
            or os.environ.get("ProgramFiles")
            or r"C:\Program Files"
        )
        common_path = program_files / "NVIDIA Corporation" / "NVSMI" / "nvidia-smi.exe"
        if common_path.is_file():
            executable = str(common_path)
    if executable is None:
        return {"available": False, "error": "nvidia-smi_not_found", "devices": []}

    query = [
        executable,
        "--query-gpu=index,name,driver_version,memory.total,memory.free,compute_cap",
        "--format=csv,noheader,nounits",
    ]
    try:
        result = subprocess.run(
            query, capture_output=True, text=True, timeout=15, check=False
        )
    except Exception as exc:
        return {
            "available": False,
            "error": f"{type(exc).__name__}:{exc}",
            "devices": [],
        }
    if result.returncode != 0:
        return {
            "available": False,
            "error": (result.stderr or result.stdout or "nvidia-smi_failed").strip()[-1000:],
            "devices": [],
        }

    devices: list[dict[str, Any]] = []
    try:
        for row in csv.reader(result.stdout.splitlines(), skipinitialspace=True):
            if len(row) < 6:
                continue
            def mib_to_bytes(value: str) -> int | None:
                value = value.strip()
                return int(float(value) * 1024 * 1024) if value and value.upper() != "N/A" else None

            devices.append({
                "index": int(row[0].strip()),
                "name": row[1].strip(),
                "driver_version": row[2].strip(),
                "total_vram_bytes": mib_to_bytes(row[3]),
                "free_vram_bytes": mib_to_bytes(row[4]),
                "compute_capability": row[5].strip(),
            })
    except (ValueError, IndexError) as exc:
        return {
            "available": False,
            "error": f"nvidia_smi_output_parse_failed:{type(exc).__name__}:{exc}",
            "devices": [],
        }

    return {
        "available": bool(devices),
        "device_count": len(devices),
        "devices": devices,
    }


def _probe_windows_system() -> dict[str, Any]:
    if sys.platform != "win32":
        return {"available": False, "error": "windows_cim_probe_not_applicable", "video_controllers": []}

    powershell = shutil.which("powershell.exe") or shutil.which("powershell")
    if powershell is None:
        return {"available": False, "error": "powershell_not_found", "video_controllers": []}

    command = (
        "$g=Get-CimInstance Win32_VideoController | "
        "Select-Object Name,VideoProcessor,AdapterRAM,DriverVersion,PNPDeviceID; "
        "$c=Get-CimInstance Win32_Processor | Select-Object -First 1 Name; "
        "$s=Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory; "
        "[pscustomobject]@{video_controllers=@($g);cpu_name=$c.Name;"
        "total_ram_bytes=[int64]$s.TotalPhysicalMemory} | ConvertTo-Json -Compress -Depth 4"
    )
    try:
        result = subprocess.run(
            [powershell, "-NoProfile", "-NonInteractive", "-Command", command],
            capture_output=True, text=True, timeout=20, check=False,
        )
    except Exception as exc:
        return {
            "available": False,
            "error": f"{type(exc).__name__}:{exc}",
            "video_controllers": [],
        }
    if result.returncode != 0:
        return {
            "available": False,
            "error": (result.stderr or result.stdout or "windows_cim_probe_failed").strip()[-1000:],
            "video_controllers": [],
        }
    try:
        payload = json.loads(result.stdout.strip())
        raw_controllers = payload.get("video_controllers") or []
        if isinstance(raw_controllers, dict):
            raw_controllers = [raw_controllers]
        controllers = []
        for item in raw_controllers:
            if not isinstance(item, dict):
                continue
            controllers.append({
                "name": item.get("Name"),
                "video_processor": item.get("VideoProcessor"),
                "adapter_ram_bytes": item.get("AdapterRAM"),
                "driver_version": item.get("DriverVersion"),
                "pnp_device_id": item.get("PNPDeviceID"),
            })
        return {
            "available": True,
            "cpu_name": payload.get("cpu_name"),
            "total_ram_bytes": payload.get("total_ram_bytes"),
            "video_controller_count": len(controllers),
            "video_controllers": controllers,
        }
    except (json.JSONDecodeError, AttributeError, TypeError) as exc:
        return {
            "available": False,
            "error": f"windows_cim_output_parse_failed:{type(exc).__name__}:{exc}",
            "video_controllers": [],
        }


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
    resolve_latest_model: bool = False,
    require_model_revision: bool = False,
    inspect_model: bool = False,
    hardware_only: bool = False,
) -> dict[str, Any]:
    if min_free_vram_gb <= 0:
        raise ValueError("min_free_vram_gb must be greater than zero.")

    errors: list[str] = []
    warnings: list[str] = []
    if sys.version_info < (3, 10):
        errors.append("python_3_10_or_newer_required")

    revision = None if hardware_only else model_revision
    if not hardware_only:
        if resolve_latest_model:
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
    else:
        libraries = {
            "versions": {},
            "missing_or_incompatible": [],
            "api_contract": {"checked": False, "issues": []},
            "note": "Skipped by explicit hardware-only request.",
        }
        if resolve_latest_model or inspect_model:
            warnings.append("model_and_network_checks_skipped_in_hardware_only_mode")

    model_metadata: dict[str, Any] | None = None
    if inspect_model and not hardware_only:
        if revision is None:
            errors.append("model_metadata_inspection_requires_pinned_revision")
        elif libraries["missing_or_incompatible"]:
            warnings.append("model_metadata_inspection_skipped_due_to_library_errors")
        else:
            try:
                model_metadata = inspect_model_artifacts(MODEL_ID, revision)
            except Exception as exc:
                errors.append(f"model_metadata_inspection_failed:{type(exc).__name__}:{exc}")

    nvidia_smi = _probe_nvidia_smi()
    windows_system = _probe_windows_system()
    if not nvidia_smi.get("available"):
        warnings.append("nvidia_smi_probe_unavailable:" + str(nvidia_smi.get("error", "no_devices_reported")))

    gpu: dict[str, Any] = {
        "nvidia_smi": nvidia_smi,
        "windows_system": windows_system,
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
        if hardware_only:
            warnings.append(f"pytorch_cuda_probe_unavailable:{type(exc).__name__}:{exc}")
        else:
            errors.append(f"gpu_probe_failed:{type(exc).__name__}:{exc}")

    minimum_bytes = int(min_free_vram_gb * (1024 ** 3))
    nvidia_devices = nvidia_smi.get("devices") or []
    nvidia_smi_vram_pass = any(
        isinstance(item.get("free_vram_bytes"), int)
        and item["free_vram_bytes"] >= minimum_bytes
        for item in nvidia_devices
    )
    torch_vram_pass = (
        gpu.get("available") is True
        and isinstance(gpu.get("free_vram_bytes"), int)
        and gpu["free_vram_bytes"] >= minimum_bytes
    )
    windows_video_controllers = windows_system.get("video_controllers") or []
    hardware_detected = (
        bool(nvidia_devices)
        or bool(windows_video_controllers)
        or gpu.get("available") is True
    )
    cuda_device_detected = bool(nvidia_devices) or gpu.get("available") is True
    hardware_probe_passed = bool(cuda_device_detected and (nvidia_smi_vram_pass or torch_vram_pass))
    if hardware_only and not hardware_detected:
        errors.append("no_graphics_device_detected_by_windows_nvidia_smi_or_pytorch")
    elif hardware_only and not cuda_device_detected:
        errors.append("no_cuda_capable_gpu_detected_intel_or_other_integrated_graphics_cannot_run_this_lora_trainer")
    elif hardware_only and not hardware_probe_passed:
        errors.append(f"no_cuda_gpu_has_at_least_{min_free_vram_gb:.2f}GiB_free_vram")

    output = _check_output_directory(Path(output_dir))
    if not output["writable"]:
        errors.append("output_directory_not_writable")

    report = {
        "schema_version": "dictalm-environment-preflight-v1",
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "model_id": MODEL_ID,
        "model_revision": revision,
        "model_revision_pinned": revision is not None,
        "model_metadata": model_metadata,
        "python": sys.version,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "libraries": libraries,
        "gpu": gpu,
        "output_storage": output,
        "minimum_free_vram_gb": min_free_vram_gb,
        "cuda_required": require_cuda,
        "hardware_only": hardware_only,
        "hardware_detected": hardware_detected,
        "cuda_device_detected": cuda_device_detected,
        "hardware_probe_passed": hardware_probe_passed,
        "training_started": False,
        "model_weights_changed": False,
        "errors": errors,
        "warnings": warnings,
        "ready_for_training": (
            False if hardware_only else not errors and gpu["available"] and revision is not None
        ),
        "note": (
            "Hardware-only inspection. It does not check training libraries or model metadata; "
            "a full environment preflight is still required."
            if hardware_only else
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
    parser.add_argument(
        "--hardware-only", action="store_true",
        help="Inspect local NVIDIA/CUDA hardware without requiring ML packages or accessing the model hub.",
    )
    parser.add_argument("--require-cuda", action="store_true")
    parser.add_argument("--model-revision")
    parser.add_argument("--resolve-model-revision", action="store_true")
    parser.add_argument("--require-model-revision", action="store_true")
    parser.add_argument(
        "--inspect-model", action="store_true",
        help="Fetch the pinned config/tokenizer metadata only; does not download model weights.",
    )
    args = parser.parse_args()
    try:
        report = run_environment_preflight(
            args.output_dir,
            min_free_vram_gb=args.min_free_vram_gb,
            require_cuda=args.require_cuda,
            model_revision=args.model_revision,
            resolve_latest_model=args.resolve_model_revision,
            require_model_revision=args.require_model_revision,
            inspect_model=args.inspect_model,
            hardware_only=args.hardware_only,
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if args.hardware_only:
            return 0 if report["hardware_probe_passed"] else 2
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
