import unittest
from verify_reference_samples import SAMPLES, build_report, verify_one

class ReferenceSampleTests(unittest.TestCase):
    def test_accepts_valid_reference_with_expected_depth(self):
        def fake(url, timeout=0):
            return {"is_ref":True,"depth":2,"normalized":"Genesis 31:39","node_type":"JaggedArrayNode"}
        result=verify_one(SAMPLES[0],fetcher=fake)
        self.assertTrue(result["ok"])
        self.assertEqual(result["normalized"],"Genesis 31:39")

    def test_rejects_wrong_depth(self):
        def fake(url, timeout=0):
            return {"is_ref":True,"depth":1,"normalized":"Genesis 31:39"}
        self.assertFalse(verify_one(SAMPLES[0],fetcher=fake)["ok"])

    def test_rejects_invalid_ref(self):
        def fake(url, timeout=0):
            return {"is_ref":False,"depth":2,"normalized":None}
        self.assertFalse(verify_one(SAMPLES[0],fetcher=fake)["ok"])

    def test_even_haezer_subnodes_are_in_live_sample_set(self):
        refs={r["reference"] for r in SAMPLES}
        self.assertIn("Shulchan Arukh, Even HaEzer, Seder HaGet 1",refs)
        self.assertIn("Shulchan Arukh, Even HaEzer, Seder Halitzah 1",refs)

    def test_partial_reference_sample_is_reported_without_gating_builder(self):
        def fake(url, timeout=0):
            if "Genesis" in url:
                return {"is_ref":True,"depth":2,"normalized":"Genesis 31:39"}
            return {"is_ref":False,"depth":None,"normalized":None}
        report=build_report(fetcher=fake,sleeper=lambda _delay:None)
        self.assertEqual(report["status"],"partial")
        self.assertEqual(report["sample_count"],len(SAMPLES))
        self.assertEqual(report["passed_count"],1)
        self.assertFalse(report["results"][1]["ok"])

if __name__=="__main__":
    unittest.main(verbosity=2)
