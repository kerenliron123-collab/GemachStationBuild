#!/usr/bin/env python3
"""Read-only audit of persisted Kaggle Fresh notebook accelerator metadata."""
# Trigger a post-run read-only audit of the Fresh notebook's persisted image and accelerator metadata.
# Trigger a contemporaneous read-only status check after the explicit GPU-image run was submitted.
# Trigger a read-only session status inspection after the pin-clear quick-save.
from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--require-clean-gpu-metadata", action="store_true")
    args = parser.parse_args()

    root = args.directory
    metadata_path = root / "kernel-metadata.json"
    if not metadata_path.is_file():
        raise SystemExit("kaggle kernels pull --metadata did not produce kernel-metadata.json")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    notebooks = sorted(root.glob("*.ipynb"))
    notebook_details: list[dict[str, Any]] = []
    for notebook_path in notebooks:
        try:
            notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        kaggle_meta = (notebook.get("metadata") or {}).get("kaggle") or {}
        notebook_details.append({
            "file": notebook_path.name,
            "dockerImageVersionId_present": bool(kaggle_meta.get("dockerImageVersionId")),
            "dockerImageVersionId": kaggle_meta.get("dockerImageVersionId"),
            "kaggle_metadata_keys": sorted(kaggle_meta.keys()),
        })

    report = {
        "kernel_ref": metadata.get("id"),
        "title": metadata.get("title"),
        "enable_gpu": metadata.get("enable_gpu"),
        "machine_shape": metadata.get("machine_shape"),
        "docker_image_present": bool(metadata.get("docker_image")),
        "docker_image": metadata.get("docker_image"),
        "docker_image_is_empty": not bool(metadata.get("docker_image")),
        "docker_image_pinning_type": metadata.get("docker_image_pinning_type"),
        "notebooks": notebook_details,
        "training_started": False,
        "model_weights_loaded": False,
        "dataset_loaded": False,
        "read_only_metadata_audit": True,
    }
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.require_clean_gpu_metadata:
        if str(report.get("enable_gpu")).lower() != "true":
            raise SystemExit("Fresh notebook persisted metadata does not have enable_gpu=true.")
        if report.get("machine_shape") != "NvidiaTeslaT4":
            raise SystemExit("Fresh notebook persisted metadata does not request NvidiaTeslaT4.")
        persisted_image = str(report.get("docker_image") or "").strip()
        if persisted_image and persisted_image != "gcr.io/kaggle-gpu-images/python":
            raise SystemExit("Fresh notebook persisted a non-GPU Docker image; refusing execution.")
        # Kaggle pull --metadata may omit docker_image after Quick Save; an
        # empty returned value is not treated as a CPU pin. The run request
        # still includes the official GPU image from the runner's local metadata.
        if any(item.get("dockerImageVersionId_present") for item in notebook_details):
            raise SystemExit("Notebook still pins a Docker image version; refusing execution.")
    print("Read-only metadata audit complete; no notebook was executed.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
