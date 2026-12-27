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
    def test_public_domain_label_and_copyrighted_false_is_verified_when_url_missing(self):
        result=classify_extmetadata({
            "LicenseShortName":field("Public domain"),
            "LicenseUrl":field(""),
            "UsageTerms":field("Public domain"),
            "Copyrighted":field("False"),
        })
        self.assertEqual(result["status"],"verified_public_domain_scan")

    def test_public_domain_label_and_copyrighted_true_remains_pending(self):
        result=classify_extmetadata({
            "LicenseShortName":field("Public domain"),
            "LicenseUrl":field(""),
            "UsageTerms":field("Public domain"),
            "Copyrighted":field("True"),
        })
        self.assertEqual(result["status"],"public_domain_label_needs_license_detail_review")

    def test_missing_rights_metadata_is_pending(self):
        result=classify_extmetadata({})
        self.assertEqual(result["status"],"rights_metadata_missing")

    def test_explicit_scan_titles_are_deduplicated_from_source_manifest(self):
        import json
        import tempfile
        from pathlib import Path
        from audit_commons_leiden_pd_scans import load_explicit_scan_file_rows
        rows=[
            {"candidate_id":"one","commons_file_title":"File:Example.pdf",
             "sample_file_checks":[{"file_title":"File:Page.jpg"},{"file_title":"File:Example.pdf"}]},
            {"candidate_id":"two","sample_file_checks":[{"file_title":"File:Other.jpg"}]},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"manifest.jsonl"
            path.write_text("".join(json.dumps(row)+"\n" for row in rows),encoding="utf-8")
            result=load_explicit_scan_file_rows(path)
        self.assertEqual([row["title"] for row in result],["File:Example.pdf","File:Page.jpg","File:Other.jpg"])

    def test_explicit_scan_manifest_rejects_non_file_titles(self):
        import json
        import tempfile
        from pathlib import Path
        from audit_commons_leiden_pd_scans import load_explicit_scan_file_rows
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"manifest.jsonl"
            path.write_text(json.dumps({"candidate_id":"bad","commons_file_title":"not-a-file"})+"\n",encoding="utf-8")
            with self.assertRaises(ValueError):
                load_explicit_scan_file_rows(path)

    def test_public_domain_mark_detected_when_license_url_is_html_link(self):
        result=classify_extmetadata({
            "LicenseShortName":field("Public domain"),
            "LicenseUrl":field('<a href="https://creativecommons.org/publicdomain/mark/1.0/">Public Domain Mark 1.0</a>'),
            "UsageTerms":field("Public domain")
        })
        self.assertEqual(result["status"],"verified_public_domain_scan")

    def test_pdm_uri_alone_is_explicit_public_domain_evidence(self):
        result=classify_extmetadata({
            "LicenseShortName":field("PD-old-100"),
            "LicenseUrl":field('<a href="https://creativecommons.org/publicdomain/mark/1.0/">Public Domain Mark 1.0</a>'),
            "UsageTerms":field(""),
        })
        self.assertEqual(result["status"],"verified_public_domain_scan")

    def test_noncommercial_marker_overrides_public_domain_mark(self):
        result=classify_extmetadata({
            "LicenseShortName":field("CC BY-NC 4.0"),
            "LicenseUrl":field("https://creativecommons.org/publicdomain/mark/1.0/"),
            "UsageTerms":field("Non-commercial only"),
        })
        self.assertEqual(result["status"],"excluded_noncommercial")

    def test_commons_fetch_retries_429_and_honors_retry_after(self):
        import io
        import json
        from email.message import Message
        from unittest.mock import patch
        from urllib.error import HTTPError
        from audit_commons_leiden_pd_scans import fetch_json
        calls = {"count": 0}
        class Response:
            status = 200
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return json.dumps({"query": {"ok": True}}).encode("utf-8")
        headers = Message()
        headers["Retry-After"] = "0"
        def fake_urlopen(*args, **kwargs):
            calls["count"] += 1
            if calls["count"] == 1:
                raise HTTPError("https://commons.wikimedia.org/w/api.php", 429, "Too Many Requests", headers, io.BytesIO(b""))
            return Response()
        with patch("urllib.request.urlopen", side_effect=fake_urlopen), patch("time.sleep") as sleep:
            result = fetch_json({"action": "query"})
        self.assertEqual(result["query"]["ok"], True)
        self.assertEqual(calls["count"], 2)
        sleep.assert_called_once_with(2.0)

if __name__=="__main__":unittest.main()
