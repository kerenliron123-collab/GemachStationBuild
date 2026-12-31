import unittest
from score_blind_pairwise_choices import score

class OneChoiceTests(unittest.TestCase):
    def setUp(self):
        self.key={"study_id":"test","blind_mapping":[]};self.choices=[]
        for i in range(20):
            pair=f"P{i:02}";m="A" if i%2==0 else "B";b="B" if m=="A" else "A";source=f"S{i:02}"
            self.key["blind_mapping"] += [
              {"pair_code":pair,"source_id":source,"blind_id":pair+"-1","candidate_label":m,"arm":"memory"},
              {"pair_code":pair,"source_id":source,"blind_id":pair+"-2","candidate_label":b,"arm":"baseline"}]
            self.choices.append({"pair_code":pair,"choice":m})
    def test_memory_preference_passes(self):
        r=score(self.choices,self.key);self.assertEqual(r["status"],"PASS");self.assertGreater(r["paired_bootstrap_95_ci"]["lower_95"],0)
    def test_ties_block(self):
        d=[{"pair_code":f"P{i:02}","choice":"tie"} for i in range(20)]
        r=score(d,self.key);self.assertEqual(r["ties"],20);self.assertEqual(r["status"],"BLOCKED")
    def test_duplicate_or_missing_choice_rejected(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):score(self.choices+[self.choices[0]],self.key)
        with self.assertRaisesRegex(ValueError,"one choice"):score(self.choices[:-1],self.key)
    def test_bad_private_key_rejected(self):
        with self.assertRaisesRegex(ValueError,"invalid private mapping|20 unique complete"):
            score(self.choices,{"blind_mapping":self.key["blind_mapping"][:-1]})
if __name__=="__main__":unittest.main()
