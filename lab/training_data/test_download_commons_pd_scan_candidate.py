import hashlib,json,tempfile,unittest
from pathlib import Path
from io import BytesIO
from pypdf import PdfWriter
from download_commons_pd_scan_candidate import load_candidate,verify_pdf,get_file_info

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

if __name__=="__main__":unittest.main()
