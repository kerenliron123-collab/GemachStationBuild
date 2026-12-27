import unittest
from audit_commons_leiden_pd_scans import classify_extmetadata

def field(value): return {"value":value}

class CommonsRightsTests(unittest.TestCase):
    def test_public_domain_mark_scan(self):
        result=classify_extmetadata({
            "LicenseShortName":field("Public domain"),
            "LicenseUrl":field("https://creativecommons.org/publicdomain/mark/1.0/"),
            "UsageTerms":field("Public domain"),
            "Copyrighted":field("False"),
            "ImageDescription":field("PD-scan (PD-old-100-expired)")
        })
        self.assertEqual(result["status"],"verified_public_domain_scan")
    def test_public_domain_scan_tag_without_pdm_url(self):
        result=classify_extmetadata({
            "LicenseShortName":field("Public domain"),
            "LicenseUrl":field(""),
            "UsageTerms":field("PD-scan"),
        })
        self.assertEqual(result["status"],"verified_public_domain_scan")
    def test_noncommercial_is_excluded(self):
        result=classify_extmetadata({
            "LicenseShortName":field("CC BY-NC 4.0"),
            "LicenseUrl":field("https://creativecommons.org/licenses/by-nc/4.0/"),
        })
        self.assertEqual(result["status"],"excluded_noncommercial")
    def test_generic_cc_license_is_not_public_domain(self):
        result=classify_extmetadata({
            "LicenseShortName":field("CC BY-SA 4.0"),
            "LicenseUrl":field("https://creativecommons.org/licenses/by-sa/4.0/"),
        })
        self.assertEqual(result["status"],"not_verified_public_domain")
    def test_pd_label_without_pdm_or_scan_is_pending(self):
        result=classify_extmetadata({"LicenseShortName":field("Public domain")})
        self.assertEqual(result["status"],"public_domain_label_needs_license_detail_review")
    def test_missing_rights_metadata_is_pending(self):
        result=classify_extmetadata({})
        self.assertEqual(result["status"],"rights_metadata_missing")

if __name__=="__main__":unittest.main()
