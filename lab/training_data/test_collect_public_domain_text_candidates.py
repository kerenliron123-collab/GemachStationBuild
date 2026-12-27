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
      "source_text_characters":len(text),"source_group_id":"tanach-text-only",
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

if __name__=="__main__":unittest.main()
