#!/usr/bin/env python3
"""Select a Gimmel score-sum margin using validation metrics only.

Fail closed: Gimmel is disabled unless a margin is non-regressing on BOTH
validation WER and CER compared with the unchanged CTC input.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


_EPSILON = 1e-12


def _metric(value: object, name: str) -> float:
    try:
        result = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Validation report contains an invalid {name}.") from exc
    if not math.isfinite(result) or result < 0:
        raise ValueError(f"Validation report contains an invalid {name}.")
    return result


def select_margin(report: dict) -> dict:
    if report.get("status") != "gimmel_postprocessing_evaluation_complete":
        raise ValueError("Validation report is not a completed Gimmel evaluation.")

    base = report.get("base_raw") or {}
    base_wer = _metric(base.get("wer"), "base WER")
    base_cer = _metric(base.get("cer_no_spaces"), "base CER")
    variants = report.get("gimmel_sum_by_score_margin") or {}
    if not variants:
        raise ValueError("Validation report contains no Gimmel margin results.")

    eligible = []
    rejected = []
    for key, value in variants.items():
        margin = _metric(key, "Gimmel margin")
        wer = _metric(value.get("wer"), f"WER for margin {key}")
        cer = _metric(value.get("cer_no_spaces"), f"CER for margin {key}")
        changed = int(value.get("changed_word_occurrences", 0))
        if changed < 0:
            raise ValueError(f"Validation report contains a negative edit count for margin {key}.")

        reasons = []
        if wer > base_wer + _EPSILON:
            reasons.append("WER_regression")
        if cer > base_cer + _EPSILON:
            reasons.append("CER_regression")
        row = {
            "margin": margin,
            "wer": wer,
            "cer_no_spaces": cer,
            "delta_wer": round(wer - base_wer, 6),
            "delta_cer": round(cer - base_cer, 6),
            "changed_word_occurrences": changed,
        }
        if reasons:
            row["rejection_reasons"] = reasons
            rejected.append(row)
        else:
            eligible.append(row)

    # Among variants that regress neither metric, minimise WER, then CER,
    # then the number of edits; prefer the larger margin only as a final tie-break.
    eligible.sort(key=lambda row: (
        row["wer"], row["cer_no_spaces"],
        row["changed_word_occurrences"], -row["margin"]
    ))

    if eligible:
        best = eligible[0]
        selected_margin = best["margin"]
        selected_wer = best["wer"]
        selected_cer = best["cer_no_spaces"]
        selected_edits = best["changed_word_occurrences"]
        enabled = True
        note = (
            "Selected on validation only. Both WER and CER are no worse than "
            "the unchanged CTC output. This is a research gate, not production approval."
        )
    else:
        selected_margin = None
        selected_wer = base_wer
        selected_cer = base_cer
        selected_edits = 0
        enabled = False
        note = (
            "No tested Gimmel margin is non-regressing on both validation WER and CER. "
            "Gimmel must be bypassed; preserve the original CTC output unchanged."
        )

    return {
        "selected_margin": selected_margin,
        "gimmel_enabled": enabled,
        "validation_base_wer": base_wer,
        "validation_selected_wer": selected_wer,
        "validation_delta_wer": round(selected_wer - base_wer, 6),
        "validation_base_cer": base_cer,
        "validation_selected_cer": selected_cer,
        "validation_delta_cer": round(selected_cer - base_cer, 6),
        "changed_word_occurrences": selected_edits,
        "validation_samples": int(report.get("test_samples", 0)),
        "validation_recording_groups": int(report.get("test_recording_groups", 0)),
        "selection_source": "validation split only; no test references used",
        "selection_policy": "A margin is eligible only when both WER and CER are no worse than base_raw.",
        "eligible_variants": eligible,
        "rejected_variants": rejected,
        "deployment_approved": False,
        "note": note,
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
