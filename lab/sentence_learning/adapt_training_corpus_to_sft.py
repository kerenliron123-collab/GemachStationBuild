#!/usr/bin/env python3
"""Fail-closed adapter from the isolated Torah corpus to explicitly authorized SFT."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable

CORPUS_DOMAIN = {
    "tanakh": "Torah",
    "gemara_bavli": "Gemara",
    "gemara_yerushalmi": "Gemara",
    "shulchan_aruch": "Shulchan Aruch",
}
WORK_ALIASES = {"בראשית": "Genesis"}
TRAINING_SCOPE = "exact_source_retrieval_and_verbatim_reconstruction_only"
SFT_SCOPE = "exact_source_preservation_only"
TASK_TYPE = "copy_exact_source"


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def normal(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).split())


def normal_ref(value: str) -> str:
    return normal(value).replace(":", ".").replace(" .", ".")


def normal_license(value: str) -> str:
    return "".join(ch for ch in value.casefold() if ch.isalnum())


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line_no, raw in enumerate(handle, 1):
            if not raw.strip():
                continue
            try:
                row = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path.name}:{line_no}: invalid JSON: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path.name}:{line_no}: expected a JSON object")
            rows.append(row)
    return rows


def iter_jsonl(path: Path) -> Iterable[dict[str, Any]]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as handle:
        for line_no, raw in enumerate(handle, 1):
            if not raw.strip():
                continue
            try:
                row = json.loads(raw)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path.name}:{line_no}: invalid JSON: {exc}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path.name}:{line_no}: expected a JSON object")
            yield row


def validate_corpus(corpus_dir: Path):
    manifest_path = corpus_dir / "manifest.json"
    if not manifest_path.is_file():
        raise ValueError("Corpus manifest.json is missing.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("test_partition_reserved") is not True:
        raise ValueError("Manifest does not reserve the blind-test partition.")
    leakage = manifest.get("split_text_leakage_counts") or {}
    if any(leakage.get(key) != 0 for key in ("train_validation", "train_test", "validation_test")):
        raise ValueError("Manifest leakage checks are missing or non-zero.")
    if manifest.get("training_started") is not False or manifest.get("model_weights_changed") is not False:
        raise ValueError("Unexpected training state in the corpus artifact.")
    forbidden = [
        p.name for p in corpus_dir.iterdir()
        if p.is_file() and p.suffix in {".jsonl", ".gz"}
        and any(token in p.name.casefold() for token in ("test", "blind", "answer"))
    ]
    if forbidden:
        raise ValueError("Blind-test questions or answer material is present in corpus_dir.")
    paths = {}
    for split in ("train", "validation"):
        path = next((p for p in (corpus_dir / f"{split}.jsonl.gz", corpus_dir / f"{split}.jsonl") if p.is_file()), None)
        if path is None:
            raise ValueError(f"Missing {split} corpus file.")
        paths[split] = path
    return manifest, paths


def metadata_key(row: dict[str, Any], *, queue_record: bool) -> tuple[str, str, str, str, str] | None:
    if queue_record:
        domain = CORPUS_DOMAIN.get(row.get("domain"))
        work_value = WORK_ALIASES.get(
            normal(str(row.get("work") or "")), normal(str(row.get("work") or ""))
        )
        edition_value = row.get("edition")
    else:
        domain = row.get("domain")
        work_value = normal(str(row.get("work") or ""))
        edition_value = row.get("version_title")
    if not isinstance(domain, str):
        return None
    return (
        domain,
        normal(str(work_value or "")),
        normal_ref(str(row.get("reference") or "")),
        normal(str(edition_value or "")),
        normal_license(str(row.get("license") or "")),
    )


def index_sources(
    paths: dict[str, Path],
    requested_hashes: set[str],
    requested_metadata: set[tuple[str, str, str, str, str]] | None = None,
):
    index = defaultdict(list)
    metadata_index = defaultdict(list)
    counts = {}
    for split, path in paths.items():
        count = 0
        for row in iter_jsonl(path):
            count += 1
            digest = row.get("text_sha256")
            metadata = metadata_key(row, queue_record=False)
            hash_requested = digest in requested_hashes
            metadata_requested = requested_metadata is not None and metadata in requested_metadata
            if not hash_requested and not metadata_requested:
                continue
            text = row.get("text")
            if not isinstance(text, str) or sha256(text) != digest:
                raise ValueError(f"Corpus text SHA-256 mismatch in {path.name}.")
            if hash_requested:
                index[digest].append((split, row))
            if metadata_requested:
                metadata_index[metadata].append((split, row))
        counts[split] = count
    return index, metadata_index, counts


def quarantine_reason(queue_row: dict[str, Any], manifest: dict[str, Any]) -> str | None:
    excluded = manifest.get("excluded_counts") or {}
    work = normal(str(queue_row.get("work") or "")).casefold()
    edition = normal(str(queue_row.get("edition") or "")).casefold()
    if (
        queue_row.get("domain") == "shulchan_aruch"
        and "choshen" in work
        and "lemberg, 1898" in edition
        and excluded.get("ch_mishpat_lemberg_1898_rights_conflict", 0) > 0
    ):
        return "source_excluded_by_corpus_rights_quarantine"
    return None


def find_match(
    queue_row: dict[str, Any],
    candidates,
    metadata_candidates=None,
    manifest: dict[str, Any] | None = None,
):
    if not candidates:
        if metadata_candidates:
            return None, "source_text_mismatch_in_train_validation"
        if manifest is not None:
            quarantined = quarantine_reason(queue_row, manifest)
            if quarantined:
                return None, quarantined
        return None, "source_not_found_in_train_validation"
    expected_domain = CORPUS_DOMAIN.get(queue_row.get("domain"))
    if expected_domain is None:
        return None, "domain_not_in_requested_scope"
    work = normal(str(queue_row.get("work") or ""))
    expected = (
        expected_domain,
        WORK_ALIASES.get(work, work),
        normal_ref(str(queue_row.get("reference") or "")),
        normal(str(queue_row.get("edition") or "")),
        normal_license(str(queue_row.get("license") or "")),
    )
    matches = []
    for split, row in candidates:
        observed = (
            row.get("domain"),
            normal(str(row.get("work") or "")),
            normal_ref(str(row.get("reference") or "")),
            normal(str(row.get("version_title") or "")),
            normal_license(str(row.get("license") or "")),
        )
        if observed == expected and row.get("text") == queue_row.get("source_text"):
            matches.append((split, row))
    if len(matches) == 1:
        return matches[0], "matched"
    if len(matches) > 1:
        return None, "ambiguous_duplicate_corpus_match"
    return None, "source_hash_found_but_metadata_mismatch"


def training_approval_problem(row: dict[str, Any]) -> str | None:
    if row.get("training_authorized") is not True or row.get("training_decision") != "approved":
        return "no_separate_training_authorization"
    approval = row.get("training_approval")
    if not isinstance(approval, dict):
        return "training_approval_record_missing"
    required = (
        "approval_id", "reviewer_id", "approved_at", "approval_evidence_url",
        "rights_basis", "attribution_plan",
    )
    for key in required:
        if not isinstance(approval.get(key), str) or not approval[key].strip():
            return f"training_approval_{key}_missing"
    if approval.get("approved_for_training") is not True:
        return "approved_for_training_not_true"
    if approval.get("approved_by_human") is not True or approval.get("reviewer_type") != "human":
        return "human_training_approval_required"
    if approval.get("task_type") != TASK_TYPE:
        return "only_verbatim_copy_task_is_supported"
    if approval.get("scope") != TRAINING_SCOPE:
        return "training_scope_mismatch"
    if approval.get("source_text_sha256") != row.get("source_text_sha256"):
        return "training_approval_source_hash_mismatch"
    for key in ("source_verified", "license_verified", "attribution_verified", "training_rights_verified"):
        if approval.get(key) is not True:
            return f"training_{key}_missing"
    if not approval["approval_evidence_url"].startswith(("https://", "http://")):
        return "training_approval_evidence_url_invalid"

    route = row.get("training_rights_route")
    if route == "jurisdiction_and_public_domain_evidence_required":
        for key in ("public_domain_jurisdiction", "public_domain_evidence_url"):
            if not isinstance(approval.get(key), str) or not approval[key].strip():
                return f"{key}_missing"
        if not approval["public_domain_evidence_url"].startswith(("https://", "http://")):
            return "public_domain_evidence_url_invalid"
    elif route == "cc_version_and_attribution_review_required":
        if not isinstance(approval.get("license_version"), str) or not approval["license_version"].strip():
            return "license_version_missing"
    elif route == "cc_version_attribution_and_sharealike_review_required":
        for key in ("license_version", "sharealike_plan"):
            if not isinstance(approval.get(key), str) or not approval[key].strip():
                return f"{key}_missing"
    elif route == "noncommercial_restriction_review_required":
        url = approval.get("written_permission_url")
        if not isinstance(url, str) or not url.startswith(("https://", "http://")):
            return "written_permission_for_restricted_license_missing"
    else:
        return "unresolved_license_route"
    return None


def to_sft_row(queue_row, corpus_row):
    approval = queue_row["training_approval"]
    source = corpus_row["text"]
    return {
        "approval_id": approval["approval_id"],
        "review_status": "approved",
        "approved_by_human": True,
        "approved_for_training": True,
        "approval_evidence": approval["approval_evidence_url"],
        "approval_scope": SFT_SCOPE,
        "task_type": TASK_TYPE,
        "domain": queue_row["domain"],
        "source_group_id": corpus_row["source_group_key"],
        "work": corpus_row["work"],
        "reference": corpus_row["reference"],
        "source_text": source,
        "instruction": "העתק את קטע המקור שסופק בדיוק, ללא שינוי וללא תוספת.",
        "target_text": source,
        "reviewer_id": approval["reviewer_id"],
        "reviewer_type": "human",
        "approved_at": approval["approved_at"],
        "source_url": queue_row["source_url"],
        "license": queue_row["license"],
        "attribution_url": queue_row["attribution_url"],
        "source_verified": True,
        "license_verified": True,
        "attribution_verified": True,
        "training_rights_verified": True,
    }


def load_user_exclusions(
    exclusion_path: Path | None,
    rights_rows: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    if exclusion_path is None:
        return []
    exclusions = read_jsonl(exclusion_path)
    rights_by_id = {}
    for row in rights_rows:
        approval_id = row.get("approval_id")
        if not isinstance(approval_id, str) or not approval_id:
            raise ValueError("Rights queue contains a row without approval_id.")
        if approval_id in rights_by_id:
            raise ValueError(f"Duplicate approval_id in rights queue: {approval_id}")
        rights_by_id[approval_id] = row

    seen: set[str] = set()
    validated = []
    for line_number, item in enumerate(exclusions, 1):
        approval_id = item.get("approval_id")
        if not isinstance(approval_id, str) or approval_id not in rights_by_id:
            raise ValueError(f"Exclusion line {line_number}: approval_id not found in rights queue.")
        if approval_id in seen:
            raise ValueError(f"Exclusion line {line_number}: duplicate approval_id.")
        seen.add(approval_id)
        source = rights_by_id[approval_id]
        if item.get("source_text_sha256") != source.get("source_text_sha256"):
            raise ValueError(f"Exclusion line {line_number}: source hash mismatch.")
        if item.get("status") != "excluded_by_user_request":
            raise ValueError(f"Exclusion line {line_number}: unsupported exclusion status.")
        if item.get("exclusion_scope") != "exclude_from_sft_training_candidates_only":
            raise ValueError(f"Exclusion line {line_number}: exclusion scope is not limited to SFT candidates.")
        if not isinstance(item.get("reason"), str) or not item["reason"].strip():
            raise ValueError(f"Exclusion line {line_number}: exclusion reason is required.")
        if not isinstance(item.get("recorded_at"), str) or not item["recorded_at"].strip():
            raise ValueError(f"Exclusion line {line_number}: recorded_at is required.")
        if item.get("decision_source") != "explicit_user_request_in_conversation":
            raise ValueError(f"Exclusion line {line_number}: explicit user request provenance is required.")
        validated.append({
            "approval_id": approval_id,
            "source_text_sha256": item["source_text_sha256"],
            "domain": source.get("domain"),
            "work": source.get("work"),
            "reference": source.get("reference"),
            "status": item["status"],
            "reason": item["reason"],
            "exclusion_scope": item["exclusion_scope"],
        })
    return validated


def adapt_corpus_to_sft(
    corpus_dir, rights_queue_path, output_dir, seed=42, min_examples=50,
    min_source_groups=20, exclusions_path=None,
):
    corpus_dir, output_dir = Path(corpus_dir), Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest, split_paths = validate_corpus(corpus_dir)
    all_rights = read_jsonl(Path(rights_queue_path))
    user_exclusions = load_user_exclusions(
        Path(exclusions_path) if exclusions_path is not None else None,
        all_rights,
    )
    excluded_ids = {item["approval_id"] for item in user_exclusions}
    rights = [row for row in all_rights if row.get("approval_id") not in excluded_ids]
    hashes = set()
    for line_no, row in enumerate(rights, 1):
        source, digest = row.get("source_text"), row.get("source_text_sha256")
        if not isinstance(source, str) or not source or not isinstance(digest, str) or sha256(source) != digest:
            raise ValueError(f"Rights queue line {line_no}: source_text/hash mismatch.")
        hashes.add(digest)

    requested_metadata = {
        key for row in rights
        if (key := metadata_key(row, queue_record=True)) is not None
    }
    index, metadata_index, corpus_counts = index_sources(
        split_paths, hashes, requested_metadata
    )
    expected = manifest.get("split_record_counts") or {}
    for split in ("train", "validation"):
        if isinstance(expected.get(split), int) and expected[split] != corpus_counts[split]:
            raise ValueError(f"{split} row count differs from corpus manifest.")

    approved, excluded = [], Counter()
    matched_by_domain, eligible_by_domain = Counter(), Counter()
    groups_by_domain = defaultdict(set)
    matched_pending = unmatched = 0
    details = []
    for row in rights:
        metadata = metadata_key(row, queue_record=True)
        candidate, match_status = find_match(
            row,
            index.get(row["source_text_sha256"], []),
            metadata_index.get(metadata, []) if metadata is not None else [],
            manifest,
        )
        reason = match_status
        if candidate is None:
            unmatched += 1
        else:
            matched_by_domain[row["domain"]] += 1
            reason = training_approval_problem(row)
            if reason == "no_separate_training_authorization":
                matched_pending += 1
            if reason is None:
                _, corpus_row = candidate
                if not isinstance(corpus_row.get("source_group_key"), str) or not corpus_row["source_group_key"].strip():
                    reason = "source_group_key_missing"
                else:
                    approved.append(to_sft_row(row, corpus_row))
                    eligible_by_domain[row["domain"]] += 1
                    groups_by_domain[row["domain"]].add(corpus_row["source_group_key"])
        if reason is not None:
            excluded[reason] += 1
            details.append({
                "approval_id": str(row.get("approval_id") or ""),
                "domain": str(row.get("domain") or ""),
                "work": str(row.get("work") or ""),
                "reference": str(row.get("reference") or ""),
                "reason": reason,
            })

    group_counts = {domain: len(groups_by_domain.get(domain, set())) for domain in CORPUS_DOMAIN}
    unique_groups = len({group for values in groups_by_domain.values() for group in values})
    missing = [domain for domain in CORPUS_DOMAIN if not eligible_by_domain[domain]]
    low_groups = {domain: count for domain, count in group_counts.items() if count < 3}
    errors = []
    if len(approved) < min_examples:
        errors.append(f"approved examples {len(approved)} < required {min_examples}")
    if unique_groups < min_source_groups:
        errors.append(f"unique source groups {unique_groups} < required {min_source_groups}")
    if missing:
        errors.append("missing domains: " + ", ".join(missing))
    if low_groups:
        errors.append("fewer than 3 source groups in domains: " + ", ".join(f"{d}={n}" for d, n in sorted(low_groups.items())))

    report = {
        "schema_version": "torah-corpus-to-sft-preflight-v1",
        "status": "blocked_no_training_authorizations" if matched_pending and not approved else ("blocked" if errors else "ready_for_sft_dataset_preparation"),
        "corpus_manifest_schema": manifest.get("schema_version"),
        "corpus_record_counts_read": corpus_counts,
        "corpus_test_partition_read": False,
        "blind_test_questions_read": False,
        "blind_test_answer_key_read": False,
        "rights_queue_records": len(all_rights),
        "active_rights_queue_records": len(rights),
        "sft_exclusion_records": len(user_exclusions),
        "user_excluded_sources": user_exclusions,
        "corpus_exact_matches": sum(matched_by_domain.values()),
        "exact_matches_by_domain": dict(matched_by_domain),
        "matched_but_pending_training_rights": matched_pending,
        "unmatched_or_metadata_mismatch": unmatched,
        "eligible_training_examples": len(approved),
        "eligible_examples_by_domain": dict(eligible_by_domain),
        "eligible_source_groups_by_domain": group_counts,
        "eligible_unique_source_groups": unique_groups,
        "excluded_reasons": dict(sorted(excluded.items())),
        "excluded_records": details,
        "thresholds": {
            "minimum_examples": min_examples,
            "minimum_source_groups": min_source_groups,
            "minimum_source_groups_per_domain": 3,
            "required_domains": sorted(CORPUS_DOMAIN),
        },
        "threshold_errors": errors,
        "dataset_prepared": False,
        "training_started": False,
        "model_weights_changed": False,
    }
    if errors:
        (output_dir / "preflight_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return report

    dataset_dir = output_dir / "dataset"
    if dataset_dir.exists() and any(dataset_dir.iterdir()):
        raise ValueError("Refusing to overwrite a non-empty SFT dataset directory.")
    from prepare_sft_dataset import prepare_dataset
    try:
        partitions, sft_manifest = prepare_dataset(
            approved, seed=seed, min_examples=min_examples, min_source_groups=min_source_groups
        )
    except ValueError as exc:
        report["status"] = "blocked_sft_validation"
        report["threshold_errors"].append(str(exc))
        (output_dir / "preflight_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return report

    dataset_dir.mkdir(parents=True, exist_ok=True)
    for split, rows in partitions.items():
        (dataset_dir / f"{split}.jsonl").write_text(
            "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in rows), encoding="utf-8"
        )
    (dataset_dir / "manifest.json").write_text(json.dumps(sft_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report.update({
        "status": "sft_dataset_prepared",
        "dataset_prepared": True,
        "dataset_manifest": "dataset/manifest.json",
        "sft_split_examples": sft_manifest["split_examples"],
        "sft_split_source_groups": sft_manifest["split_source_groups"],
        "source_groups_are_disjoint": sft_manifest["source_groups_are_disjoint"],
    })
    (output_dir / "preflight_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus-dir", type=Path, required=True)
    parser.add_argument("--rights-queue", type=Path, required=True)
    parser.add_argument("--exclusions", type=Path, default=None)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--min-examples", type=int, default=50)
    parser.add_argument("--min-source-groups", type=int, default=20)
    args = parser.parse_args()
    try:
        report = adapt_corpus_to_sft(
            args.corpus_dir, args.rights_queue, args.output_dir,
            seed=args.seed, min_examples=args.min_examples,
            min_source_groups=args.min_source_groups,
            exclusions_path=args.exclusions,
        )
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        report = {
            "status": "preflight_error",
            "error": f"{type(exc).__name__}: {exc}",
            "corpus_test_partition_read": False,
            "blind_test_questions_read": False,
            "blind_test_answer_key_read": False,
            "training_started": False,
            "model_weights_changed": False,
        }
        args.output_dir.mkdir(parents=True, exist_ok=True)
        (args.output_dir / "preflight_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
