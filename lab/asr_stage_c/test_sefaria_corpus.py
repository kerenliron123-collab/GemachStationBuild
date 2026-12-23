import unittest
from build_sefaria_domain_corpus import classify, allowed_license, extract_segments, priority

class CorpusTests(unittest.TestCase):
    def test_primary_tanakh_only(self):
        self.assertEqual(classify({"language":"Hebrew","categories":["Tanakh","Torah"],"title":"Genesis"}),"Tanakh")
        self.assertIsNone(classify({"language":"Hebrew","categories":["Tanakh","Rishonim on Tanakh","Rashi"],"title":"Rashi on Genesis"}))

    def test_bavli_and_yerushalmi_only_seder_paths(self):
        self.assertEqual(classify({"language":"Hebrew","categories":["Talmud","Bavli","Seder Moed"],"title":"Shabbat"}),"Gemara Bavli")
        self.assertEqual(classify({"language":"Hebrew","categories":["Talmud","Yerushalmi","Seder Zeraim"],"title":"Berakhot"}),"Gemara Yerushalmi")
        self.assertIsNone(classify({"language":"Hebrew","categories":["Talmud","Bavli","Acharonim on Talmud","Ben Yehoyada"],"title":"Ben Yehoyada"}))

    def test_shulchan_aruch_and_rambam(self):
        self.assertEqual(classify({"language":"Hebrew","categories":["Halakhah","Shulchan Arukh"],"title":"Shulchan Arukh, Orach Chaim"}),"Shulchan Aruch")
        self.assertIsNone(classify({"language":"Hebrew","categories":["Halakhah","Shulchan Arukh HaRav"],"title":"Shulchan Arukh HaRav"}))
        self.assertEqual(classify({"language":"Hebrew","categories":["Halakhah","Mishneh Torah","Sefer Madda"],"title":"Mishneh Torah, Foundations"}),"Rambam")

    def test_non_hebrew_entries_are_excluded(self):
        self.assertIsNone(classify({"language":"English","categories":["Tanakh","Torah"],"title":"Genesis"}))

    def test_license_allowlist(self):
        self.assertEqual(allowed_license("Public Domain"),"Public Domain")
        self.assertEqual(allowed_license("CC0"),"CC0")
        self.assertEqual(allowed_license("CC-BY"),"CC-BY")
        self.assertIsNone(allowed_license("CC-BY-NC"))
        self.assertIsNone(allowed_license("unknown"))
        self.assertIsNone(allowed_license("CC-BY-SA 4.0"))
        self.assertEqual(allowed_license("CC-BY-SA 4.0",True),"CC-BY-SA")

    def test_hebrew_text_is_extracted_and_deduplicated(self):
        data={"text":[["בְּרֵאשִׁית בָּרָא","אֵת הַשָּׁמַיִם"],["בְּרֵאשִׁית בָּרָא","In the beginning"]]}
        rows=extract_segments(data)
        self.assertEqual(len(rows),2)
        self.assertTrue(all(any("\u05d0"<=c<="\u05ea" for c in row) for row in rows))

    def test_preferred_editions_rank_first(self):
        a={"versionTitle":"Miqra according to the Masorah","json_url":"https://example.invalid/a"}
        b={"versionTitle":"merged","json_url":"https://example.invalid/b"}
        self.assertLess(priority(a,"Tanakh"),priority(b,"Tanakh"))

if __name__=="__main__": unittest.main(verbosity=2)
