import json
import tempfile
import unittest
import zipfile
from pathlib import Path
import sys

BROWSER_DIR = Path(__file__).resolve().parent / "browser_extension"
sys.path.insert(0, str(BROWSER_DIR))
from build_browser_extension import EXPECTED_ORDER, SOURCES, build_extension, zip_extension


class BuildTests(unittest.TestCase):
    def make_data(self, temp: Path, auth_text=None):
        folder = temp / "tanach-data"
        folder.mkdir()
        (folder / "approved_tanach_uxlc_authorization.js").write_text(
            auth_text or 'root.ApprovedTanachUxLCAuthorization = Object.freeze({"projectTrainingRunAuthorized":false});',
            encoding="utf-8"
        )
        (folder / "approved_tanach_uxlc_verse_data.js").write_text(
            'root.ApprovedTanachUxLCVerseData = Object.freeze({"books":[],"records":[]});', encoding="utf-8"
        )
        return folder

    def test_local_manifest_is_minimal_and_isolated_by_default(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            data = self.make_data(root)
            output = build_extension(root / "ext", data)
            manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            content_script = manifest["content_scripts"][0]
            self.assertEqual(manifest["manifest_version"], 3)
            self.assertEqual(content_script["matches"], ["file:///*"])
            self.assertEqual(content_script["run_at"], "document_idle")
            self.assertNotIn("world", content_script)
            self.assertFalse(any(key in manifest for key in ("permissions", "host_permissions", "background")))

    def test_only_read_only_retrieval_scripts_are_packaged(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            data = self.make_data(root)
            output = build_extension(root / "ext", data)
            manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            scripts = manifest["content_scripts"][0]["js"]
            self.assertEqual(scripts, EXPECTED_ORDER)
            self.assertEqual(len(scripts), 8)
            self.assertIn("approved_runtime_source_memory_data.js", scripts)
            for forbidden in ("editor_feature_integration.js", "editor_runtime_integration.js",
                              "editor_runtime_integration_bootstrap.js"):
                self.assertFalse((output / forbidden).exists())

    def test_packaged_static_js_matches_canonical_sources_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            data = self.make_data(root)
            output = build_extension(root / "ext", data)
            for source, packaged in SOURCES:
                self.assertEqual((output / packaged).read_bytes(), source.read_bytes(), packaged)

    def test_ci_match_override_does_not_change_private_manifest(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            data = self.make_data(root)
            test = build_extension(root / "test", data, "http://127.0.0.1/*")
            private = build_extension(root / "private", data)
            test_matches = json.loads((test / "manifest.json").read_text(encoding="utf-8"))["content_scripts"][0]["matches"]
            private_matches = json.loads((private / "manifest.json").read_text(encoding="utf-8"))["content_scripts"][0]["matches"]
            self.assertEqual(test_matches, ["http://127.0.0.1/*"])
            self.assertEqual(private_matches, ["file:///*"])

    def test_unlocked_project_training_state_is_rejected(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            data = self.make_data(root, 'root.ApprovedTanachUxLCAuthorization = {"projectTrainingRunAuthorized":true};')
            with self.assertRaisesRegex(ValueError, "project_training_state_not_locked_in_package"):
                build_extension(root / "ext", data)

    def test_zip_contains_all_runtime_files_and_readme(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            data = self.make_data(root)
            output = build_extension(root / "ext", data)
            archive = root / "ext.zip"
            zip_extension(output, archive)
            with zipfile.ZipFile(archive) as zf:
                names = set(zf.namelist())
            self.assertIn("manifest.json", names)
            self.assertIn("README_HE.txt", names)
            self.assertTrue(set(EXPECTED_ORDER).issubset(names))
            self.assertEqual(len([name for name in names if name.endswith(".js")]), 8)


if __name__ == "__main__":
    unittest.main()
