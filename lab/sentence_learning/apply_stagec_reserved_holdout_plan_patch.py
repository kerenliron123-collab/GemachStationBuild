#!/usr/bin/env python3
"""Fail-closed plan-only reservation patch for the Stage C builder."""
from __future__ import annotations

import argparse
from pathlib import Path


def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise ValueError(f"{label}: expected exactly one patch anchor, found {count}")
    return source.replace(old, new, 1)


def apply_builder(source: str) -> str:
    source = replace_once(
        source,
        '''def build(input_jsonl: Path, out: Path, seed: int = 42) -> dict[str, Any]:
    rows = _load_jsonl(input_jsonl)
''',
        '''def _load_reserved_holdout_manifest(path: Path) -> dict[str, Any]:
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read reserved-holdout manifest: {exc}") from exc
    if not isinstance(doc, dict) or doc.get("schema_version") != 1:
        raise ValueError("Reserved-holdout manifest must use schema_version=1.")
    if doc.get("scope") != "stage_c_builder_plan_only":
        raise ValueError("Reserved-holdout manifest scope is invalid.")
    counts = doc.get("counts")
    sources = doc.get("sources")
    out_of_scope_sources = doc.get("out_of_scope_sources")
    excerpts = doc.get("legacy_public_excerpt_reservations")
    if (
        not isinstance(counts, dict)
        or not isinstance(sources, list)
        or not isinstance(out_of_scope_sources, list)
        or not isinstance(excerpts, list)
    ):
        raise ValueError("Reserved-holdout manifest is missing counts, source lists, or excerpt reservations.")
    expected_sources = counts.get("stagec_source_reservations")
    expected_out_of_scope = counts.get("out_of_scope_rambam_independent_sources")
    expected_excerpts = counts.get("legacy_excerpt_reservations")
    if (
        expected_sources != len(sources)
        or expected_out_of_scope != len(out_of_scope_sources)
        or expected_excerpts != len(excerpts)
    ):
        raise ValueError("Reserved-holdout counts do not match the explicit reservation rows.")
    global_count = counts.get("global_independent_metric_eligible_sources")
    if global_count != len(sources) + len(out_of_scope_sources):
        raise ValueError("The 20-source global count must equal Stage C and out-of-scope independent source rows.")
    if counts.get("stagec_independent_metric_eligible_sources") != len(sources):
        raise ValueError("Stage C source count does not match the independent-source count.")
    stagec_source_ids: set[str] = set()
    out_of_scope_source_ids: set[str] = set()
    source_ids: set[str] = set()
    source_hashes: dict[str, dict[str, Any]] = {}
    source_gram_hash_to_ids: dict[str, set[str]] = defaultdict(set)
    for index, row in enumerate(sources, 1):
        if not isinstance(row, dict):
            raise ValueError(f"Reserved source {index} is not an object.")
        source_id = str(row.get("source_id", "")).strip()
        digest = str(row.get("source_text_sha256", "")).lower()
        if not source_id or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
            raise ValueError(f"Reserved source {index} has an invalid ID or SHA-256.")
        if source_id in source_ids or digest in source_hashes:
            raise ValueError("Reserved source IDs and source hashes must be unique.")
        if row.get("permission_status") != "approved" or row.get("usage_scope") != "private_blind_evaluation_only":
            raise ValueError(f"Reserved source {source_id} lacks separate private blind permission.")
        if row.get("private_blind_holdout_eligible") is not True or row.get("independent_metric_eligible") is not True:
            raise ValueError(f"Reserved source {source_id} is not eligible for the Stage C independent holdout.")
        for key in ("public_test_overlap", "runtime_retrieval_allowed", "sft_eligible", "lora_eligible", "model_rewrite_allowed", "model_weights_update_allowed"):
            if row.get(key) is not False:
                raise ValueError(f"Reserved source {source_id} has unsafe or inconsistent {key}.")
        if row.get("domain") not in {"tanakh", "gemara_bavli", "gemara_yerushalmi", "shulchan_aruch"}:
            raise ValueError(f"Reserved source {source_id} is not in the Stage C domain scope.")
        gram_rows = row.get("normalized_24gram_sha256s")
        if not isinstance(gram_rows, list) or not gram_rows:
            raise ValueError(f"Reserved source {source_id} lacks normalized 24-gram reservation hashes.")
        for gram in gram_rows:
            gram = str(gram).lower()
            if len(gram) != 64 or any(ch not in "0123456789abcdef" for ch in gram):
                raise ValueError(f"Reserved source {source_id} has an invalid 24-gram hash.")
            source_gram_hash_to_ids[gram].add(source_id)
        source_ids.add(source_id)
        stagec_source_ids.add(source_id)
        source_hashes[digest] = row

    for index, row in enumerate(out_of_scope_sources, 1):
        if not isinstance(row, dict):
            raise ValueError(f"Out-of-scope reserved source {index} is not an object.")
        source_id = str(row.get("source_id", "")).strip()
        digest = str(row.get("source_text_sha256", "")).lower()
        if not source_id or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
            raise ValueError(f"Out-of-scope source {index} has an invalid ID or SHA-256.")
        if source_id in source_ids or digest in source_hashes:
            raise ValueError("Global reserved source IDs and source hashes must be unique.")
        if row.get("domain") != "rambam":
            raise ValueError(f"Out-of-scope source {source_id} must be a Rambam source.")
        if row.get("permission_status") != "approved" or row.get("usage_scope") != "private_blind_evaluation_only":
            raise ValueError(f"Out-of-scope source {source_id} lacks separate private blind permission.")
        if row.get("private_blind_holdout_eligible") is not True or row.get("independent_metric_eligible") is not True:
            raise ValueError(f"Out-of-scope source {source_id} is not eligible for independent holdout.")
        for key in ("public_test_overlap", "runtime_retrieval_allowed", "sft_eligible", "lora_eligible", "model_rewrite_allowed", "model_weights_update_allowed"):
            if row.get(key) is not False:
                raise ValueError(f"Out-of-scope source {source_id} has unsafe or inconsistent {key}.")
        gram_rows = row.get("normalized_24gram_sha256s")
        if not isinstance(gram_rows, list) or not gram_rows:
            raise ValueError(f"Out-of-scope source {source_id} lacks normalized 24-gram hashes.")
        for gram in gram_rows:
            gram = str(gram).lower()
            if len(gram) != 64 or any(ch not in "0123456789abcdef" for ch in gram):
                raise ValueError(f"Out-of-scope source {source_id} has an invalid 24-gram hash.")
            source_gram_hash_to_ids[gram].add(source_id)
        source_ids.add(source_id)
        out_of_scope_source_ids.add(source_id)
        source_hashes[digest] = row

    excerpt_hashes: dict[str, str] = {}
    for index, row in enumerate(excerpts, 1):
        if not isinstance(row, dict):
            raise ValueError(f"Legacy excerpt reservation {index} is not an object.")
        question_id = str(row.get("question_id", "")).strip()
        digest = str(row.get("normalized_text_sha256", "")).lower()
        if not question_id or len(digest) != 64 or any(ch not in "0123456789abcdef" for ch in digest):
            raise ValueError(f"Legacy excerpt reservation {index} has an invalid ID or hash.")
        if question_id in excerpt_hashes.values() or digest in excerpt_hashes:
            raise ValueError("Legacy excerpt question IDs and normalized hashes must be unique.")
        excerpt_hashes[digest] = question_id
    policy = doc.get("policy")
    if not isinstance(policy, dict) or policy.get("plan_only_required") is not True:
        raise ValueError("Reserved-holdout manifest must require plan-only mode.")
    for key in ("emit_public_blind_questions", "emit_answer_key", "answer_key_opened", "training_authorized", "weights_update_authorized"):
        if policy.get(key) is not False:
            raise ValueError(f"Reserved-holdout manifest must keep {key}=false.")
    return {
        "manifest_id": doc.get("manifest_id"),
        "sources_by_hash": source_hashes,
        "source_gram_hash_to_ids": source_gram_hash_to_ids,
        "source_ids": sorted(source_ids),
        "stagec_source_ids": sorted(stagec_source_ids),
        "out_of_scope_source_ids": sorted(out_of_scope_source_ids),
        "excerpt_hashes": excerpt_hashes,
        "counts": counts,
    }


def build(
    input_jsonl: Path,
    out: Path,
    seed: int = 42,
    reserved_holdout_manifest: Path | None = None,
    plan_only: bool = False,
) -> dict[str, Any]:
    if not plan_only:
        raise ValueError("This WS2 candidate is plan-only. Full build, blind questions, and answer-key creation are disabled.")
    if reserved_holdout_manifest is None:
        raise ValueError("A hash-only reserved-holdout manifest is required.")
    holdout = _load_reserved_holdout_manifest(reserved_holdout_manifest)
    if out.exists() and any(out.iterdir()):
        raise ValueError("Plan-only output directory must be absent or empty; refusing to overwrite existing artifacts.")
    rows = _load_jsonl(input_jsonl)
''',
        "plan-only build entrypoint",
    )
    source = replace_once(
        source,
        '''    all_group_keys = sorted({g for row in deduped for g in row["duplicate_source_group_keys"]})
    components = _union_find_components(all_group_keys, duplicate_to_groups)
''',
        '''    all_group_keys = sorted({g for row in deduped for g in row["duplicate_source_group_keys"]})
    components = _union_find_components(all_group_keys, duplicate_to_groups)

    # Resolve private source holds by exact raw SHA-256 OR any normalized
    # 24-character source window. This catches an approved witness that appears
    # in a source corpus under a variant version or as a quotation in another work.
    source_group_keys_by_id: dict[str, set[str]] = {source_id: set() for source_id in holdout["source_ids"]}
    source_exact_hash_matched: set[str] = set()
    source_matched_grams: dict[str, set[str]] = defaultdict(set)
    source_hash_to_id = {
        digest: str(row["source_id"]) for digest, row in holdout["sources_by_hash"].items()
    }
    source_gram_hash_to_ids = holdout["source_gram_hash_to_ids"]
    for row in included:
        exact_source_id = source_hash_to_id.get(row["source_text_sha256"])
        if exact_source_id:
            source_group_keys_by_id[exact_source_id].add(row["source_group_key"])
            source_exact_hash_matched.add(exact_source_id)
        normalized_text = normalized_content_for_split(row["text"])
        if len(normalized_text) >= 24:
            for index in range(len(normalized_text) - 23):
                gram_digest = sha256(normalized_text[index:index + 24])
                matching_source_ids = source_gram_hash_to_ids.get(gram_digest, ())
                for source_id in matching_source_ids:
                    source_group_keys_by_id[source_id].add(row["source_group_key"])
                    source_matched_grams[source_id].add(gram_digest)
    missing_sources = sorted(
        source_id
        for source_id in holdout["stagec_source_ids"]
        if not source_group_keys_by_id[source_id]
    )
    if missing_sources:
        raise ValueError(
            "Reserved private source has no exact or normalized 24-gram match in the included Stage C corpus: "
            + repr(missing_sources)
        )
    reserved_source_group_keys: set[str] = set()
    source_reservation_matches = []
    for source_id in holdout["source_ids"]:
        group_keys = source_group_keys_by_id[source_id]
        reserved_source_group_keys.update(group_keys)
        is_stagec_source = source_id in holdout["stagec_source_ids"]
        source_reservation_matches.append({
            "source_id": source_id,
            "in_stagec_corpus_scope": is_stagec_source,
            "exact_sha256_matched": source_id in source_exact_hash_matched,
            "normalized_24gram_match_count": len(source_matched_grams.get(source_id, set())),
            "matched_source_group_count": len(group_keys),
            "match_basis": (
                "exact_sha256_and_normalized_24gram"
                if source_id in source_exact_hash_matched and source_matched_grams.get(source_id)
                else "exact_sha256"
                if source_id in source_exact_hash_matched
                else "normalized_24gram_only"
                if source_matched_grams.get(source_id)
                else "not_present_in_included_stagec_corpus"
            ),
        })

    missing_excerpts = sorted(set(holdout["excerpt_hashes"]) - set(normalized_content_to_groups))
    if missing_excerpts:
        raise ValueError(f"Legacy public excerpt hash(es) missing from the included Stage C corpus: {missing_excerpts}")
    reserved_excerpt_group_keys: set[str] = set()
    for digest in holdout["excerpt_hashes"]:
        reserved_excerpt_group_keys.update(normalized_content_to_groups[digest])

    reserved_group_keys = reserved_source_group_keys | reserved_excerpt_group_keys
    unknown_reserved_groups = reserved_group_keys - set(components)
    if unknown_reserved_groups:
        raise ValueError(f"Reserved source group(s) were not included in split components: {sorted(unknown_reserved_groups)}")
    reserved_components = {components[key] for key in reserved_group_keys}
    if not reserved_components:
        raise ValueError("Reserved-holdout resolution produced no components.")
''',
        "reserved component resolution",
    )
    source = replace_once(
        source,
        '''        split_by_component[component] = forced
    for row in deduped:
''',
        '''        split_by_component[component] = forced
    conflicting_reserved_forced = {
        component: sorted(forced_by_component.get(component, set()))
        for component in reserved_components
        if forced_by_component.get(component)
    }
    if conflicting_reserved_forced:
        raise ValueError(f"Reserved holdout components also have forced public split assignments: {conflicting_reserved_forced}")
    for component in reserved_components:
        split_by_component[component] = "reserved_holdout"
    for row in deduped:
''',
        "reserved split override",
    )
    source = replace_once(
        source,
        '''    partitions: dict[str, list[dict[str, Any]]] = {k: [] for k in ("train", "validation", "test")}
''',
        '''    partitions: dict[str, list[dict[str, Any]]] = {k: [] for k in ("train", "validation", "test", "reserved_holdout")}
''',
        "reserved partition",
    )
    source = replace_once(
        source,
        '''    for name in partitions:
        partitions[name].sort(key=lambda r: (r["domain"], r["reference"], r["record_id"]))

    # Provenance-preserving text corpus. The text and source location stay paired.
''',
        '''    for name in partitions:
        partitions[name].sort(key=lambda r: (r["domain"], r["reference"], r["record_id"]))

    public_splits = ("train", "validation", "test")
    public_normalized_hashes = {
        split: {sha256(normalized_content_for_split(row["text"])) for row in partitions[split]}
        for split in public_splits
    }
    public_source_hashes = {
        split: {row["source_text_sha256"] for row in partitions[split]}
        for split in public_splits
    }
    public_excerpt_leakage = {
        split: len(set(holdout["excerpt_hashes"]) & public_normalized_hashes[split])
        for split in public_splits
    }
    public_source_leakage = {
        split: len(set(holdout["sources_by_hash"]) & public_source_hashes[split])
        for split in public_splits
    }
    reserved_source_component_ids = {
        sha256(components[key])[:20] for key in reserved_source_group_keys
    }
    public_source_component_leakage = {
        split: len(
            {row["split_component_id"] for row in partitions[split]}
            & reserved_source_component_ids
        )
        for split in public_splits
    }
    if (
        any(public_excerpt_leakage.values())
        or any(public_source_leakage.values())
        or any(public_source_component_leakage.values())
    ):
        raise RuntimeError("A reserved holdout source or legacy public excerpt entered a public split.")
    for left, right in (("train", "validation"), ("train", "test"), ("validation", "test")):
        if public_normalized_hashes[left] & public_normalized_hashes[right]:
            raise RuntimeError(f"Normalized-content leakage remains between {left} and {right}.")

    split_counts = {k: Counter(r["domain"] for r in v) for k, v in partitions.items()}
    group_counts = {k: len({r["split_component_id"] for r in v}) for k, v in partitions.items()}

    # Count each connected component and its records by the exact domain-set
    # stratum used by _assign_splits. Counts are based on final destinations,
    # after explicit forced_split rules and reserved-holdout overrides.
    component_record_counts = Counter(
        components[row["source_group_key"]] for row in deduped
    )
    components_by_stratum: dict[str, list[str]] = defaultdict(list)
    for component, domains in component_domains.items():
        components_by_stratum["+".join(sorted(domains))].append(component)

    domain_set_strata = []
    sparse_mixed_fallback_totals = Counter()
    for stratum, stratum_components in sorted(components_by_stratum.items()):
        stratum_components = sorted(stratum_components)
        domains = sorted(component_domains[stratum_components[0]])
        stratum_component_splits = Counter(
            split_by_component[component] for component in stratum_components
        )
        stratum_record_splits = Counter()
        for component in stratum_components:
            stratum_record_splits[split_by_component[component]] += component_record_counts[component]

        sparse_mixed = len(stratum_components) < 3 and "+" in stratum
        fallback_train_components = [
            component
            for component in stratum_components
            if sparse_mixed
            and split_by_component[component] == "train"
            and component not in forced_by_component
            and component not in reserved_components
        ]
        sparse_mixed_reserved_components = [
            component for component in stratum_components
            if sparse_mixed and component in reserved_components
        ]
        sparse_mixed_forced_components = [
            component for component in stratum_components
            if sparse_mixed and component in forced_by_component
        ]
        fallback_train_records = sum(
            component_record_counts[component] for component in fallback_train_components
        )
        sparse_mixed_fallback_totals["strata_count"] += int(sparse_mixed)
        sparse_mixed_fallback_totals["candidate_component_count"] += (
            len(stratum_components) if sparse_mixed else 0
        )
        sparse_mixed_fallback_totals["candidate_record_count"] += (
            sum(component_record_counts[component] for component in stratum_components)
            if sparse_mixed else 0
        )
        sparse_mixed_fallback_totals["fallback_train_component_count"] += len(fallback_train_components)
        sparse_mixed_fallback_totals["fallback_train_record_count"] += fallback_train_records
        sparse_mixed_fallback_totals["reserved_component_count"] += len(sparse_mixed_reserved_components)
        sparse_mixed_fallback_totals["explicit_forced_component_count"] += len(sparse_mixed_forced_components)

        domain_set_strata.append({
            "stratum_key": stratum,
            "domains": domains,
            "component_count": len(stratum_components),
            "deduplicated_record_count": sum(
                component_record_counts[component] for component in stratum_components
            ),
            "components_by_final_split": {
                split: stratum_component_splits.get(split, 0)
                for split in ("train", "validation", "test", "reserved_holdout")
            },
            "records_by_final_split": {
                split: stratum_record_splits.get(split, 0)
                for split in ("train", "validation", "test", "reserved_holdout")
            },
            "sparse_mixed_domain_fallback_applies": sparse_mixed,
            "sparse_mixed_domain_fallback_train_component_count": len(fallback_train_components),
            "sparse_mixed_domain_fallback_train_record_count": fallback_train_records,
            "sparse_mixed_domain_reserved_component_count": len(sparse_mixed_reserved_components),
            "sparse_mixed_domain_explicit_forced_component_count": len(sparse_mixed_forced_components),
        })

    sparse_mixed_fallback_summary = {
        key: int(sparse_mixed_fallback_totals[key])
        for key in (
            "strata_count",
            "candidate_component_count",
            "candidate_record_count",
            "fallback_train_component_count",
            "fallback_train_record_count",
            "reserved_component_count",
            "explicit_forced_component_count",
        )
    }
    plan = {
        "schema_version": "stagec-reserved-holdout-plan-v1",
        "plan_only": True,
        "manifest_id": holdout["manifest_id"],
        "seed": seed,
        "included_deduplicated_records": len(deduped),
        "split_record_counts": {k: len(v) for k, v in partitions.items()},
        "split_source_group_component_counts": group_counts,
        "included_counts_by_domain_and_split": {
            split: dict(sorted(counts.items())) for split, counts in split_counts.items()
        },
        "record_fields_by_public_split": {
            split: sorted(partitions[split][0].keys()) if partitions[split] else []
            for split in public_splits
        },
        "record_field_types_by_public_split": {
            split: {
                key: type(partitions[split][0][key]).__name__
                for key in sorted(partitions[split][0].keys())
                if key not in {"text", "source_text", "content", "answer", "target_text"}
            } if partitions[split] else {}
            for split in public_splits
        },
        "domain_set_strata": domain_set_strata,
        "sparse_mixed_domain_fallback_summary": sparse_mixed_fallback_summary,
        "reserved_holdout_source_ids": holdout["source_ids"],
        "reserved_holdout_source_count": len(holdout["source_ids"]),
        "stagec_reserved_source_count": len(holdout["stagec_source_ids"]),
        "out_of_scope_rambam_source_count": len(holdout["out_of_scope_source_ids"]),
        "out_of_scope_rambam_sources_present_in_stagec_corpus": sum(
            1 for source_id in holdout["out_of_scope_source_ids"]
            if source_group_keys_by_id[source_id]
        ),
        "matched_legacy_public_excerpt_question_ids": sorted(holdout["excerpt_hashes"].values()),
        "legacy_public_excerpt_reservation_count": len(holdout["excerpt_hashes"]),
        "reserved_source_component_count": len({components[key] for key in reserved_source_group_keys}),
        "source_reservation_matches": source_reservation_matches,
        "public_split_reserved_source_component_leakage": public_source_component_leakage,
        "reserved_excerpt_component_count": len({components[key] for key in reserved_excerpt_group_keys}),
        "reserved_holdout_component_count": len(reserved_components),
        "reserved_holdout_record_count": len(partitions["reserved_holdout"]),
        "public_split_reserved_source_hash_leakage": public_source_leakage,
        "public_split_legacy_excerpt_hash_leakage": public_excerpt_leakage,
        "public_split_normalized_content_leakage": {
            "train_validation": len(public_normalized_hashes["train"] & public_normalized_hashes["validation"]),
            "train_test": len(public_normalized_hashes["train"] & public_normalized_hashes["test"]),
            "validation_test": len(public_normalized_hashes["validation"] & public_normalized_hashes["test"]),
        },
        "public_blind_questions_created": False,
        "answer_key_created": False,
        "answer_key_opened": False,
        "packet_created": False,
        "inference_run": False,
        "scoring_run": False,
        "training_started": False,
        "model_weights_changed": False,
        "source_texts_in_plan": False,
        "only_output_file": "reserved-holdout-plan.json",
    }
    if out.exists() and any(out.iterdir()):
        raise ValueError("Plan-only output directory became non-empty before writing.")
    out.mkdir(parents=True, exist_ok=True)
    (out / "reserved-holdout-plan.json").write_text(
        json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return plan

    # Provenance-preserving text corpus. The text and source location stay paired.
''',
        "plan-only early return",
    )
    source = replace_once(
        source,
        '''    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args()
    manifest = build(args.input, args.output, args.seed)
''',
        '''    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--reserved-holdout-manifest", type=Path, required=True)
    p.add_argument("--plan-only", action="store_true")
    args = p.parse_args()
    if not args.plan_only:
        p.error("This research candidate only supports --plan-only; full builds and blind artifact creation are disabled.")
    manifest = build(
        args.input,
        args.output,
        args.seed,
        reserved_holdout_manifest=args.reserved_holdout_manifest,
        plan_only=args.plan_only,
    )
''',
        "plan-only CLI",
    )
    old_cli_summary = '''    print(json.dumps({
        "status": "prepared",
        "records": manifest["included_deduplicated_records"],
        "split_record_counts": manifest["split_record_counts"],
        "test_questions": manifest["test_questions_count"],
        "excluded_counts": manifest["excluded_counts"],
        "leakage": manifest["split_text_leakage_counts"],
        "training_started": False,
    }, ensure_ascii=False, indent=2))
'''
    new_cli_summary = '''    print(json.dumps({
        "status": "plan_only",
        "plan_path": str(args.output / "reserved-holdout-plan.json"),
        "split_record_counts": manifest["split_record_counts"],
        "reserved_holdout_source_count": manifest["reserved_holdout_source_count"],
        "reserved_holdout_record_count": manifest["reserved_holdout_record_count"],
        "public_blind_questions_created": False,
        "answer_key_created": False,
        "training_started": False,
    }, ensure_ascii=False, indent=2))
'''
    summary_count = source.count(old_cli_summary)
    if summary_count not in {1, 2}:
        raise ValueError(f"plan-only CLI summary: expected one or two known source anchors, found {summary_count}")
    source = source.rsplit(old_cli_summary, 1)[0] + new_cli_summary + source.rsplit(old_cli_summary, 1)[1]
    return source


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--builder", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    original = args.builder.read_text(encoding="utf-8")
    patched = apply_builder(original)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(patched, encoding="utf-8")
    print("STAGEC_RESERVED_HOLDOUT_PLAN_PATCH_APPLIED")
    print(f"builder_lines={len(patched.splitlines())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
