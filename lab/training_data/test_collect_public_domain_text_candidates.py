import hashlib,json,tempfile,unittest
from pathlib import Path
from collect_public_domain_text_candidates import read_reports

def report_row(**updates):
    text="טקסט עברי מדויק"
    row={
      "candidate_id":"candidate-1","domain":"tanakh","reference_candidate":"Genesis 1:1",
      "normalized_reference":"Genesis 1:1","version_title_requested":"Tanach with Text Only",
      "license_returned":"Public Domain","reference_verified":True,"exact_version_found":True,
      "license_matches":True,"language_matches":True,"source_language_returned":"he",
      "source_url_returned":"https://tanach.us/Tanach.xml","source_text":text,
      "source_text_sha256":hashlib.sha256(text.encode()).hexdigest(),"text_segment_count":1,
      "source_text_characters":len(text),"source_text_structure":text,
      "node_type":"JaggedArrayNode","reference_depth":2,
      "reference_section_names":["Chapter","Verse"],"reference_address_types":["Integer","Integer"],
      "source_group_id":"tanach-text-only",
      "status":"public_domain_text_candidate_pending_human_review"
    }
    row.update(updates)
    return row

def write_report(path,rows,domain="tanakh"):
    path.write_text(json.dumps({"status":"sefaria_public_domain_probe_completed","domain":domain,"probe_count":len(rows),"results":rows},ensure_ascii=False),encoding="utf-8")

class CollectorTests(unittest.TestCase):
    def collect(self,rows,domain="tanakh"):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"r.json"
            write_report(p,rows,domain)
            return read_reports([p])
    def test_collects_exact_pd_hebrew_candidate_only_as_pending(self):
        rows,summary=self.collect([report_row()])
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["human_review_status"],"pending_source_and_rights_review")
        self.assertFalse(rows[0]["training_authorized"])
        self.assertFalse(rows[0]["dataset_imported"])
        self.assertEqual(rows[0]["version_source_url"],"https://tanach.us/Tanach.xml")
    def test_cc_text_is_not_added_to_pd_queue(self):
        r=report_row(status="open_license_alternative_not_public_domain",license_returned="CC-BY-SA")
        rows,summary=self.collect([r])
        self.assertEqual(rows,[])
        self.assertEqual(summary["open_license_alternative_count"],1)
    def test_noncommercial_text_is_excluded(self):
        r=report_row(status="excluded_noncommercial_not_for_training",license_returned="CC-BY-NC")
        rows,summary=self.collect([r])
        self.assertEqual(rows,[])
        self.assertEqual(summary["noncommercial_excluded_count"],1)
    def test_license_conflict_is_quarantined(self):
        r=report_row(status="license_metadata_conflict_pending_manual_review",license_returned="CC-BY-NC",license_conflict={"version_page_listing":"Public Domain","texts_api_returned":"CC-BY-NC"})
        rows,summary=self.collect([r])
        self.assertEqual(rows,[])
        self.assertEqual(summary["license_conflict_count"],1)
    def test_hash_mismatch_rejected(self):
        r=report_row(source_text_sha256="0"*64)
        with self.assertRaises(ValueError):self.collect([r])
    def test_missing_source_url_rejected(self):
        r=report_row(source_url_returned=None)
        with self.assertRaises(ValueError):self.collect([r])
    def test_non_hebrew_source_rejected(self):
        r=report_row(language_matches=False,source_language_returned="en")
        with self.assertRaises(ValueError):self.collect([r])
    def test_duplicate_candidate_with_different_text_rejected(self):
        a=report_row()
        other_text="טקסט אחר"
        b=report_row(source_text=other_text,source_text_sha256=hashlib.sha256(other_text.encode()).hexdigest())
        with self.assertRaises(ValueError):self.collect([a,b])
    def test_verse_already_covered_by_full_book_is_deduplicated(self):
        root_text="פסוק ראשון\nפסוק שני"
        root=report_row(candidate_id="genesis-full",normalized_reference="Genesis",reference_candidate="Genesis",
            source_text=root_text,source_text_sha256=hashlib.sha256(root_text.encode()).hexdigest(),
            source_text_structure=[["פסוק ראשון","פסוק שני"]],text_segment_count=2,source_text_characters=len(root_text))
        verse=report_row(candidate_id="genesis-1-1",normalized_reference="Genesis 1:1",reference_candidate="Genesis 1:1",
            source_text="פסוק ראשון",source_text_sha256=hashlib.sha256("פסוק ראשון".encode()).hexdigest(),
            source_text_structure="פסוק ראשון")
        rows,summary=self.collect([root,verse])
        self.assertEqual([r["candidate_id"] for r in rows],["genesis-full"])
        self.assertEqual(summary["overlapping_segment_candidates_removed_count"],1)
        self.assertEqual(summary["full_text_root_count"],1)
        self.assertEqual(summary["full_text_root_segment_count"],2)
        self.assertEqual(rows[0]["source_text_structure"],[["פסוק ראשון","פסוק שני"]])
    def test_non_torah_books_are_deduplicated_by_exact_locator(self):
        root_text="נביא א\nנביא ב"
        root=report_row(candidate_id="isaiah-full",normalized_reference="Isaiah",reference_candidate="Isaiah",
            source_text=root_text,source_text_sha256=hashlib.sha256(root_text.encode()).hexdigest(),
            source_text_structure=[["נביא א","נביא ב"]],text_segment_count=2,source_text_characters=len(root_text))
        verse=report_row(candidate_id="isaiah-1-1",normalized_reference="Isaiah 1:1",reference_candidate="Isaiah 1:1",
            source_text="נביא א",source_text_sha256=hashlib.sha256("נביא א".encode()).hexdigest(),
            source_text_structure="נביא א")
        rows,summary=self.collect([root,verse])
        self.assertEqual([r["candidate_id"] for r in rows],["isaiah-full"])
        self.assertEqual(summary["overlapping_segment_candidates_removed_count"],1)
        self.assertEqual(summary["full_text_root_count"],1)
    def test_same_text_at_different_verse_locator_is_not_deduplicated(self):
        root_text="א\nב"
        root=report_row(candidate_id="genesis-full",normalized_reference="Genesis",reference_candidate="Genesis",
            source_text=root_text,source_text_sha256=hashlib.sha256(root_text.encode()).hexdigest(),
            source_text_structure=[["א","ב"]],text_segment_count=2,source_text_characters=len(root_text))
        verse=report_row(candidate_id="genesis-1-1",normalized_reference="Genesis 1:1",reference_candidate="Genesis 1:1",
            source_text="ב",source_text_sha256=hashlib.sha256("ב".encode()).hexdigest(),
            source_text_structure="ב")
        rows,summary=self.collect([root,verse])
        self.assertEqual(len(rows),2)
        self.assertEqual(summary["overlapping_segment_candidates_removed_count"],0)

    def test_shulchan_aruch_full_section_deduplicates_exact_siman_seif(self):
        simanim=[[] for _ in range(117)]
        simanim[116]=["סעיף א","סעיף ב","סעיף ג","קטע מדויק"]
        full_text="\n".join(["סעיף א","סעיף ב","סעיף ג","קטע מדויק"])
        root=report_row(candidate_id="oc-full",domain="shulchan_aruch",
            normalized_reference="Shulchan Arukh, Orach Chayim",
            reference_candidate="Shulchan Arukh, Orach Chayim",
            source_text=full_text,source_text_sha256=hashlib.sha256(full_text.encode()).hexdigest(),
            source_text_structure=simanim,text_segment_count=4,source_text_characters=len(full_text))
        sample=report_row(candidate_id="oc-117-4",domain="shulchan_aruch",
            normalized_reference="Shulchan Arukh, Orach Chayim 117:4",
            reference_candidate="Shulchan Arukh, Orach Chayim 117:4",
            source_text="קטע מדויק",source_text_sha256=hashlib.sha256("קטע מדויק".encode()).hexdigest(),
            source_text_structure="קטע מדויק")
        rows,summary=self.collect([root,sample],domain="shulchan_aruch")
        self.assertEqual([r["candidate_id"] for r in rows],["oc-full"])
        self.assertEqual(summary["overlapping_segment_candidates_removed_count"],1)
        self.assertEqual(summary["overlap_dedup_removed_by_domain"],{"shulchan_aruch":1})
        self.assertEqual(summary["full_text_root_count"],1)
        self.assertEqual(summary["shulchan_aruch_full_section_count"],1)
        self.assertEqual(summary["full_text_root_segment_count"],4)
    def test_same_shulchan_text_at_different_siman_seif_is_not_deduplicated(self):
        simanim=[[] for _ in range(117)]
        simanim[116]=["טקסט א","טקסט ב"]
        full_text="טקסט א\nטקסט ב"
        root=report_row(candidate_id="oc-full",domain="shulchan_aruch",
            normalized_reference="Shulchan Arukh, Orach Chayim",
            reference_candidate="Shulchan Arukh, Orach Chayim",
            source_text=full_text,source_text_sha256=hashlib.sha256(full_text.encode()).hexdigest(),
            source_text_structure=simanim,text_segment_count=2,source_text_characters=len(full_text))
        sample=report_row(candidate_id="oc-117-1",domain="shulchan_aruch",
            normalized_reference="Shulchan Arukh, Orach Chayim 117:1",
            reference_candidate="Shulchan Arukh, Orach Chayim 117:1",
            source_text="טקסט ב",source_text_sha256=hashlib.sha256("טקסט ב".encode()).hexdigest(),
            source_text_structure="טקסט ב")
        rows,summary=self.collect([root,sample],domain="shulchan_aruch")
        self.assertEqual(len(rows),2)
        self.assertEqual(summary["overlapping_segment_candidates_removed_count"],0)

    def test_different_editions_are_not_deduplicated(self):
        root_text="פסוק ראשון\nפסוק שני"
        root=report_row(candidate_id="genesis-full",normalized_reference="Genesis",reference_candidate="Genesis",
            source_text=root_text,source_text_sha256=hashlib.sha256(root_text.encode()).hexdigest(),
            source_text_structure=[["פסוק ראשון","פסוק שני"]],text_segment_count=2,source_text_characters=len(root_text))
        verse=report_row(candidate_id="genesis-1-1",normalized_reference="Genesis 1:1",reference_candidate="Genesis 1:1",
            source_text="פסוק ראשון",source_text_sha256=hashlib.sha256("פסוק ראשון".encode()).hexdigest(),
            source_text_structure="פסוק ראשון",version_title_requested="Another edition")
        rows,summary=self.collect([root,verse])
        self.assertEqual(len(rows),2)
        self.assertEqual(summary["overlapping_segment_candidates_removed_count"],0)

if __name__=="__main__":unittest.main()
