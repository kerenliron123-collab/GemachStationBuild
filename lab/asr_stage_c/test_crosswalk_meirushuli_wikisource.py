import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("crosswalk_meirushuli_wikisource.py")
spec = importlib.util.spec_from_file_location("crosswalk", SCRIPT)
crosswalk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(crosswalk)


class MatchTests(unittest.TestCase):
    def test_exact_filename_and_transcript_marker(self):
        row = {
            "name": "תוס_פסחים_3_מט_א_ושורפו_לפני_הבירה.ogg",
            "source_as_listed": "תוס_פסחים_3_מט_א_ושורפו לפני הבירה",
        }
        result = crosswalk.match_candidate(
            row,
            "תוס_פסחים_3_מט_א_ושורפו לפני הבירה תמלול מט א ושורפו לפני הבירה::טקסט",
        )
        self.assertEqual(
            result["match_status"], "exact_filename_plus_transcript_marker"
        )

    def test_filename_without_nearby_marker_is_not_approved(self):
        row = {
            "name": "תוס_פסחים_3_מט_א_ושורפו_לפני_הבירה.ogg",
            "source_as_listed": "",
        }
        result = crosswalk.match_candidate(
            row, "תוס_פסחים_3_מט_א_ושורפו לפני הבירה פירוש אחר"
        )
        self.assertEqual(
            result["match_status"], "exact_filename_without_nearby_marker"
        )

    def test_source_label_only_is_not_exact(self):
        row = {
            "name": "different.ogg",
            "source_as_listed": "תוס_פסחים_3_מט_א",
        }
        result = crosswalk.match_candidate(
            row, "תוס פסחים 3 מט א תמלול"
        )
        self.assertEqual(result["match_status"], "source_label_only")

    def test_normalization_handles_prefix_underscores_and_extension(self):
        self.assertEqual(
            crosswalk.norm("File:תוס_שבת_11_קיט_א.ogg"),
            crosswalk.norm("תוס שבת 11 קיט א"),
        )


if __name__ == "__main__":
    unittest.main()
