#!/usr/bin/env python3
"""Convert validation-locked GigaAM CTC beam outputs into Gimmel's input schema."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def convert(input_path: Path, config_path: Path, train_manifest: Path, output_path: Path) -> dict:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    if config.get("selection_source") != "validation_manifest":
        raise ValueError("CTC config must have been selected on the validation manifest.")
    actual_train_hash = sha256(train_manifest)
    if config.get("train_manifest_sha256") != actual_train_hash:
        raise ValueError("Train manifest hash differs from the CTC validation-selected config.")
    if config.get("extra_text_sha256") is not None:
        raise ValueError("This adapter expects the transcript-only CTC LM config; extra text hash is present.")

    weight = float(config["selected_lm_weight"])
    key = f"beam_lm_{weight:g}"
    rows = []
    seen = set()
    for line_no, line in enumerate(input_path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        item = json.loads(line)
        identifier = str(item["id"])
        if identifier in seen:
            raise ValueError(f"Duplicate prediction ID at input line {line_no}: {identifier}")
        seen.add(identifier)
        predictions = item.get("predictions")
        if not isinstance(predictions, dict) or key not in predictions:
            raise ValueError(f"Missing validation-selected beam output {key!r} for ID {identifier}")
        prediction = str(predictions[key]).strip()
        reference = str(item.get("reference", "")).strip()
        if not prediction or not reference:
            raise ValueError(f"Empty prediction or reference for ID {identifier}")
        rows.append({
            "id": identifier,
            "reference": reference,
            "prediction": prediction,
            "domain": item.get("domain", "unknown"),
            "recording_hash": item.get("recording_hash", ""),
            "prediction_source": "GigaAM-He adapted acoustic checkpoint + validation-locked CTC beam",
            "ctc_selected_lm_weight": weight,
        })
    if not rows:
        raise ValueError("No CTC predictions were converted.")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n",
        encoding="utf-8",
    )
    return {
        "status": "converted",
        "rows": len(rows),
        "prediction_key": key,
        "selected_lm_weight": weight,
        "train_manifest_sha256": actual_train_hash,
        "source_predictions_sha256": sha256(input_path),
        "output_sha256": sha256(output_path),
        "output": str(output_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--selected-config", type=Path, required=True)
    parser.add_argument("--train-manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = convert(args.input, args.selected_config, args.train_manifest, args.output)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
