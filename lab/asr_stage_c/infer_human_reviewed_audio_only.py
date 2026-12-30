#!/usr/bin/env python3
"""Reference-free paired GigaAM inference for a human-reviewed audio-only test manifest.

The test reference file is deliberately not an argument to this program. Predictions
are written and hashed before the separate reference file can be used by the scorer.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
import time
from pathlib import Path
from typing import Any

from ctc_beam import CharacterNGramLM, ctc_prefix_beam_search

DOMAINS = {"gemara_shiur", "gemara_reading", "torah_reading"}
FORBIDDEN_LABEL_FIELDS = {
    "reference", "reference_sha256", "transcript", "transcription",
    "human_review", "gold_reference",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def latency_summary(values: list[float]) -> dict[str, float | int]:
    if not values:
        raise ValueError("latency_values_empty")
    ordered = sorted(float(value) for value in values)
    if any(not math.isfinite(value) or value < 0 for value in ordered):
        raise ValueError("latency_values_must_be_finite_and_nonnegative")

    def percentile(p: float) -> float:
        # Nearest-rank percentile; deterministic for small test sets.
        index = max(0, math.ceil(p * len(ordered)) - 1)
        return ordered[index]

    return {
        "samples": len(ordered),
        "mean_seconds": sum(ordered) / len(ordered),
        "p50_seconds": percentile(0.50),
        "p95_seconds": percentile(0.95),
        "max_seconds": ordered[-1],
    }


def read_audio_manifest(path: Path, audio_root: Path | None = None) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    seen_audio: set[str] = set()
    root = audio_root.resolve() if audio_root else None

    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid_json_line_{line_number}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"line_{line_number}_must_be_an_object")

        leaked = sorted(FORBIDDEN_LABEL_FIELDS.intersection(row))
        if leaked:
            raise ValueError(f"audio_manifest_contains_reference_fields:{line_number}:{','.join(leaked)}")

        identifier = row.get("id")
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError(f"missing_id:{line_number}")
        identifier = identifier.strip()
        if identifier in seen_ids:
            raise ValueError(f"duplicate_id:{identifier}")
        seen_ids.add(identifier)

        raw_path = row.get("path")
        if not isinstance(raw_path, str) or not raw_path.strip():
            raise ValueError(f"missing_path:{identifier}")
        candidate = Path(raw_path)
        if not candidate.is_file() and root is not None:
            rooted = root / candidate.name
            if rooted.is_file():
                candidate = rooted
            else:
                rooted = root / candidate
                if rooted.is_file():
                    candidate = rooted
        if not candidate.is_file():
            raise ValueError(f"missing_audio:{identifier}:{raw_path}")
        candidate = candidate.resolve()

        declared_hash = row.get("audio_sha256")
        if not isinstance(declared_hash, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", declared_hash):
            raise ValueError(f"invalid_audio_sha256:{identifier}")
        actual_hash = sha256_file(candidate)
        if actual_hash != declared_hash.lower():
            raise ValueError(f"audio_sha256_mismatch:{identifier}")
        if actual_hash in seen_audio:
            raise ValueError(f"duplicate_audio_content:{identifier}")
        seen_audio.add(actual_hash)

        domain = row.get("domain")
        if domain not in DOMAINS:
            raise ValueError(f"invalid_domain:{identifier}")
        recording_hash = row.get("recording_hash")
        if not isinstance(recording_hash, str) or not recording_hash.strip():
            raise ValueError(f"missing_recording_hash:{identifier}")
        duration = row.get("duration_seconds")
        if (not isinstance(duration, (int, float)) or isinstance(duration, bool)
                or not math.isfinite(float(duration)) or not 0.5 <= float(duration) <= 20.0):
            raise ValueError(f"invalid_duration_seconds:{identifier}")

        rows.append({
            "id": identifier,
            "path": str(candidate),
            "duration_seconds": float(duration),
            "domain": domain,
            "recording_hash": recording_hash.strip(),
            "audio_sha256": actual_hash,
        })

    if not rows:
        raise ValueError("audio_manifest_empty")
    return rows


def read_training_text(train_manifest: Path, extra_text: Path | None) -> list[str]:
    texts: list[str] = []
    if train_manifest.suffix.lower() == ".tsv":
        with train_manifest.open(encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle, delimiter="\t"):
                text = row.get("transcription_raw") or row.get("transcription") or ""
                if text.strip():
                    texts.append(text.strip())
    else:
        for line in train_manifest.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            text = row.get("transcript") or row.get("transcription") or ""
            if text.strip():
                texts.append(text.strip())
    if not texts:
        raise ValueError("train_manifest_contains_no_text")
    if extra_text:
        texts.extend(line.strip() for line in extra_text.read_text(encoding="utf-8").splitlines() if line.strip())
    return texts


def text_from_result(result: Any) -> str:
    for key in ("text", "transcription"):
        value = getattr(result, key, None)
        if isinstance(value, str):
            return value
    if isinstance(result, dict):
        for key in ("text", "transcription"):
            value = result.get(key)
            if isinstance(value, str):
                return value
    raise RuntimeError(f"unknown_transcription_result_type:{type(result).__name__}")


def build_prediction_record(
    row: dict[str, Any],
    predictions: dict[str, str],
    inference_seconds: dict[str, float],
) -> dict[str, Any]:
    if not predictions or set(predictions) != set(inference_seconds):
        raise ValueError("prediction_and_latency_systems_must_match")
    for system, value in predictions.items():
        if not isinstance(system, str) or not system.strip() or not isinstance(value, str):
            raise ValueError("prediction_values_must_be_strings")
        if not math.isfinite(float(inference_seconds[system])) or float(inference_seconds[system]) < 0:
            raise ValueError("invalid_inference_seconds")
    return {
        "id": row["id"],
        "audio_sha256": row["audio_sha256"],
        "domain": row["domain"],
        "recording_hash": row["recording_hash"],
        "predictions": predictions,
        "inference_seconds": {key: float(value) for key, value in inference_seconds.items()},
    }


def write_predictions(path: Path, rows: list[dict[str, Any]]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return sha256_file(path)


def run_pair(
    rows: list[dict[str, Any]],
    base_transcribe,
    adapted_transcribe,
) -> tuple[list[dict[str, Any]], dict[str, list[float]]]:
    output: list[dict[str, Any]] = []
    timings = {"base_raw": [], "adapted_raw": []}
    for index, row in enumerate(rows, 1):
        start = time.perf_counter()
        base_text = base_transcribe(row["path"])
        base_seconds = time.perf_counter() - start

        start = time.perf_counter()
        adapted_text = adapted_transcribe(row["path"])
        adapted_seconds = time.perf_counter() - start

        record = build_prediction_record(
            row,
            {"base_raw": base_text, "adapted_raw": adapted_text},
            {"base_raw": base_seconds, "adapted_raw": adapted_seconds},
        )
        output.append(record)
        timings["base_raw"].append(base_seconds)
        timings["adapted_raw"].append(adapted_seconds)
        if index % 25 == 0 or index == len(rows):
            print(f"completed {index}/{len(rows)} reference-free paired clips", flush=True)
    return output, timings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True, help="test_audio_only.jsonl from the human-review gate.")
    parser.add_argument("--audio-root", type=Path)
    parser.add_argument("--base-checkpoint", required=True)
    parser.add_argument("--adapted-checkpoint", required=True)
    parser.add_argument("--train-manifest", type=Path, required=True)
    parser.add_argument("--extra-text", type=Path)
    parser.add_argument("--locked-config", type=Path, required=True, help="CTC configuration selected on Validation.")
    parser.add_argument("--output-predictions", type=Path, required=True)
    parser.add_argument("--output-report", type=Path, required=True)
    parser.add_argument("--device", default="cuda")
    args = parser.parse_args()

    import torch
    import gigaam

    if args.device.startswith("cuda") and not torch.cuda.is_available():
        raise SystemExit("CUDA requested but torch.cuda.is_available() is false.")
    base_path = Path(args.base_checkpoint).resolve()
    adapted_path = Path(args.adapted_checkpoint).resolve()
    for checkpoint in (base_path, adapted_path):
        if not checkpoint.is_file():
            raise SystemExit(f"checkpoint_not_found:{checkpoint}")
    if not args.locked_config.is_file() or not args.train_manifest.is_file():
        raise SystemExit("locked_config_and_train_manifest_must_exist")

    locked = json.loads(args.locked_config.read_text(encoding="utf-8"))
    if locked.get("selection_source") != "validation_manifest":
        raise SystemExit("locked_config_must_be_validation_selected")
    train_sha = sha256_file(args.train_manifest)
    extra_sha = sha256_file(args.extra_text) if args.extra_text else None
    if locked.get("train_manifest_sha256") != train_sha:
        raise SystemExit("train_manifest_sha256_differs_from_validation_selection")
    if locked.get("extra_text_sha256") != extra_sha:
        raise SystemExit("extra_text_sha256_differs_from_validation_selection")

    rows = read_audio_manifest(args.manifest, args.audio_root)
    lm = CharacterNGramLM(
        read_training_text(args.train_manifest, args.extra_text),
        order=int(locked["lm_order"]),
        alpha=float(locked["lm_alpha"]),
    )

    print("Loading original selected GigaAM-He checkpoint…", flush=True)
    base = gigaam.load_model(str(base_path), device=args.device, fp16_encoder=False)
    print("Loading adapted selected GigaAM-He checkpoint…", flush=True)
    adapted = gigaam.load_model(str(adapted_path), device=args.device, fp16_encoder=False)

    tokenizer = adapted.decoding.tokenizer
    symbols = [tokenizer.id_to_str(i) for i in range(len(tokenizer))] + [None]
    blank_id = int(adapted.decoding.blank_id)
    if blank_id >= len(symbols) or symbols[blank_id] is not None:
        raise SystemExit("unexpected_ctc_tokenizer_blank_layout")

    import time as time_module
    from ctc_beam import ctc_prefix_beam_search

    output: list[dict[str, Any]] = []
    timings: dict[str, list[float]] = {
        "base_raw": [], "adapted_raw": [], "adapted_ctc_beam": []
    }
    selected_weight = float(locked["selected_lm_weight"])

    for index, row in enumerate(rows, 1):
        start = time_module.perf_counter()
        with torch.inference_mode():
            base_result = base.transcribe(row["path"])
        base_seconds = time_module.perf_counter() - start
        base_text = text_from_result(base_result)

        # One adapted acoustic forward pass supplies both greedy and beam outputs.
        adapted_start = time_module.perf_counter()
        with torch.inference_mode():
            wav, wav_len = adapted.prepare_wav(row["path"])
            encoded, encoded_len = adapted(wav, wav_len)
            logits = adapted.head(encoded)
            greedy_text = adapted.decoding.decode(adapted.head, encoded, encoded_len)[0][0]
            log_probs = logits[0, :int(encoded_len[0].item()), :].float().cpu()
        acoustic_seconds = time_module.perf_counter() - adapted_start

        beam_start = time_module.perf_counter()
        beam = ctc_prefix_beam_search(
            log_probs,
            symbols,
            blank_id,
            beam_width=int(locked["beam_width"]),
            token_topk=int(locked["token_topk"]),
            lm=lm if selected_weight else None,
            lm_weight=selected_weight,
            word_boundary_bonus=float(locked["word_boundary_bonus"]),
        )
        beam_seconds = time_module.perf_counter() - beam_start

        adapted_greedy_seconds = acoustic_seconds
        adapted_beam_seconds = acoustic_seconds + beam_seconds
        record = build_prediction_record(
            row,
            {
                "base_raw": base_text,
                "adapted_raw": greedy_text,
                "adapted_ctc_beam": beam["text"],
            },
            {
                "base_raw": base_seconds,
                "adapted_raw": adapted_greedy_seconds,
                "adapted_ctc_beam": adapted_beam_seconds,
            },
        )
        output.append(record)
        timings["base_raw"].append(base_seconds)
        timings["adapted_raw"].append(adapted_greedy_seconds)
        timings["adapted_ctc_beam"].append(adapted_beam_seconds)
        if index % 25 == 0 or index == len(rows):
            print(f"completed {index}/{len(rows)} reference-free clips", flush=True)

    prediction_sha = write_predictions(args.output_predictions, output)
    report = {
        "status": "reference_free_predictions_written",
        "samples": len(output),
        "systems": sorted(timings),
        "latency_seconds": {key: latency_summary(value) for key, value in timings.items()},
        "audio_manifest_sha256": sha256_file(args.manifest),
        "train_manifest_sha256": train_sha,
        "extra_text_sha256": extra_sha,
        "locked_config_sha256": sha256_file(args.locked_config),
        "selected_lm_weight": selected_weight,
        "base_checkpoint_sha256": sha256_file(base_path),
        "adapted_checkpoint_sha256": sha256_file(adapted_path),
        "prediction_file_sha256": prediction_sha,
        "reference_used": False,
        "predictions_include_reference": False,
        "model_weights_changed": False,
        "note": "Only test_audio_only.jsonl was read. No test reference was available to inference. Scoring must occur separately after this prediction file is frozen.",
    }
    args.output_report.parent.mkdir(parents=True, exist_ok=True)
    args.output_report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
