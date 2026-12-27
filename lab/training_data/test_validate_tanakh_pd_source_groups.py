import copy
import json
import unittest
from pathlib import Path

from validate_tanakh_pd_source_groups import read_jsonl, validate

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "lab" / "training_data" / "public_domain_text_candidates.jsonl"
AUDIT = ROOT / "lab" / "training_data" / "tanakh_pd_source_group_audit_2026-12-27.json"

class TanakhSourceGroupAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.candidates = read_jsonl(MANIFEST)
        cls.audit = json.loads(AUDIT.read_text(encoding="utf-8"))

    def test_source_groups_map_39_full_book_records_to_24_sefarim(self):
        report = validate(self.candidates, self.audit)
        self.assertEqual(report["candidate_count"], 41)
        self.assertEqual(report["full_book_reference_count"], 39)
        self.assertEqual(report["canonical_sefarim_count"], 24)
        self.assertEqual(report["training_authorized_count"], 0)

    def test_two_nikkud_records_remain_excerpt_candidates(self):
        report = validate(self.candidates, self.audit)
        self.assertEqual(report["groups"]["tanach-with-nikkud"]["candidate_count"], 2)
        self.assertEqual(report["groups"]["tanach-with-nikkud"]["canonical_sefarim_count"], 0)

    def test_corrupt_parent_hash_fails_closed(self):
        changed = copy.deepcopy(self.candidates)
        row = next(x for x in changed if x["candidate_id"] == "tanakh-genesis-full-text-only")
        row["source_text"] = row["source_text"] + "שגיאה"
        with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
            validate(changed, self.audit)

    def test_non_pd_or_missing_exact_version_flag_fails_closed(self):
        changed = copy.deepcopy(self.candidates)
        target = next(x for x in changed if x.get("domain") == "tanakh")
        target["license"] = "CC-BY-SA"
        with self.assertRaisesRegex(ValueError, "license/language"):
            validate(changed, self.audit)
        changed = copy.deepcopy(self.candidates)
        target = next(x for x in changed if x.get("domain") == "tanakh")
        target["api_exact_version_found"] = False
        with self.assertRaisesRegex(ValueError, "exact-version API check"):
            validate(changed, self.audit)

    def test_cannot_promote_copying_terms_to_training_permission(self):
        changed = copy.deepcopy(self.audit)
        changed["training_scope_review"]["training_authorized"] = True
        with self.assertRaisesRegex(ValueError, "never imply training authorization"):
            validate(self.candidates, changed)

    def test_current_site_snapshot_match_must_remain_pending(self):
        changed = copy.deepcopy(self.audit)
        changed["matching_and_fidelity"]["current_site_snapshot_match"] = "verified"
        with self.assertRaisesRegex(ValueError, "must remain pending"):
            validate(self.candidates, changed)

if __name__ == "__main__":
    unittest.main(verbosity=2)
