import hashlib
import unittest
from build_pending_source_segment_index import build_index

def parent(cid="genesis", domain="tanakh", reference="Genesis", structure=None,
           sections=("Chapter", "Verse"), addresses=("Perek", "Pasuk")):
    if structure is None:
        structure = [["פסוק א", "פסוק ב"], ["פסוק ג"]]
    leaves = []
    def walk(v):
        if isinstance(v, str):
            leaves.append(v)
        elif isinstance(v, list):
            for x in v: walk(x)
        elif v is None:
            leaves.append("")
    walk(structure)
    text = "\n".join(leaves)
    return {
        "candidate_id": cid, "domain": domain, "work": "Test", "reference": reference,
        "edition": "Test edition", "license": "Public Domain", "license_evidence": "exact API",
        "source_url": "https://example.org/ref", "version_source_url": "https://example.org/source",
        "source_text": text, "source_text_structure": structure,
        "reference_structure": {"node_type": "JaggedArrayNode", "depth": 2,
                                "section_names": list(sections), "address_types": list(addresses)},
        "source_text_sha256": hashlib.sha256(text.encode()).hexdigest(),
        "source_language": "he", "source_segment_count": sum(x != "" for x in leaves),
        "source_character_count": len(text), "api_reference_verified": True,
        "api_exact_version_found": True, "api_license_matches": True, "api_language_matches": True,
        "source_text_returned_from_exact_api_version": True,
        "human_review_status": "pending_source_and_rights_review", "training_rights_verified": False,
        "training_authorized": False, "dataset_imported": False, "model_weights_changed": False,
        "source_group_id": "test"
    }

class SegmentIndexTests(unittest.TestCase):
    def test_tanakh_locators_keep_original_chapter_and_verse(self):
        rows, _ = build_index([parent()])
        self.assertEqual([r["reference"] for r in rows], ["Genesis 1:1", "Genesis 1:2", "Genesis 2:1"])
    def test_empty_slot_does_not_shift_later_locator(self):
        rows, _ = build_index([parent(structure=[["א", ""], ["ג"]])])
        self.assertEqual([r["reference"] for r in rows], ["Genesis 1:1", "Genesis 2:1"])
    def test_shulchan_aruch_siman_and_seif(self):
        p = parent(cid="oc", domain="shulchan_aruch", reference="Shulchan Arukh, Orach Chayim",
                   structure=[["א", "ב"], ["ג"]], sections=("Siman", "Seif"), addresses=("Siman", "Seif"))
        rows, _ = build_index([p])
        self.assertEqual([r["reference"] for r in rows], [
            "Shulchan Arukh, Orach Chayim 1:1", "Shulchan Arukh, Orach Chayim 1:2",
            "Shulchan Arukh, Orach Chayim 2:1"])
    def test_single_verse_keeps_exact_reference_and_niqqud(self):
        p = parent(cid="nikkud", reference="Isaiah 1:1", structure="חֲזוֹן יְשַׁעְיָהוּ")
        rows, _ = build_index([p])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["reference"], "Isaiah 1:1")
        self.assertEqual(rows[0]["source_text"], "חֲזוֹן יְשַׁעְיָהוּ")
    def test_no_text_normalization_or_trim(self):
        value = "  חֲזוֹן   \u05b0"
        rows, _ = build_index([parent(cid="exact", reference="Isaiah 1:1", structure=value)])
        self.assertEqual(rows[0]["source_text"], value)
        self.assertEqual(rows[0]["source_text_sha256"], hashlib.sha256(value.encode()).hexdigest())
    def test_parent_hash_mismatch_rejected(self):
        p = parent(); p["source_text_sha256"] = "0" * 64
        with self.assertRaises(ValueError): build_index([p])
    def test_cc_license_rejected(self):
        p = parent(); p["license"] = "CC-BY"
        with self.assertRaises(ValueError): build_index([p])
    def test_training_authorized_parent_rejected(self):
        p = parent(); p["training_authorized"] = True
        with self.assertRaises(ValueError): build_index([p])
    def test_reference_schema_mismatch_rejected(self):
        p = parent(); p["reference_structure"]["section_names"] = ["Other", "Fields"]
        with self.assertRaises(ValueError): build_index([p])
    def test_all_segments_remain_pending(self):
        rows, summary = build_index([parent()])
        self.assertTrue(all(r["human_review_status"] == "pending_source_and_rights_review" for r in rows))
        self.assertTrue(all(r["training_authorized"] is False for r in rows))
        self.assertEqual(summary["training_authorized_count"], 0)
        self.assertFalse(summary["dataset_created"])
        self.assertFalse(summary["model_weights_changed"])

if __name__ == "__main__":
    unittest.main()
