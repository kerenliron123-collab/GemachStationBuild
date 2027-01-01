import unittest
from urllib.error import HTTPError
from io import BytesIO
from probe_nli_iiif_manifest import fetch_manifest

class NliManifestTests(unittest.TestCase):
    def manifest(self):
        return {
            "@type":"sc:Manifest",
            "label":{"@value":"Maginei Eretz Orach Chaim"},
            "metadata":[{"label":{"@value":"Title"},"value":{"@value":"Maginei Eretz"}}],
            "sequences":[{"canvases":[
                {"@id":"canvas-1","label":{"@value":"1"},"images":[{"resource":{"@id":"image-1","service":{"@id":"service-1"}}}]},
                {"@id":"canvas-2","label":{"@value":"2"},"images":[]}
            ]}]
        }
    def test_manifest_summary_keeps_page_images_unfetched(self):
        result=fetch_manifest("NNL_ALEPH001157672",lambda url:self.manifest())
        self.assertEqual(result["canvas_count"],2)
        self.assertEqual(result["first_image_service"],"service-1")
        self.assertEqual(result["canvas_page_map"][0]["canvas_id"],"canvas-1")
        self.assertEqual(result["canvas_page_map"][0]["image_service"],"service-1")
        self.assertEqual(result["canvas_page_map"][1]["page_number_one_based"],2)
        self.assertFalse(result["page_images_downloaded"])
        self.assertFalse(result["training_authorized"])
    def test_empty_manifest_rejected(self):
        with self.assertRaises(ValueError):
            fetch_manifest("NNL_ALEPH001157672",lambda url:{"sequences":[{"canvases":[]}]})
    def test_http_403_is_recorded_as_access_denied_not_exception(self):
        def denied(url):
            raise HTTPError(url,403,"Forbidden",{},BytesIO(b"forbidden"))
        result=fetch_manifest("NNL_ALEPH001157672",denied)
        self.assertEqual(result["status"],"nli_iiif_access_denied")
        self.assertEqual(result["http_status"],403)
        self.assertFalse(result["page_images_downloaded"])
    def test_non_nli_id_rejected(self):
        with self.assertRaises(ValueError):
            fetch_manifest("some-other-id",lambda url:self.manifest())

if __name__=="__main__":
    unittest.main()
