#!/usr/bin/env python3
"""Score reference-free predictions against separately held, human-reviewed references.

This tool is intentionally post-inference only: it requires the inference report's
prediction hash to match the exact JSONL file before reading the separate reference file.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from stage_c import metrics

FORBIDDEN_PREDICTION_FIELDS = {
    "reference", "reference_sha256", "transcript", "transcription",
    "human_review", "gold_reference",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def read_jsonl(path: Path, kind: str) -> list[dict[str, Any]]:
    rows = []
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{kind}_invalid_json_line:{line_number}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{kind}_line_must_be_object:{line_number}")
        rows.append(row)
    if not rows:
        raise ValueError(f"{kind}_empty")
    return rows


def unique_by_id(rows: list[dict[str, Any]], kind: str) -> dict[str, dict[str, Any]]:
    output: dict[str, dict[str, Any]] = {}
    for row in rows:
        identifier = row.get("id")
        if not isinstance(identifier, str) or not identifier.strip():
            raise ValueError(f"{kind}_missing_id")
        identifier = identifier.strip()
        if identifier in output:
            raise ValueError(f"{kind}_duplicate_id:{identifier}")
        output[identifier] = row
    return output


def validate_predictions(
    audio_manifest: Path,
    predictions_path: Path,
    inference_report_path: Path,
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]], dict[str, dict[str, str]], dict[str, dict[str, float]]]:
    audio_rows = read_jsonl(audio_manifest, "audio_manifest")
    audio = unique_by_id(audio_rows, "audio_manifest")
    report = json.loads(inference_report_path.read_text(encoding="utf-8"))

    if report.get("status") != "reference_free_predictions_written":
        raise ValueError("inference_report_status_not_reference_free")
    if report.get("reference_used") is not False or report.get("predictions_include_reference") is not False:
        raise ValueError("inference_report_does_not_certify_reference_free_inference")
    if report.get("audio_manifest_sha256") != sha256_file(audio_manifest):
        raise ValueError("audio_manifest_sha256_differs_from_inference_report")
    if report.get("prediction_file_sha256") != sha256_file(predictions_path):
        raise ValueError("prediction_file_sha256_differs_from_inference_report")

    prediction_rows = read_jsonl(predictions_path, "predictions")
    predictions = unique_by_id(prediction_rows, "predictions")
    if set(predictions) != set(audio):
        raise ValueError("prediction_ids_must_exactly_match_audio_manifest_ids")

    prediction_texts: dict[str, dict[str, str]] = {}
    prediction_times: dict[str, dict[str, float]] = {}
    expected_systems: set[str] | None = None
    for identifier, row in predictions.items():
        leaked = sorted(FORBIDDEN_PREDICTION_FIELDS.intersection(row))
        if leaked:
            raise ValueError(f"prediction_contains_reference_fields:{identifier}:{','.join(leaked)}")
        meta = audio[identifier]
        if row.get("audio_sha256") != meta.get("audio_sha256"):
            raise ValueError(f"prediction_audio_sha256_mismatch:{identifier}")
        for field in ("domain", "recording_hash"):
            if row.get(field) != meta.get(field):
                raise ValueError(f"prediction_{field}_mismatch:{identifier}")
        texts = row.get("predictions")
        times = row.get("inference_seconds")
        if not isinstance(texts, dict) or not texts:
            raise ValueError(f"prediction_systems_missing:{identifier}")
        if not isinstance(times, dict) or set(times) != set(texts):
            raise ValueError(f"prediction_latency_systems_mismatch:{identifier}")
        systems = set(texts)
        if expected_systems is None:
            expected_systems = systems
        elif systems != expected_systems:
            raise ValueError("all_test_rows_must_contain_the_same_systems")
        clean_texts = {}
        clean_times = {}
        for system, value in texts.items():
            if not isinstance(system, str) or not system.strip() or not isinstance(value, str):
                raise ValueError(f"invalid_prediction_text:{identifier}")
            if not isinstance(times[system], (int, float)) or isinstance(times[system], bool):
                raise ValueError(f"invalid_prediction_latency:{identifier}:{system}")
            latency = float(times[system])
            if not math.isfinite(latency) or latency < 0:
                raise ValueError(f"invalid_prediction_latency:{identifier}:{system}")
            clean_texts[system] = value
            clean_times[system] = latency
        prediction_texts[identifier] = clean_texts
        prediction_times[identifier] = clean_times

    return audio, predictions, prediction_texts, prediction_times


def validate_references(references_path: Path, expected_ids: set[str]) -> dict[str, dict[str, Any]]:
    rows = read_jsonl(references_path, "references")
    references = unique_by_id(rows, "references")
    if set(references) != expected_ids:
        raise ValueError("reference_ids_must_exactly_match_audio_manifest_ids")
    for identifier, row in references.items():
        reference = row.get("reference")
        if not isinstance(reference, str) or not reference.strip():
            raise ValueError(f"empty_reference:{identifier}")
        declared = row.get("reference_sha256")
        if declared != sha256_text(reference):
            raise ValueError(f"reference_sha256_mismatch:{identifier}")
        review = row.get("human_review")
        if not isinstance(review, dict) or not review.get("reviewer_id") or not review.get("reviewed_at"):
            raise ValueError(f"human_review_audit_missing:{identifier}")
    return references


def score_human_reviewed_predictions(
    audio_manifest: Path,
    references_path: Path,
    predictions_path: Path,
    inference_report_path: Path,
    output_path: Path,
) -> dict[str, Any]:
    audio, _, texts, times = validate_predictions(audio_manifest, predictions_path, inference_report_path)
    references = validate_references(references_path, set(audio))
    ordered_ids = sorted(audio)
    systems = sorted(next(iter(texts.values())))
    refs = [references[identifier]["reference"] for identifier in ordered_ids]

    global_metrics = {}
    for system in systems:
        value = metrics(refs, [texts[identifier][system] for identifier in ordered_ids])
        global_metrics[system] = value

    if "base_raw" in global_metrics:
        base = global_metrics["base_raw"]
        for system, value in global_metrics.items():
            if system != "base_raw":
                value["delta_wer_vs_base_raw"] = value["wer"] - base["wer"]
                value["delta_cer_vs_base_raw"] = value["cer_no_spaces"] - base["cer_no_spaces"]

    by_domain: dict[str, Any] = {}
    domain_ids: dict[str, list[str]] = defaultdict(list)
    recording_ids: dict[str, list[str]] = defaultdict(list)
    for identifier in ordered_ids:
        domain_ids[str(audio[identifier]["domain"])].append(identifier)
        recording_ids[str(audio[identifier]["recording_hash"])].append(identifier)

    for domain, identifiers in sorted(domain_ids.items()):
        by_domain[domain] = {
            system: metrics(
                [references[identifier]["reference"] for identifier in identifiers],
                [texts[identifier][system] for identifier in identifiers],
            )
            for system in systems
        }
        if "base_raw" in by_domain[domain]:
            base = by_domain[domain]["base_raw"]
            for system, value in by_domain[domain].items():
                if system != "base_raw":
                    value["delta_wer_vs_base_raw"] = value["wer"] - base["wer"]
                    value["delta_cer_vs_base_raw"] = value["cer_no_spaces"] - base["cer_no_spaces"]

    by_recording: dict[str, Any] = {}
    for recording_hash, identifiers in sorted(recording_ids.items()):
        by_recording[recording_hash] = {
            "samples": len(identifiers),
            "systems": {
                system: metrics(
                    [references[identifier]["reference"] for identifier in identifiers],
                    [texts[identifier][system] for identifier in identifiers],
                )
                for system in systems
            },
        }

    latency = {}
    for system in systems:
        values = sorted(times[identifier][system] for identifier in ordered_ids)
        latency[system] = {
            "samples": len(values),
            "mean_seconds": sum(values) / len(values),
            "p50_seconds": values[max(0, math.ceil(0.50 * len(values)) - 1)],
            "p95_seconds": values[max(0, math.ceil(0.95 * len(values)) - 1)],
            "max_seconds": values[-1],
        }

    report = {
        "status": "human_reviewed_test_scored_after_reference_free_inference",
        "test_samples": len(ordered_ids),
        "test_recording_groups": len(recording_ids),
        "test_domains": dict(Counter(str(audio[identifier]["domain"]) for identifier in ordered_ids)),
        "systems": global_metrics,
        "by_domain": by_domain,
        "by_recording": by_recording,
        "latency_seconds": latency,
        "audio_manifest_sha256": sha256_file(audio_manifest),
        "reference_manifest_sha256": sha256_file(references_path),
        "prediction_file_sha256": sha256_file(predictions_path),
        "inference_report_sha256": sha256_file(inference_report_path),
        "note": "References were joined only after the reference-free prediction file hash matched the inference report. All systems were scored on exactly the same audio IDs.",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audio-manifest", type=Path, required=True)
    parser.add_argument("--references", type=Path, required=True, help="Separate scoring-only file from the human-review gate.")
    parser.add_argument("--predictions", type=Path, required=True)
    parser.add_argument("--inference-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = score_human_reviewed_predictions(
        args.audio_manifest, args.references, args.predictions, args.inference_report, args.output
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
