import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("acquire_single_rights_verified_candidate.py")
spec = importlib.util.spec_from_file_location("acquire", SCRIPT)
acquire = importlib.util.module_from_spec(spec)
spec.loader.exec_module(acquire)


class SourceManifestTests(unittest.TestCase):
    def test_manifest_has_separate_cc0_audio_and_pd_text_rights(self):
        acquire.validate_source()
        self.assertEqual(acquire.SOURCE["audio_license"], "CC0 1.0")
        self.assertEqual(acquire.SOURCE["reference_license"], "Public Domain")
        self.assertEqual(acquire.SOURCE["reference"], "Tosafot on Pesachim 49a:5")

    def test_download_manifest_cannot_authorize_training(self):
        source = dict(acquire.SOURCE)
        source["training_approval"] = "approved"
        with self.assertRaisesRegex(ValueError, "unexpected_training_approval"):
            acquire.validate_source(source)

    def test_training_rights_field_must_remain_false(self):
        source = dict(acquire.SOURCE)
        source["rights_approved_for_project_training"] = True
        with self.assertRaisesRegex(ValueError, "project_training_must_remain_pending"):
            acquire.validate_source(source)


if __name__ == "__main__":
    unittest.main()
