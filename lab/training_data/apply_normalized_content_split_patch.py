#!/usr/bin/env python3
"""Apply the proposed global normalized split-grouping change to isolated Stage C copies.

This is a research-branch patch applier. It never writes to the Stage C checkout.
"""
from __future__ import annotations

import argparse
from pathlib import Path


def replace_once(value: str, old: str, new: str, label: str) -> str:
    count = value.count(old)
    if count != 1:
        raise ValueError(f"{label}: expected exactly one patch target, found {count}")
    return value.replace(old, new, 1)


def apply_builder(source: str) -> str:
    source = replace_once(source, "import hashlib\n", "import hashlib\nimport html\n", "html import")
    source = replace_once(
        source,
        '''def nfc_space(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", str(text)).split())


''',
        '''def nfc_space(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", str(text)).split())


def normalized_content_for_split(text: str) -> str:
    """Normalize for split isolation, matching the independent collision audit."""
    value = html.unescape(unicodedata.normalize("NFKC", str(text))).lower()
    chars: list[str] = []
    for char in value:
        category = unicodedata.category(char)
        if category.startswith("M"):
            continue
        if category.startswith("P") or category.startswith("S"):
            chars.append(" ")
        else:
            chars.append(char)
    normalized = " ".join("".join(chars).split())
    if not normalized:
        raise ValueError("Source text is empty after normalized split-isolation cleaning")
    return normalized


''',
        "normalized content helper",
    )
    source = replace_once(
        source,
        '''    # Exact duplicate removal within top-level domain. When duplicates point to
    # different source groups, keep their groups linked to one split component.
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
''',
        '''    # Link normalized content globally for split assignment only; do not merge source records.
    normalized_content_to_groups: dict[str, set[str]] = defaultdict(set)
    for row in included:
        normalized_text = normalized_content_for_split(row["text"])
        normalized_content_to_groups[sha256(normalized_text)].add(row["source_group_key"])

    # Exact duplicate removal within top-level domain. When duplicates point to
    # different source groups, keep their groups linked to one split component.
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
''',
        "global content grouping",
    )
    source = replace_once(
        source,
        '''    all_group_keys = sorted({g for row in deduped for g in row["duplicate_source_group_keys"]})
    components = _union_find_components(all_group_keys, duplicate_to_groups)
''',
        '''    # Link all groups that share normalized content across works, references, and domains.
    for normalized_digest, source_groups in normalized_content_to_groups.items():
        duplicate_to_groups["normalized-content:" + normalized_digest].update(source_groups)

    all_group_keys = sorted({g for row in deduped for g in row["duplicate_source_group_keys"]})
    components = _union_find_components(all_group_keys, duplicate_to_groups)
''',
        "union-find global linking",
    )
    source = replace_once(
        source,
        '''        if count < 3:
            raise ValueError(f"Not enough independent source groups in stratum {stratum}: {count}")
''',
        '''        if count < 3:
            if "+" in stratum:
                # Sparse mixed-domain components cannot be split into three meaningful sets.
                # Keep them in train unless an explicit forced split applies later.
                for component in values:
                    result[component] = "train"
                continue
            raise ValueError(f"Not enough independent source groups in stratum {stratum}: {count}")
''',
        "small mixed-domain strata",
    )
    source = replace_once(
        source,
        '''    if any(leakage.values()):
        raise RuntimeError(f"Text leakage across partitions: {leakage}")
''',
        '''    if any(leakage.values()):
        raise RuntimeError(f"Raw exact-text leakage across partitions: {leakage}")

    split_normalized_text_hashes = {
        split: {sha256(normalized_content_for_split(row["text"])) for row in split_rows}
        for split, split_rows in partitions.items()
    }
    normalized_leakage = {
        "train_validation": len(split_normalized_text_hashes["train"] & split_normalized_text_hashes["validation"]),
        "train_test": len(split_normalized_text_hashes["train"] & split_normalized_text_hashes["test"]),
        "validation_test": len(split_normalized_text_hashes["validation"] & split_normalized_text_hashes["test"]),
    }
    if any(normalized_leakage.values()):
        raise RuntimeError(f"Normalized-content leakage across partitions: {normalized_leakage}")
''',
        "normalized leakage assertion",
    )
    source = replace_once(
        source,
        '''        "split_text_leakage_counts": leakage,
        "test_partition_reserved": True,
''',
        '''        "split_text_leakage_counts": leakage,
        "split_normalized_content_leakage_counts": normalized_leakage,
        "normalized_content_grouping": {
            "algorithm": "NFKC; HTML entity decode; lowercase; remove Unicode Mark; punctuation/symbols to spaces; collapse whitespace; SHA-256",
            "scope": "global across works, references, and top-level domains",
            "purpose": "link source groups before split assignment; preserve source records and provenance",
            "small_mixed_domain_strata_policy": "train_only_when_fewer_than_three_independent_components",
            "exact_text_deduplication_policy_unchanged": True,
        },
        "test_partition_reserved": True,
''',
        "manifest",
    )
    return source


def apply_tests(tests: str) -> str:
    tests = replace_once(tests, "import json\n", "import gzip\nimport json\n", "gzip import")
    tests = replace_once(
        tests,
        "from build_torah_corpora import build, derive_reference, WIKISOURCE_CHOSHEN, _group_key\\n",
        "from build_torah_corpora import build, derive_reference, WIKISOURCE_CHOSHEN, _group_key, _assign_splits\\n",
        "split helper import",
    )
    tests = replace_once(
        tests,
        '''    def test_wikisource_replacements_use_cc_by_sa_and_distinct_references(self):
''',
        '''    def test_sparse_mixed_domain_strata_fall_back_to_train(self):
        groups = {
            "component-a": {"Torah", "Gemara"},
            "component-b": {"Torah", "Gemara"},
        }
        self.assertEqual(_assign_splits(groups, seed=17), {
            "component-a": "train",
            "component-b": "train",
        })

    def test_sparse_single_domain_strata_still_fail_closed(self):
        groups = {
            "component-a": {"Torah"},
            "component-b": {"Torah"},
        }
        with self.assertRaisesRegex(ValueError, "Not enough independent source groups"):
            _assign_splits(groups, seed=17)

    def test_three_mixed_domain_components_can_populate_all_splits(self):
        groups = {
            "component-a": {"Torah", "Gemara"},
            "component-b": {"Torah", "Gemara"},
            "component-c": {"Torah", "Gemara"},
        }
        assigned = _assign_splits(groups, seed=17)
        self.assertEqual(set(assigned.values()), {"train", "validation", "test"})

    def test_global_normalized_duplicates_share_one_split_without_losing_references(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            inp = self.make_fixture(root)
            rows = [json.loads(line) for line in inp.read_text(encoding="utf-8").splitlines() if line.strip()]
            tanakh_structure = {"schema_status": "single_jagged_array_node", "jagged_array_nodes": [{"depth": 2, "section_names": ["Chapter", "Verse"], "address_types": ["Perek", "Pasuk"]}]}
            bavli_structure = {"schema_status": "single_jagged_array_node", "jagged_array_nodes": [{"depth": 2, "section_names": ["Daf", "Line"], "address_types": ["Talmud", "Integer"]}]}
            rows.append(source_row("Tanakh", "Genesis", "בְּרֵאשִׁ֖ית, בָּרָא", [6, 0], tanakh_structure))
            rows.append(source_row("Gemara Bavli", "Yoma", "בראשית ברא", [6, 0], bavli_structure))
            inp.write_text("".join(json.dumps(row, ensure_ascii=False) + "\\n" for row in rows), encoding="utf-8")

            out = root / "out"
            manifest = build(inp, out, seed=17)
            self.assertEqual(manifest["split_normalized_content_leakage_counts"], {
                "train_validation": 0, "train_test": 0, "validation_test": 0,
            })
            emitted = []
            for split in ("train", "validation"):
                with gzip.open(out / "train_validation" / f"{split}.jsonl.gz", "rt", encoding="utf-8") as handle:
                    emitted.extend(json.loads(line) for line in handle if line.strip())
            with (out / "blind_test_questions" / "questions.jsonl").open(encoding="utf-8") as handle:
                question_rows = [json.loads(line) for line in handle if line.strip()]
            matches = [row for row in emitted if row["text"] in {"בְּרֵאשִׁ֖ית, בָּרָא", "בראשית ברא"}]
            test_excerpts = [q for q in question_rows if q["question_type"] == "reference_lookup_exact_excerpt" and q["question"].split("\\n", 1)[-1] in {"בְּרֵאשִׁ֖ית, בָּרָא", "בראשית ברא"}]
            self.assertEqual(len(matches) + len(test_excerpts), 2)
            self.assertIn(len(matches), {0, 2})
            self.assertIn(len(test_excerpts), {0, 2})
            self.assertFalse(matches and test_excerpts, "normalized duplicate pair crossed the test boundary")
            if matches:
                self.assertEqual(len({row["split"] for row in matches}), 1)
                self.assertEqual({row["reference"] for row in matches}, {"Genesis 7.1", "Yoma 4a.1"})

    def test_wikisource_replacements_use_cc_by_sa_and_distinct_references(self):
''',
        "normalized duplicate regression test",
    )
    return tests


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--builder", type=Path, required=True)
    parser.add_argument("--tests", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    builder = apply_builder(args.builder.read_text(encoding="utf-8"))
    tests = apply_tests(args.tests.read_text(encoding="utf-8"))
    (args.output_dir / "build_torah_corpora.py").write_text(builder, encoding="utf-8")
    (args.output_dir / "test_build_torah_corpora.py").write_text(tests, encoding="utf-8")
    print("PATCH_APPLIED_TO_ISOLATED_COPY")
    print(f"builder_lines={len(builder.splitlines())}")
    print(f"test_lines={len(tests.splitlines())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
