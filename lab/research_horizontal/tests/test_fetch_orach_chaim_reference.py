import importlib.util
from pathlib import Path
import unittest

MODULE_PATH = (
    Path(__file__).resolve().parents[1]
    / "tools"
    / "fetch_orach_chaim_reference.py"
)
spec = importlib.util.spec_from_file_location("fetch_orach_chaim_reference", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class SourceRetrievalUtilityTests(unittest.TestCase):
    def test_git_blob_sha1_uses_nul_terminated_header(self):
        self.assertEqual(
            module.git_blob_sha1(b"hello"),
            "b6fc4c620b67d95f953a5c1c1230aaab5db5a1b0",
        )

    def test_select_records_keeps_exact_version_and_base_first(self):
        rows = [{
            "title": f"Commentary {i:02d}",
            "language": "Hebrew",
            "versionTitle": module.VERSION_TITLE,
            "categories": ["Halakhah", "Shulchan Arukh", "Commentary"],
            "json_url": f"https://example.invalid/{i}.json",
        } for i in range(13)]
        rows.append({
            "title": module.EXPECTED_MAIN_TITLE,
            "language": "Hebrew",
            "versionTitle": module.VERSION_TITLE,
            "categories": ["Halakhah", "Shulchan Arukh"],
            "json_url": "https://example.invalid/base.json",
        })
        rows.append({
            "title": "Wrong edition",
            "language": "Hebrew",
            "versionTitle": "Different edition",
            "categories": ["Halakhah", "Shulchan Arukh"],
            "json_url": "https://example.invalid/wrong.json",
        })
        selected = module.select_records({"books": rows})
        self.assertEqual(len(selected), 14)
        self.assertEqual(selected[0]["title"], module.EXPECTED_MAIN_TITLE)
        self.assertTrue(all(r["versionTitle"] == module.VERSION_TITLE for r in selected))

    def test_select_records_rejects_incomplete_index(self):
        with self.assertRaisesRegex(RuntimeError, "Expected 14"):
            module.select_records({"books": []})

    def test_select_records_rejects_missing_download_url(self):
        rows = [{
            "title": module.EXPECTED_MAIN_TITLE,
            "language": "Hebrew",
            "versionTitle": module.VERSION_TITLE,
            "categories": ["Halakhah", "Shulchan Arukh"],
            "json_url": "https://example.invalid/base.json",
        }]
        rows.extend({
            "title": f"Commentary {i:02d}",
            "language": "Hebrew",
            "versionTitle": module.VERSION_TITLE,
            "categories": ["Halakhah", "Shulchan Arukh", "Commentary"],
            "json_url": None if i == 0 else f"https://example.invalid/{i}.json",
        } for i in range(13))
        with self.assertRaisesRegex(RuntimeError, "no JSON URL"):
            module.select_records({"books": rows})


if __name__ == "__main__":
    unittest.main()
