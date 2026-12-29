#!/usr/bin/env python3
"""Read-only train/validation isolation check for private-Blind candidates.

Reads only manifest.json, train.jsonl.gz and validation.jsonl.gz. It never
opens the test split, Blind answer keys, reviewer ratings, or model output.
A pass is not source, Blind, inference, or training permission.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import html
import json
import re
import unicodedata
import zipfile
from pathlib import Path
from typing import Any, Iterator


class IsolationAuditError(ValueError):
    """Invalid or incomplete split artifact; the audit must fail closed."""


def normalize_text(value: str) -> str:
    value = html.unescape(value or "")
    value = re.sub(r"<[^>]*>", "", value).replace("\u00a0", " ")
    return " ".join(unicodedata.normalize("NFC", value).split())


def text_sha256(value: str) -> str:
    return hashlib.sha256(normalize_text(value).encode("utf-8")).hexdigest()


def reference_key(value: str) -> str:
    value = unicodedata.normalize("NFC", value or "").casefold()
    value = re.sub(r"[׳״'\".,:;()\[\]{}_/-]+", " ", value)
    return " ".join(value.split())


def consonantal_sha256(value: str) -> str:
    value = normalize_text(value)
    value = re.sub(r"\{[א-ת]{1,3}\}", "", value)
    value = unicodedata.normalize("NFD", value)
    letters = "".join(c for c in value if "\u05d0" <= c <= "\u05ea")
    return hashlib.sha256(letters.encode("utf-8")).hexdigest()


def read_candidates(path: Path) -> list[dict[str, Any]]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise IsolationAuditError(f"Cannot read candidate manifest: {exc}") from exc
    candidates = data.get("candidates") if isinstance(data, dict) else data
    if not isinstance(candidates, list) or not candidates:
        raise IsolationAuditError("Candidate manifest requires a non-empty candidates array.")
    seen: set[str] = set()
    for i, candidate in enumerate(candidates, 1):
        if not isinstance(candidate, dict):
            raise IsolationAuditError(f"Candidate {i} must be an object.")
        cid = str(candidate.get("candidate_id", "")).strip()
        ref = str(candidate.get("reference", "")).strip()
        if not cid or not ref or cid in seen:
            raise IsolationAuditError(f"Candidate {i} needs a unique ID and reference.")
        seen.add(cid)
        digest = str(candidate.get("source_text_sha256", "")).strip().lower()
        if digest and not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise IsolationAuditError(f"Candidate {cid} has an invalid SHA-256.")
        if candidate.get("source_text") is not None and not isinstance(candidate["source_text"], str):
            raise IsolationAuditError(f"Candidate {cid} source_text must be a string.")
    return candidates


def open_corpus(path: Path) -> zipfile.ZipFile:
    try:
        outer = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as exc:
        raise IsolationAuditError(f"Invalid corpus artifact: {exc}") from exc
    nested = "torah-training-validation.zip"
    if nested not in outer.namelist():
        return outer
    payload = outer.read(nested)
    outer.close()
    try:
        import io
        return zipfile.ZipFile(io.BytesIO(payload))
    except zipfile.BadZipFile as exc:
        raise IsolationAuditError("Nested train/validation archive is invalid.") from exc


def iter_jsonl_gz(archive: zipfile.ZipFile, member: str) -> Iterator[tuple[int, dict[str, Any]]]:
    try:
        raw = archive.open(member)
    except KeyError as exc:
        raise IsolationAuditError(f"Required split member missing: {member}") from exc
    with raw, gzip.GzipFile(fileobj=raw, mode="rb") as gz:
        for line_no, line in enumerate(gz, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise IsolationAuditError(f"{member}:{line_no} is invalid UTF-8 JSONL.") from exc
            if not isinstance(row, dict):
                raise IsolationAuditError(f"{member}:{line_no} must be a JSON object.")
            yield line_no, row


def audit_blind_split_isolation(
    corpus_artifact: Path, candidates: list[dict[str, Any]]
) -> dict[str, Any]:
    archive = open_corpus(corpus_artifact)
    rows_scanned = {"train": 0, "validation": 0}
    prepared: dict[str, dict[str, Any]] = {}
    try:
        try:
            manifest = json.loads(archive.read("manifest.json").decode("utf-8"))
        except (KeyError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise IsolationAuditError(f"Split manifest missing or invalid: {exc}") from exc
        if not isinstance(manifest, dict) or manifest.get("schema_version") != "torah-source-corpus-split-v1":
            raise IsolationAuditError("Unexpected split-corpus schema_version.")

        for candidate in candidates:
            cid = str(candidate["candidate_id"])
            source_text = candidate.get("source_text")
            prepared[cid] = {
                "candidate": candidate,
                "reference": reference_key(candidate["reference"]),
                "sha": str(candidate.get("source_text_sha256", "")).lower(),
                "consonants": consonantal_sha256(source_text) if source_text else "",
                "matches": [],
                "checks": {
                    "reference_checked": True,
                    "source_sha256_checked": bool(candidate.get("source_text_sha256")),
                    "consonantal_text_checked": bool(source_text),
                },
            }

        for split in ("train", "validation"):
            member = f"{split}.jsonl.gz"
            for line_no, row in iter_jsonl_gz(archive, member):
                rows_scanned[split] += 1
                row_ref = str(row.get("reference") or row.get("canonical_ref_candidate") or "")
                row_ref_key = reference_key(row_ref)
                row_text = str(row.get("text", ""))
                row_hashes = {
                    str(row.get("text_sha256", "")).lower(),
                    str(row.get("source_text_sha256", "")).lower(),
                    text_sha256(row_text) if row_text else "",
                }
                row_consonants = ""
                row_group = str(row.get("source_group_key", "")).strip()
                for cid, item in prepared.items():
                    candidate = item["candidate"]
                    reasons: list[str] = []
                    if item["reference"] and row_ref_key and item["reference"] == row_ref_key:
                        reasons.append("exact_reference")
                    if item["sha"] and item["sha"] in row_hashes:
                        reasons.append("source_text_sha256")
                    if item["consonants"] and row_text:
                        if not row_consonants:
                            row_consonants = consonantal_sha256(row_text)
                        if item["consonants"] == row_consonants:
                            reasons.append("consonantal_text")
                    group = str(candidate.get("split_group_key", "")).strip()
                    if group and group == row_group:
                        reasons.append("split_group_key")
                    if reasons:
                        item["matches"].append({
                            "split": split,
                            "line": line_no,
                            "reference": row_ref or None,
                            "version_title": row.get("version_title"),
                            "license": row.get("license"),
                            "source_group_key": row_group or None,
                            "match_reasons": reasons,
                            "text_sha256": row.get("text_sha256"),
                            "source_text_sha256": row.get("source_text_sha256"),
                        })

        results = {}
        for cid, item in prepared.items():
            matches = item["matches"]
            results[cid] = {
                "work": item["candidate"].get("work"),
                "reference": item["candidate"]["reference"],
                "version_title": item["candidate"].get("version_title"),
                "checks": item["checks"],
                "train_validation_overlap": bool(matches),
                "match_count": len(matches),
                "matches": matches,
                "private_blind_candidate_gate": (
                    "blocked_train_validation_overlap" if matches else "passed_train_validation_only"
                ),
                "authorization_note": "A pass grants no source, Blind, inference, or training permission.",
            }
        split_counts = manifest.get("split_record_counts", {})
        return {
            "status": "completed_read_only",
            "scope": "training_and_validation_only",
            "manifest_split_record_counts": {
                key: split_counts.get(key) for key in ("train", "validation", "test")
            },
            "rows_scanned": rows_scanned,
            "test_split_content_opened": False,
            "blind_answer_key_opened": False,
            "inference_or_generation_performed": False,
            "training_or_weight_changes_performed": False,
            "candidates": results,
            "limitations": [
                "This checks train/validation only; it does not validate public-test overlap, historical Blind use, rights, separate Blind approval, or inference permission.",
                "Test split and answer keys are intentionally not opened.",
            ],
        }
    finally:
        archive.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus-artifact", type=Path, required=True)
    parser.add_argument("--candidates", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = audit_blind_split_isolation(args.corpus_artifact, read_candidates(args.candidates))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        blocked = sum(bool(item["train_validation_overlap"]) for item in report["candidates"].values())
        print(json.dumps({
            "status": report["status"],
            "rows_scanned": report["rows_scanned"],
            "candidate_count": len(report["candidates"]),
            "blocked_train_validation_overlap": blocked,
            "passed_train_validation_only": len(report["candidates"]) - blocked,
            "test_split_content_opened": False,
            "blind_answer_key_opened": False,
            "output": str(args.output),
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "failed", "error": f"{type(exc).__name__}: {exc}"}, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
