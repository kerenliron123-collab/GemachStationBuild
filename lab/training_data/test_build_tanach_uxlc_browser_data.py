import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("build_tanach_uxlc_browser_data.py")
spec = importlib.util.spec_from_file_location("tanach_browser_builder", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


class TanachBrowserBuilderTests(unittest.TestCase):
    def make_fixture(self, root: Path):
        index_dir = root / "artifact"
        (index_dir / "exact-verse-index").mkdir(parents=True)
        archive = b"fixture official tanach archive"
        archive_sha = digest(archive)
        (index_dir / "Tanach.xml.zip").write_bytes(archive)
        xml_a = '<v n="1"><w>בְּרֵאשִׁית</w></v>'
        xml_b = '<v n="2"><w>דָּבָר</w><k>כתיב</k><q>קְרִי</q><pe /></v>'
        rows = [
            {"source_archive_sha256": archive_sha, "text_normalized": False, "text_flattened": False,
             "dataset_record": False, "training_authorized": False, "source_book_file": "Books/Genesis.xml",
             "source_book_sha256": "a" * 64, "book_number": 1, "chapter": 1, "verse": 1,
             "verse_xml": xml_a, "verse_xml_sha256": digest(xml_a.encode()),
             "variant_status": "no_ketiv_qere_elements_in_verse"},
            {"source_archive_sha256": archive_sha, "text_normalized": False, "text_flattened": False,
             "dataset_record": False, "training_authorized": False, "source_book_file": "Books/Genesis.xml",
             "source_book_sha256": "a" * 64, "book_number": 1, "chapter": 1, "verse": 2,
             "verse_xml": xml_b, "verse_xml_sha256": digest(xml_b.encode()),
             "variant_status": "ketiv_qere_present_preserved_separately"}
        ]
        index_bytes = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode()
        index_sha = digest(index_bytes)
        (index_dir / "exact-verse-index" / "tanach_us_uxlc_exact_verse_index.jsonl").write_bytes(index_bytes)
        summary = {"source_archive_sha256": archive_sha, "book_chapter_verse_order_verified": True,
                   "all_verse_fragments_have_sha256": True, "ketiv_qere_preserved_as_distinct_elements": True,
                   "paragraph_and_special_markers_preserved": True, "text_normalized": False, "text_flattened": False,
                   "training_dataset_created": False, "training_started": False, "unmarked_book_count": 1,
                   "dh_files_excluded_count": 5, "verse_count": 2,
                   "books": [{"book_number": 1, "book_name_he": "בראשית", "book_name_en": "Genesis"}],
                   "element_counts": {"w": 2, "k": 1, "q": 1, "pe": 1}}
        (index_dir / "exact-verse-index" / "tanach_us_uxlc_exact_verse_index_summary.json").write_text(
            json.dumps(summary, ensure_ascii=False), encoding="utf-8")
        manifest = {"archive_sha256": archive_sha, "archive_bytes": len(archive), "text_version": "UXLC 2.6",
                    "build": "27.7", "unmarked_book_files": [{"name": "Books/Genesis.xml", "sha256": "a" * 64}],
                    "unmarked_book_count": 1, "dh_book_count_excluded_from_text_corpus": 5}
        (index_dir / "tanach_us_uxlc_snapshot_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        auth = {
            "source_provider": "Tanach.us Inc.",
            "authorization_evidence": {"received_at_utc": "2026-12-28T01:11:28Z"},
            "official_license": {"url": "https://www.tanach.us/License.html", "attribution_text": "UXLC source attribution"},
            "authorized_source_snapshot": {"archive_sha256": archive_sha, "archive_bytes": len(archive),
                "url": "https://www.tanach.us/Books/Tanach.xml.zip", "text_version": "UXLC 2.6", "build": "27.7",
                "build_date_time": "18 Oct 2026 06:43", "historical_sefaria_snapshot_match_verified": False},
            "authorized_scopes": {"sft": True, "lora": True, "model_weight_updates": True,
                "commercial_model_use": True, "model_weight_distribution": True, "attribution_required": True},
            "scope_limits": {"only_biblical_hebrew_text": True},
            "project_quality_and_execution": {"exact_snapshot_integrity_verified": True,
                "project_training_run_authorized": False, "dataset_created": False,
                "training_started": False, "model_weights_changed": False},
            "project_training_rights_status": {"exact_verse_index_sha256": index_sha}}
        auth_path = root / "authorization.json"
        auth_path.write_text(json.dumps(auth, ensure_ascii=False), encoding="utf-8")
        return index_dir, auth_path, archive_sha, index_sha

    def test_builds_compact_data_and_preserves_ketiv_qere(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            index_dir, auth, archive_sha, index_sha = self.make_fixture(root)
            output = root / "out"
            report = module.build(index_dir, auth, output, expected_archive_sha256=archive_sha,
                expected_index_sha256=index_sha, expected_records=2, expected_books=1,
                expected_variants=1, expected_excluded_dh_files=5)
            self.assertEqual(report["verse_count"], 2)
            self.assertEqual(report["ketiv_qere_verses"], 1)
            data_js = (output / "approved_tanach_uxlc_verse_data.js").read_text(encoding="utf-8")
            self.assertIn("<k>כתיב</k>", data_js)
            self.assertIn("<q>קְרִי</q>", data_js)
            auth_js = (output / "approved_tanach_uxlc_authorization.js").read_text(encoding="utf-8")
            self.assertIn('"projectTrainingRunAuthorized":false', auth_js)
            self.assertIn('"historicalSefariaVersionMatchVerified":false', auth_js)
            self.assertIn('"exactSnapshotIntegrityVerified":true', auth_js)

    def test_tampered_archive_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            index_dir, auth, archive_sha, index_sha = self.make_fixture(root)
            (index_dir / "Tanach.xml.zip").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "official_archive_(sha256|size)_mismatch"):
                module.build(index_dir, auth, root / "out", expected_archive_sha256=archive_sha,
                    expected_index_sha256=index_sha, expected_records=2, expected_books=1,
                    expected_variants=1, expected_excluded_dh_files=5)

    def test_duplicate_reference_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            index_dir, auth, archive_sha, index_sha = self.make_fixture(root)
            path = index_dir / "exact-verse-index" / "tanach_us_uxlc_exact_verse_index.jsonl"
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
            rows[1]["verse"] = 1
            rows[1]["verse_xml"] = '<v n="1"><w>דָּבָר</w><k>כתיב</k><q>קְרִי</q><pe /></v>'
            rows[1]["verse_xml_sha256"] = digest(rows[1]["verse_xml"].encode())
            path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
            changed_index_sha = digest(path.read_bytes())
            auth_obj = json.loads(auth.read_text(encoding="utf-8"))
            auth_obj["project_training_rights_status"]["exact_verse_index_sha256"] = changed_index_sha
            auth.write_text(json.dumps(auth_obj, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate_verse_reference"):
                module.build(index_dir, auth, root / "out", expected_archive_sha256=archive_sha,
                    expected_index_sha256=changed_index_sha, expected_records=2, expected_books=1,
                    expected_variants=1, expected_excluded_dh_files=5)

    def test_pending_training_state_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            index_dir, auth, archive_sha, index_sha = self.make_fixture(root)
            auth_obj = json.loads(auth.read_text(encoding="utf-8"))
            auth_obj["project_quality_and_execution"]["project_training_run_authorized"] = True
            auth.write_text(json.dumps(auth_obj, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "project_training_execution_must_remain_locked"):
                module.build(index_dir, auth, root / "out", expected_archive_sha256=archive_sha,
                    expected_index_sha256=index_sha, expected_records=2, expected_books=1,
                    expected_variants=1, expected_excluded_dh_files=5)


if __name__ == "__main__":
    unittest.main()
