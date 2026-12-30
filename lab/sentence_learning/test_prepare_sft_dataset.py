import unittest

from prepare_sft_dataset import prepare_dataset

DOMAINS = [
    "tanakh", "gemara_bavli", "gemara_yerushalmi", "shulchan_aruch",
]


def make_rows(groups_per_domain=5):
    rows = []
    for domain in DOMAINS:
        for group_index in range(groups_per_domain):
            group_id = f"{domain}-source-{group_index}"
            source = f"טקסט מקור ייחודי {domain} {group_index}"
            rows.append({
                "approval_id": f"approval-{group_id}",
                "review_status": "approved",
                "approved_by_human": True,
                "approved_for_training": True,
                "approval_evidence": "human-approval-record-001",
                "approval_scope": "exact_source_preservation_only",
                "task_type": "copy_exact_source",
                "domain": domain,
                "source_group_id": group_id,
                "work": f"work-{domain}",
                "reference": f"reference-{group_index}",
                "source_text": source,
                "instruction": "העתק את המקור בדיוק ללא שינוי.",
                "target_text": source,
                "reviewer_id": "human-reviewer",
                "reviewer_type": "human",
                "approved_at": "2026-12-24",
                "source_url": "https://example.org/source",
                "license": "CC-BY-SA",
                "attribution_url": "https://example.org/attribution",
                "source_verified": True,
                "license_verified": True,
                "attribution_verified": True,
                "training_rights_verified": True,
            })
    return rows


class PrepareSftDatasetTests(unittest.TestCase):
    def test_splits_sources_without_leakage_and_is_reproducible(self):
        rows = make_rows()
        splits_a, manifest_a = prepare_dataset(rows, seed=73, min_examples=20, min_source_groups=20)
        splits_b, manifest_b = prepare_dataset(rows, seed=73, min_examples=20, min_source_groups=20)
        self.assertEqual(splits_a, splits_b)
        self.assertEqual(manifest_a, manifest_b)
        self.assertEqual(manifest_a["total_examples"], 20)
        self.assertEqual(manifest_a["unique_source_groups"], 20)
        self.assertTrue(manifest_a["source_groups_are_disjoint"])
        self.assertEqual(set(manifest_a["source_groups_by_split"]), set(splits_a))
        for split in splits_a:
            self.assertEqual(
                len(manifest_a["source_groups_by_split"][split]),
                manifest_a["split_source_groups"][split],
            )
        self.assertTrue(manifest_a["test_split_reserved_for_final_evaluation"])
        self.assertFalse(manifest_a["training_started"])
        self.assertEqual(set(splits_a), {"train", "validation", "test"})
        self.assertEqual(sum(map(len, splits_a.values())), 20)
        self.assertTrue(all(splits_a[name] for name in splits_a))
        for split_rows in splits_a.values():
            for row in split_rows:
                self.assertEqual(set(row), {"prompt", "completion"})
                self.assertEqual([message["role"] for message in row["prompt"]], ["system", "user"])
                self.assertEqual([message["role"] for message in row["completion"]], ["assistant"])
                self.assertTrue(row["prompt"][1]["content"].startswith("הוראה:"))
                self.assertTrue(row["completion"][0]["content"].strip())

    def test_requires_explicit_training_permission(self):
        rows = make_rows()
        rows[0]["approved_for_training"] = False
        with self.assertRaisesRegex(ValueError, "approved_for_training=true"):
            prepare_dataset(rows, min_examples=20, min_source_groups=20)

    def test_exact_source_approval_does_not_authorize_rewrite(self):
        rows = make_rows()
        rows[0]["task_type"] = "rewrite_for_clarity"
        with self.assertRaisesRegex(ValueError, "requires matching approval_scope"):
            prepare_dataset(rows, min_examples=20, min_source_groups=20)

    def test_exact_copy_target_must_match_source_byte_for_byte(self):
        rows = make_rows()
        rows[0]["target_text"] += " תוספת"
        with self.assertRaisesRegex(ValueError, "exactly equal source_text"):
            prepare_dataset(rows, min_examples=20, min_source_groups=20)

    def test_rejects_unreviewed_or_unverified_records(self):
        rows = make_rows()
        rows[0]["review_status"] = "pending"
        with self.assertRaisesRegex(ValueError, "human-reviewed approved"):
            prepare_dataset(rows, min_examples=20, min_source_groups=20)
        rows = make_rows()
        rows[0]["license_verified"] = False
        with self.assertRaisesRegex(ValueError, "license_verified=true"):
            prepare_dataset(rows, min_examples=20, min_source_groups=20)
        rows = make_rows()
        rows[0]["training_rights_verified"] = False
        with self.assertRaisesRegex(ValueError, "training_rights_verified=true"):
            prepare_dataset(rows, min_examples=20, min_source_groups=20)

    def test_requires_human_reviewer_and_evidence(self):
        rows = make_rows()
        rows[0]["reviewer_type"] = "model"
        with self.assertRaisesRegex(ValueError, "human approval record"):
            prepare_dataset(rows, min_examples=20, min_source_groups=20)
        rows = make_rows()
        rows[0]["approval_evidence"] = ""
        with self.assertRaisesRegex(ValueError, "approval_evidence"):
            prepare_dataset(rows, min_examples=20, min_source_groups=20)

    def test_rejects_duplicate_source_text_across_groups(self):
        rows = make_rows()
        rows[1]["source_text"] = rows[0]["source_text"]
        rows[1]["target_text"] = rows[0]["target_text"]
        with self.assertRaisesRegex(ValueError, "Identical normalized source text"):
            prepare_dataset(rows, min_examples=20, min_source_groups=20)

    def test_requires_all_four_domains_and_minimum_group_coverage(self):
        rows = [row for row in make_rows() if row["domain"] != "tanakh"]
        with self.assertRaisesRegex(ValueError, "must cover all four in-scope Torah domains"):
            prepare_dataset(rows, min_examples=15, min_source_groups=15)
        rows = [
            row for row in make_rows()
            if not (
                row["domain"] == "tanakh"
                and row["source_group_id"] in {"tanakh-source-0", "tanakh-source-1", "tanakh-source-2"}
            )
        ]
        with self.assertRaisesRegex(ValueError, "at least 3 are required"):
            prepare_dataset(rows, min_examples=15, min_source_groups=15)

    def test_rejects_duplicate_approval_ids(self):
        rows = make_rows()
        rows[1]["approval_id"] = rows[0]["approval_id"]
        with self.assertRaisesRegex(ValueError, "Duplicate approval_id"):
            prepare_dataset(rows, min_examples=20, min_source_groups=20)


    def test_source_group_can_contain_multiple_references_without_split_leakage(self):
        rows = make_rows()
        rows[1]["source_group_id"] = rows[0]["source_group_id"]
        splits, manifest = prepare_dataset(
            rows, seed=73, min_examples=20, min_source_groups=19
        )
        split_by_approval = {
            approval_id: split
            for split, ids in manifest["approval_ids_by_split"].items()
            for approval_id in ids
        }
        first = rows[0]["approval_id"]
        second = rows[1]["approval_id"]
        self.assertEqual(split_by_approval[first], split_by_approval[second])
        assigned_split = split_by_approval[first]
        group = next(
            item for item in manifest["source_groups_by_split"][assigned_split]
            if item["domain"] == rows[0]["domain"]
            and item["work"] == rows[0]["work"]
            and rows[0]["reference"] in item["references"]
        )
        self.assertEqual(
            set(group["references"]),
            {rows[0]["reference"], rows[1]["reference"]},
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
