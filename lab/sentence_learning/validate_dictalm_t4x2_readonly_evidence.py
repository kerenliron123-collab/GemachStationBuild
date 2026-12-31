#!/usr/bin/env python3
"""Validate committed read-only DictaLM T4x2 evidence without using Kaggle/GPU."""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

MODEL_ID = "dicta-il/DictaLM-3.0-1.7B-Instruct"
MODEL_REVISION = "5add44d6941d6ffb9eb6cc6b516f9fb4fd472494"
CHAT_TEMPLATE_SHA256 = "00d3026f698ff7f844f9b489b1491b5423ed872b2e5bd7e68b0596c53f7ed784"
EXPECTED_PACKAGES = {
    "torch": "2.14.1+cu130",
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
REQUIRED_FALSE_GUARDS = (
    "datasets_loaded",
    "training_split_loaded",
    "validation_split_loaded",
    "blind_test_loaded",
    "trainer_instantiated",
    "trainer_train_called",
    "optimizer_created",
    "adapter_created",
    "base_weights_changed",
    "model_weights_changed",
    "training_started",
)
EXPECTED_PARAMETER_COUNT = 1_720_574_976


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate_report(report: dict[str, Any]) -> dict[str, Any]:
    _require(isinstance(report, dict), "Report must be a JSON object.")
    _require(report.get("schema_version") == "dictalm-t4x2-readonly-load-smoke-v1",
             "Unexpected report schema.")
    _require(report.get("status") == "passed", "Read-only load report did not pass.")
    _require(report.get("model_id") == MODEL_ID, "Model ID mismatch.")
    _require(report.get("model_revision") == MODEL_REVISION, "Pinned model revision mismatch.")
    _require(report.get("model_type") == "qwen3", "Expected Qwen3 model type.")
    _require("Qwen3ForCausalLM" in (report.get("architectures") or []),
             "Expected Qwen3ForCausalLM architecture.")
    _require(report.get("chat_template_sha256") == CHAT_TEMPLATE_SHA256,
             "Chat-template SHA-256 mismatch.")
    _require(report.get("torch_cuda_build") == "13.0", "Expected CUDA 13.0 build.")
    _require(report.get("device_count") == 2, "Expected exactly two tested GPUs.")
    _require(report.get("packages") == EXPECTED_PACKAGES, "Pinned package versions mismatch.")

    checked_at = report.get("checked_at_utc")
    _require(isinstance(checked_at, str), "Missing checked_at_utc timestamp.")
    try:
        parsed = datetime.fromisoformat(checked_at.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("Invalid checked_at_utc timestamp.") from exc
    _require(parsed.tzinfo is not None, "checked_at_utc must include a timezone.")

    commit = report.get("repository_commit")
    _require(isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit) is not None,
             "repository_commit must be a 40-character lowercase commit SHA.")
    disk_bytes = report.get("free_disk_bytes_before_model_download")
    minimum_disk = int(float(report.get("required_free_disk_gb", 8)) * 1024**3)
    _require(isinstance(disk_bytes, int) and disk_bytes >= minimum_disk,
             "Free disk was below the reported minimum.")

    devices = report.get("devices")
    _require(isinstance(devices, list) and len(devices) == 2, "Expected two device reports.")
    device_summary = []
    minimum_vram = int(float(report.get("required_free_vram_gb_per_gpu", 8)) * 1024**3)
    for expected_index, device in enumerate(devices):
        _require(isinstance(device, dict), f"Device {expected_index} report must be an object.")
        _require(device.get("index") == expected_index, "GPU indices must be 0 and 1 in order.")
        _require("T4" in str(device.get("name", "")).upper(), f"GPU {expected_index} is not a T4.")
        _require(device.get("compute_capability") == [7, 5], "T4 compute capability must be 7.5.")
        _require(device.get("load_dtype") == "torch.float16", "T4 must load in FP16.")
        _require(device.get("bf16_native_supported") is False,
                 "T4 must not be marked as native BF16 capable.")
        _require(device.get("parameter_count") == EXPECTED_PARAMETER_COUNT,
                 "Loaded parameter count mismatch.")
        _require(device.get("parameter_dtypes") == {"torch.float16": EXPECTED_PARAMETER_COUNT},
                 "Expected every base parameter to be FP16.")
        _require(device.get("loaded_revision") == MODEL_REVISION,
                 "Loaded weights do not match the pinned revision.")
        _require(device.get("checkpoint_keys_all_loaded") is True,
                 "Checkpoint keys were not completely loaded.")
        _require(device.get("loading_info_issue_counts") == {
            "missing_keys": 0, "unexpected_keys": 0, "mismatched_keys": 0, "error_msgs": 0
        }, "Checkpoint loader reported key or load errors.")
        _require(device.get("base_model_frozen") is True, "Base model was not frozen.")
        _require(device.get("all_parameters_on_target_gpu") is True,
                 "Not all model parameters were on the target GPU.")
        _require(device.get("load_only") is True, "Device check was not load-only.")
        free_before = device.get("free_vram_before_load_bytes")
        free_after = device.get("free_vram_after_load_bytes")
        _require(isinstance(free_before, int) and free_before >= minimum_vram,
                 f"GPU {expected_index} was below the minimum free VRAM before load.")
        _require(isinstance(free_after, int) and free_after >= minimum_vram,
                 f"GPU {expected_index} was below the minimum free VRAM after load.")
        device_summary.append({
            "index": expected_index,
            "name": device["name"],
            "load_dtype": device["load_dtype"],
            "peak_allocated_bytes": device["peak_allocated_bytes"],
            "free_vram_after_load_bytes": free_after,
            "all_checkpoint_keys_loaded": True,
        })

    guards = report.get("read_only_guards")
    _require(isinstance(guards, dict), "Missing read_only_guards object.")
    for name in REQUIRED_FALSE_GUARDS:
        _require(guards.get(name) is False, f"Read-only guard must remain false: {name}.")

    return {
        "status": "PASS_READ_ONLY_EVIDENCE_VALIDATION",
        "model_id": MODEL_ID,
        "model_revision": MODEL_REVISION,
        "repository_commit": commit,
        "checked_at_utc": checked_at,
        "devices": device_summary,
        "read_only_guards_all_false": True,
        "training_started": False,
        "model_weights_changed": False,
        "note": "Validates the committed report only; does not access Kaggle, load weights, or run GPU code.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    result = validate_report(report)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
