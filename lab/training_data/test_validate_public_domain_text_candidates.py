import hashlib,json,tempfile,unittest
from pathlib import Path
from validate_public_domain_text_candidates import read

def row():
    text="טקסט מקור"
    return {"candidate_id":"id1","domain":"tanakh","work":"בראשית","reference":"Genesis 1:1","edition":"Test edition","license":"Public Domain","source_url":"https://example.org/text","version_source_url":"https://example.org/source","source_text":text,"source_text_structure":text,"reference_structure":{"node_type":"JaggedArrayNode","depth":2,"section_names":["Chapter","Verse"],"address_types":["Integer","Integer"]},"source_text_sha256":hashlib.sha256(text.encode()).hexdigest(),"source_language":"he","source_segment_count":1,"api_reference_verified":True,"api_exact_version_found":True,"api_license_matches":True,"api_language_matches":True,"source_text_returned_from_exact_api_version":True,"human_review_status":"pending_source_and_rights_review","training_rights_verified":False,"training_authorized":False,"dataset_imported":False,"model_weights_changed":False}

class CandidateTests(unittest.TestCase):
    def validate(self,r):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.jsonl";p.write_text(json.dumps(r,ensure_ascii=False)+"\n",encoding="utf-8")
            return read(p)
    def test_valid_pending_candidate(self):
        self.assertEqual(len(self.validate(row())),1)
    def test_tampered_hash_rejected(self):
        r=row();r["source_text"]="שינוי"
        with self.assertRaises(ValueError):self.validate(r)
    def test_non_public_domain_license_rejected(self):
        r=row();r["license"]="CC-BY"
        with self.assertRaises(ValueError):self.validate(r)
    def test_training_authorization_rejected(self):
        r=row();r["training_authorized"]=True
        with self.assertRaises(ValueError):self.validate(r)
    def test_non_hebrew_candidate_rejected(self):
        r=row();r["source_language"]="en"
        with self.assertRaises(ValueError):self.validate(r)
    def test_nested_structure_must_reproduce_flattened_text(self):
        r=row();r["source_text_structure"]=["different"]
        with self.assertRaises(ValueError):self.validate(r)
    def test_reference_structure_must_be_text_node(self):
        r=row();r["reference_structure"]["node_type"]="ArrayMapNode"
        with self.assertRaises(ValueError):self.validate(r)
    def test_pending_state_required(self):
        r=row();r["human_review_status"]="approved"
        with self.assertRaises(ValueError):self.validate(r)

if __name__=="__main__":unittest.main()
