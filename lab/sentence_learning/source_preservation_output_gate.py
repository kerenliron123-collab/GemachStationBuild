#!/usr/bin/env python3
"""Fail-closed gate for exact preservation of canonical Hebrew source text.

A pass means only that the candidate is an exact Unicode string copy. It is
never an approval of generated content and always leaves human review required.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import unicodedata
from typing import Any


WORD_RE = re.compile(r"[\u05D0-\u05EA]+|[A-Za-z0-9]+")
EDITORIAL_MARKER_RE = re.compile(r"\[[^\]\r\n]*\]")


def _hebrew_marks_signature(value: str) -> list[tuple[str, str]]:
    result: list[list[str]] = []
    current_index: int | None = None
    for char in value:
        codepoint = ord(char)
        if 0x05D0 <= codepoint <= 0x05EA:
            result.append([char, ""])
            current_index = len(result) - 1
        elif 0x0591 <= codepoint <= 0x05C7 and unicodedata.category(char).startswith("M"):
            if current_index is not None:
                result[current_index][1] += char
        elif not unicodedata.category(char).startswith("M"):
            current_index = None
    return [(letter, marks) for letter, marks in result if marks]


def _without_marks(value: str) -> str:
    decomposed = unicodedata.normalize("NFD", value)
    unmarked = "".join(
        char for char in decomposed
        if not unicodedata.category(char).startswith("M")
    )
    return unicodedata.normalize("NFC", unmarked)


def _without_spacing_and_punctuation(value: str) -> str:
    return "".join(
        char for char in value
        if not char.isspace()
        and not unicodedata.category(char).startswith("P")
    )


def _char_record(value: str, index: int) -> dict[str, Any]:
    if index >= len(value):
        return {"index": index, "character": None, "codepoint": None}
    char = value[index]
    return {
        "index": index,
        "character": repr(char),
        "codepoint": f"U+{ord(char):04X}",
    }


def _is_truncation(source: str, candidate: str) -> bool:
    if not candidate or len(candidate) >= len(source):
        return False
    if source.startswith(candidate) or source.endswith(candidate):
        return True
    source_words = WORD_RE.findall(source)
    candidate_words = WORD_RE.findall(candidate)
    if not candidate_words or len(candidate_words) >= len(source_words):
        return False
    width = len(candidate_words)
    return (
        source_words[:width] == candidate_words
        or source_words[-width:] == candidate_words
    )


def evaluate_source_preservation(
    source_text: str,
    candidate_text: str,
) -> dict[str, Any]:
    """Allow only an exact Unicode copy; block every changed candidate.

    No stripping, whitespace normalization, punctuation normalization, or
    Unicode normalization is performed before the equality decision.
    """
    if not isinstance(source_text, str) or not source_text.strip():
        raise ValueError("A non-empty source_text string is required.")
    if not isinstance(candidate_text, str):
        raise ValueError("candidate_text must be a string.")

    exact = source_text == candidate_text
    reasons: list[str] = []
    if not exact:
        if not candidate_text.strip():
            reasons.append("empty_candidate")
        if EDITORIAL_MARKER_RE.findall(source_text) != EDITORIAL_MARKER_RE.findall(candidate_text):
            reasons.append("editorial_markers_changed")
        if _hebrew_marks_signature(source_text) != _hebrew_marks_signature(candidate_text):
            if _hebrew_marks_signature(source_text) or _hebrew_marks_signature(candidate_text):
                reasons.append("niqqud_or_taamim_changed")
        if WORD_RE.findall(source_text) != WORD_RE.findall(candidate_text):
            reasons.append("letters_or_terms_changed")
        if _is_truncation(source_text, candidate_text):
            reasons.append("truncation_or_excerpt")
        if (
            _without_spacing_and_punctuation(source_text)
            == _without_spacing_and_punctuation(candidate_text)
        ):
            reasons.append("spacing_or_punctuation_changed")
        if not reasons:
            reasons.append("character_sequence_changed")

    mismatch = None
    if not exact:
        for index, (source_char, candidate_char) in enumerate(zip(source_text, candidate_text)):
            if source_char != candidate_char:
                mismatch = index
                break
        if mismatch is None:
            mismatch = min(len(source_text), len(candidate_text))

    return {
        "gate": "exact_source_preservation",
        "decision": "pass_to_human_review" if exact else "blocked",
        "passed": exact,
        "auto_approved": False,
        "human_approval_required": True,
        "source_char_count": len(source_text),
        "candidate_char_count": len(candidate_text),
        "source_sha256": hashlib.sha256(source_text.encode("utf-8")).hexdigest(),
        "candidate_sha256": hashlib.sha256(candidate_text.encode("utf-8")).hexdigest(),
        "failure_reasons": reasons,
        "first_mismatch_index": mismatch,
        "source_mismatch_character": _char_record(source_text, mismatch) if mismatch is not None else None,
        "candidate_mismatch_character": _char_record(candidate_text, mismatch) if mismatch is not None else None,
        "interpretation": (
            "Exact string preservation only. A passing candidate still requires human review."
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="Exact source text.")
    parser.add_argument("--candidate", required=True, help="Generated candidate text.")
    args = parser.parse_args(argv)
    try:
        result = evaluate_source_preservation(args.source, args.candidate)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["passed"] else 2
    except Exception as exc:
        print(json.dumps({
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
        }, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
