#!/usr/bin/env python3
"""Select a Gimmel score-sum margin using validation metrics only."""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def select_margin(report: dict) -> dict:
    if report.get("status") != "gimmel_postprocessing_evaluation_complete":
        raise ValueError("Validation report is not a completed Gimmel evaluation.")
    base = report["base_raw"]
    variants = report["gimmel_sum_by_score_margin"]
    if not variants:
        raise ValueError("Validation report contains no Gimmel margin results.")
    rows = []
    for key, value in variants.items():
        margin = float(key)
        rows.append((float(value["wer"]), -margin,
                     int(value.get("changed_word_occurrences", 0)), margin, value))
    # Minimise validation WER. For ties prefer the larger margin (fewer edits).
    rows.sort(key=lambda item: (item[0], item[1], item[2]))
    best = rows[0]
    return {
        "selected_margin": best[3],
        "validation_base_wer": float(base["wer"]),
        "validation_selected_wer": best[0],
        "validation_delta_wer": round(best[0] - float(base["wer"]), 6),
        "validation_base_cer": float(base["cer_no_spaces"]),
        "validation_selected_cer": float(best[4]["cer_no_spaces"]),
        "validation_delta_cer": round(float(best[4]["cer_no_spaces"]) - float(base["cer_no_spaces"]), 6),
        "changed_word_occurrences": best[2],
        "validation_samples": int(report["test_samples"]),
        "validation_recording_groups": int(report["test_recording_groups"]),
        "selection_source": "validation split only; no test references used",
        "deployment_approved": False,
        "note": "This margin is locked for one test evaluation only; it is not a production setting.",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    selected = select_margin(json.loads(args.report.read_text(encoding="utf-8")))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(selected, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(selected, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
