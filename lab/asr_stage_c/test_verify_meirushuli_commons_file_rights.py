import importlib.util, unittest
from pathlib import Path
SCRIPT=Path(__file__).with_name("verify_meirushuli_commons_file_rights.py")
spec=importlib.util.spec_from_file_location("verify",SCRIPT)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

EXPECTED={"commons_sha1":"abc123","expected_size_bytes":1000,
          "expected_author":"מאירושולי","expected_credit":"Own work"}

def payload(sha="abc123",size=1000,license_name="CC0 1.0",artist="<a>מאירושולי</a>",
            credit="<p>Own work</p>",license_url="https://creativecommons.org/publicdomain/zero/1.0/"):
    return {"query":{"pages":[{"pageid":77,"title":"File:test.ogg","imageinfo":[{
        "sha1":sha,"size":size,"extmetadata":{
            "LicenseShortName":{"value":license_name},"LicenseUrl":{"value":license_url},
            "Artist":{"value":artist},"Credit":{"value":credit},"UsageTerms":{"value":"Creative Commons Zero"}
        }}]}]}}

class VerifyCommonsRightsTests(unittest.TestCase):
    def test_matches_cc0_page_author_credit_sha_and_size(self):
        result=module.verify_record(EXPECTED,payload(),200)
        self.assertEqual(result["rights_recheck_status"],"individual_commons_page_metadata_match")
        self.assertTrue(result["sha1_matches"]);self.assertTrue(result["size_matches"])
        self.assertTrue(result["license_matches_cc0_1_0"]);self.assertTrue(result["author_matches"])
        self.assertTrue(result["credit_matches"])
    def test_rejects_changed_sha(self):
        result=module.verify_record(EXPECTED,payload(sha="different"),200)
        self.assertEqual(result["rights_recheck_status"],"pending_metadata_mismatch_or_missing_field")
        self.assertFalse(result["sha1_matches"])
    def test_rejects_size_mismatch(self):
        result=module.verify_record(EXPECTED,payload(size=999),200)
        self.assertFalse(result["size_matches"])
    def test_rejects_non_cc0_license(self):
        result=module.verify_record(EXPECTED,payload(license_name="CC BY-SA 4.0"),200)
        self.assertFalse(result["license_matches_cc0_1_0"])
    def test_rejects_wrong_author_or_credit(self):
        result=module.verify_record(EXPECTED,payload(artist="someone else",credit="unknown"),200)
        self.assertFalse(result["author_matches"]);self.assertFalse(result["credit_matches"])
    def test_missing_page_is_pending(self):
        result=module.verify_record(EXPECTED,{"query":{"pages":[{"missing":True,"title":"File:test.ogg"}]}},200)
        self.assertEqual(result["rights_recheck_status"],"commons_file_page_missing")

if __name__=="__main__":unittest.main()
