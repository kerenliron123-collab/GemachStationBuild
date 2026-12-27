import sys
import json, tempfile, unittest, zipfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / 'browser_extension'))
from build_browser_extension import ROOT, SOURCES, build_extension, zip_extension
class BuildTests(unittest.TestCase):
 def test_local_manifest_is_minimal(self):
  with tempfile.TemporaryDirectory() as t:
   out=build_extension(Path(t)/"ext"); m=json.loads((out/"manifest.json").read_text()); cs=m["content_scripts"][0]
   self.assertEqual(m["manifest_version"],3); self.assertEqual(cs["matches"],["file:///*"])
   self.assertEqual(cs["world"],"MAIN"); self.assertEqual(cs["run_at"],"document_idle")
   self.assertFalse(any(k in m for k in ("permissions","host_permissions","background")))
 def test_packaged_js_matches_canonical_sources_byte_for_byte(self):
  with tempfile.TemporaryDirectory() as t:
   out=build_extension(Path(t)/"ext")
   for src,dst in SOURCES: self.assertEqual((out/dst).read_bytes(),(ROOT/src).read_bytes(),dst)
 def test_ci_match_override_does_not_change_private_manifest(self):
  with tempfile.TemporaryDirectory() as t:
   test=build_extension(Path(t)/"test","http://127.0.0.1/*")
   private=build_extension(Path(t)/"private")
   self.assertEqual(json.loads((test/"manifest.json").read_text())["content_scripts"][0]["matches"],["http://127.0.0.1/*"])
   self.assertEqual(json.loads((private/"manifest.json").read_text())["content_scripts"][0]["matches"],["file:///*"])
 def test_zip_contains_all_runtime_files(self):
  with tempfile.TemporaryDirectory() as t:
   out=build_extension(Path(t)/"ext"); archive=Path(t)/"ext.zip"; zip_extension(out,archive)
   with zipfile.ZipFile(archive) as z: names=set(z.namelist())
   self.assertIn("manifest.json",names); self.assertIn("README_HE.txt",names)
   self.assertTrue(all(dst in names for _,dst in SOURCES))
if __name__=="__main__": unittest.main()
