import importlib.util, unittest
from pathlib import Path
SCRIPT=Path(__file__).with_name("build_meirushuli_audio_rights_shortlist.py")
spec=importlib.util.spec_from_file_location("shortlist",SCRIPT)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

def mapped(t,daf,sha,status="exact_segment_and_rights_verified"):
    return {"tractate":t,"daf_ref":f"Tosafot_on_{t}.{daf}a","canonical_ref":f"Tosafot on {t} {daf}a:1",
            "commons_sha1":sha,"candidate_file_title":f"File:{sha}.ogg","exact_segment_status":status,
            "segment_hebrew_sha256":"abc","wikisource_pageid":1,"wikisource_revision_id":2}

def commons(sha,label=None,license="CC0",author="מאירושולי",credit="Own work",duration=90):
    return {"sha1":sha,"commons_file_page_url":"https://commons.wikimedia.org/wiki/File:test.ogg",
            "size_bytes":12345,"source_as_listed":label or sha,"license_short_name_raw":license,
            "author_as_listed":author,"credit_as_listed":credit,"duration":duration}

class ShortlistTests(unittest.TestCase):
    def test_balanced_and_unique_selection(self):
        mappings=[];commons_rows=[]
        for t in module.TRACTATES:
            for i in range(9):
                sha=f"{len(mappings)+1:040x}"
                mappings.append(mapped(t,i+1,sha))
                commons_rows.append(commons(sha))
        selected=module.select_sample(mappings,commons_rows,5,60,180)
        self.assertEqual(len(selected),20)
        self.assertEqual({t:sum(r["tractate"]==t for r in selected) for t in module.TRACTATES},
                         {t:5 for t in module.TRACTATES})
        self.assertEqual(len({r["commons_sha1"] for r in selected}),20)
        self.assertEqual(len({r["daf_ref"] for r in selected}),20)
        self.assertEqual(len({r["canonical_ref"] for r in selected}),20)
    def test_excludes_wrong_license_or_provenance_or_range(self):
        mappings=[];commons_rows=[]
        for t in module.TRACTATES:
            for i in range(7):
                sha=f"{len(mappings)+1:040x}"
                mappings.append(mapped(t,i+1,sha))
                commons_rows.append(commons(sha,license="CC-BY" if i==0 else "CC0",
                                             author="Other" if i==1 else "מאירושולי",
                                             credit="Unknown" if i==2 else "Own work",
                                             duration=240 if i==3 else 90))
        selected=module.select_sample(mappings,commons_rows,3,60,180)
        self.assertEqual(len(selected),12)
        self.assertTrue(all(r["expected_license_short_name"]=="CC0" for r in selected))
    def test_rejects_unresolved_segment(self):
        mappings=[];commons_rows=[]
        for t in module.TRACTATES:
            for i in range(5):
                sha=f"{len(mappings)+1:040x}"
                mappings.append(mapped(t,i+1,sha,status="no_exact_incipit_match_pending"))
                commons_rows.append(commons(sha))
        with self.assertRaisesRegex(ValueError, "only 0 eligible candidates"):
            module.select_sample(mappings,commons_rows,1,60,180)
    def test_needs_unique_source_labels(self):
        mappings=[];commons_rows=[]
        for t in module.TRACTATES:
            for i in range(6):
                sha=f"{len(mappings)+1:040x}"
                mappings.append(mapped(t,i+1,sha))
                commons_rows.append(commons(sha,label="shared" if i<2 else sha))
        selected=module.select_sample(mappings,commons_rows,4,60,180)
        self.assertEqual(len(selected),16)
        self.assertNotIn("shared",{r["source_as_listed"] for r in selected})

if __name__=="__main__": unittest.main()
