import hashlib,json,tempfile,unittest
from pathlib import Path
from io import BytesIO
from pypdf import PdfWriter
from download_commons_pd_scan_candidate import load_candidate,verify_pdf,get_file_info,fetch_pdf,fetch_candidate_pdf

def row():
    return {"candidate_id":"test","domain":"gemara_bavli","title":"Test",
            "commons_file_title":"File:Test.pdf","page_count":1,
            "rights_verified_from_file_page":True,"training_authorized":False,
            "dataset_imported":False,"model_weights_changed":False}

def pdf_bytes():
    stream=BytesIO();writer=PdfWriter();writer.add_blank_page(width=300,height=400);writer.write(stream)
    return stream.getvalue()

class ScanDownloadTests(unittest.TestCase):
    def test_pending_scan_candidate_loads(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"m.jsonl";path.write_text(json.dumps(row())+"\n",encoding="utf-8")
            self.assertEqual(load_candidate(path,"test")["candidate_id"],"test")
    def test_training_authorized_candidate_rejected(self):
        data=row();data["training_authorized"]=True
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"m.jsonl";path.write_text(json.dumps(data)+"\n",encoding="utf-8")
            with self.assertRaises(ValueError):load_candidate(path,"test")
    def test_pdf_page_count_and_sha_verified(self):
        data=pdf_bytes();result=verify_pdf(data,1,len(data))
        self.assertEqual(result["pages"],1)
        self.assertEqual(result["sha256"],hashlib.sha256(data).hexdigest())
    def test_wrong_page_count_rejected(self):
        data=pdf_bytes()
        with self.assertRaises(ValueError):verify_pdf(data,2,len(data))
    def test_wrong_size_rejected(self):
        data=pdf_bytes()
        with self.assertRaises(ValueError):verify_pdf(data,1,len(data)+1)
    def test_pdf_download_retries_http_429(self):
        import io
        from email.message import Message
        from urllib.error import HTTPError
        from unittest.mock import patch
        calls={"count":0}
        headers=Message();headers["Retry-After"]="0"
        class Response:
            status=200
            headers={"Content-Type":"application/pdf"}
            def __enter__(self):return self
            def __exit__(self,*args):return False
            def read(self):return b"%PDF-1.4 test"
        def fake_urlopen(*args,**kwargs):
            calls["count"]+=1
            if calls["count"]==1:
                raise HTTPError("https://example.org/test.pdf",429,"Too Many Requests",headers,io.BytesIO(b""))
            return Response()
        with patch("urllib.request.urlopen",side_effect=fake_urlopen),patch("time.sleep") as sleep:
            result=fetch_pdf("https://example.org/test.pdf")
        self.assertEqual(result,b"%PDF-1.4 test")
        self.assertEqual(calls["count"],2)
        sleep.assert_called_once_with(3.0)

    def test_cc_license_rejected_at_file_level(self):
        def fetcher(_):
            return {"query":{"pages":[{"title":"File:Test.pdf","imageinfo":[{
                "url":"https://example.org/test.pdf","size":10,"mime":"application/pdf",
                "extmetadata":{"LicenseShortName":{"value":"CC BY-NC 4.0"},
                "LicenseUrl":{"value":"https://creativecommons.org/licenses/by-nc/4.0/"}}}]}]}}
        with self.assertRaises(ValueError):get_file_info("File:Test.pdf",fetcher)
    def test_pd_mark_required_at_file_level(self):
        def fetcher(_):
            return {"query":{"pages":[{"title":"File:Test.pdf","imageinfo":[{
                "url":"https://example.org/test.pdf","size":10,"mime":"application/pdf",
                "extmetadata":{"LicenseShortName":{"value":"Public domain"},
                "LicenseUrl":{"value":"https://creativecommons.org/publicdomain/mark/1.0/"}}}]}]}}
        self.assertEqual(get_file_info("File:Test.pdf",fetcher)["rights"]["status"],"verified_public_domain_scan")

    def test_pd_label_plus_verified_manifest_pdm_is_accepted_when_api_url_blank(self):
        def fetcher(_):
            return {"query":{"pages":[{"title":"File:Test.pdf","imageinfo":[{
                "url":"https://example.org/test.pdf","size":10,"mime":"application/pdf",
                "extmetadata":{"LicenseShortName":{"value":"Public domain"},
                "LicenseUrl":{"value":""},"UsageTerms":{"value":"Public domain"}}}]}]}}
        result=get_file_info(
            "File:Test.pdf",fetcher,
            manifest_rights_verified=True,
            manifest_rights_status="Public Domain; Public Domain Mark 1.0"
        )
        self.assertEqual(result["rights"]["status"],"verified_public_domain_scan")
        self.assertIn("PDM 1.0",result["rights"]["verification_basis"])

    def test_pd_label_without_manifest_pdm_remains_pending(self):
        def fetcher(_):
            return {"query":{"pages":[{"title":"File:Test.pdf","imageinfo":[{
                "url":"https://example.org/test.pdf","size":10,"mime":"application/pdf",
                "extmetadata":{"LicenseShortName":{"value":"Public domain"},
                "LicenseUrl":{"value":""},"UsageTerms":{"value":"Public domain"}}}]}]}}
        with self.assertRaises(ValueError):
            get_file_info(
                "File:Test.pdf",fetcher,
                manifest_rights_verified=True,
                manifest_rights_status="Public Domain"
            )

    def test_noncommercial_api_metadata_not_overridden_by_manifest_pdm(self):
        def fetcher(_):
            return {"query":{"pages":[{"title":"File:Test.pdf","imageinfo":[{
                "url":"https://example.org/test.pdf","size":10,"mime":"application/pdf",
                "extmetadata":{"LicenseShortName":{"value":"CC BY-NC 4.0"},
                "LicenseUrl":{"value":""},"UsageTerms":{"value":"Non-commercial only"}}}]}]}}
        with self.assertRaises(ValueError):
            get_file_info(
                "File:Test.pdf",fetcher,
                manifest_rights_verified=True,
                manifest_rights_status="Public Domain; Public Domain Mark 1.0"
            )


    def test_hebbooks_source_mirror_must_match_exact_item(self):
        from download_commons_pd_scan_candidate import validated_source_mirror_url
        data=row()
        data.update({"source_item_id":"45298","source_collection":"HebrewBooks item 45298 (as stated on the Wikimedia Commons file page)",
                     "source_mirror_url":"https://download.hebrewbooks.org/downloadhandler.ashx?req=45298"})
        self.assertEqual(validated_source_mirror_url(data),data["source_mirror_url"])
        data["source_mirror_url"]="https://download.hebrewbooks.org/downloadhandler.ashx?req=99999"
        with self.assertRaises(ValueError):validated_source_mirror_url(data)
        data["source_mirror_url"]="http://download.hebrewbooks.org/downloadhandler.ashx?req=45298"
        with self.assertRaises(ValueError):validated_source_mirror_url(data)

    def test_hebbooks_mirror_used_only_after_commons_429(self):
        from unittest.mock import patch
        data=row()
        data.update({"source_item_id":"45298","source_collection":"HebrewBooks item 45298",
                     "source_mirror_url":"https://download.hebrewbooks.org/downloadhandler.ashx?req=45298"})
        info={"url":"https://upload.wikimedia.org/example.pdf"}
        with patch("download_commons_pd_scan_candidate.fetch_pdf",
                   side_effect=[RuntimeError("HTTP Error 429: Too Many Requests"),b"%PDF-1.4 mirror"]) as mocked:
            result,url,method=fetch_candidate_pdf(data,info)
        self.assertEqual(result,b"%PDF-1.4 mirror")
        self.assertEqual(url,data["source_mirror_url"])
        self.assertIn("HebrewBooks source-item",method)
        self.assertEqual(mocked.call_args_list[0].kwargs,{"retries":2})

    def test_mirror_pdf_checks_pages_and_hash_without_assuming_same_bytes_as_commons(self):
        data=pdf_bytes()
        result=verify_pdf(data,1,None)
        self.assertIsNone(result["size_matches_commons"])
        self.assertEqual(result["sha256"],hashlib.sha256(data).hexdigest())

if __name__=="__main__":unittest.main()
