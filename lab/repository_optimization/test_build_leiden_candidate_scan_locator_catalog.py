import hashlib
import unittest

from build_leiden_candidate_scan_locator_catalog import CANDIDATES, build_candidate_records, render_markdown


def make_index():
    tractates = []
    page_id = 1000
    for spec in CANDIDATES:
        pages = []
        for leaf in spec["leaf_codes"]:
            for side in ("left", "right"):
                page_id += 1
                pages.append({
                    "commons_page_id":str(page_id),
                    "file_title":f"File:Leiden {spec['catalog_tractate_label']} {spec['catalog_chapter_label']} {leaf} {side}.jpg",
                    "page_url":f"https://commons.wikimedia.org/wiki/File:Leiden_{page_id}.jpg",
                    "original_file_url":f"https://upload.wikimedia.org/wikipedia/commons/{page_id}.jpg",
                    "catalog_chapter_label":spec["catalog_chapter_label"],
                    "catalog_leaf_code":leaf,
                    "catalog_leaf_number":int(leaf[1:]),
                    "catalog_side":side,
                    "image_width":6000,"image_height":7000,"file_size_bytes":1000000,
                    "rights_status":"verified_public_domain_scan",
                    "license_short_name":"Public domain","usage_terms":"Public domain","copyrighted":"False"
                })
        tractates.append({"catalog_tractate_label":spec["catalog_tractate_label"],"pages":pages})
    return {
        "status":"leiden_yerushalmi_scan_locator_index_completed",
        "manuscript":"Leiden University Libraries Or. 4720 (Scaliger 3)",
        "copy_date":"1289","copy_location":"Rome",
        "scribe":"Jehiel ben Jekuthiel ben Benjamin ha-Rofe",
        "indexed_file_count":sum(len(t["pages"]) for t in tractates),
        "unparsed_file_count":0,"all_file_level_rights_verified":True,"tractates":tractates
    }


class CandidateCatalogTests(unittest.TestCase):
    def test_builds_16_distinct_metadata_only_candidates(self):
        digest = hashlib.sha1(b"blob 13\0fixture-index").hexdigest()
        records = build_candidate_records(make_index(),digest)
        self.assertEqual(len(records),16)
        self.assertEqual(len({r["catalog_tractate_label"] for r in records}),16)
        self.assertTrue(all(r["status"]=="metadata_candidate_only" for r in records))
        self.assertEqual(sum(r["scan_page_count"] for r in records),96)
        self.assertTrue(all(len(r["scan_pages"])==r["scan_page_count"] for r in records))
        self.assertTrue(all("private_blind_evaluation_or_holdout" in r["not_authorized"] for r in records))
        self.assertTrue(all(r["source_index_git_blob_sha"]==digest for r in records))

    def test_rejects_non_public_domain_scan(self):
        index=make_index()
        index["tractates"][0]["pages"][0]["rights_status"]="pending"
        with self.assertRaisesRegex(ValueError,"Public Domain gate failed"):
            build_candidate_records(index,"a"*40)

    def test_rejects_missing_page_or_leaf(self):
        index=make_index()
        index["tractates"][0]["pages"].pop()
        with self.assertRaisesRegex(ValueError,"leaf-code mismatch|two scan sides"):
            build_candidate_records(index,"a"*40)

    def test_rejects_missing_commons_url(self):
        index=make_index()
        del index["tractates"][0]["pages"][0]["page_url"]
        with self.assertRaisesRegex(ValueError,"missing fields"):
            build_candidate_records(index,"a"*40)

    def test_markdown_preserves_metadata_only_warning(self):
        digest="b"*40
        md=render_markdown(build_candidate_records(make_index(),digest),digest)
        self.assertIn("metadata only",md.lower())
        self.assertIn("does not by itself authorize",md)


if __name__=="__main__":
    unittest.main()
