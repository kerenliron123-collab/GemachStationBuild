import sys
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "browser_extension"))
from build_browser_extension import ROOT, SOURCES, build_extension, zip_extension


class BuildTests(unittest.TestCase):
    def test_local_manifest_is_minimal_and_isolated_by_default(self):
        with tempfile.TemporaryDirectory() as temp:
            output = build_extension(Path(temp) / "ext")
            manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            content_script = manifest["content_scripts"][0]
            self.assertEqual(manifest["manifest_version"], 3)
            self.assertEqual(content_script["matches"], ["file:///*"])
            self.assertEqual(content_script["run_at"], "document_idle")
            self.assertNotIn("world", content_script)  # Chrome default is ISOLATED.
            self.assertFalse(any(key in manifest for key in ("permissions", "host_permissions", "background")))

    def test_only_read_only_retrieval_scripts_are_packaged(self):
        with tempfile.TemporaryDirectory() as temp:
            output = build_extension(Path(temp) / "ext")
            manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            scripts = manifest["content_scripts"][0]["js"]
            self.assertEqual(scripts, [name for _, name in SOURCES])
            self.assertEqual(len(scripts), 3)
            self.assertFalse((output / "editor_feature_integration.js").exists())
            self.assertFalse((output / "editor_runtime_integration.js").exists())
            self.assertFalse((output / "editor_runtime_integration_bootstrap.js").exists())

    def test_packaged_js_matches_canonical_sources_byte_for_byte(self):
        with tempfile.TemporaryDirectory() as temp:
            output = build_extension(Path(temp) / "ext")
            for source, packaged in SOURCES:
                self.assertEqual((output / packaged).read_bytes(), (ROOT / source).read_bytes(), packaged)

    def test_ci_match_override_does_not_change_private_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            test = build_extension(Path(temp) / "test", "http://127.0.0.1/*")
            private = build_extension(Path(temp) / "private")
            test_matches = json.loads((test / "manifest.json").read_text(encoding="utf-8"))["content_scripts"][0]["matches"]
            private_matches = json.loads((private / "manifest.json").read_text(encoding="utf-8"))["content_scripts"][0]["matches"]
            self.assertEqual(test_matches, ["http://127.0.0.1/*"])
            self.assertEqual(private_matches, ["file:///*"])

    def test_zip_contains_only_runtime_files_and_readme(self):
        with tempfile.TemporaryDirectory() as temp:
            output = build_extension(Path(temp) / "ext")
            archive = Path(temp) / "ext.zip"
            zip_extension(output, archive)
            with zipfile.ZipFile(archive) as zf:
                names = set(zf.namelist())
            self.assertIn("manifest.json", names)
            self.assertIn("README_HE.txt", names)
            self.assertEqual(
                {name for _, name in SOURCES}.intersection(names),
                {name for _, name in SOURCES}
            )
            self.assertFalse({"editor_feature_integration.js", "editor_runtime_integration.js"}.intersection(names))


if __name__ == "__main__":
    unittest.main()
