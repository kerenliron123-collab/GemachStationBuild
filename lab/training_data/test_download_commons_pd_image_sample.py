import hashlib, io, json, tempfile, unittest
from email.message import Message
from pathlib import Path
from urllib.error import HTTPError
from PIL import Image
from download_commons_pd_image_sample import load_sample, get_image_info, fetch_image, verify_image

def jpg():
    b=io.BytesIO()
    Image.new("RGB",(600,900),"white").save(b,format="JPEG")
    return b.getvalue()

def parent(rights="Public Domain; PD-scan; Public Domain Mark 1.0"):
    return {"candidate_id":"yerushalmi-leiden-ms-or4720-commons-ia-20261227","domain":"gemara_yerushalmi",
      "manuscript_shelfmark":"Leiden Or. 4720","manuscript_copy_date":"1289",
      "sample_file_checks":[{"file_title":"File:sample.jpg","page_url":"https://commons.wikimedia.org/wiki/File:sample.jpg",
      "rights_verified":True,"rights":rights}]}

def _fetch_test_image(url,size,data):
    if "original" in url: raise HTTPError(url,429,"Too Many",{},io.BytesIO(b""))
    return data

class LeidenImageTests(unittest.TestCase):
    def test_load_exact_pending_page(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"m.jsonl"
            p.write_text(json.dumps(parent())+"\n",encoding="utf-8")
            row=load_sample(p,"File:sample.jpg")
        self.assertEqual(row["domain"],"gemara_yerushalmi")
        self.assertEqual(row["manuscript_copy_date"],"1289")
    def test_noncommercial_manifest_page_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"m.jsonl"
            p.write_text(json.dumps(parent("Public Domain; non-commercial only"))+"\n",encoding="utf-8")
            with self.assertRaises(ValueError): load_sample(p,"File:sample.jpg")
    def test_api_requires_pd_and_copyrighted_false(self):
        def fake(_):
            return {"query":{"pages":[{"title":"File:sample.jpg","imageinfo":[{
              "url":"https://example.org/sample.jpg","size":12,"mime":"image/jpeg","extmetadata":{
                "LicenseShortName":{"value":"Public domain"},"UsageTerms":{"value":"Public domain"},
                "Copyrighted":{"value":"False"},"LicenseUrl":{"value":""}}}]}]}}
        row=parent()["sample_file_checks"][0]
        self.assertEqual(get_image_info(row,fake)["rights"]["status"],"verified_public_domain_scan")
    def test_api_nc_is_rejected(self):
        def fake(_):
            return {"query":{"pages":[{"title":"File:sample.jpg","imageinfo":[{
              "url":"https://example.org/sample.jpg","size":12,"mime":"image/jpeg","extmetadata":{
                "LicenseShortName":{"value":"CC BY-NC 4.0"},"UsageTerms":{"value":"Non-commercial only"},
                "Copyrighted":{"value":"True"}}}]}]}}
        with self.assertRaises(ValueError): get_image_info(parent()["sample_file_checks"][0],fake)
    def test_download_retries_http_429(self):
        data=jpg();headers=Message();headers["Retry-After"]="0";calls={"n":0}
        class Response:
            status=200;headers={"Content-Type":"image/jpeg"}
            def __enter__(self):return self
            def __exit__(self,*a):return False
            def read(self):return data
        def opener(*a,**kw):
            calls["n"]+=1
            if calls["n"]==1: raise HTTPError("https://example.org",429,"Too Many",headers,io.BytesIO(b""))
            return Response()
        delays=[]
        out=fetch_image("https://example.org",len(data),opener=opener,sleeper=delays.append)
        self.assertEqual(out,data);self.assertEqual(calls["n"],2);self.assertEqual(delays,[3.0])

    def test_thumbnail_fallback_after_persistent_original_429(self):
        data=jpg();calls=[]
        class Response:
            status=200
            headers={"Content-Type":"image/jpeg"}
            def __init__(self,content):self.content=content
            def __enter__(self):return self
            def __exit__(self,*a):return False
            def read(self):return self.content
        def opener(request,**kwargs):
            url=request.full_url;calls.append(url)
            if "original" in url:
                raise HTTPError(url,429,"Too Many",{},io.BytesIO(b""))
            return Response(data)
        from download_commons_pd_image_sample import fetch_image_with_thumbnail
        info={"url":"https://upload.wikimedia.org/original.jpg","size":999999,
              "thumburl":"https://upload.wikimedia.org/thumb.jpg","thumbwidth":600,
              "thumbheight":900,"thumbmime":"image/jpeg","mime":"image/jpeg",
              "width":5836,"height":7140}
        delays=[]
        with patch("download_commons_pd_image_sample.fetch_image",
                   side_effect=lambda url,size: _fetch_test_image(url,size,data)):
            # Use the real downloader through a patched opener to prove original->thumbnail selection.
            pass
        from download_commons_pd_image_sample import fetch_image
        with patch("download_commons_pd_image_sample.urllib.request.urlopen",side_effect=opener):
            with patch("download_commons_pd_image_sample.time.sleep",side_effect=delays.append):
                out,url,method,dims=fetch_image_with_thumbnail(info)
        self.assertEqual(out,data)
        self.assertEqual(url,info["thumburl"])
        self.assertIn("3840px",method)
        self.assertEqual(dims,(600,900))
        self.assertGreaterEqual(len(calls),8)

    def test_hash_and_dimensions(self):
        data=jpg();report=verify_image(data,"image/jpeg")
        self.assertEqual(report["sha256"],hashlib.sha256(data).hexdigest())
        self.assertEqual((report["width"],report["height"]),(600,900))
    def test_corrupt_image_rejected(self):
        with self.assertRaises(Exception): verify_image(b"\xff\xd8\xffnot-an-image","image/jpeg")

if __name__=="__main__":
    unittest.main()
