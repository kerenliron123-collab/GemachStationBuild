import unittest
from build_leiden_scan_locator_index import parse_file, build_index

def row(title, status="verified_public_domain_scan"):
    return {
      "file_title":title,
      "page_url":"https://commons.wikimedia.org/wiki/File:test.jpg",
      "original_file_url":"https://upload.wikimedia.org/test.jpg",
      "width":1000,"height":1200,"size_bytes":300000,"pageid":"1",
      "status":status,"license_short_name":"Public domain",
      "usage_terms":"Public domain","copyrighted":"False"
    }

class LeidenLocatorIndexTests(unittest.TestCase):
    def test_parse_simple_filename(self):
        result=parse_file(row("File:Jerusalem Talmud, Leiden Or. 4720 - YL a008 BERAKHOT 02 - right page.jpg"))
        self.assertEqual(result["catalog_leaf_code"],"a008")
        self.assertEqual(result["catalog_tractate_label"],"BERAKHOT")
        self.assertEqual(result["catalog_chapter_label"],"02")
        self.assertEqual(result["catalog_side"],"right")
    def test_parse_filename_with_catalog_numbers(self):
        result=parse_file(row("File:Jerusalem Talmud, Leiden Or. 4720 - YL a011 0025 21-BERAKHOT 03 - left page.jpg"))
        self.assertEqual(result["catalog_locator_label"],"BERAKHOT 03")
        self.assertEqual(result["catalog_leaf_code"],"a011")
    def test_parse_chapter_ranges_without_normalizing(self):
        one=parse_file(row("File:Jerusalem Talmud, Leiden Or. 4720 - YL a189 SHABBAT 18,19 - left page.jpg"))
        two=parse_file(row("File:Jerusalem Talmud, Leiden Or. 4720 - YL b035 YEVAMOT 15-16 - right page.jpg"))
        self.assertEqual(one["catalog_chapter_label"],"18,19")
        self.assertEqual(two["catalog_chapter_label"],"15-16")
    def test_unverified_scan_rejected(self):
        with self.assertRaises(ValueError):
            parse_file(row("File:Jerusalem Talmud, Leiden Or. 4720 - YL a008 BERAKHOT 02 - right page.jpg","not_verified_public_domain"))
    def test_build_index_checks_full_inventory_and_groups(self):
        report={"files":[
          row("File:Jerusalem Talmud, Leiden Or. 4720 - YL a008 BERAKHOT 02 - right page.jpg"),
          row("File:Jerusalem Talmud, Leiden Or. 4720 - YL b091 NEDARIM 01 - left page.jpg"),
        ]}
        result=build_index(report,expected_minimum=2)
        self.assertEqual(result["indexed_file_count"],2)
        self.assertEqual(result["distinct_tractate_labels"],2)
        self.assertEqual(result["training_authorized_count"],0)
        self.assertFalse(result["dataset_created"])
    def test_unparsed_title_rejected(self):
        with self.assertRaises(ValueError):
            parse_file(row("File:unrecognized.jpg"))

if __name__=="__main__":
    unittest.main()
