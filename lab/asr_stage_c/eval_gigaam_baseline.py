#!/usr/bin/env python3
"""Measure the unadapted GigaAM-He acoustic baseline on a sealed Stage-C test set."""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path


def transcription_text(result) -> str:
    for key in ("transcription", "text"):
        value = getattr(result, key, None)
        if isinstance(value, str):
            return value
    if isinstance(result, dict):
        for key in ("transcription", "text"):
            value = result.get(key)
            if isinstance(value, str):
                return value
    raise RuntimeError(f"Unknown GigaAM result type: {type(result).__name__}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", type=Path, required=True)
    parser.add_argument("--audio-root", type=Path, required=True)
    parser.add_argument("--base-checkpoint", type=Path, required=True)
    parser.add_argument("--output-predictions", type=Path, required=True)
    parser.add_argument("--output-report", type=Path, required=True)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--max-samples", type=int, default=0,
                        help="0 evaluates the complete held-out test set")
    args = parser.parse_args()

    import torch
    import gigaam
    from stage_c import metrics

    if args.device.startswith("cuda") and not torch.cuda.is_available():
        raise SystemExit("CUDA requested but torch.cuda.is_available() is false.")
    if not args.base_checkpoint.is_file():
        raise SystemExit(f"Checkpoint not found: {args.base_checkpoint}")

    rows = [
        json.loads(line)
        for line in args.test.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if args.max_samples:
        rows = rows[:args.max_samples]
    if not rows:
        raise SystemExit("Held-out test manifest is empty.")

    ids = [str(row["id"]) for row in rows]
    if len(ids) != len(set(ids)):
        raise SystemExit("Duplicate IDs in held-out test manifest.")

    resolved = []
    for row in rows:
        audio_path = (args.audio_root / Path(row["path"]).name).resolve()
        if not audio_path.is_file():
            raise SystemExit(f"Missing held-out audio file: {audio_path}")
        resolved.append((row, audio_path))

    torch.set_num_threads(max(1, min(4, torch.get_num_threads())))
    print("Loading original GigaAM-He checkpoint (no adaptation)…", flush=True)
    model = gigaam.load_model(
        str(args.base_checkpoint.resolve()),
        device=args.device,
        fp16_encoder=False,
    )

    predictions = []
    inference_seconds = []
    for index, (row, audio_path) in enumerate(resolved, 1):
        started = time.perf_counter()
        with torch.inference_mode():
            result = model.transcribe(str(audio_path))
        hypothesis = transcription_text(result)
        elapsed = time.perf_counter() - started
        inference_seconds.append(elapsed)
        predictions.append({
            "id": str(row["id"]),
            "reference": row["transcript"],
            "prediction": hypothesis,
            "domain": row.get("domain", "unknown"),
            "recording_hash": row.get("recording_hash", ""),
            "audio_file": audio_path.name,
            "duration_seconds": float(row.get("duration", 0.0)),
            "inference_seconds": round(elapsed, 4),
        })
        if index % 10 == 0 or index == len(rows):
            print(f"completed {index}/{len(rows)} held-out clips", flush=True)

    refs = [row["reference"] for row in predictions]
    hyps = [row["prediction"] for row in predictions]
    overall = metrics(refs, hyps)
    by_domain = {}
    for domain in sorted({row["domain"] for row in predictions}):
        subset = [row for row in predictions if row["domain"] == domain]
        by_domain[domain] = metrics(
            [row["reference"] for row in subset],
            [row["prediction"] for row in subset],
        )

    by_recording = {}
    for recording in sorted({row["recording_hash"] for row in predictions}):
        subset = [row for row in predictions if row["recording_hash"] == recording]
        by_recording[recording] = {
            "clips": len(subset),
            "metrics": metrics(
                [row["reference"] for row in subset],
                [row["prediction"] for row in subset],
            ),
        }

    args.output_predictions.parent.mkdir(parents=True, exist_ok=True)
    with args.output_predictions.open("w", encoding="utf-8") as handle:
        for row in predictions:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    report = {
        "status": "base_acoustic_evaluation_complete",
        "model": "asfberlin/fast-hebrew-asr",
        "model_revision": "f374969f14a6c7b9d5a829f8bfb80de041931f8b",
        "gigaam_source_revision": "7447938d791c4f3e643386ee22c33777004293a5",
        "device": args.device,
        "test_samples": len(predictions),
        "test_recording_groups": len(by_recording),
        "test_audio_hours": round(sum(row["duration_seconds"] for row in predictions) / 3600, 4),
        "metrics_base_raw": overall,
        "metrics_by_domain": by_domain,
        "mean_inference_seconds_per_clip": round(sum(inference_seconds) / len(inference_seconds), 4),
        "recording_metrics": by_recording,
        "note": (
            "Unadapted acoustic model only. No Gimmel, TorahLex, TalmudFix, "
            "or other post-processing. Test references are used only for scoring. "
            "No model weights were changed."
        ),
    }
    args.output_report.parent.mkdir(parents=True, exist_ok=True)
    args.output_report.write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
