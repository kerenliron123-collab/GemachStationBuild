import hashlib,json,tempfile,unittest
from pathlib import Path
from validate_blind_evaluation_permissions import validate_blind_evaluation_permissions,validate_report_source_permission

TEXT="fixed exact source text"
DIGEST=hashlib.sha256(TEXT.encode("utf-8")).hexdigest()
CHECKS={"reference_checked":True,"edition_checked":True,"source_text_checked":True,"license_checked":True,"attribution_checked":True}
def source_registry_row():
 return {"record_type":"approved_runtime_source_memory","approval_id":"source-approval-1","source_id":"source-1","source_text_sha256":DIGEST,"domain":"test-domain","work":"Test Work","reference":"Test Work 1:1","version_title":"Verified Edition","license":"CC-BY-SA","source_url":"https://example.org/source","attribution_url":"https://example.org/attribution","source_checks":CHECKS,"public_test_overlap":False}
def source_approval_row():
 return {"approval_id":"source-approval-1","source_id":"source-1","work":"Test Work","reference":"Test Work 1:1","source_text":TEXT}
def permission_row():
 s=source_registry_row()
 return {"evaluation_permission_id":"blind-permission-1","blind_evaluation_approval_id":"blind-approval-1","source_approval_id":"source-approval-1","source_id":"source-1","source_text_sha256":DIGEST,"domain":"test-domain","work":"Test Work","reference":"Test Work 1:1","version_title":"Verified Edition","license":"CC-BY-SA","source_url":s["source_url"],"attribution_url":s["attribution_url"],"rights_status":"verified","rights_basis":"CC-BY-SA source license and attribution record","rights_evidence_urls":[s["source_url"],s["attribution_url"]],"source_checks":dict(CHECKS),"permission_status":"approved","approved_by":"user_explicit_blind_evaluation_approval","approved_at":"2026-12-29","approval_evidence":"Separate explicit approval for private blind evaluation only.","usage_scope":"private_blind_evaluation_only","blind_evaluation_allowed":True,"private_blind_holdout_eligible":True,"public_test_overlap":False,"runtime_retrieval_allowed":False,"sft_eligible":False,"lora_eligible":False,"model_rewrite_allowed":False,"model_weights_update_allowed":False}
class BlindEvaluationPermissionTests(unittest.TestCase):
 def write_inputs(self,root,rows):
  approvals=root/"approvals.jsonl";approvals.write_text(json.dumps(source_approval_row())+"\n",encoding="utf-8")
  registry=root/"registry.js";registry.write_text("const records = Object.freeze("+json.dumps([source_registry_row()])+");\n",encoding="utf-8")
  permissions=root/"permissions.json";permissions.write_text(json.dumps({"schema_version":1,"permissions":rows}),encoding="utf-8")
  split=root/"split-isolation.json"
  clean=[{"source_id":"source-1","source_approval_id":"source-approval-1","source_text_sha256":DIGEST,"reference":"Test Work 1:1","split_clean":True,"max_train_shared_chars":0,"max_validation_shared_chars":0,"max_public_question_shared_chars":0}] if rows else []
  split.write_text(json.dumps({"schema_version":1,"current_permissions_review":{"approved_permission_records":len(rows),"split_clean_permission_records":len(clean),"split_blocked_permission_records":0,"clean_existing_permissions":clean,"blocked_existing_permissions":[]} }),encoding="utf-8")
  return permissions,approvals,registry,split
 def test_empty_registry_valid_but_authorizes_no_source(self):
  with tempfile.TemporaryDirectory() as tmp:
   result=validate_blind_evaluation_permissions(*self.write_inputs(Path(tmp),[]))
   self.assertEqual(result["approved_blind_evaluation_sources"],0);self.assertEqual(result["packet_generation_authorized_sources"],0)
 def test_separate_approval_with_rights_is_accepted(self):
  with tempfile.TemporaryDirectory() as tmp:
   result=validate_blind_evaluation_permissions(*self.write_inputs(Path(tmp),[permission_row()]))
   self.assertEqual(result["approved_blind_evaluation_sources"],1)
 def test_read_only_runtime_permission_is_not_blind_permission(self):
  p=permission_row();p["usage_scope"]="read_only_exact_source_retrieval";p["blind_evaluation_allowed"]=False;p["private_blind_holdout_eligible"]=False
  with tempfile.TemporaryDirectory() as tmp:
   with self.assertRaisesRegex(ValueError,"wrong scope"):validate_blind_evaluation_permissions(*self.write_inputs(Path(tmp),[p]))
 def test_wrong_source_hash_rejected(self):
  p=permission_row();p["source_text_sha256"]="0"*64
  with tempfile.TemporaryDirectory() as tmp:
   with self.assertRaisesRegex(ValueError,"SHA-256 mismatch"):validate_blind_evaluation_permissions(*self.write_inputs(Path(tmp),[p]))
 def test_public_test_overlap_rejected(self):
  p=permission_row();p["public_test_overlap"]=True
  with tempfile.TemporaryDirectory() as tmp:
   with self.assertRaisesRegex(ValueError,"public test"):validate_blind_evaluation_permissions(*self.write_inputs(Path(tmp),[p]))
 def test_no_permission_fails_closed_for_packet_source(self):
  with self.assertRaisesRegex(ValueError,"No separate"):validate_report_source_permission({"approval_id":"source-approval-1"},{"work":"Test Work","reference":"Test Work 1:1"},TEXT,{})
 def test_previously_blind_reviewed_source_cannot_enter_new_holdout(self):
  p=permission_row();p["source_id"]="tanakh-d898ea63697883bb01a8"
  report={"approval_id":"source-approval-1"};source={"work":"Test Work","reference":"Test Work 1:1"}
  with self.assertRaisesRegex(ValueError,"previous blind evaluation"):
   validate_report_source_permission(report,source,TEXT,{"source-approval-1":p})
 def test_report_text_hash_must_match_permission(self):
  with self.assertRaisesRegex(ValueError,"SHA-256"):validate_report_source_permission({"approval_id":"source-approval-1"},{"work":"Test Work","reference":"Test Work 1:1"},TEXT+" changed",{"source-approval-1":permission_row()})
 def test_source_with_permission_but_no_split_allowlist_is_rejected(self):
  p=permission_row()
  report={"approval_id":"source-approval-1"}
  source={"work":"Test Work","reference":"Test Work 1:1"}
  with self.assertRaisesRegex(ValueError,"not split-isolated"):
   validate_report_source_permission(report,source,TEXT,{"source-approval-1":p})
if __name__=="__main__":unittest.main(verbosity=2)
