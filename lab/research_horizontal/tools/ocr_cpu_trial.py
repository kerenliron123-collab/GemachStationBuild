#!/usr/bin/env python3
"""Reproducible CPU-only Tesseract comparison for historical Hebrew page images.

Runs several installed Tesseract language models against the same images, stores raw
outputs, and records source/model hashes, command lines, latency and optional CER/WER.
It never downloads models, starts cloud jobs, or changes input images.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from pathlib import Path
from typing import Any

HEBREW = re.compile(r"[\u05D0-\u05EA]")
HEBREW_RUN = re.compile(r"[\u05D0-\u05EA]+")
DIACRITICS = re.compile(r"[\u0591-\u05BD\u05BF-\u05C7]")
SPACE = re.compile(r"\s+")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def normalize_letters(text: str, keep_marks: bool = False) -> str:
    text = unicodedata.normalize("NFC", text)
    if not keep_marks:
        text = DIACRITICS.sub("", text)
    return "".join(HEBREW.findall(text))


def normalize_words(text: str) -> list[str]:
    """Return contiguous Hebrew letter runs after removing cantillation/niqqud.

    Splitting on Hebrew runs (rather than whitespace alone) treats maqaf,
    punctuation and other non-Hebrew symbols consistently as separators.
    """
    text = unicodedata.normalize("NFC", text)
    text = DIACRITICS.sub("", text)
    return HEBREW_RUN.findall(text)


def edit_distance(a: list | str, b: list | str) -> int:
    if len(a) < len(b):
        a, b = b, a
    if not b:
        return len(a)
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def metric(reference: str, hypothesis: str) -> dict[str, Any]:
    """Calculate letter CER and word WER after NFC + Hebrew-only normalization.

    Niqqud/taamim and all non-Hebrew characters are excluded. Final letters remain
    distinct Hebrew code points. WER tokens are contiguous runs of Hebrew letters,
    so punctuation and maqaf are treated as word separators.
    """
    ref_letters = normalize_letters(reference)
    hyp_letters = normalize_letters(hypothesis)
    ref_words = normalize_words(reference)
    hyp_words = normalize_words(hypothesis)
    return {
        "cer_letters": edit_distance(ref_letters, hyp_letters) / max(1, len(ref_letters)),
        "wer": edit_distance(ref_words, hyp_words) / max(1, len(ref_words)),
        "reference_letters": len(ref_letters),
        "hypothesis_letters": len(hyp_letters),
        "reference_words": len(ref_words),
        "hypothesis_words": len(hyp_words),
        "normalization": "NFC; remove Hebrew diacritics U+0591-U+05BD and U+05BF-U+05C7; preserve maqaf and punctuation separators; retain Hebrew letters U+05D0-U+05EA; WER over contiguous Hebrew-letter runs",
    }


def parse_models(values: list[str]) -> list[tuple[str, str]]:
    pairs = []
    for item in values:
        if "=" not in item:
            raise ValueError(f"Invalid model {item!r}; use LABEL=LANGUAGE")
        label, language = item.split("=", 1)
        label, language = label.strip(), language.strip()
        if not label or not language:
            raise ValueError(f"Invalid model {item!r}; label and language must be nonempty")
        pairs.append((label, language))
    if not pairs:
        raise ValueError("At least one --model LABEL=LANGUAGE is required")
    return pairs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--images", required=True, type=Path, help="Directory of source PNG/JPG/TIFF images")
    ap.add_argument("--output", required=True, type=Path, help="New/empty results directory")
    ap.add_argument("--model", action="append", default=[], help="Repeat LABEL=LANGUAGE; e.g. heb=heb")
    ap.add_argument("--tessdata-dir", type=Path, default=None, help="Optional Tesseract tessdata directory")
    ap.add_argument("--reference-dir", type=Path, default=None, help="Optional directory of matching <stem>.txt references")
    ap.add_argument("--psm", type=int, default=3)
    ap.add_argument("--oem", type=int, default=1)
    ap.add_argument("--timeout", type=int, default=90)
    args = ap.parse_args()

    executable = shutil.which("tesseract")
    if not executable:
        print("ERROR: tesseract executable not found", file=sys.stderr)
        return 2
    if not args.images.is_dir():
        print(f"ERROR: image directory does not exist: {args.images}", file=sys.stderr)
        return 2
    if args.output.exists() and any(args.output.iterdir()):
        print(f"ERROR: output directory is not empty: {args.output}", file=sys.stderr)
        return 2

    models = parse_models(args.model)
    images = sorted(p for p in args.images.rglob("*") if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp"})
    if not images:
        print("ERROR: no supported images found", file=sys.stderr)
        return 2

    args.output.mkdir(parents=True, exist_ok=True)
    version_result = subprocess.run([executable, "--version"], capture_output=True, text=True, check=False)
    version = (version_result.stdout or version_result.stderr).splitlines()[0] if (version_result.stdout or version_result.stderr) else "unknown"
    rows: list[dict[str, Any]] = []

    for label, language in models:
        model_out = args.output / label
        model_out.mkdir(parents=True, exist_ok=True)
        for image in images:
            ref_path = args.reference_dir / f"{image.stem}.txt" if args.reference_dir else None
            if args.reference_dir and (ref_path is None or not ref_path.is_file()):
                ref_path = None
            command = [executable, str(image), "stdout"]
            if args.tessdata_dir:
                command.extend(["--tessdata-dir", str(args.tessdata_dir)])
            command.extend(["-l", language, "--oem", str(args.oem), "--psm", str(args.psm)])
            started = time.perf_counter()
            try:
                result = subprocess.run(command, capture_output=True, text=False, timeout=args.timeout, check=False)
                elapsed = time.perf_counter() - started
                output_text = result.stdout.decode("utf-8", errors="replace")
                stderr = result.stderr.decode("utf-8", errors="replace")[-2000:]
                exit_code = result.returncode
                timed_out = False
            except subprocess.TimeoutExpired as exc:
                elapsed = time.perf_counter() - started
                output_text = (exc.stdout or b"").decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
                stderr = "TIMEOUT"
                exit_code = None
                timed_out = True

            output_path = model_out / f"{image.stem}.txt"
            output_path.write_text(output_text, encoding="utf-8", newline="\n")
            row: dict[str, Any] = {
                "model": label,
                "language": language,
                "image": str(image),
                "image_sha256": sha256_file(image),
                "output": str(output_path),
                "output_sha256": sha256_file(output_path),
                "exit_code": exit_code,
                "timed_out": timed_out,
                "elapsed_seconds": round(elapsed, 4),
                "output_characters": len(output_text),
                "stderr_tail": stderr,
                "reference": str(ref_path) if ref_path else None,
                "reference_sha256": sha256_file(ref_path) if ref_path else None,
            }
            if exit_code == 0 and ref_path:
                row.update(metric(ref_path.read_text(encoding="utf-8"), output_text))
            else:
                row.update({
                    "cer_letters": None, "wer": None,
                    "reference_letters": None, "hypothesis_letters": None,
                    "reference_words": None, "hypothesis_words": None,
                    "normalization": None,
                })
            rows.append(row)
            print(f"{label}\t{image.name}\texit={exit_code}\ttime={elapsed:.2f}s\tchars={len(output_text)}\tCER={row['cer_letters']}")

    manifest = {
        "schema": "hebrew_ocr_cpu_trial.v1",
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "tesseract": {"executable": executable, "version": version, "oem": args.oem, "psm": args.psm},
        "models": [{"label": label, "language": language} for label, language in models],
        "images": [{"path": str(p), "sha256": sha256_file(p), "bytes": p.stat().st_size} for p in images],
        "reference_dir": str(args.reference_dir) if args.reference_dir else None,
        "metric_profile": {
            "name": "hebrew_letters_no_marks_hebrew_runs.v1",
            "unicode_normalization": "NFC",
            "excluded_marks": "U+0591-U+05BD and U+05BF-U+05C7 (niqqud and taamim); U+05BE maqaf is preserved as a token separator",
            "included_characters": "Hebrew letters U+05D0-U+05EA; final forms remain distinct",
            "letter_metric": "Levenshtein distance over normalized Hebrew-letter sequence / reference Hebrew-letter count",
            "word_metric": "Levenshtein distance over contiguous Hebrew-letter runs after removing niqqud/taamim but preserving maqaf and non-Hebrew separators / reference token count",
            "reference_integrity": "SHA-256 of each exact reference file recorded per image/model result",
            "limitations": "Punctuation, layout order, omitted non-Hebrew marks and niqqud/taamim are not scored by this profile; report separately when relevant."
        },
        "results": rows,
        "interpretation": "CER/WER are present only when matching reference files were supplied. Without references this run is operational smoke testing, not an accuracy benchmark. A reference must be aligned to the exact image region and verified against the correct edition before interpreting the score.",
    }
    (args.output / "run.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    with (args.output / "summary.csv").open("w", encoding="utf-8-sig", newline="") as f:
        fields = ["model", "language", "image", "image_sha256", "output_sha256", "exit_code", "timed_out", "elapsed_seconds", "output_characters", "cer_letters", "wer", "reference", "reference_sha256", "reference_letters", "hypothesis_letters", "reference_words", "hypothesis_words", "normalization"]
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    return 0 if all(r["exit_code"] == 0 and not r["timed_out"] for r in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())