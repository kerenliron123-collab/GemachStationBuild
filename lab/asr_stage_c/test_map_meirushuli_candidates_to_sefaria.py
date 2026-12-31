import importlib.util, unittest
from pathlib import Path

SCRIPT=Path(__file__).with_name("map_meirushuli_candidates_to_sefaria.py")
spec=importlib.util.spec_from_file_location("mapper",SCRIPT)
mapper=importlib.util.module_from_spec(spec); spec.loader.exec_module(mapper)

class MapperTests(unittest.TestCase):
    def test_arabic_series_and_hebrew_daf(self):
        x=mapper.parse_title("File:תוס_שבת_8_פ_ב_למימרא_דשיעורא.ogg")
        self.assertEqual(x["daf_ref"],"Tosafot_on_Shabbat.80b")
        self.assertEqual(x["incipit"],"למימרא דשיעורא")
    def test_hebrew_series_and_high_daf(self):
        x=mapper.parse_title("File:תוס_שבת_כד_קנז_ב_מדידה_דמצוה.ogg")
        self.assertEqual(x["daf_ref"],"Tosafot_on_Shabbat.157b")
    def test_no_series_number(self):
        x=mapper.parse_title("File:תוס_שבת_טו_ב_וחכמים_מטהרין.ogg")
        self.assertEqual(x["daf_ref"],"Tosafot_on_Shabbat.15b")
    def test_leading_dot_variant(self):
        x=mapper.parse_title("File:.תוס_עירובין_10_קג_א_יבישה_אפילו_בכלי_שרי.ogg")
        self.assertEqual(x["daf_ref"],"Tosafot_on_Eruvin.103a")
    def test_gematria_punctuation(self):
        self.assertEqual(mapper.hebrew_number("כ״ב"),22)
        self.assertEqual(mapper.hebrew_number("קנז"),157)
    def test_ambiguous_or_unsupported_names_remain_unparsed(self):
        self.assertIsNone(mapper.parse_title("File:תוס_מנחות_כד_א_דיבור.ogg"))
        self.assertIsNone(mapper.parse_title("File:תוס_שבת_כג_מילים.ogg"))
    def test_normalization_ignores_marks_and_punctuation(self):
        self.assertEqual(mapper.norm("וְשׂוֹרְפוֹ, לִפְנֵי הַבִּירָה!"),mapper.norm("ושורפו לפני הבירה"))
    def test_he_segments_keep_top_level_numbers(self):
        self.assertEqual(mapper.segments({"he":["first",["second","part"],"third"]}),["first","second part","third"])
    def test_balanced_unique_daf_selection(self):
        rows=[]
        for tractate,he in (("Shabbat","שבת"),("Eruvin","עירובין"),("Pesachim","פסחים"),("Berakhot","ברכות")):
            for n,daf in enumerate(("א","ב","ג","ד"),1):
                rows.append({"candidate_file_title":f"File:תוס_{he}_{n}_{daf}_א_דיבור{n}.ogg",
                    "commons_sha1":f"{n:040x}","filename_stem_match":True,"transcript_marker_near_filename":True})
        selected=mapper.choose(rows,2)
        self.assertEqual(len(selected),8)
        self.assertEqual(len({x["daf_ref"] for x in selected}),8)
        self.assertEqual({t:sum(x["tractate"]==t for x in selected) for t in ("Shabbat","Eruvin","Pesachim","Berakhot")},
            {"Shabbat":2,"Eruvin":2,"Pesachim":2,"Berakhot":2})

    def test_choose_skips_previously_mapped_daf_pages(self):
        rows = []
        for tractate, heb in (("Shabbat","שבת"),("Eruvin","עירובין"),("Pesachim","פסחים"),("Berakhot","ברכות")):
            for n, daf in enumerate(("א","ב","ג"), 1):
                rows.append({
                    "candidate_file_title": f"File:תוס_{heb}_{n}_{daf}_א_דיבור{n}.ogg",
                    "commons_sha1": f"{n:040x}",
                    "filename_stem_match": True,
                    "transcript_marker_near_filename": True,
                })
        excluded = {"Tosafot_on_Shabbat.1a", "Tosafot_on_Eruvin.2a"}
        chosen = mapper.choose(rows, 10, excluded)
        self.assertEqual(len(chosen), 10)
        self.assertFalse({x["daf_ref"] for x in chosen} & excluded)
        self.assertEqual(
            {t:sum(x["tractate"]==t for x in chosen) for t in ("Shabbat","Eruvin","Pesachim","Berakhot")},
            {"Shabbat":2,"Eruvin":2,"Pesachim":3,"Berakhot":3},
        )

if __name__=="__main__": unittest.main()
