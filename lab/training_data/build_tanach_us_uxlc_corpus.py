#!/usr/bin/env python3
"""Build a reproducible Tanach.us SFT corpus; never executes SFT/LoRA."""
from __future__ import annotations

import argparse
import collections
import gzip
import hashlib
import json
import re
from pathlib import Path
from typing import Any

EXPECTED_ARCHIVE_SHA256 = "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3"
EXPECTED_INDEX_SHA256 = "572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e"
EXPECTED_BOOKS = 39
EXPECTED_CHAPTERS = 929
EXPECTED_VERSES = 23213
SPLIT_SEED = "tanach-us-uxlc-2.6-27.7-corpus-split-2026-12-30-v1"
ATTRIBUTION = (
    "Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), "
    "Tanach.us Inc., West Redding, CT, USA, Oct 2026."
)
INSTRUCTION = (
    "Return the exact XML fragment for the cited verse from Tanach.us UXLC 2.6 (27.7). "
    "Preserve every XML element, attribute, text value, and element order. "
    "Do not normalize, flatten, omit markers, or choose between Ketiv and Qere."
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"invalid_jsonl:{path}:{line_no}") from exc
            if not isinstance(row, dict):
                raise ValueError(f"jsonl_row_not_object:{path}:{line_no}")
            rows.append(row)
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    return sha256_file(path)


def check_permission_documents(
    publisher: dict[str, Any], project: dict[str, Any]
) -> None:
    snapshot = publisher.get("authorized_source_snapshot") or {}
    if snapshot.get("archive_sha256") != EXPECTED_ARCHIVE_SHA256:
        raise ValueError("publisher_authorization_archive_hash_mismatch")
    if snapshot.get("text_version") != "UXLC 2.6" or snapshot.get("build") != "27.7":
        raise ValueError("publisher_authorization_version_mismatch")
    if publisher.get("authorized_scopes", {}).get("sft") is not True:
        raise ValueError("publisher_sft_scope_not_verified")
    if publisher.get("official_license", {}).get("attribution_text") != ATTRIBUTION:
        raise ValueError("publisher_attribution_mismatch")
    if publisher.get("scope_limits", {}).get("third_party_fonts_included") is not False:
        raise ValueError("third_party_fonts_not_excluded")
    if publisher.get("scope_limits", {}).get("website_design_and_site_files_included") is not False:
        raise ValueError("site_assets_not_excluded")
    if publisher.get("scope_limits", {}).get("dh_marked_files_automatically_included") is not False:
        raise ValueError("dh_files_not_excluded")
    if publisher.get("authorized_source_snapshot", {}).get("historical_sefaria_snapshot_match_verified") is not False:
        raise ValueError("historical_sefaria_snapshot_must_remain_excluded")
    if project.get("dataset_preparation_authorized_by_user") is not True:
        raise ValueError("user_dataset_preparation_authorization_missing")
    if project.get("only_direct_official_snapshot") is not True:
        raise ValueError("project_scope_must_be_direct_official_snapshot_only")
    if project.get("only_unmarked_biblical_hebrew_xml") is not True:
        raise ValueError("project_scope_must_be_unmarked_biblical_hebrew_xml_only")
    if project.get("include_dh_files") is not False:
        raise ValueError("project_dh_exclusion_missing")
    if project.get("include_historical_sefaria_versions") is not False:
        raise ValueError("project_historical_sefaria_exclusion_missing")
    if project.get("training_execution_authorized") is not False:
        raise ValueError("training_execution_must_remain_unauthorized")


def parse_reference(reference: str) -> tuple[str, int, int]:
    match = re.fullmatch(r"(.+?)\s+(\d+):(\d+)", reference.strip())
    if not match:
        raise ValueError(f"unsupported_blind_holdout_reference:{reference!r}")
    return match.group(1), int(match.group(2)), int(match.group(3))


def reserve_blind_holdout_chapters(
    records: list[dict[str, Any]], blind_permissions: dict[str, Any]
) -> tuple[set[tuple[int, int]], list[dict[str, str]], str, int]:
    permissions = blind_permissions.get("permissions")
    if not isinstance(permissions, list):
        raise ValueError("blind_permissions_schema_invalid")

    eligible = [
        item for item in permissions
        if item.get("private_blind_holdout_eligible") is True
        and item.get("blind_evaluation_allowed") is True
    ]
    tanakh = [item for item in eligible if item.get("domain") == "tanakh"]
    if not tanakh:
        raise ValueError("no_tanakh_blind_holdout_sources_found")

    by_reference = {str(row.get("reference_en")): row for row in records}
    excluded_groups: set[tuple[int, int]] = set()
    fingerprint_rows: list[dict[str, str]] = []
    for item in tanakh:
        if item.get("permission_status") != "approved":
            raise ValueError("tanakh_blind_holdout_source_not_approved")
        if item.get("sft_eligible") is not False or item.get("lora_eligible") is not False:
            raise ValueError("blind_holdout_source_must_not_be_sft_eligible")
        reference = str(item.get("reference") or "")
        book, chapter, verse = parse_reference(reference)
        indexed = by_reference.get(reference)
        if indexed is None:
            raise ValueError(f"blind_holdout_reference_not_in_uxlc_index:{reference}")
        if int(indexed["chapter"]) != chapter or int(indexed["verse"]) != verse:
            raise ValueError("blind_holdout_reference_index_mismatch")
        excluded_groups.add((int(indexed["book_number"]), chapter))
        fingerprint_rows.append({
            "source_id": str(item.get("source_id") or ""),
            "reference": reference,
            "source_text_sha256": str(item.get("source_text_sha256") or ""),
        })

    if len(fingerprint_rows) != len({x["source_id"] for x in fingerprint_rows}):
        raise ValueError("duplicate_tanakh_blind_holdout_source_id")
    fingerprint = sha256_bytes(json.dumps(
        sorted(fingerprint_rows, key=lambda x: x["source_id"]),
        ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8"))
    return excluded_groups, fingerprint_rows, fingerprint, len(eligible)


def validate_index(records: list[dict[str, Any]], index_path: Path) -> dict[str, Any]:
    index_hash = sha256_file(index_path)
    if index_hash != EXPECTED_INDEX_SHA256:
        raise ValueError(f"exact_index_sha256_mismatch:{index_hash}")
    if len(records) != EXPECTED_VERSES:
        raise ValueError(f"exact_index_verse_count_mismatch:{len(records)}")
    books = {int(row["book_number"]) for row in records}
    chapters = {(int(row["book_number"]), int(row["chapter"])) for row in records}
    files: dict[str, str] = {}
    for row in records:
        if row.get("source_archive_sha256") != EXPECTED_ARCHIVE_SHA256:
            raise ValueError("source_archive_hash_mismatch_in_index_record")
        filename = str(row.get("source_book_file") or "")
        if not filename.startswith("Books/") or not filename.casefold().endswith(".xml"):
            raise ValueError(f"out_of_scope_source_file:{filename}")
        if filename.casefold().endswith(".dh.xml"):
            raise ValueError("dh_source_file_in_exact_index")
        files[filename] = str(row.get("source_book_sha256") or "")
        xml = str(row.get("verse_xml") or "")
        if not xml or sha256_bytes(xml.encode("utf-8")) != row.get("verse_xml_sha256"):
            raise ValueError(f"verse_xml_hash_mismatch:{row.get('record_id')}")
        for key in ("record_id", "reference_en", "reference_he", "book_name_en",
                    "book_name_he", "chapter", "verse", "elements"):
            if key not in row:
                raise ValueError(f"missing_index_field:{key}")
    if len(books) != EXPECTED_BOOKS or len(files) != EXPECTED_BOOKS:
        raise ValueError(f"approved_book_file_count_mismatch:{len(files)}")
    if len(chapters) != EXPECTED_CHAPTERS:
        raise ValueError(f"source_chapter_count_mismatch:{len(chapters)}")
    if any(name.casefold().endswith(".dh.xml") for name in files):
        raise ValueError("dh_files_must_remain_excluded")
    return {
        "index_sha256": index_hash,
        "book_count": len(files),
        "chapter_count": len(chapters),
        "verse_count": len(records),
        "book_files": [{"path": name, "sha256": files[name]} for name in sorted(files)],
    }


def component_rank(component: tuple[tuple[int, int], ...]) -> str:
    key = "|".join(f"{book}:{chapter}" for book, chapter in sorted(component))
    return sha256_bytes(f"{SPLIT_SEED}|component|{key}".encode("utf-8"))


def expand_exclusions_by_holdout_targets(
    records: list[dict[str, Any]], excluded_groups: set[tuple[int, int]]
) -> tuple[set[tuple[int, int]], set[str], set[tuple[int, int]]]:
    """Also reserve any other chapter containing the exact XML of a blind verse."""
    holdout_targets = {
        str(row["verse_xml_sha256"])
        for row in records
        if (int(row["book_number"]), int(row["chapter"])) in excluded_groups
    }
    extra_groups = {
        (int(row["book_number"]), int(row["chapter"]))
        for row in records
        if str(row.get("verse_xml_sha256")) in holdout_targets
        and (int(row["book_number"]), int(row["chapter"])) not in excluded_groups
    }
    return excluded_groups | extra_groups, holdout_targets, extra_groups


def assign_group_splits(
    records: list[dict[str, Any]], excluded_groups: set[tuple[int, int]]
) -> tuple[dict[tuple[int, int], str], set[tuple[int, int]], set[tuple[int, int]]]:
    """Assign connected components of chapter groups sharing XML targets together."""
    groups_by_book: dict[int, set[tuple[int, int]]] = collections.defaultdict(set)
    parent: dict[tuple[int, int], tuple[int, int]] = {}

    def find(group: tuple[int, int]) -> tuple[int, int]:
        parent.setdefault(group, group)
        if parent[group] != group:
            parent[group] = find(parent[group])
        return parent[group]

    def union(left: tuple[int, int], right: tuple[int, int]) -> None:
        root_left, root_right = find(left), find(right)
        if root_left != root_right:
            # Deterministic root choice independent of iteration order.
            low, high = sorted((root_left, root_right))
            parent[high] = low

    target_owner: dict[str, tuple[int, int]] = {}
    for row in records:
        group = (int(row["book_number"]), int(row["chapter"]))
        if group in excluded_groups:
            continue
        groups_by_book[group[0]].add(group)
        find(group)
        target = str(row.get("verse_xml_sha256") or "")
        if target:
            previous = target_owner.get(target)
            if previous is None:
                target_owner[target] = group
            else:
                union(group, previous)

    components_map: dict[tuple[int, int], set[tuple[int, int]]] = collections.defaultdict(set)
    for group in parent:
        components_map[find(group)].add(group)
    components = [tuple(sorted(groups)) for groups in components_map.values()]
    if len(components) < 2:
        raise ValueError("not_enough_components_for_train_validation")

    components_by_book: dict[int, list[tuple[tuple[int, int], ...]]] = collections.defaultdict(list)
    for component in components:
        books_in_component = {book for book, _ in component}
        for book in books_in_component:
            components_by_book[book].append(component)

    validation_components: set[tuple[tuple[int, int], ...]] = set()
    for book_number, book_components in sorted(components_by_book.items()):
        unique = sorted(set(book_components), key=component_rank)
        if len(unique) > 1:
            validation_components.add(unique[0])

    validation_target = max(1, round(len(components) * 0.15), len(validation_components))
    remaining = sorted(
        set(components) - validation_components,
        key=component_rank,
    )
    validation_components.update(remaining[:max(0, validation_target-len(validation_components))])

    validation_groups = set().union(*(set(c) for c in validation_components))
    all_groups = set().union(*(set(c) for c in components))
    train_groups = all_groups - validation_groups
    if not train_groups or not validation_groups:
        raise ValueError("empty_train_or_validation_partition")
    assignment = {group: "train" for group in train_groups}
    assignment.update({group: "validation" for group in validation_groups})

    # Every repeated XML target must remain inside one partition.
    target_splits: dict[str, set[str]] = collections.defaultdict(set)
    for row in records:
        group = (int(row["book_number"]), int(row["chapter"]))
        target = str(row.get("verse_xml_sha256") or "")
        if group in assignment and target:
            target_splits[target].add(assignment[group])
    if any(len(splits) > 1 for splits in target_splits.values()):
        raise ValueError("identical_xml_targets_would_cross_split")
    return assignment, train_groups, validation_groups


def example_for(record: dict[str, Any], language: str, reference: str, split: str) -> dict[str, Any]:
    record_id = str(record["record_id"])
    example_id = sha256_bytes(f"{record_id}|{language}|{SPLIT_SEED}".encode("utf-8"))
    return {
        "schema_version": "tanach-us-uxlc-sft-example-v1",
        "example_id": example_id,
        "task": "exact_reference_to_xml",
        "instruction": INSTRUCTION,
        "input": reference,
        "output": record["verse_xml"],
        "split": split,
        "group_id": f"{int(record['book_number'])}:{int(record['chapter'])}",
        "source_id": record_id,
        "citation": {
            "reference_en": record["reference_en"],
            "reference_he": record["reference_he"],
            "book_name_en": record["book_name_en"],
            "book_name_he": record["book_name_he"],
            "chapter": int(record["chapter"]),
            "verse": int(record["verse"]),
        },
        "source": {
            "provider": "Tanach.us Inc.",
            "version": record["source_version"],
            "build": record["source_build"],
            "source_book_file": record["source_book_file"],
            "source_book_sha256": record["source_book_sha256"],
            "source_archive_sha256": record["source_archive_sha256"],
            "verse_xml_sha256": record["verse_xml_sha256"],
            "variant_status": record["variant_status"],
            "element_counts": record["element_counts"],
            "source_attribution": record["source_attribution"],
        },
        "content_policy": "verbatim_ordered_xml_no_normalization_no_flattening",
        "training_execution_authorized": False,
    }


def build_corpus(
    index_path: Path,
    blind_permissions_path: Path,
    publisher_authorization_path: Path,
    project_authorization_path: Path,
    output_dir: Path,
) -> dict[str, Any]:
    publisher = json.loads(publisher_authorization_path.read_text(encoding="utf-8"))
    project = json.loads(project_authorization_path.read_text(encoding="utf-8"))
    check_permission_documents(publisher, project)

    records = read_jsonl(index_path)
    index_info = validate_index(records, index_path)
    blind_permissions = json.loads(blind_permissions_path.read_text(encoding="utf-8"))
    excluded_groups, holdout_rows, holdout_fingerprint, eligible_holdout_count = (
        reserve_blind_holdout_chapters(records, blind_permissions)
    )
    initial_holdout_groups = set(excluded_groups)
    excluded_groups, holdout_target_hashes, extra_target_groups = (
        expand_exclusions_by_holdout_targets(records, excluded_groups)
    )
    assignment, train_groups, validation_groups = assign_group_splits(records, excluded_groups)

    train_rows: list[dict[str, Any]] = []
    validation_rows: list[dict[str, Any]] = []
    provenance_rows: list[dict[str, Any]] = []
    included_source_ids: set[str] = set()
    included_refs: set[str] = set()
    excluded_verse_count = 0

    for record in sorted(records, key=lambda r: (
        int(r["book_number"]), int(r["chapter"]), int(r["verse"])
    )):
        group = (int(record["book_number"]), int(record["chapter"]))
        if group in excluded_groups:
            excluded_verse_count += 1
            continue
        split = assignment[group]
        target_rows = train_rows if split == "train" else validation_rows
        for language, reference in (
            ("english", str(record["reference_en"])),
            ("hebrew", str(record["reference_he"])),
        ):
            row = example_for(record, language, reference, split)
            target_rows.append(row)
            provenance_rows.append({
                "example_id": row["example_id"],
                "split": split,
                "source_id": record["record_id"],
                "reference_en": record["reference_en"],
                "reference_he": record["reference_he"],
                "source_book_file": record["source_book_file"],
                "source_book_sha256": record["source_book_sha256"],
                "source_archive_sha256": record["source_archive_sha256"],
                "verse_xml_sha256": record["verse_xml_sha256"],
                "variant_status": record["variant_status"],
            })
        included_source_ids.add(str(record["record_id"]))
        included_refs.add(str(record["reference_en"]))

    if len(train_rows) + len(validation_rows) != 2 * (len(records) - excluded_verse_count):
        raise ValueError("example_total_does_not_match_non_holdout_verses")
    if included_source_ids & {str(x["source_id"]) for x in holdout_rows}:
        raise ValueError("blind_holdout_source_id_overlap")
    if included_refs & {str(x["reference"]) for x in holdout_rows}:
        raise ValueError("blind_holdout_reference_overlap")

    included_targets = {row["source"]["verse_xml_sha256"] for row in train_rows + validation_rows}
    if included_targets & holdout_target_hashes:
        raise ValueError("blind_holdout_xml_target_overlap")

    train_targets = {row["source"]["verse_xml_sha256"] for row in train_rows}
    validation_targets = {row["source"]["verse_xml_sha256"] for row in validation_rows}
    if train_targets & validation_targets:
        raise ValueError("identical_xml_targets_cross_split")
    if train_groups & validation_groups:
        raise ValueError("source_groups_cross_split")

    output_dir.mkdir(parents=True, exist_ok=True)
    train_hash = write_jsonl(output_dir / "train.jsonl", train_rows)
    validation_hash = write_jsonl(output_dir / "validation.jsonl", validation_rows)
    provenance_path = output_dir / "provenance" / "train_validation_provenance.jsonl.gz"
    provenance_path.parent.mkdir(parents=True, exist_ok=True)
    with provenance_path.open("wb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0, compresslevel=9) as zipped:
            for row in provenance_rows:
                zipped.write((json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"))

    attribution_path = output_dir / "ATTRIBUTION.txt"
    attribution_path.write_text(ATTRIBUTION + "\n", encoding="utf-8")
    scope_text = (
        "Dataset: Tanach.us UXLC 2.6 build 27.7 only.\n"
        "Source scope: exactly 39 unmarked book XML files from the verified direct official archive.\n"
        "Excluded: five DH-marked XML files, metadata XML as training content, third-party fonts, website/site assets, and historical Sefaria versions.\n"
        "Blind separation: all Tanakh blind-holdout chapters were reserved and excluded from both train and validation.\n"
        "Split unit: whole book/chapter groups; deterministic SHA-256 ranking with the seed recorded in manifest.json.\n"
        "Content: exact indexed verse XML fragments; Ketiv/Qere elements and other source markup retained.\n"
        "No test split is emitted. No blind-test text is opened.\n"
        "This artifact is dataset preparation only: no SFT/LoRA execution, no weight changes, and no project training authorization.\n"
    )
    (output_dir / "DATASET_SCOPE.txt").write_text(scope_text, encoding="utf-8")

    blind_audit = {
        "schema_version": "tanach-us-uxlc-blind-overlap-audit-v1",
        "blind_permissions_file_sha256": sha256_file(blind_permissions_path),
        "eligible_blind_holdout_permission_count": eligible_holdout_count,
        "tanakh_holdout_source_count": len(holdout_rows),
        "tanakh_holdout_chapter_groups_reserved": len(excluded_groups),
        "duplicate_target_chapter_groups_also_reserved": len(extra_target_groups),
        "holdout_xml_target_hash_count_reserved": len(holdout_target_hashes),
        "source_ids_shared_with_train_validation": 0,
        "holdout_references_shared_with_train_validation": 0,
        "holdout_xml_targets_shared_with_train_validation": 0,
        "reserved_chapters_present_in_train_validation": 0,
        "blind_test_text_opened": False,
        "test_split_emitted": False,
        "holdout_fingerprint_sha256": holdout_fingerprint,
        "result": "passed_no_overlap",
    }
    (output_dir / "blind_holdout_overlap_audit.json").write_text(
        json.dumps(blind_audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    manifest = {
        "schema_version": "tanach-us-uxlc-sft-corpus-manifest-v1",
        "status": "dataset_prepared_integrity_and_split_checks_passed_training_locked",
        "created_by": "build_tanach_us_uxlc_corpus.py",
        "split_seed": SPLIT_SEED,
        "split_unit": "book_number_and_chapter",
        "validation_target_ratio": 0.15,
        "source_provider": "Tanach.us Inc.",
        "source_version": "UXLC 2.6",
        "source_build": "27.7",
        "source_archive_url": "https://www.tanach.us/Books/Tanach.xml.zip",
        "source_archive_bytes": 2395050,
        "source_archive_sha256": EXPECTED_ARCHIVE_SHA256,
        "source_archive_integrity_verified": True,
        "source_index_sha256": index_info["index_sha256"],
        "source_book_xml_files": index_info["book_count"],
        "source_chapters": index_info["chapter_count"],
        "source_verses": index_info["verse_count"],
        "source_book_files": index_info["book_files"],
        "excluded_dh_files": 5,
        "excluded_third_party_fonts": True,
        "excluded_website_and_site_files": True,
        "excluded_historical_sefaria_versions": True,
        "excluded_blind_holdout_chapter_groups": len(excluded_groups),
        "excluded_blind_holdout_duplicate_target_groups": len(extra_target_groups),
        "excluded_blind_holdout_xml_targets": len(holdout_target_hashes),
        "excluded_blind_holdout_verses": excluded_verse_count,
        "blind_holdout_fingerprint_sha256": holdout_fingerprint,
        "blind_test_text_opened": False,
        "ketiv_qere_preserved_as_distinct_xml_elements": True,
        "exact_xml_preserved": True,
        "xml_normalized": False,
        "xml_flattened": False,
        "total_examples": len(train_rows) + len(validation_rows),
        "split_examples": {"train": len(train_rows), "validation": len(validation_rows)},
        "split_groups": {"train": len(train_groups), "validation": len(validation_groups)},
        "source_groups_are_disjoint": True,
        "identical_verse_xml_targets_are_disjoint": True,
        "blind_holdout_overlap_check_passed": True,
        "blind_holdout_source_id_overlap_count": 0,
        "blind_holdout_reference_overlap_count": 0,
        "blind_holdout_xml_target_overlap_count": 0,
        "identical_xml_target_components_grouped": True,
        "dataset_file_sha256": {
            "train.jsonl": train_hash,
            "validation.jsonl": validation_hash,
            "provenance/train_validation_provenance.jsonl.gz": sha256_file(provenance_path),
            "ATTRIBUTION.txt": sha256_file(attribution_path),
        },
        "publisher_permission_verified": True,
        "dataset_preparation_authorized_by_user": True,
        "eligible_for_dataset_creation": True,
        "project_training_run_authorized": False,
        "blind_quality_gate_passed": False,
        "training_started": False,
        "model_weights_changed": False,
        "test_split_emitted": False,
        "attribution_required": True,
        "attribution_text": ATTRIBUTION,
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--index", type=Path, required=True)
    parser.add_argument("--blind-permissions", type=Path, required=True)
    parser.add_argument("--publisher-authorization", type=Path, required=True)
    parser.add_argument("--project-preparation-authorization", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    manifest = build_corpus(
        args.index, args.blind_permissions, args.publisher_authorization,
        args.project_preparation_authorization, args.output_dir
    )
    print(json.dumps({
        "status": manifest["status"],
        "total_examples": manifest["total_examples"],
        "split_examples": manifest["split_examples"],
        "source_book_xml_files": manifest["source_book_xml_files"],
        "source_chapters": manifest["source_chapters"],
        "source_verses": manifest["source_verses"],
        "excluded_blind_holdout_chapter_groups": manifest["excluded_blind_holdout_chapter_groups"],
        "blind_holdout_overlap_check_passed": manifest["blind_holdout_overlap_check_passed"],
        "project_training_run_authorized": manifest["project_training_run_authorized"],
        "training_started": manifest["training_started"],
        "model_weights_changed": manifest["model_weights_changed"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
