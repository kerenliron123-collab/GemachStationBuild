#!/usr/bin/env python3
"""Diagnose exact-source preservation errors in paired Torah memory experiments.

This tool performs mechanical comparisons only. It does not decide semantic,
halakhic, or editorial correctness and never approves model-generated text.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import unicodedata
from pathlib import Path
from typing import Any


TOKEN_RE = re.compile(r"[\u0590-\u05ff]+|[A-Za-z0-9]+")


def first_candidate(arm: dict[str, Any]) -> str:
    rows = arm.get("model_generated_candidates")
    if not isinstance(rows, list):
        rows = arm.get("candidates", [])
    if not isinstance(rows, list):
        return ""
    for item in rows:
        value = item.get("text", "") if isinstance(item, dict) else item
        text = str(value).strip()
        sentinel = " ".join(text.casefold().replace("_", " ").split())
        if text and sentinel not in {"cannot rewrite", "none", "null"}:
            return text
    return ""


def remove_marks(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    unmarked = "".join(
        char for char in decomposed
        if not unicodedata.category(char).startswith("M")
    )
    return unicodedata.normalize("NFC", unmarked)


def normalize_formatting(text: str) -> str:
    """Remove punctuation and whitespace, but preserve niqqud and taamim."""
    normalized = unicodedata.normalize("NFC", text)
    return "".join(
        char for char in normalized
        if not char.isspace()
        and not unicodedata.category(char).startswith("P")
    )


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(remove_marks(text))


def _best_window_similarity(source_tokens: list[str], output_tokens: list[str]) -> float:
    if not source_tokens or not output_tokens or len(output_tokens) > len(source_tokens):
        return 0.0
    best = 0.0
    width = len(output_tokens)
    for start in range(len(source_tokens) - width + 1):
        ratio = difflib.SequenceMatcher(
            a=source_tokens[start:start + width],
            b=output_tokens,
            autojunk=False,
        ).ratio()
        best = max(best, ratio)
    return best


def _prefix_similarity(source_tokens: list[str], output_tokens: list[str]) -> float:
    if not source_tokens or not output_tokens:
        return 0.0
    width = min(len(source_tokens), len(output_tokens))
    return difflib.SequenceMatcher(
        a=source_tokens[:width],
        b=output_tokens[:width],
        autojunk=False,
    ).ratio()


def word_changes(source: str, output: str) -> list[dict[str, Any]]:
    source_tokens = tokenize(source)
    output_tokens = tokenize(output)
    matcher = difflib.SequenceMatcher(
        a=source_tokens, b=output_tokens, autojunk=False
    )
    changes: list[dict[str, Any]] = []
    for operation, a1, a2, b1, b2 in matcher.get_opcodes():
        if operation != "equal":
            changes.append({
                "operation": operation,
                "source_tokens": source_tokens[a1:a2],
                "output_tokens": output_tokens[b1:b2],
            })
    return changes


def compare_text(source: str, output: str) -> dict[str, Any]:
    source = str(source).strip()
    output = str(output).strip()
    source_tokens = tokenize(source)
    output_tokens = tokenize(output)
    exact = unicodedata.normalize("NFC", source) == unicodedata.normalize("NFC", output)
    format_only = (
        not exact
        and normalize_formatting(source) == normalize_formatting(output)
    )
    marks_only = (
        not exact
        and remove_marks(source) == remove_marks(output)
    )

    prefix_similarity = _prefix_similarity(source_tokens, output_tokens)
    window_similarity = _best_window_similarity(source_tokens, output_tokens)
    length_ratio = (
        len(output_tokens) / len(source_tokens) if source_tokens else 0.0
    )
    excerpt = (
        not exact
        and not format_only
        and length_ratio < 0.80
        and max(prefix_similarity, window_similarity) >= 0.66
    )

    if exact:
        category = "exact_copy"
    elif format_only:
        category = "spacing_or_punctuation_only"
    elif marks_only:
        category = "marks_only"
    elif excerpt:
        category = "excerpt_or_truncation"
    else:
        category = "lexical_or_spelling_changes"

    source_has_marks = any(
        unicodedata.category(char).startswith("M") for char in source
    )
    output_has_marks = any(
        unicodedata.category(char).startswith("M") for char in output
    )
    return {
        "exact_match": exact,
        "category": category,
        "source_token_count": len(source_tokens),
        "output_token_count": len(output_tokens),
        "output_to_source_token_ratio": round(length_ratio, 4),
        "source_has_niqqud_or_taamim": source_has_marks,
        "output_has_niqqud_or_taamim": output_has_marks,
        "source_marks_missing_from_output": source_has_marks and not output_has_marks,
        "same_after_removing_marks": remove_marks(source) == remove_marks(output),
        "same_after_removing_spacing_and_punctuation": (
            normalize_formatting(source) == normalize_formatting(output)
        ),
        "prefix_similarity": round(prefix_similarity, 4),
        "best_excerpt_similarity": round(window_similarity, 4),
        "word_changes": word_changes(source, output),
    }


def build_diagnostic_report(bundle: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(bundle, dict):
        raise ValueError("Experiment bundle must be a JSON object.")
    if bundle.get("status") not in {
        "multi_source_memory_comparison_completed",
        "multi_source_memory_comparison_partial",
    }:
        raise ValueError("Input is not a multi-source memory comparison bundle.")
    reports = bundle.get("reports")
    if not isinstance(reports, list):
        raise ValueError("Experiment bundle is missing its reports list.")

    rows: list[dict[str, Any]] = []
    for report in reports:
        if not isinstance(report, dict):
            raise ValueError("Each source report must be an object.")
        source = report.get("source", {})
        baseline = report.get("baseline", {})
        memory = report.get("memory", {})
        text = str(source.get("text", "")).strip()
        if not text:
            raise ValueError("A source report is missing source text.")
        for arm_name, arm in (("baseline", baseline), ("memory", memory)):
            if not isinstance(arm, dict):
                raise ValueError(f"{arm_name} arm is missing or invalid.")
        if baseline.get("source_fingerprint") != memory.get("source_fingerprint"):
            raise ValueError("Paired arms do not share the same source fingerprint.")

        baseline_text = first_candidate(baseline)
        memory_text = first_candidate(memory)
        rows.append({
            "approval_id": report.get("approval_id"),
            "work": source.get("work"),
            "reference": source.get("reference"),
            "source_text": text,
            "baseline": {
                "candidate_text": baseline_text,
                **compare_text(text, baseline_text),
            },
            "memory": {
                "candidate_text": memory_text,
                **compare_text(text, memory_text),
            },
        })

    strict_rows = rows
    baseline_exact = sum(row["baseline"]["exact_match"] for row in strict_rows)
    memory_exact = sum(row["memory"]["exact_match"] for row in strict_rows)
    paired = {
        "both_exact": sum(
            row["baseline"]["exact_match"] and row["memory"]["exact_match"]
            for row in strict_rows
        ),
        "memory_only_exact": sum(
            not row["baseline"]["exact_match"] and row["memory"]["exact_match"]
            for row in strict_rows
        ),
        "baseline_only_exact": sum(
            row["baseline"]["exact_match"] and not row["memory"]["exact_match"]
            for row in strict_rows
        ),
    }
    paired["neither_exact"] = (
        len(strict_rows) - paired["both_exact"]
        - paired["memory_only_exact"] - paired["baseline_only_exact"]
    )
    return {
        "status": "source_fidelity_diagnostics_completed",
        "study_id": bundle.get("study_id"),
        "generator_model": bundle.get("generator_model"),
        "prompt_version": bundle.get("prompt_version"),
        "source_count": len(rows),
        "baseline_exact_count": baseline_exact,
        "memory_exact_count": memory_exact,
        "baseline_exact_rate": (
            round(baseline_exact / len(rows), 4) if rows else None
        ),
        "memory_exact_rate": (
            round(memory_exact / len(rows), 4) if rows else None
        ),
        "paired_outcomes": paired,
        "interpretation": (
            "Mechanical source-string comparison only. Categories are diagnostics, "
            "not semantic, halakhic, or editorial judgments."
        ),
        "rows": rows,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        bundle = json.loads(args.input.read_text(encoding="utf-8"))
        report = build_diagnostic_report(bundle)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(json.dumps({
            "status": report["status"],
            "source_count": report["source_count"],
            "baseline_exact_count": report["baseline_exact_count"],
            "memory_exact_count": report["memory_exact_count"],
            "output": str(args.output),
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
        }, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
