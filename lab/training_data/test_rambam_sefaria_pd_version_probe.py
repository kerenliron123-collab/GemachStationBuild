import hashlib,json,unittest
from rambam_sefaria_pd_version_probe import probe_candidate,run_probe
SPEC={"candidate_id":"rambam-test","work":"משנה תורה — בדיקה","index_title":"Mishneh Torah, Foundations of the Torah","reference":"Mishneh Torah, Foundations of the Torah 5:1","about_url":"https://www.sefaria.org/example"}
class Response:
 status=200
 def __init__(self,data): self.data=json.dumps(data).encode()
 def read(self): return self.data
 def __enter__(self): return self
 def __exit__(self,*a): return False
def text_payload(**kw):
 d={"ref":SPEC["reference"],"versions":[{"versionTitle":"Torat Emet 363","language":"he","license":"CC-BY-NC","versionSource":"https://toratemetfreeware.com/","text":["הלכה א"]}]}; d.update(kw); return d
def versions_payload(license="CC-BY-NC"):
 return [{"versionTitle":"Torat Emet 363","language":"he","license":license,"versionSource":"https://toratemetfreeware.com/"}]
def opener_for(text_data,version_data):
 def open_url(request,timeout=30): return Response(text_data if "/api/v3/texts/" in request.full_url else version_data)
 return open_url
class ProbeTests(unittest.TestCase):
 def test_detects_about_vs_api_conflict(self):
  r=probe_candidate(SPEC,opener_for(text_payload(),versions_payload()))
  self.assertEqual(r["about_page_license"],"Public Domain")
  self.assertEqual(r["texts_v3_license"],"CC-BY-NC")
  self.assertEqual(r["versions_api_license"],"CC-BY-NC")
  self.assertTrue(r["api_endpoints_agree"]); self.assertTrue(r["license_metadata_conflict"])
  self.assertFalse(r["eligible_for_current_commercial_training_scope"])
  self.assertEqual(r["source_text_sha256"],hashlib.sha256("הלכה א".encode()).hexdigest())
  self.assertFalse(r["source_text_exported"]); self.assertFalse(r["training_authorized"])
 def test_api_license_disagreement_fails_closed(self):
  with self.assertRaisesRegex(ValueError,"API license endpoints disagree"):
   probe_candidate(SPEC,opener_for(text_payload(),versions_payload("Public Domain")))
 def test_wrong_ref_rejected(self):
  with self.assertRaisesRegex(ValueError,"Reference mismatch"):
   probe_candidate(SPEC,opener_for(text_payload(ref="Mishneh Torah, Torah Study 1:6"),versions_payload()))
 def test_wrong_version_rejected(self):
  d=text_payload(); d["versions"][0]["versionTitle"]="Wikisource Mishneh Torah"
  with self.assertRaisesRegex(ValueError,"exact 'Torat Emet 363' Texts v3 version"):
   probe_candidate(SPEC,opener_for(d,versions_payload()))
 def test_nonhebrew_rejected(self):
  d=text_payload(); d["versions"][0]["language"]="en"
  with self.assertRaisesRegex(ValueError,"not Hebrew"):
   probe_candidate(SPEC,opener_for(d,versions_payload()))
 def test_empty_text_rejected(self):
  d=text_payload(); d["versions"][0]["text"]=[]
  with self.assertRaisesRegex(ValueError,"No Hebrew text"):
   probe_candidate(SPEC,opener_for(d,versions_payload()))
 def test_report_keeps_training_blocked(self):
  r=run_probe([SPEC],opener_for(text_payload(),versions_payload()))
  self.assertEqual(r["verified_candidate_count"],1); self.assertEqual(r["failed_candidate_count"],0)
  self.assertEqual(r["license_metadata_conflict_count"],1); self.assertEqual(r["commercial_training_eligible_count"],0)
  self.assertEqual(r["training_authorized_count"],0); self.assertFalse(r["dataset_created"])
  self.assertFalse(r["model_weights_changed"]); self.assertFalse(r["source_text_exported"])
if __name__=="__main__": unittest.main()
