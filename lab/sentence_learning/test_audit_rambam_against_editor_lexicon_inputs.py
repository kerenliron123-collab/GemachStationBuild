import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from audit_rambam_against_editor_lexicon_inputs import (
    audit,
    flatten_text,
    normalize,
    sha256_text,
)


def grams(text):
    normalized = normalize(text)
    return sorted({sha256_text(normalized[i:i + 24]) for i in range(len(normalized) - 23)})


def source_row(index, text):
    return {
        "source_id": f"synthetic-rambam-{index}",
        "domain": "rambam",
        "reference": f"Mishneh Torah, Synthetic {index}:1",
        "source_text_sha256": sha256_text(text),
        "permission_status": "approved",
        "usage_scope": "private_blind_evaluation_only",
        "private_blind_holdout_eligible": True,
        "runtime_retrieval_allowed": False,
        "sft_eligible": False,
        "lora_eligible": False,
        "model_rewrite_allowed": False,
        "model_weights_update_allowed": False,
        "normalized_24gram_sha256s": grams(text),
    }


class EditorLexiconRambamAuditTests(unittest.TestCase):
    def make_holdout_manifest(self):
        texts = [f"מקור רמבם סינתטי ייחודי מספר {i} שאינו משמש בשום טקסט אחר" for i in range(7)]
        return {
            "schema_version": 1,
            "scope": "stage_c_builder_plan_only",
            "counts": {"out_of_scope_rambam_independent_sources": 7},
            "out_of_scope_sources": [source_row(i, text) for i, text in enumerate(texts)],
        }, texts

    def make_lexicon_manifest(self, source_count=102):
        layer_names = ["tanakhExpanded", "bavliExpanded", "yerushalmi", "shulchanArukhExpanded", "mishnehTorah"]
        layers = []
        for layer_index, layer_name in enumerate(layer_names):
            indices = [i for i in range(source_count) if i % len(layer_names) == layer_index]
            layers.append({
                "layer": layer_name,
                "sourceList": [{
                    "title": f"synthetic-source-{i}",
                    "url": f"https://example.invalid/{i}.json",
                    "sha256": "0" * 64,
                    "segments": 0,
                } for i in indices],
            })
        return {"layers": layers}

    def run_audit_with_payload(self, payload_texts, source_count=102):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        holdout, sources = self.make_holdout_manifest()
        (root / "holdout.json").write_text(json.dumps(holdout, ensure_ascii=False), encoding="utf-8")
        (root / "lexicon.json").write_text(json.dumps(self.make_lexicon_manifest(source_count)), encoding="utf-8")
        payloads = payload_texts

        def fake_loader(item):
            return item, {"text": payloads if item["title"] == "synthetic-source-0" else []}

        with patch("audit_rambam_against_editor_lexicon_inputs.load_one_source", side_effect=fake_loader):
            report = audit(root / "lexicon.json", root / "holdout.json", root / "out.json")
        return report, sources, root / "out.json"

    def test_normalized_match_is_detected_without_raw_hash_match(self):
        source = "קטע מקור תורני ייחודי לצורך בדיקת חפיפה מדויקת במיוחד"
        variant = "קטע מקור תורני יחודי לצורך בדיקת חפיפה מדויקת במיוחד"
        # Keep six other approved sources clean; only the first source is represented in this test record.
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        holdout, _ = self.make_holdout_manifest()
        holdout["out_of_scope_sources"][0] = source_row(0, source)
        (root / "holdout.json").write_text(json.dumps(holdout, ensure_ascii=False), encoding="utf-8")
        (root / "lexicon.json").write_text(json.dumps(self.make_lexicon_manifest()), encoding="utf-8")
        payload = [variant]

        def fake_loader(item):
            return item, {"text": payload if item["title"] == "synthetic-source-0" else []}

        with patch("audit_rambam_against_editor_lexicon_inputs.load_one_source", side_effect=fake_loader):
            report = audit(root / "lexicon.json", root / "holdout.json", root / "out.json")
        first = next(x for x in report["sources"] if x["source_id"] == "synthetic-rambam-0")
        self.assertEqual(first["exact_segment_match_count"], 0)
        self.assertGreater(first["normalized_24gram_hash_count"], 0)
        self.assertEqual(first["matched_segments_count"], 1)
        self.assertEqual(first["match_basis"], "normalized_24gram_only")
        self.assertFalse(report["privacy"]["source_texts_in_report"])
        serialized = (root / "out.json").read_text(encoding="utf-8")
        self.assertNotIn(source, serialized)
        self.assertNotIn(variant, serialized)

    def test_exact_match_is_detected(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        holdout, texts = self.make_holdout_manifest()
        (root / "holdout.json").write_text(json.dumps(holdout, ensure_ascii=False), encoding="utf-8")
        (root / "lexicon.json").write_text(json.dumps(self.make_lexicon_manifest()), encoding="utf-8")

        def fake_loader(item):
            return item, {"text": [texts[0]] if item["title"] == "synthetic-source-0" else []}

        with patch("audit_rambam_against_editor_lexicon_inputs.load_one_source", side_effect=fake_loader):
            report = audit(root / "lexicon.json", root / "holdout.json", root / "out.json")
        first = next(x for x in report["sources"] if x["source_id"] == "synthetic-rambam-0")
        self.assertEqual(first["exact_segment_match_count"], 1)
        self.assertGreater(first["normalized_24gram_hash_count"], 0)
        self.assertEqual(first["match_basis"], "exact_sha256_and_normalized_24gram")

    def test_rejects_wrong_source_count(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        holdout, _ = self.make_holdout_manifest()
        holdout["out_of_scope_sources"].pop()
        holdout["counts"]["out_of_scope_rambam_independent_sources"] = 6
        (root / "holdout.json").write_text(json.dumps(holdout), encoding="utf-8")
        (root / "lexicon.json").write_text(json.dumps(self.make_lexicon_manifest()), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Exactly seven"):
            audit(root / "lexicon.json", root / "holdout.json", root / "out.json")

    def test_requires_all_102_source_files(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        holdout, _ = self.make_holdout_manifest()
        (root / "holdout.json").write_text(json.dumps(holdout), encoding="utf-8")
        (root / "lexicon.json").write_text(json.dumps(self.make_lexicon_manifest(101)), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Expected 102"):
            audit(root / "lexicon.json", root / "holdout.json", root / "out.json")


if __name__ == "__main__":
    unittest.main(verbosity=2)
