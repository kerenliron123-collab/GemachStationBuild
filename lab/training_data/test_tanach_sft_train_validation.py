import gzip, hashlib, json, tempfile, unittest
from pathlib import Path
import validate_tanach_sft_train_validation as v

def sha(b): return hashlib.sha256(b).hexdigest()
def st(s): return sha(s.encode())
def write_rows(p,rows): p.write_text("".join(json.dumps(r,ensure_ascii=False,separators=(",",":"))+"\n" for r in rows),encoding="utf-8")

def fixture(root):
    (root/"provenance").mkdir(parents=True); rows={}; groups={}; prov=[]
    sources=[
      ("train","s1","Genesis 1:1","בראשית 1:1","g1",'<v n="1"><w>אב</w></v>'),
      ("validation","s2","Genesis 2:1","בראשית 2:1","g2",'<v n="1"><w>גד</w></v>')]
    for split,sid,en,he,g,target in sources:
        rows[split]=[]; groups[split]=[{"source_group_sha256":st("tanach-source-group-v1|"+g),"domain":"tanakh"}]
        for lang,ref,prefix in [("en",en,v.EN_PREFIX),("he",he,v.HE_PREFIX)]:
            rows[split].append({"prompt":[{"role":"system","content":"system"},{"role":"user","content":prefix+ref+"."}],
                                "completion":[{"role":"assistant","content":target}]})
            prov.append({"language":lang,"source_id":sid,"reference_en":en,"reference_he":he,
                         "source_archive_sha256":v.ARCHIVE_SHA,"verse_xml_sha256":st(target),
                         "source_attribution":v.ATTRIBUTION,"publisher_training_permission":True,
                         "user_dataset_preparation_authorized":True,"training_execution_authorized":False,"split":split})
    hashes={}
    for split in ("train","validation"):
        p=root/(split+".jsonl");write_rows(p,rows[split]);hashes[split+".jsonl"]=sha(p.read_bytes())
    pp=root/"provenance"/"train_validation_provenance.jsonl.gz"
    with gzip.open(pp,"wt",encoding="utf-8") as f:
        for r in prov:f.write(json.dumps(r,ensure_ascii=False)+"\n")
    hashes["provenance/train_validation_provenance.jsonl.gz"]=sha(pp.read_bytes())
    (root/"ATTRIBUTION.txt").write_text(v.ATTRIBUTION+"\n",encoding="utf-8")
    hashes["ATTRIBUTION.txt"]=sha((root/"ATTRIBUTION.txt").read_bytes())
    m={"schema_version":"tanach-us-uxlc-sft-train-validation-candidate-v1",
       "model_target":"dicta-il/DictaLM-3.0-1.7B-Instruct","dataset_mode":"tanakh_only_publisher_authorized",
       "source_archive_sha256":v.ARCHIVE_SHA,"source_book_xml_files":39,"publisher_training_permission_verified":True,
       "publisher_sft_permission":True,"dataset_preparation_authorized_by_user":True,
       "test_split_reserved_for_final_blind_evaluation":True,"test_split_emitted":False,"test_split_present":False,
       "blind_test_text_opened":False,"project_training_run_authorized":False,"blind_quality_gate_passed":False,
       "training_started":False,"model_weights_changed":False,"trainer_preflight_compatible":False,
       "required_attribution":v.ATTRIBUTION,"source_groups_by_split":groups,
       "split_source_groups":{"train":1,"validation":1},"split_examples":{"train":2,"validation":2},
       "total_examples":4,"dataset_file_sha256":hashes,
       "dataset_fingerprints":{s:sha(json.dumps(rows[s],ensure_ascii=False,sort_keys=True).encode()) for s in rows}}
    (root/"manifest.json").write_text(json.dumps(m),encoding="utf-8")

class CandidatePreflightTests(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);fixture(self.root)
    def tearDown(self): self.tmp.cleanup()
    def test_valid_train_validation_bundle_passes_but_training_stays_locked(self):
        r=v.validate_bundle(self.root);self.assertEqual(r["status"],"PASS_TRAIN_VALIDATION_PREFLIGHT_ONLY")
        self.assertFalse(r["training_authorized"]);self.assertFalse(r["model_weights_changed"])
    def test_test_file_is_rejected(self):
        (self.root/"test.jsonl").write_text("{}\n")
        with self.assertRaisesRegex(ValueError,"forbidden test"):v.validate_bundle(self.root)
    def test_group_overlap_is_rejected(self):
        p=self.root/"manifest.json";m=json.loads(p.read_text());m["source_groups_by_split"]["validation"]=m["source_groups_by_split"]["train"];p.write_text(json.dumps(m))
        with self.assertRaisesRegex(ValueError,"group leakage"):v.validate_bundle(self.root)
    def test_file_hash_mismatch_is_rejected(self):
        p=self.root/"train.jsonl";p.write_text(p.read_text()+"{}\n")
        with self.assertRaisesRegex(ValueError,"SHA-256 mismatch"):v.validate_bundle(self.root)
    def test_provenance_cannot_authorize_training(self):
        p=self.root/"provenance"/"train_validation_provenance.jsonl.gz"
        with gzip.open(p,"rt",encoding="utf-8") as f: rs=[json.loads(x) for x in f]
        rs[0]["training_execution_authorized"]=True
        with gzip.open(p,"wt",encoding="utf-8") as f:
            for r in rs:f.write(json.dumps(r)+"\n")
        m=json.loads((self.root/"manifest.json").read_text());m["dataset_file_sha256"]["provenance/train_validation_provenance.jsonl.gz"]=sha(p.read_bytes());(self.root/"manifest.json").write_text(json.dumps(m))
        with self.assertRaisesRegex(ValueError,"permission/source mismatch"):v.validate_bundle(self.root)
    def test_malformed_xml_target_is_rejected(self):
        p=self.root/"train.jsonl";rs=[json.loads(x) for x in p.read_text().splitlines()];rs[0]["completion"][0]["content"]="<v>"
        write_rows(p,rs);m=json.loads((self.root/"manifest.json").read_text())
        m["dataset_file_sha256"]["train.jsonl"]=sha(p.read_bytes());m["dataset_fingerprints"]["train"]=sha(json.dumps(rs,ensure_ascii=False,sort_keys=True).encode());(self.root/"manifest.json").write_text(json.dumps(m))
        with self.assertRaisesRegex(ValueError,"invalid XML target"):v.validate_bundle(self.root)

if __name__=="__main__":unittest.main(verbosity=2)
