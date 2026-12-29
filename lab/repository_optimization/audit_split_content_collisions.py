#!/usr/bin/env python3
"""Audit exact and normalized text overlap across Torah corpus splits.

Blind-test handling is intentionally limited to question prompts of type
reference_lookup_exact_excerpt. The tool never opens an answer key.
"""
from __future__ import annotations

import argparse
import contextlib
import gzip
import hashlib
import html
import io
import json
import unicodedata
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable, Iterator, TextIO

PROMPT_TYPE = "reference_lookup_exact_excerpt"
IGNORED_PROMPT_TYPES = {"verbatim_retrieval_exact_reference"}
SHORT_COLLISION_LENGTH = 30


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normalize_text(value: str) -> str:
    """NFKC, remove Unicode marks, and convert punctuation/symbols to spaces."""
    value = html.unescape(unicodedata.normalize("NFKC", value)).lower()
    chars: list[str] = []
    for char in value:
        category = unicodedata.category(char)
        if category.startswith("M"):
            continue
        if category.startswith("P") or category.startswith("S"):
            chars.append(" ")
        else:
            chars.append(char)
    return " ".join("".join(chars).split())


def _zip_member_candidates(zf: zipfile.ZipFile, kind: str) -> list[str]:
    names = [n for n in zf.namelist() if not n.endswith("/")]
    if kind == "blind":
        return [n for n in names if Path(n).name == "questions.jsonl"]
    if kind == "train":
        return [n for n in names if Path(n).name in {"train.jsonl", "train.jsonl.gz"}]
    if kind == "validation":
        return [n for n in names if Path(n).name in {"validation.jsonl", "validation.jsonl.gz"}]
    raise ValueError(f"unsupported split kind: {kind}")


def _pick_zip_member(zf: zipfile.ZipFile, kind: str) -> str:
    candidates = _zip_member_candidates(zf, kind)
    if len(candidates) != 1:
        raise ValueError(
            f"expected exactly one {kind} JSONL member in ZIP; found {candidates}. "
            "Blind archives must expose exactly one questions.jsonl member; answer keys are never opened."
        )
    return candidates[0]


@contextlib.contextmanager
def _open_zip_member(zf: zipfile.ZipFile, member: str) -> Iterator[TextIO]:
    with zf.open(member, "r") as raw:
        if member.lower().endswith(".gz"):
            with gzip.GzipFile(fileobj=raw, mode="rb") as decompressed:
                with io.TextIOWrapper(decompressed, encoding="utf-8") as text_stream:
                    yield text_stream
        else:
            with io.TextIOWrapper(raw, encoding="utf-8") as text_stream:
                yield text_stream


@contextlib.contextmanager
def open_jsonl(path: str | Path, kind: str) -> Iterator[TextIO]:
    """Open JSONL, JSONL.GZ, a split ZIP, or a GitHub-wrapped blind ZIP."""
    path = Path(path)
    suffix = path.name.lower()
    stem = path.stem.lower().replace("-", "_")
    if "answer_key" in stem or "answerkey" in stem or "answer_key" in suffix:
        raise ValueError("answer-key files are not accepted by this audit tool")

    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as zf:
            direct = _zip_member_candidates(zf, kind)
            if len(direct) == 1:
                with _open_zip_member(zf, direct[0]) as text_stream:
                    yield text_stream
                return

            if kind == "blind" and not direct:
                # GitHub Actions may wrap the blind questions ZIP in an outer ZIP
                # named after the artifact. Open only questions.jsonl inside it.
                names = [n for n in zf.namelist() if not n.endswith("/")]
                nested_candidates = [
                    n for n in names
                    if n.lower().endswith(".zip")
                    and "answer" not in Path(n).name.lower()
                ]
                if len(nested_candidates) == 1:
                    with zf.open(nested_candidates[0], "r") as nested_raw:
                        nested_bytes = nested_raw.read()
                    with zipfile.ZipFile(io.BytesIO(nested_bytes)) as nested_zip:
                        member = _pick_zip_member(nested_zip, "blind")
                        with _open_zip_member(nested_zip, member) as text_stream:
                            yield text_stream
                    return

            raise ValueError(
                f"expected exactly one {kind} JSONL member in ZIP; "
                f"found {direct}. Nested blind archive candidates: "
                f"{nested_candidates if kind == 'blind' and not direct else []}. "
                "Blind archives must contain questions.jsonl; answer-key files are never opened."
            )
        return

    if suffix.endswith(".gz"):
        with gzip.open(path, "rt", encoding="utf-8") as stream:
            yield stream
    else:
        with path.open("r", encoding="utf-8") as stream:
            yield stream


def iter_jsonl(path: str | Path, kind: str) -> Iterator[dict[str, Any]]:
    with open_jsonl(path, kind) as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}: invalid JSON on line {line_number}: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path}: line {line_number} is not a JSON object")
            yield row


def _source_entry(row: dict[str, Any], split: str, index: int) -> dict[str, Any] | None:
    text = row.get("text")
    if not isinstance(text, str) or not text.strip():
        return None
    normalized = normalize_text(text)
    if not normalized:
        return None
    return {
        "split": split,
        "record_id": row.get("record_id") or row.get("segment_id") or f"{split}:{index}",
        "reference": row.get("reference") or row.get("canonical_ref_candidate"),
        "work": row.get("work"),
        "domain": row.get("domain"),
        "version_title": row.get("version_title"),
        "reference_status": row.get("reference_status"),
        "canonical_ref_verified": row.get("canonical_ref_verified"),
        "raw_sha256": sha256_text(text),
        "source_text_sha256": row.get("source_text_sha256"),
        "normalized_sha256": sha256_text(normalized),
        "normalized_length": len(normalized),
    }


def _blind_entry(row: dict[str, Any], index: int) -> dict[str, Any] | None:
    question = row.get("question")
    if not isinstance(question, str) or "\n" not in question:
        return None
    _instruction, _sep, excerpt = question.partition("\n")
    excerpt = excerpt.strip()
    normalized = normalize_text(excerpt)
    if not normalized:
        return None
    return {
        "split": "blind",
        "question_id": row.get("question_id") or f"blind:{index}",
        "question_type": PROMPT_TYPE,
        "domain": row.get("domain"),
        "raw_sha256": sha256_text(excerpt),
        "normalized_sha256": sha256_text(normalized),
        "normalized_length": len(normalized),
    }


def load_split(path: str | Path, kind: str) -> tuple[list[dict[str, Any]], dict[str, int]]:
    entries: list[dict[str, Any]] = []
    diagnostics: Counter[str] = Counter()
    for index, row in enumerate(iter_jsonl(path, kind), start=1):
        if kind == "blind":
            question_type = row.get("question_type")
            if question_type in IGNORED_PROMPT_TYPES:
                diagnostics["ignored_prompt_types"] += 1
                continue
            if question_type != PROMPT_TYPE:
                diagnostics["other_prompt_types"] += 1
                continue
            diagnostics["reference_lookup_questions"] += 1
            entry = _blind_entry(row, index)
            if entry is None:
                diagnostics["malformed_reference_lookup_questions"] += 1
                diagnostics["skipped_empty_or_unusable"] += 1
            else:
                entries.append(entry)
        else:
            diagnostics["input_records"] += 1
            entry = _source_entry(row, kind, index)
            if entry is None:
                diagnostics["skipped_empty_or_unusable"] += 1
            else:
                entries.append(entry)
    return entries, dict(diagnostics)


def group_by(entries: Iterable[dict[str, Any]], key_name: str) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for entry in entries:
        grouped[entry[key_name]].append(entry)
    return grouped


def intra_split_summary(entries: list[dict[str, Any]]) -> dict[str, int]:
    groups = group_by(entries, "normalized_sha256")
    duplicated = [items for items in groups.values() if len(items) > 1]
    return {
        "unique_normalized_keys": len(groups),
        "duplicate_key_groups": len(duplicated),
        "extra_records_in_duplicate_groups": sum(len(items) - 1 for items in duplicated),
    }


def cross_collisions(
    left: list[dict[str, Any]], right: list[dict[str, Any]],
    left_name: str, right_name: str, key_name: str,
) -> list[dict[str, Any]]:
    left_groups = group_by(left, key_name)
    right_groups = group_by(right, key_name)
    result: list[dict[str, Any]] = []
    for key in sorted(left_groups.keys() & right_groups.keys()):
        for first in left_groups[key]:
            for second in right_groups[key]:
                result.append({
                    "left_split": left_name,
                    "right_split": right_name,
                    "left_id": first.get("record_id") or first.get("question_id"),
                    "right_id": second.get("record_id") or second.get("question_id"),
                    "left_reference": first.get("reference"),
                    "right_reference": second.get("reference"),
                    "left_reference_status": first.get("reference_status"),
                    "right_reference_status": second.get("reference_status"),
                    "left_canonical_ref_verified": first.get("canonical_ref_verified"),
                    "right_canonical_ref_verified": second.get("canonical_ref_verified"),
                    "left_work": first.get("work"),
                    "right_work": second.get("work"),
                    "normalized_sha256": key,
                    "normalized_length": first["normalized_length"],
                    "short_match_warning": first["normalized_length"] < SHORT_COLLISION_LENGTH,
                    "left_raw_sha256": first["raw_sha256"],
                    "right_raw_sha256": second["raw_sha256"],
                    "left_source_text_sha256": first.get("source_text_sha256"),
                    "right_source_text_sha256": second.get("source_text_sha256"),
                    "raw_exact_match": first["raw_sha256"] == second["raw_sha256"],
                })
    return result


def build_audit(train_path: str, validation_path: str, blind_questions_path: str) -> dict[str, Any]:
    train, train_diag = load_split(train_path, "train")
    validation, validation_diag = load_split(validation_path, "validation")
    blind, blind_diag = load_split(blind_questions_path, "blind")
    pairs = {
        "train_validation": cross_collisions(train, validation, "train", "validation", "normalized_sha256"),
        "train_blind": cross_collisions(train, blind, "train", "blind", "normalized_sha256"),
        "validation_blind": cross_collisions(validation, blind, "validation", "blind", "normalized_sha256"),
    }
    exact = {
        "train_validation": cross_collisions(train, validation, "train", "validation", "raw_sha256"),
        "train_blind": cross_collisions(train, blind, "train", "blind", "raw_sha256"),
        "validation_blind": cross_collisions(validation, blind, "validation", "blind", "raw_sha256"),
    }
    return {
        "audit_schema": "torah-split-content-collision-audit-v1",
        "normalization": "NFKC + html.unescape + lowercase + remove Unicode marks + punctuation/symbols to spaces + whitespace collapse",
        "blind_policy": "questions-only; uses reference_lookup_exact_excerpt prompt bodies; never opens answer key",
        "inputs": {"train": str(train_path), "validation": str(validation_path), "blind_questions": str(blind_questions_path)},
        "counts": {"train": len(train), "validation": len(validation), "blind_reference_lookup_questions": len(blind)},
        "diagnostics": {"train": train_diag, "validation": validation_diag, "blind": blind_diag},
        "within_split_normalized_duplicates": {
            "train": intra_split_summary(train),
            "validation": intra_split_summary(validation),
            "blind": intra_split_summary(blind),
        },
        "cross_split_normalized_pair_counts": {key: len(value) for key, value in pairs.items()},
        "cross_split_normalized_unique_key_counts": {
            key: len({item["normalized_sha256"] for item in value}) for key, value in pairs.items()
        },
        "cross_split_exact_raw_pair_counts": {key: len(value) for key, value in exact.items()},
        "normalized_collisions": [item for group in pairs.values() for item in group],
        "exact_raw_collisions": [item for group in exact.values() for item in group],
        "notes": [
            "A normalized collision means equivalent text after the declared normalization; it is not proof of same source record or source leakage.",
            "Blind results identify question_id only. No target reference, answer key, or mapping file is read.",
            "Only reference_lookup_exact_excerpt questions can be audited for text overlap from prompts alone; reference-only prompts are intentionally excluded.",
            "Source references are carried through as supplied metadata; the tool does not independently verify citation locators or editions.",
            "Short normalized matches are flagged for human review because repeated formulae may be legitimate.",
        ],
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Torah split content-collision audit",
        "",
        f"- Schema: {report['audit_schema']}",
        f"- Normalization: {report['normalization']}",
        f"- Blind policy: {report['blind_policy']}",
        "",
        "## Counts",
        "",
        "| Split | Audited records |",
        "|---|---:|",
        f"| train | {report['counts']['train']:,} |",
        f"| validation | {report['counts']['validation']:,} |",
        f"| blind reference-lookup questions | {report['counts']['blind_reference_lookup_questions']:,} |",
        "",
        "| Cross-split pair | Normalized pairs | Exact raw-text pairs |",
        "|---|---:|---:|",
    ]
    for key in ("train_validation", "train_blind", "validation_blind"):
        lines.append(
            f"| {key.replace('_', ' ↔ ')} | {report['cross_split_normalized_pair_counts'][key]} | {report['cross_split_exact_raw_pair_counts'][key]} |"
        )
    lines += ["", "## Normalized collisions", "", "| Pair | Left ID | Right ID | Left reference | Right reference | Normalized length | Short warning |", "|---|---|---|---|---|---:|---|"]
    for item in report["normalized_collisions"]:
        left_ref = item.get("left_reference") or "—"
        right_ref = item.get("right_reference") or "—"
        left_status = item.get("left_reference_status") or ("candidate-unverified" if item.get("left_reference") else "—")
        right_status = item.get("right_reference_status") or ("candidate-unverified" if item.get("right_reference") else "—")
        lines.append(
            f"| {item['left_split']} ↔ {item['right_split']} | {item['left_id']} | {item['right_id']} | {left_ref} ({left_status}) | {right_ref} ({right_status}) | {item['normalized_length']} | {'yes' if item['short_match_warning'] else 'no'} |"
        )
    lines += ["", "## Within-split duplicates", "", "| Split | Duplicate normalized-key groups | Extra records |", "|---|---:|---:|"]
    for split, stats in report["within_split_normalized_duplicates"].items():
        lines.append(f"| {split} | {stats['duplicate_key_groups']} | {stats['extra_records_in_duplicate_groups']} |")
    lines += ["", "## Interpretation and safety", ""]
    lines.extend(f"- {note}" for note in report["notes"])
    lines += ["", "The script does not modify input files, create training data, open answer keys, or change model weights.", ""]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train", required=True, help="train JSONL/JSONL.GZ or training-validation ZIP")
    parser.add_argument("--validation", required=True, help="validation JSONL/JSONL.GZ or training-validation ZIP")
    parser.add_argument("--blind-questions", required=True, help="questions-only JSONL or blind-questions ZIP; answer keys are rejected/not opened")
    parser.add_argument("--out-json", required=True, help="output JSON report path")
    parser.add_argument("--out-md", required=True, help="output Markdown report path")
    parser.add_argument("--fail-on-cross-split-collisions", action="store_true", help="return exit code 2 if normalized cross-split collisions are found")
    args = parser.parse_args(argv)

    report = build_audit(args.train, args.validation, args.blind_questions)
    json_path = Path(args.out_json)
    md_path = Path(args.out_md)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    md_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(render_markdown(report), encoding="utf-8")
    print(json.dumps({
        "status": "completed",
        "counts": report["counts"],
        "normalized_pair_counts": report["cross_split_normalized_pair_counts"],
        "exact_pair_counts": report["cross_split_exact_raw_pair_counts"],
        "out_json": str(json_path),
        "out_md": str(md_path),
    }, ensure_ascii=False))
    if args.fail_on_cross_split_collisions and any(report["cross_split_normalized_pair_counts"].values()):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
