import json
import tempfile
import unittest
from pathlib import Path

from run_public_domain_group import read_manifest, run_group


def row(domain="tanakh", rights="public_domain_unrestricted", attribution=False):
    return {
        "candidate_id": f"candidate-{domain}-{rights}-{attribution}",
        "domain": domain,
        "work": "Test",
        "nli_record_id": "NNL_ALEPH990000000000000000",
        "record_url": "https://www.nli.org.il/he/books/NNL_ALEPH990000000000000000/NLI",
        "record_title": "Test catalogue record",
        "rights_class": rights,
        "commercial_use_explicit": rights == "public_domain_unrestricted",
        "attribution_required": attribution,
        "attribution_text": "Required credit" if attribution else "",
        "content_layer": "base_text",
        "evidence_method": "official NLI catalogue indexed result",
        "evidence_reference": "https://www.nli.org.il/he/books/NNL_ALEPH990000000000000000/NLI",
        "status": (
            "metadata_only_pending_text_edition_and_reference_audit"
            if rights == "public_domain_unrestricted" else "excluded_noncommercial_restriction"
        ),
        "training_authorized": False,
        "dataset_imported": False
    }


class PublicDomainGroupTests(unittest.TestCase):
    def test_group_is_partitioned_independently(self):
        rows = [row("tanakh"), row("gemara_bavli"), row("shulchan_aruch")]
        report = run_group(rows, "gemara_bavli")
        self.assertEqual(report["manifest_records_in_group"], 1)
        self.assertEqual(report["public_domain_unrestricted_metadata_candidates"], 1)
        self.assertEqual(report["domain"], "gemara_bavli")

    def test_noncommercial_is_excluded(self):
        report = run_group([row("tanakh", "public_domain_unrestricted"), row("tanakh", "public_domain_noncommercial_only")], "tanakh")
        self.assertEqual(report["public_domain_unrestricted_metadata_candidates"], 1)
        self.assertEqual(report["excluded_noncommercial_records"], 1)

    def test_attribution_line_required(self):
        item = row(attribution=True)
        item["attribution_text"] = ""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "manifest.jsonl"
            path.write_text(json.dumps(item) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_manifest(path)

    def test_training_never_authorized(self):
        report = run_group([row()], "tanakh")
        self.assertEqual(report["training_authorized_count"], 0)
        self.assertFalse(report["dataset_created"])
        self.assertEqual(report["dataset_imported_count"], 0)
        self.assertFalse(report["model_weights_changed"])

    def test_domain_must_exist_in_this_run(self):
        with self.assertRaises(ValueError):
            run_group([row("tanakh")], "rambam")

    def test_unrestricted_rights_label_must_match(self):
        item = row()
        item["rights_label"] = "נחלת הכלל – שימוש לא מסחרי בלבד"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "manifest.jsonl"
            path.write_text(json.dumps(item) + "\\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_manifest(path)

    def test_unknown_rights_class_rejected(self):
        item = row()
        item["rights_class"] = "CC-BY-SA"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "manifest.jsonl"
            path.write_text(json.dumps(item) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_manifest(path)


if __name__ == "__main__":
    unittest.main()
