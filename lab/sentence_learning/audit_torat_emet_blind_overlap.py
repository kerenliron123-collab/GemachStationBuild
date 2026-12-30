#!/usr/bin/env python3
"""Audit Torat Emet Rambam candidates against train/validation and public questions only."""
from __future__ import annotations
import argparse, gzip, hashlib, html, io, json, re, time, unicodedata, urllib.error, urllib.parse, urllib.request, zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

REVISION = "bcae86630cee5a81feb9126d7e60142468188465"
REPO_URL = "https://huggingface.co/Sefaria/database_export/resolve/"
MIN_SHARED = 24
BASE = 1_000_003
MASK = (1 << 64) - 1
WORK_FILES = {
    "Mishneh Torah, Torah Study": ("Torat Emet 363", "json/Halakhah/Mishneh Torah/Sefer Madda/Mishneh Torah, Torah Study/Hebrew/Torat Emet 363.json"),
    "Mishneh Torah, Foundations of the Torah": ("Torat Emet 363", "json/Halakhah/Mishneh Torah/Sefer Madda/Mishneh Torah, Foundations of the Torah/Hebrew/Torat Emet 363.json"),
    "Mishneh Torah, Slaves": ("Torat Emet 363", "json/Halakhah/Mishneh Torah/Sefer Kinyan/Mishneh Torah, Slaves/Hebrew/Torat Emet 363.json"),
    "Mishneh Torah, Prayer and the Priestly Blessing": ("Torat Emet 370", "json/Halakhah/Mishneh Torah/Sefer Ahavah/Mishneh Torah, Prayer and the Priestly Blessing/Hebrew/Torat Emet 370.json"),
}

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def normalize_text(value: Any) -> str:
    text = html.unescape(str(value or ""))
    text = re.sub(r"<[^>]*>", " ", text)
    text = unicodedata.normalize("NFKC", text).casefold()
    return "".join(ch for ch in text if not ("\u0591" <= ch <= "\u05C7") and (ch.isalpha() or ch.isdigit()))

def rolling_hashes(text: str, width: int = MIN_SHARED) -> Iterable[tuple[int, int]]:
    if len(text) < width:
        return
    power = pow(BASE, width - 1, 1 << 64)
    current = 0
    for ch in text[:width]:
        current = (current * BASE + ord(ch)) & MASK
    yield current, 0
    for start in range(1, len(text) - width + 1):
        current = (current - ord(text[start - 1]) * power) & MASK
        current = (current * BASE + ord(text[start + width - 1])) & MASK
        yield current, start

def build_gram_index(candidates: list[dict[str, Any]]) -> tuple[dict[int, list[tuple[int, int, str]]], list[str]]:
    index: dict[int, list[tuple[int, int, str]]] = defaultdict(list)
    normalized = []
    for candidate_index, row in enumerate(candidates):
        text = normalize_text(row["source_text"])
        normalized.append(text)
        for digest, position in rolling_hashes(text):
            index[digest].append((candidate_index, position, text[position:position + MIN_SHARED]))
    return index, normalized

def longest_shared_span(candidate_text: str, candidate_position: int, corpus_text: str, corpus_position: int) -> int:
    left = 0
    while candidate_position-left-1 >= 0 and corpus_position-left-1 >= 0 and candidate_text[candidate_position-left-1] == corpus_text[corpus_position-left-1]:
        left += 1
    right = MIN_SHARED
    while candidate_position+right < len(candidate_text) and corpus_position+right < len(corpus_text) and candidate_text[candidate_position+right] == corpus_text[corpus_position+right]:
        right += 1
    return left + right

def scan_text_rows(rows: Iterable[tuple[str, str]], split_name: str, index: dict[int, list[tuple[int, int, str]]], candidate_texts: list[str], result_rows: list[dict[str, Any]]) -> int:
    row_count = 0
    for row_id, raw_text in rows:
        row_count += 1
        normalized = normalize_text(raw_text)
        if len(normalized) < MIN_SHARED:
            continue
        overlaps_this_row: set[int] = set()
        for digest, position in rolling_hashes(normalized):
            for candidate_index, candidate_position, candidate_gram in index.get(digest, ()):
                if normalized[position:position + MIN_SHARED] != candidate_gram:
                    continue
                span = longest_shared_span(candidate_texts[candidate_index], candidate_position, normalized, position)
                if span >= MIN_SHARED:
                    overlaps_this_row.add(candidate_index)
                    field = f"max_{split_name}_shared_chars"
                    result_rows[candidate_index][field] = max(result_rows[candidate_index][field], span)
        for candidate_index in overlaps_this_row:
            result_rows[candidate_index][f"{split_name}_overlap_rows"] += 1
    return row_count

def nested_zip(path: Path) -> zipfile.ZipFile:
    outer = zipfile.ZipFile(path)
    names = [name for name in outer.namelist() if name.lower().endswith(".zip")]
    if len(names) == 1 and len(outer.namelist()) == 1:
        payload = outer.read(names[0])
        outer.close()
        return zipfile.ZipFile(io.BytesIO(payload))
    # actions/download-artifact extracts the outer artifact archive already;
    # in that case path is the inner corpus/questions zip itself.
    return outer

def read_jsonl_gzip_rows(archive: zipfile.ZipFile, name: str) -> Iterable[tuple[str, str]]:
    with archive.open(name) as compressed:
        with gzip.GzipFile(fileobj=compressed) as handle:
            for line_number, raw in enumerate(handle, 1):
                if raw.strip():
                    row = json.loads(raw)
                    if isinstance(row.get("text"), str):
                        yield str(row.get("segment_id") or line_number), row["text"]

def read_question_rows(archive: zipfile.ZipFile) -> Iterable[tuple[str, str]]:
    with archive.open("questions.jsonl") as handle:
        for line_number, raw in enumerate(handle, 1):
            if raw.strip():
                row = json.loads(raw)
                question = row.get("question")
                if not isinstance(question, str):
                    raise ValueError(f"Public question {line_number} has no question text.")
                yield str(row.get("question_id") or line_number), question

def download_source_file(path: str, cache_dir: Path) -> tuple[dict[str, Any], str, str]:
    cache_dir.mkdir(parents=True, exist_ok=True)
    local = cache_dir / (hashlib.sha256(path.encode()).hexdigest()[:16] + ".json")
    url = REPO_URL + REVISION + "/" + urllib.parse.quote(path, safe="/")
    if not local.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "TorahBlindOverlapAudit/1.0"})
        last_error = None
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=120) as response:
                    local.write_bytes(response.read())
                last_error = None
                break
            except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
                last_error = exc
                if attempt < 3:
                    time.sleep(2 ** (attempt + 1))
        if last_error is not None:
            raise RuntimeError(f"Unable to download pinned source {path}: {last_error}")
    raw = local.read_bytes()
    return json.loads(raw), sha256_bytes(raw), url

def load_candidates(candidate_manifest: Path, cache_dir: Path) -> list[dict[str, Any]]:
    manifest = json.loads(candidate_manifest.read_text(encoding="utf-8"))
    source_rows = manifest.get("clean_candidates")
    if not isinstance(source_rows, list) or len(source_rows) != 18:
        raise ValueError("Expected 18 candidate records in the split-clean manifest.")
    candidates = []
    for row in source_rows:
        version_title, path = WORK_FILES[row["work"]]
        source, file_digest, url = download_source_file(path, cache_dir)
        if source.get("versionTitle") != version_title or source.get("license") != "Public Domain" or source.get("isSource") is not True or source.get("isPrimary") is not True or source.get("actualLanguage") != "he":
            raise ValueError(f"{row['reference']}: pinned Torat Emet source metadata failed validation.")
        chapter, segment = row["text_path"]
        try:
            source_text = source["text"][chapter][segment]
        except (IndexError, TypeError, KeyError) as exc:
            raise ValueError(f"{row['reference']}: source path missing from Torat Emet.") from exc
        candidates.append({
            "candidate_id": row["candidate_id"],
            "source_id": "rambam-torat-emet-" + sha256_bytes(source_text.encode("utf-8"))[:16],
            "work": row["work"], "reference": row["reference"], "version_title": version_title,
            "license": source["license"], "source_text_sha256": sha256_bytes(source_text.encode("utf-8")),
            "source_text_length": len(source_text), "source_file_sha256": file_digest,
            "source_file_url": url, "source_revision": REVISION, "source_text": source_text,
        })
    return candidates

def audit(train_artifact: Path, public_questions_artifact: Path, candidate_manifest: Path, source_cache: Path) -> dict[str, Any]:
    candidates = load_candidates(candidate_manifest, source_cache)
    index, candidate_texts = build_gram_index(candidates)
    results = [{
        "candidate_id": c["candidate_id"], "source_id": c["source_id"], "work": c["work"],
        "reference": c["reference"], "version_title": c["version_title"], "license": c["license"],
        "source_text_sha256": c["source_text_sha256"], "source_text_length": c["source_text_length"],
        "source_file_sha256": c["source_file_sha256"], "source_file_url": c["source_file_url"],
        "source_revision": REVISION, "max_train_shared_chars": 0, "max_validation_shared_chars": 0,
        "max_public_question_shared_chars": 0, "train_overlap_rows": 0, "validation_overlap_rows": 0,
        "public_question_overlap_rows": 0,
    } for c in candidates]
    with nested_zip(train_artifact) as archive:
        train_manifest = json.loads(archive.read("manifest.json"))
        train_count = scan_text_rows(read_jsonl_gzip_rows(archive, "train.jsonl.gz"), "train", index, candidate_texts, results)
        validation_count = scan_text_rows(read_jsonl_gzip_rows(archive, "validation.jsonl.gz"), "validation", index, candidate_texts, results)
    with nested_zip(public_questions_artifact) as archive:
        question_manifest = json.loads(archive.read("manifest.json"))
        if question_manifest.get("answer_key_not_included") is not True:
            raise ValueError("Public question artifact does not confirm that no answer key is included.")
        question_count = scan_text_rows(read_question_rows(archive), "public_question", index, candidate_texts, results)
    for row in results:
        row["split_clean"] = all(row[field] < MIN_SHARED for field in ("max_train_shared_chars", "max_validation_shared_chars", "max_public_question_shared_chars"))
        row["private_blind_holdout_eligible"] = False
        row["separate_evaluation_permission_status"] = "pending_user_decision"
    eligible = [r for r in results if r["split_clean"]]
    return {
        "schema_version": 1, "status": "audit_completed", "audit_type": "Torat Emet alternate Rambam source split-isolation audit",
        "source_revision": REVISION, "minimum_contiguous_shared_characters": MIN_SHARED,
        "normalization": "NFKC; casefold; strip HTML; remove Hebrew diacritics; retain letters and digits only.",
        "train_validation": {"manifest_schema": train_manifest.get("schema_version"), "included_domains": train_manifest.get("included_domains"), "train_record_count_scanned": train_count, "validation_record_count_scanned": validation_count, "test_partition_reserved": train_manifest.get("test_partition_reserved"), "preexisting_split_leakage_counts": train_manifest.get("split_text_leakage_counts")},
        "public_questions": {"manifest_schema": question_manifest.get("schema_version"), "question_count_scanned": question_count, "answer_key_present_in_artifact": False, "answer_key_downloaded_or_read": False},
        "candidate_counts": {"candidates_scanned": len(results), "split_clean_candidates": len(eligible), "overlapping_candidates": len(results)-len(eligible), "evaluation_permissions_granted": 0, "packet_generation_authorized": 0},
        "candidates": results,
        "gate": {"minimum_clean_authorized_sources": 20, "existing_clean_authorized_sources": 3, "torat_emet_split_clean_candidates": len(eligible), "torat_emet_candidates_still_need_separate_permission": len(eligible), "total_if_all_eligible_are_separately_approved": 3+len(eligible), "evaluation_gate_passed": False},
        "privacy": {"answer_key_downloaded": False, "answer_key_read": False, "blind_packet_created": False, "training_started": False, "model_weights_changed": False},
    }

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--train-artifact", type=Path, required=True)
    parser.add_argument("--public-questions-artifact", type=Path, required=True)
    parser.add_argument("--candidate-manifest", type=Path, required=True)
    parser.add_argument("--source-cache", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = audit(args.train_artifact, args.public_questions_artifact, args.candidate_manifest, args.source_cache)
    except Exception as exc:
        report = {"schema_version": 1, "status": "failed", "error": f"{type(exc).__name__}: {exc}", "answer_key_downloaded": False, "answer_key_read": False, "training_started": False, "model_weights_changed": False}
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "candidate_counts": report["candidate_counts"], "train_validation": report["train_validation"], "public_questions": report["public_questions"], "gate": report["gate"], "report": str(args.output)}, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
