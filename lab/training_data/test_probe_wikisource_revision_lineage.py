import unittest
from probe_wikisource_revision_lineage import fetch_page_lineage, build_report

class WikisourceRevisionLineageTests(unittest.TestCase):
    def payload(self, revisions, cont=None):
        result = {
            "query": {
                "pages": [{
                    "pageid": 123,
                    "title": "יומא לח א",
                    "revisions": revisions
                }]
            }
        }
        if cont:
            result["continue"] = cont
        return result

    def rev(self, revid, user="Testbot", timestamp="2008-09-25T11:34:00Z", **extra):
        return {
            "revid": revid, "parentid": revid - 1, "user": user,
            "timestamp": timestamp, "size": 100, "sha1": "abc123",
            "comment": "import", **extra
        }

    def test_collects_initial_and_current_revision_metadata_without_text(self):
        calls = []
        payloads = [
            self.payload([self.rev(1), self.rev(2, user="Editor")])
        ]
        def fetch(url):
            calls.append(url)
            return payloads.pop(0)
        result = fetch_page_lineage(
            {"source_group":"bavli","reference":"Yoma 38a:6","title":"יומא לח א"},
            fetch
        )
        self.assertEqual(result["status"], "history_retrieved")
        self.assertEqual(result["revision_count"], 2)
        self.assertEqual(result["oldest_revision"]["revid"], 1)
        self.assertEqual(result["current_revision"]["editor"], "Editor")
        self.assertFalse(result["page_text_downloaded"])
        self.assertEqual(len(calls), 1)

    def test_paginates_and_redacts_ip_editors(self):
        payloads = [
            self.payload([self.rev(1, user="192.0.2.10")], {"continue":"-||","rvcontinue":"x"}),
            self.payload([self.rev(2, user="NamedEditor")])
        ]
        def fetch(url):
            return payloads.pop(0)
        result = fetch_page_lineage(
            {"source_group":"tanakh","reference":"Genesis 1:3","title":"בראשית א/טעמים"},
            fetch
        )
        self.assertEqual(result["request_count"], 2)
        self.assertEqual(result["revision_metadata"][0]["editor"], "[IP editor redacted]")
        self.assertEqual(result["revision_metadata"][1]["editor"], "NamedEditor")

    def test_missing_page_is_reported(self):
        result = fetch_page_lineage(
            {"source_group":"bavli","reference":"Yoma 38a:6","title":"יומא לח א"},
            lambda url: {"query":{"pages":[{"title":"יומא לח א","missing":True}]}}
        )
        self.assertEqual(result["status"], "page_missing")
        self.assertEqual(result["revision_count"], 0)

    def test_report_preserves_all_ten_targets(self):
        def fetch(url):
            import urllib.parse
            params = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
            title = params["titles"][0]
            return {"query":{"pages":[{"pageid":1,"title":title,"revisions":[self.rev(1)]}]}}
        report = build_report(fetcher=fetch, max_workers=3)
        self.assertEqual(report["summary"]["targets"], 10)
        self.assertEqual(report["summary"]["errors"], 0)
        self.assertFalse(report["training_authorized"])

if __name__ == "__main__":
    unittest.main()
