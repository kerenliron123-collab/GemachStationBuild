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

    def test_select_records_keeps_exact_index_edition_and_base_first(self):
        rows = [{
            "title": f"Commentary {i:02d}",
            "language": "Hebrew",
            "versionTitle": module.INDEX_VERSION_TITLE,
            "categories": ["Halakhah", "Shulchan Arukh", "Commentary"],
            "json_url": f"https://example.invalid/{i}.json",
        } for i in range(13)]
        rows.append({
            "title": module.EXPECTED_MAIN_TITLE,
            "language": "Hebrew",
            "versionTitle": module.INDEX_VERSION_TITLE,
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
        self.assertTrue(all(r["versionTitle"] == module.INDEX_VERSION_TITLE for r in selected))

    def test_select_records_rejects_incomplete_index(self):
        with self.assertRaisesRegex(RuntimeError, "Expected 14"):
            module.select_records({"books": []})

    def test_select_records_rejects_missing_download_url(self):
        rows = [{
            "title": module.EXPECTED_MAIN_TITLE,
            "language": "Hebrew",
            "versionTitle": module.INDEX_VERSION_TITLE,
            "categories": ["Halakhah", "Shulchan Arukh"],
            "json_url": "https://example.invalid/base.json",
        }]
        rows.extend({
            "title": f"Commentary {i:02d}",
            "language": "Hebrew",
            "versionTitle": module.INDEX_VERSION_TITLE,
            "categories": ["Halakhah", "Shulchan Arukh", "Commentary"],
            "json_url": None if i == 0 else f"https://example.invalid/{i}.json",
        } for i in range(13))
        with self.assertRaisesRegex(RuntimeError, "no JSON URL"):
            module.select_records({"books": rows})

    def test_payload_verifies_source_metadata(self):
        module.validate_payload({
            "title": module.EXPECTED_MAIN_TITLE,
            "versionTitle": module.PAYLOAD_VERSION_TITLE,
            "language": "he",
            "license": "Public Domain",
        }, module.EXPECTED_MAIN_TITLE)

    def test_payload_rejects_wrong_version_title(self):
        payload = {
            "title": module.EXPECTED_MAIN_TITLE,
            "versionTitle": module.INDEX_VERSION_TITLE,
            "language": "he",
            "license": "Public Domain",
        }
        with self.assertRaisesRegex(RuntimeError, "versionTitle"):
            module.validate_payload(payload, module.EXPECTED_MAIN_TITLE)

    def test_payload_rejects_wrong_license(self):
        payload = {
            "title": module.EXPECTED_MAIN_TITLE,
            "versionTitle": module.PAYLOAD_VERSION_TITLE,
            "language": "he",
            "license": "Copyright",
        }
        with self.assertRaisesRegex(RuntimeError, "license"):
            module.validate_payload(payload, module.EXPECTED_MAIN_TITLE)


    def test_pinned_main_json_sha256_accepts_external_pin(self):
        module.validate_pinned_payload_sha256(
            module.EXPECTED_MAIN_TITLE,
            module.EXPECTED_MAIN_JSON_SHA256,
        )

    def test_pinned_main_json_sha256_rejects_changed_payload(self):
        with self.assertRaisesRegex(RuntimeError, "SHA-256 mismatch"):
            module.validate_pinned_payload_sha256(
                module.EXPECTED_MAIN_TITLE,
                "0" * 64,
            )

    def test_commentary_payload_does_not_use_base_text_hash_pin(self):
        module.validate_pinned_payload_sha256(
            "Ateret Zekenim on Shulchan Arukh, Orach Chayim",
            "0" * 64,
        )


if __name__ == "__main__":
    unittest.main()
