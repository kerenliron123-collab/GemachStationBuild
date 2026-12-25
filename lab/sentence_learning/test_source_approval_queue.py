import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from build_source_approval_queue import (
    ALLOWED_LICENSES,
    build_queue,
    iter_corpus_rows,
)


DOMAINS = [
    "Tanakh",
    "Gemara Bavli",
    "Gemara Yerushalmi",
    "Rambam",
    "Shulchan Aruch",
]


def sample_row(domain, segment_id, work=None, license_name="Public Domain", text=None):
    text = text or ("טקסט מקור מדויק לצורך בדיקה של שמירת נוסח המקור. " * 3)
    return {
        "segment_id": segment_id,
        "text_sha256": f"hash-{segment_id}",
        "text": text,
        "domain": domain,
        "work": work or f"Work {segment_id}",
        "version_title": "Test edition",
        "license": license_name,
        "version_source": "https://example.org/attribution",
        "source_url": "https://example.org/source.json",
        "source_structure": {
            "schema_url": "https://example.org/schema.json",
            "schema_status": "single_jagged_array_node",
            "jagged_array_nodes": [{
                "depth": 1,
                "section_names": ["Chapter"],
                "address_types": ["Integer"],
            }],
        },
        "segment_index": 0,
        "segment_path": [0],
        "locator_type": "source_json_nested_path",
        "canonical_ref_candidate": f"Work {segment_id} 1.1",
        "canonical_ref_verified": False,
        "formal_reference_available": False,
    }


class SourceApprovalQueueTests(unittest.TestCase):
    def test_builds_pending_queue_for_all_five_domains(self):
        rows = [sample_row(domain, f"segment-{index}") for index, domain in enumerate(DOMAINS)]
        queue, report = build_queue(rows, per_domain=1)

        self.assertEqual(len(queue), 5)
        self.assertEqual(report["counts_by_domain"], {
            "tanakh": 1,
            "gemara_bavli": 1,
            "gemara_yerushalmi": 1,
            "rambam": 1,
            "shulchan_aruch": 1,
        })
        self.assertTrue(report["all_records_pending"])
        self.assertTrue(report["all_references_unverified"])
        self.assertEqual(report["approved_memory_records_created"], 0)

    def test_preserves_source_text_and_license_attribution_metadata(self):
        source = "טקסט מקור מדויק לצורך בדיקת שימור. " * 4
        row = sample_row("Tanakh", "genesis-test", text=source, license_name="CC-BY-SA")
        queue, _ = build_queue([row], per_domain=1)

        self.assertEqual(queue[0]["source_text"], source)
        self.assertEqual(queue[0]["proposed_text"], source)
        self.assertEqual(queue[0]["license"], "CC-BY-SA")
        self.assertEqual(queue[0]["attribution_url"], row["version_source"])
        self.assertEqual(queue[0]["source_url"], row["source_url"])
        self.assertEqual(queue[0]["reference_status"], "candidate_unverified")
        self.assertFalse(queue[0]["reference_verified_in_source_api"])
        self.assertEqual(queue[0]["human_decision"], None)
        self.assertEqual(queue[0]["scope"], "exact_source_preservation_only")

    def test_unlicensed_or_unverified_locator_rows_are_excluded(self):
        rows = [
            sample_row("Tanakh", "good"),
            sample_row("Tanakh", "bad-license", license_name="CC-BY-NC"),
            sample_row("Tanakh", "bad-ref", text="טקסט מקור מדויק לצורך בדיקה. " * 4),
        ]
        rows[2]["canonical_ref_verified"] = True
        queue, report = build_queue(rows, per_domain=2)

        self.assertEqual(len(queue), 1)
        self.assertEqual(report["shortfall_by_domain"]["tanakh"], 1)
        self.assertIn(queue[0]["license"], ALLOWED_LICENSES)

    def test_excludes_sensitive_topic_terms_from_candidate_text(self):
        clean = sample_row("Gemara Bavli", "clean")
        excluded = sample_row(
            "Gemara Bavli", "excluded",
            text=("טקסט מקור הכולל נדה ולכן אינו נבחר לתור הבדיקה. " * 4),
        )
        queue, _ = build_queue([clean, excluded], per_domain=2)
        self.assertEqual(len(queue), 1)
        self.assertEqual(queue[0]["corpus_segment_id"], "clean")

    def test_prefers_distinct_works_before_selecting_second_segment_from_same_work(self):
        rows = [
            sample_row("Rambam", "a", work="Mishneh Torah, Sales"),
            sample_row("Rambam", "b", work="Mishneh Torah, Sales"),
            sample_row("Rambam", "c", work="Mishneh Torah, Torts"),
        ]
        queue, _ = build_queue(rows, per_domain=2)
        self.assertEqual(len(queue), 2)
        self.assertEqual(len({row["work"] for row in queue}), 2)

    def test_duplicate_text_hash_is_not_selected_twice(self):
        first = sample_row("Shulchan Aruch", "first")
        duplicate = sample_row("Shulchan Aruch", "second")
        duplicate["text_sha256"] = first["text_sha256"]
        queue, _ = build_queue([first, duplicate], per_domain=2)
        self.assertEqual(len(queue), 1)

    def test_reads_corpus_jsonl_from_zip_without_extracting(self):
        with tempfile.TemporaryDirectory() as tmp:
            zip_path = Path(tmp) / "corpus.zip"
            row = sample_row("Tanakh", "zip-test")
            with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
                archive.writestr(
                    "extra_text.jsonl",
                    json.dumps(row, ensure_ascii=False) + "\n",
                )
            loaded = list(iter_corpus_rows(zip_path))
        self.assertEqual(len(loaded), 1)
        self.assertEqual(loaded[0]["segment_id"], "zip-test")


if __name__ == "__main__":
    unittest.main(verbosity=2)
