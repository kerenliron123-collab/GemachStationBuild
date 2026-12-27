import unittest
from probe_sefaria_public_domain_seeds import probe_one, run, api_urls

class Fake:
    def __init__(self,license_name="Public Domain",text="טקסט מקור"):
        self.license_name=license_name; self.text=text
    def __call__(self,url,timeout=30):
        if "/api/ref/" in url:
            return {"is_ref":True,"normalized":"Genesis 18:1","node_type":"JaggedArrayNode"}
        return {"versions":[{"versionTitle":"Tanach with Text Only","license":self.license_name,"versionSource":"https://tanach.us/","text":self.text}]}

ROW={"candidate_id":"test","domain":"tanakh","reference_candidate":"Genesis 18:1","version_title_requested":"Tanach with Text Only","expected_license":"Public Domain","expected_route":"public_domain","status":"pending_api_probe","training_authorized":False,"dataset_imported":False}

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
    def test_open_license_is_only_an_alternative(self):
        row={**ROW,"expected_license":"CC-BY-SA","expected_route":"open_license_alternative"}
        result=probe_one(row,fetcher=Fake("CC-BY-SA"))
        self.assertEqual(result["status"],"open_license_alternative_not_public_domain")
        self.assertFalse(result["text_candidate_created"])
    def test_group_is_isolated(self):
        report=run([ROW,{**ROW,"candidate_id":"other","domain":"rambam"}],"tanakh",sleeper=lambda _:None)
        self.assertEqual(report["probe_count"],1)
        self.assertEqual(report["training_authorized_count"],0)

if __name__=="__main__": unittest.main()
