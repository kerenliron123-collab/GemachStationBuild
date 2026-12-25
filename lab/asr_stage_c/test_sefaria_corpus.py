import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from build_sefaria_domain_corpus import build, classify, allowed_license, extract_segments, extract_segment_records, collect_jagged_array_nodes, summarize_source_schema, canonical_reference_candidate, priority

class CorpusTests(unittest.TestCase):
    def test_primary_tanakh_only(self):
        self.assertEqual(classify({"language":"Hebrew","categories":["Tanakh","Torah"],"title":"Genesis"}),"Tanakh")
        self.assertIsNone(classify({"language":"Hebrew","categories":["Tanakh","Rishonim on Tanakh","Rashi"],"title":"Rashi on Genesis"}))

    def test_bavli_and_yerushalmi_only_seder_paths(self):
        self.assertEqual(classify({"language":"Hebrew","categories":["Talmud","Bavli","Seder Moed"],"title":"Shabbat"}),"Gemara Bavli")
        self.assertEqual(classify({"language":"Hebrew","categories":["Talmud","Yerushalmi","Seder Zeraim"],"title":"Berakhot"}),"Gemara Yerushalmi")
        self.assertIsNone(classify({"language":"Hebrew","categories":["Talmud","Bavli","Acharonim on Talmud","Ben Yehoyada"],"title":"Ben Yehoyada"}))

    def test_shulchan_aruch_and_rambam(self):
        self.assertEqual(classify({"language":"Hebrew","categories":["Halakhah","Shulchan Arukh"],"title":"Shulchan Arukh, Orach Chaim"}),"Shulchan Aruch")
        self.assertIsNone(classify({"language":"Hebrew","categories":["Halakhah","Shulchan Arukh HaRav"],"title":"Shulchan Arukh HaRav"}))
        self.assertEqual(classify({"language":"Hebrew","categories":["Halakhah","Mishneh Torah","Sefer Madda"],"title":"Mishneh Torah, Foundations"}),"Rambam")

    def test_non_hebrew_entries_are_excluded(self):
        self.assertIsNone(classify({"language":"English","categories":["Tanakh","Torah"],"title":"Genesis"}))

    def test_license_allowlist(self):
        self.assertEqual(allowed_license("Public Domain"),"Public Domain")
        self.assertEqual(allowed_license("CC0"),"CC0")
        self.assertEqual(allowed_license("CC-BY"),"CC-BY")
        self.assertIsNone(allowed_license("CC-BY-NC"))
        self.assertIsNone(allowed_license("unknown"))
        self.assertIsNone(allowed_license("CC-BY-SA 4.0"))
        self.assertEqual(allowed_license("CC-BY-SA 4.0",True),"CC-BY-SA")

    def test_hebrew_text_is_extracted_and_deduplicated(self):
        data={"text":[["בְּרֵאשִׁית בָּרָא","אֵת הַשָּׁמַיִם"],["בְּרֵאשִׁית בָּרָא","In the beginning"]]}
        rows=extract_segments(data)
        self.assertEqual(len(rows),2)
        self.assertTrue(all(any("\u05d0"<=c<="\u05ea" for c in row) for row in rows))

    def test_extract_segment_records_preserves_nested_json_path(self):
        data = {
            "text": [
                ["מאימתי קורין את שמע בערבין", "משעה שהכהנים נכנסים לאכול בתרומתן"],
            ]
        }
        records = extract_segment_records(data)
        self.assertEqual([row["segment_path"] for row in records], [[0, 0], [0, 1]])
        self.assertEqual(
            [row["text"] for row in records],
            ["מאימתי קורין את שמע בערבין", "משעה שהכהנים נכנסים לאכול בתרומתן"],
        )

    def test_schema_summary_and_bavli_ref_candidate(self):
        schema_doc = {
            "title": "Berakhot",
            "schema": {
                "nodeType": "JaggedArrayNode",
                "key": "Berakhot",
                "depth": 2,
                "sectionNames": ["Daf", "Line"],
                "addressTypes": ["Talmud", "Integer"],
                "lengths": [70, 20],
            },
        }
        summary = summarize_source_schema(schema_doc, "https://example.invalid/schema.json")
        self.assertEqual(summary["schema_status"], "single_jagged_array_node")
        self.assertEqual(
            canonical_reference_candidate("Berakhot", [2, 0], summary),
            "Berakhot 2a.1",
        )
        self.assertIsNone(canonical_reference_candidate("Berakhot", [2], summary))

        tanakh = summarize_source_schema({
            "schema": {
                "nodeType":"JaggedArrayNode","key":"Genesis","depth":2,
                "sectionNames":["Chapter","Verse"],
                "addressTypes":["Perek","Pasuk"],
            }
        }, "https://example.invalid/genesis-schema.json")
        self.assertEqual(
            canonical_reference_candidate("Genesis",[0,2],tanakh),
            "Genesis 1.3",
        )

        halakhah = summarize_source_schema({
            "schema": {
                "nodeType":"JaggedArrayNode","key":"Shulchan Arukh, Orach Chayim",
                "depth":2,"sectionNames":["Siman","Seif"],
                "addressTypes":["Siman","Seif"],
            }
        }, "https://example.invalid/shulchan-schema.json")
        self.assertEqual(
            canonical_reference_candidate("Shulchan Arukh, Orach Chayim",[0,0],halakhah),
            "Shulchan Arukh, Orach Chayim 1.1",
        )

    def test_schema_summary_does_not_guess_with_multiple_jagged_nodes(self):
        schema_doc = {
            "schema": {
                "nodeType": "SchemaNode",
                "key": "Book",
                "nodes": [
                    {"nodeType":"JaggedArrayNode","key":"A","depth":2,"sectionNames":["Chapter","Verse"],"addressTypes":["Integer","Integer"]},
                    {"nodeType":"JaggedArrayNode","key":"B","depth":1,"sectionNames":["Section"],"addressTypes":["Integer"]},
                ],
            }
        }
        summary = summarize_source_schema(schema_doc, "https://example.invalid/schema.json")
        self.assertEqual(summary["schema_status"], "multiple_jagged_array_nodes")
        self.assertIsNone(canonical_reference_candidate("Book", [0, 0], summary))

    def test_build_writes_provenance_preserving_jsonl_for_cc_by_sa_bavli(self):
        index = {
            "generated_at": "2026-12-02T06:04:40Z",
            "special_files": [{
                "path": "schemas/Berakhot.json",
                "url": "fake-schema",
            }],
            "books": [{
                "language": "Hebrew",
                "categories": ["Talmud", "Bavli", "Seder Zeraim"],
                "title": "Berakhot",
                "versionTitle": "Wikisource Talmud Bavli",
                "json_url": "https://example.invalid/berakhot.json",
                "textDepth": 2,
                "sectionNames": ["Daf", "Line"],
                "addressTypes": ["Talmud", "Integer"],
                "lengths": [4, 12],
            }],
        }
        source_doc = {
            "license": "CC-BY-SA 4.0",
            "versionSource": "https://he.wikisource.org/wiki/תלמוד_בבלי",
            "text": [[
                "מאימתי קורין את שמע בערבין",
                "משעה שהכהנים נכנסים לאכול בתרומתן",
            ]],
        }

        def fake_fetch(url, timeout):
            if url == "fake-index":
                return index
            if url == "fake-schema":
                return {
                    "title": "Berakhot",
                    "schema": {
                        "nodeType": "JaggedArrayNode",
                        "key": "Berakhot",
                        "depth": 2,
                        "sectionNames": ["Daf", "Line"],
                        "addressTypes": ["Talmud", "Integer"],
                        "lengths": [4, 12],
                    },
                }
            if url == "https://example.invalid/berakhot.json":
                return source_doc
            raise AssertionError(f"Unexpected URL: {url}")

        with tempfile.TemporaryDirectory() as tmp, patch(
            "build_sefaria_domain_corpus.fetch_json", side_effect=fake_fetch
        ):
            report = build(
                Path(tmp), index_url="fake-index", allow_sa=True,
                workers=1, timeout=3,
            )
            rows = [
                json.loads(line)
                for line in (Path(tmp) / "extra_text.jsonl").read_text(encoding="utf-8").splitlines()
            ]

        self.assertEqual(report["status"], "complete")
        self.assertEqual(report["by_domain"]["Gemara Bavli"]["segments"], 2)
        self.assertEqual(report["by_license"]["CC-BY-SA"], 1)
        self.assertEqual(report["jsonl_corpus_lines"], 2)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["domain"], "Gemara Bavli")
        self.assertEqual(rows[0]["work"], "Berakhot")
        self.assertEqual(rows[0]["version_title"], "Wikisource Talmud Bavli")
        self.assertEqual(rows[0]["license"], "CC-BY-SA")
        self.assertEqual(rows[0]["source_url"], "https://example.invalid/berakhot.json")
        self.assertEqual(rows[0]["source_structure"]["section_names"], ["Daf", "Line"])
        self.assertEqual(rows[0]["source_structure"]["address_types"], ["Talmud", "Integer"])
        self.assertEqual(rows[0]["source_structure"]["depth"], 2)
        self.assertEqual(rows[0]["canonical_ref_candidate"], "Berakhot 1a.1")
        self.assertFalse(rows[0]["canonical_ref_verified"])
        self.assertEqual(rows[0]["segment_index"], 0)
        self.assertFalse(rows[0]["formal_reference_available"])
        self.assertEqual(rows[0]["segment_path"], [0, 0])
        self.assertEqual(rows[1]["segment_index"], 1)
        self.assertEqual(rows[1]["segment_path"], [0, 1])
        self.assertEqual(rows[0]["locator_type"], "source_json_nested_path")
        self.assertTrue(rows[0]["segment_id"])
        self.assertTrue(rows[0]["text_sha256"])

    def test_preferred_editions_rank_first(self):
        a={"versionTitle":"Miqra according to the Masorah","json_url":"https://example.invalid/a"}
        b={"versionTitle":"merged","json_url":"https://example.invalid/b"}
        self.assertLess(priority(a,"Tanakh"),priority(b,"Tanakh"))

if __name__=="__main__": unittest.main(verbosity=2)
