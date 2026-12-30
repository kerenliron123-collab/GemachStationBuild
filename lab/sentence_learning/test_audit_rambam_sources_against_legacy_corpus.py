import json
import tempfile
import unittest
from pathlib import Path

from audit_rambam_sources_against_legacy_corpus import audit, normalize, sha256


def grams(text):
    value = normalize(text)
    return sorted({sha256(value[i:i + 24]) for i in range(len(value) - 23)})


def source_record(index, text):
    return {
        "source_id": f"synthetic-rambam-{index}",
        "domain": "rambam",
        "reference": f"Mishneh Torah, Synthetic {index}:1",
        "source_text_sha256": sha256(text),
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


class RambamLegacyCorpusAuditTests(unittest.TestCase):
    def make_manifest(self, source_texts):
        return {
            "schema_version": 1,
            "scope": "stage_c_builder_plan_only",
            "counts": {"out_of_scope_rambam_independent_sources": 7},
            "out_of_scope_sources": [source_record(i, text) for i, text in enumerate(source_texts)],
        }

    def test_detects_variant_24gram_overlap_without_raw_hash_match(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source_texts = [
                "הלכה מדויקת וייחודית לצורך בדיקת מקור ראשון",
                "נוסח מיוחד שני שאינו נמצא במאגר הטקסט הישן",
                "נוסח מיוחד שלישי שאינו נמצא במאגר הטקסט הישן",
                "נוסח מיוחד רביעי שאינו נמצא במאגר הטקסט הישן",
                "נוסח מיוחד חמישי שאינו נמצא במאגר הטקסט הישן",
                "נוסח מיוחד שישי שאינו נמצא במאגר הטקסט הישן",
                "נוסח מיוחד שביעי שאינו נמצא במאגר הטקסט הישן",
            ]
            variant = "הלכה מדויקת ויחודית לצורך בדיקת מקור ראשון"
            corpus = [
                {"source_type": "MishnehTorah", "work": "Synthetic work", "version": "Mechon Mamre", "license": "Public Domain", "segment_index": 0, "text": variant},
                {"source_type": "Tanakh", "work": "Genesis", "version": "Test", "license": "Public Domain", "segment_index": 0, "text": "קטע תנך שלא קשור לשום מקור מאושר"},
            ]
            input_path = root / "legacy.jsonl"
            input_path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in corpus), encoding="utf-8")
            manifest_path = root / "manifest.json"
            manifest_path.write_text(json.dumps(self.make_manifest(source_texts), ensure_ascii=False), encoding="utf-8")
            output_path = root / "audit.json"

            result = audit(input_path, manifest_path, output_path)
            first = next(r for r in result["sources"] if r["source_id"] == "synthetic-rambam-0")
            self.assertEqual(first["exact_sha256_match_record_count"], 0)
            self.assertGreater(first["normalized_24gram_hash_match_count"], 0)
            self.assertEqual(first["matched_legacy_record_count"], 1)
            self.assertEqual(first["match_basis"], "normalized_24gram_only")
            self.assertEqual(result["summary"]["sources_with_any_legacy_corpus_match"], 1)
            self.assertEqual(result["summary"]["sources_with_no_legacy_corpus_match"], 6)
            self.assertFalse(result["privacy"]["source_texts_in_report"])
            self.assertFalse(result["safety"]["training_started"])
            serialized = output_path.read_text(encoding="utf-8")
            self.assertNotIn(source_texts[0], serialized)
            self.assertNotIn(variant, serialized)

    def test_detects_exact_hash_match(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            texts = [f"מקור רמבם סינתטי ייחודי מספר {i} ללא חפיפה" for i in range(7)]
            corpus = [{
                "source_type": "MishnehTorah",
                "work": "Synthetic",
                "version": "Mechon Mamre",
                "segment_index": 0,
                "text": texts[0],
            }]
            input_path = root / "legacy.jsonl"
            input_path.write_text(json.dumps(corpus[0], ensure_ascii=False) + "\n", encoding="utf-8")
            manifest_path = root / "manifest.json"
            manifest_path.write_text(json.dumps(self.make_manifest(texts), ensure_ascii=False), encoding="utf-8")
            result = audit(input_path, manifest_path, root / "audit.json")
            first = result["sources"][0]
            self.assertEqual(first["exact_sha256_match_record_count"], 1)
            self.assertGreater(first["normalized_24gram_hash_match_count"], 0)
            self.assertEqual(first["match_basis"], "exact_sha256_and_normalized_24gram")

    def test_requires_exactly_seven_approved_rambam_sources(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest = self.make_manifest([f"מקור רמבם סינתטי מספר {i} ללא חפיפה" for i in range(6)])
            manifest_path = root / "manifest.json"
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
            input_path = root / "legacy.jsonl"
            input_path.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "exactly seven"):
                audit(input_path, manifest_path, root / "audit.json")

    def test_rejects_expanded_runtime_or_training_permission(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            manifest = self.make_manifest([f"מקור רמבם סינתטי מספר {i} ללא חפיפה" for i in range(7)])
            manifest["out_of_scope_sources"][0]["lora_eligible"] = True
            manifest_path = root / "manifest.json"
            manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
            input_path = root / "legacy.jsonl"
            input_path.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "expanded permission"):
                audit(input_path, manifest_path, root / "audit.json")


if __name__ == "__main__":
    unittest.main(verbosity=2)
