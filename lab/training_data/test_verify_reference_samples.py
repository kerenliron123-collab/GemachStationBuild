import unittest
from verify_reference_samples import SAMPLES, verify_one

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

if __name__=="__main__":
    unittest.main(verbosity=2)
