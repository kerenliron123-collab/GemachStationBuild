import hashlib
import tempfile
import json
import unittest
from pathlib import Path
from probe_sefaria_public_domain_seeds import probe_one, run, load_rows

class Fake:
    def __init__(self,license_name="Public Domain",text="טקסט מקור",language="he"):
        self.license_name=license_name
        self.text=text
        self.language=language
    def __call__(self,url,timeout=30):
        if "/api/ref/" in url:
            return {"is_ref":True,"normalized":"Genesis 18:1","node_type":"JaggedArrayNode","depth":2,"section_names":["Chapter","Verse"],"address_types":["Integer","Integer"]}
        return {"versions":[{"versionTitle":"Tanach with Text Only","license":self.license_name,
            "versionSource":"https://tanach.us/","language":self.language,"text":self.text}]}

ROW={"candidate_id":"test","domain":"tanakh","reference_candidate":"Genesis 18:1",
     "version_title_requested":"Tanach with Text Only","expected_license":"Public Domain",
     "expected_route":"public_domain","expected_language":"he",
     "status":"pending_api_probe","training_authorized":False,"dataset_imported":False}

class ProbeTests(unittest.TestCase):
    def test_public_domain_text_is_pending_only(self):
        result=probe_one(ROW,fetcher=Fake())
        self.assertEqual(result["status"],"public_domain_text_candidate_pending_human_review")
        self.assertFalse(result["training_authorized"])
        self.assertFalse(result["dataset_imported"])
        self.assertTrue(result["source_text_sha256"])
    def test_cc_by_sa_is_not_public_domain(self):
        result=probe_one(ROW,fetcher=Fake("CC-BY-SA"))
        self.assertEqual(result["status"],"license_not_as_expected")
        self.assertFalse(result["training_authorized"])
    def test_noncommercial_is_explicitly_excluded(self):
        row={**ROW,"expected_license":"CC-BY-NC","expected_route":"excluded_noncommercial"}
        result=probe_one(row,fetcher=Fake("CC-BY-NC"))
        self.assertEqual(result["status"],"excluded_noncommercial_not_for_training")
        self.assertFalse(result["text_candidate_created"])
    def test_public_listing_api_license_conflict_is_quarantined(self):
        row={**ROW,"expected_license":"CC-BY-NC","expected_route":"excluded_noncommercial","public_listing_license_evidence":"Public Domain"}
        result=probe_one(row,fetcher=Fake("CC-BY-NC"))
        self.assertEqual(result["status"],"license_metadata_conflict_pending_manual_review")
        self.assertFalse(result.get("text_candidate_created",False))
        self.assertEqual(result["license_conflict"]["version_page_listing"],"Public Domain")
    def test_nontext_node_rejected(self):
        class Bad(Fake):
            def __call__(self,url,timeout=30):
                if "/api/ref/" in url:
                    return {"is_ref":True,"normalized":"Genesis 18:1","node_type":"ArrayMapNode"}
                return super().__call__(url,timeout)
        self.assertEqual(probe_one(ROW,fetcher=Bad())["status"],"reference_failed")
    def test_multi_segment_text_is_preserved(self):
        result=probe_one(ROW,fetcher=Fake(text=["קטע א","קטע ב"]))
        self.assertEqual(result["text_segment_count"],2)
        self.assertEqual(result["source_text"],"קטע א\nקטע ב")
    def test_nested_book_text_and_reference_structure_are_preserved(self):
        result=probe_one(ROW,fetcher=Fake(text=[["פסוק א","פסוק ב"],["פסוק ג"]]))
        self.assertEqual(result["source_text"],"פסוק א\nפסוק ב\nפסוק ג")
        self.assertEqual(result["source_text_structure"],[["פסוק א","פסוק ב"],["פסוק ג"]])
        self.assertEqual(result["reference_depth"],2)
        self.assertEqual(result["reference_section_names"],["Chapter","Verse"])
        self.assertEqual(result["reference_address_types"],["Integer","Integer"])
    def test_language_mismatch_prevents_candidate(self):
        result=probe_one(ROW,fetcher=Fake(language="en"))
        self.assertEqual(result["status"],"source_language_mismatch")
        self.assertFalse(result.get("text_candidate_created",False))
    def test_group_is_isolated(self):
        report=run([ROW,{**ROW,"candidate_id":"other","domain":"rambam"}],
                   "tanakh",sleeper=lambda _:None)
        self.assertEqual(report["probe_count"],1)
        self.assertEqual(report["training_authorized_count"],0)
    def test_manifest_rejects_noncommercial_as_open_license(self):
        row={**ROW,"expected_license":"CC-BY-NC","expected_route":"open_license_alternative"}
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"seeds.jsonl"
            path.write_text(json.dumps(row)+"\n",encoding="utf-8")
            with self.assertRaises(ValueError):
                load_rows(path)

if __name__=="__main__": unittest.main()
