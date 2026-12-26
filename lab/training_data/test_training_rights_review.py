import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from build_training_rights_review import build_training_rights_queue

def make_record(approval_id="a1", domain="tanakh", license_name="CC-BY-SA", source_text="טקסט מקור"):
    digest = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
    return {
        "approval_id": approval_id, "status": "approved", "approval_type": "exact_source_preservation",
        "source_id": approval_id, "domain": domain, "work": "Genesis", "reference": "Genesis 1:1",
        "version_title": "Miqra according to the Masorah", "license": license_name,
        "source_url": "https://example.org/source", "attribution_url": "https://example.org/credit",
        "source_text": source_text, "approved_text": source_text, "source_text_sha256": digest,
        "source_checks": {name: True for name in ("reference_checked","edition_checked","source_text_checked","license_checked","attribution_checked")},
        "approval_scope": "exact_source_preservation_only", "model_rewrite_approval": False,
        "user_consent": {"received": True, "scope": "exact_source_preservation_only", "source_text_sha256": digest},
    }

class TrainingRightsQueueTests(unittest.TestCase):
    def _write(self, root: Path, rows):
        path = root / "human_approvals.jsonl"
        path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
        return path

    def test_exact_copy_approval_never_becomes_training_authorization(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            summary = build_training_rights_queue(self._write(root,[make_record()]),root/"queue.jsonl")
            row = json.loads((root/"queue.jsonl").read_text(encoding="utf-8"))
            self.assertEqual(summary["review_queue_records"],1)
            self.assertFalse(row["training_authorized"])
            self.assertEqual(row["training_decision"],"pending")
            self.assertEqual(row["existing_permission"],"exact_source_preservation_only")

    def test_excludes_legacy_approval_without_new_scope_or_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy={"approval_id":"legacy","status":"approved","approval_type":"exact_source_preservation","domain":"gemara_bavli","source_text":"טקסט","approved_text":"טקסט"}
            summary=build_training_rights_queue(self._write(root,[legacy]),root/"queue.jsonl")
            self.assertEqual(summary["review_queue_records"],0)
            self.assertIn("scope_not_exact_source_only",summary["excluded_records"])

    def test_excludes_rambam_from_three_domain_project_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            summary=build_training_rights_queue(self._write(root,[make_record(domain="rambam")]),root/"queue.jsonl")
            self.assertEqual(summary["review_queue_records"],0)
            self.assertEqual(summary["excluded_records"]["outside_requested_scope"],1)

    def test_license_routes_are_cautious_and_distinct(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            rows=[
                make_record("cc","tanakh","CC-BY-SA 4.0"),
                make_record("pd","tanakh","Public Domain"),
                make_record("nc","tanakh","CC-BY-NC 4.0"),
                make_record("unknown","tanakh","unknown license"),
            ]
            summary=build_training_rights_queue(self._write(root,rows),root/"queue.jsonl")
            queue=[json.loads(x) for x in (root/"queue.jsonl").read_text(encoding="utf-8").splitlines()]
            routes={row["approval_id"]:row["training_rights_route"] for row in queue}
            self.assertEqual(routes["cc"],"cc_version_attribution_and_sharealike_review_required")
            self.assertEqual(routes["pd"],"jurisdiction_and_public_domain_evidence_required")
            self.assertEqual(routes["nc"],"noncommercial_restriction_review_required")
            self.assertEqual(routes["unknown"],"license_unresolved")
            self.assertEqual(summary["training_authorized_records"],0)

    def test_rejects_license_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            row=make_record()
            row["license_conflict_detected"]=True
            summary=build_training_rights_queue(self._write(root,[row]),root/"queue.jsonl")
            self.assertEqual(summary["review_queue_records"],0)
            self.assertEqual(summary["excluded_records"]["license_conflict_detected"],1)


    def test_user_requested_exclusions_do_not_appear_in_rights_review_queue(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first = make_record("skip-one")
            second = make_record("skip-two", source_text="נוסח אחר")
            active = make_record("keep-one", source_text="נוסח שלישי")
            approvals_path = self._write(root, [first, second, active])
            exclusions_path = root / "sft_source_exclusions.jsonl"
            exclusion_rows = []
            for source in (first, second):
                exclusion_rows.append({
                    "approval_id": source["approval_id"],
                    "source_text_sha256": source["source_text_sha256"],
                    "status": "excluded_by_user_request",
                    "exclusion_scope": "exclude_from_sft_training_candidates_only",
                    "reason": "User elected to omit this source from the current SFT candidate pipeline.",
                    "recorded_at": "2026-12-26",
                    "decision_source": "explicit_user_request_in_conversation",
                })
            exclusions_path.write_text(
                "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in exclusion_rows),
                encoding="utf-8",
            )
            summary = build_training_rights_queue(
                approvals_path, root / "queue.jsonl", exclusions_path
            )
            queue = [json.loads(line) for line in (root / "queue.jsonl").read_text(encoding="utf-8").splitlines()]
            archived = [json.loads(line) for line in (root / "training_rights_review_exclusions.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(summary["review_queue_records"], 1)
            self.assertEqual(summary["user_excluded_sft_candidates"], 2)
            self.assertEqual([row["approval_id"] for row in queue], ["keep-one"])
            self.assertEqual({row["approval_id"] for row in archived}, {"skip-one", "skip-two"})
            self.assertTrue(all(row["status"] == "excluded_by_user_request" for row in archived))
            self.assertFalse(any(row["training_authorized"] for row in queue))

    def test_user_exclusion_with_wrong_hash_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = make_record("skip-one")
            approvals_path = self._write(root, [source])
            exclusions_path = root / "sft_source_exclusions.jsonl"
            item = {
                "approval_id": "skip-one",
                "source_text_sha256": "0" * 64,
                "status": "excluded_by_user_request",
                "exclusion_scope": "exclude_from_sft_training_candidates_only",
                "reason": "User elected to omit this source.",
                "recorded_at": "2026-12-26",
                "decision_source": "explicit_user_request_in_conversation",
            }
            exclusions_path.write_text(json.dumps(item) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "source hash does not match"):
                build_training_rights_queue(
                    approvals_path, root / "queue.jsonl", exclusions_path
                )

    def test_rejects_changed_source_text_even_when_old_hash_is_present(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            row=make_record()
            row["source_text"]="טקסט שונה"
            summary=build_training_rights_queue(self._write(root,[row]),root/"queue.jsonl")
            self.assertEqual(summary["review_queue_records"],0)
            self.assertEqual(summary["excluded_records"]["approved_text_not_exact_source"],1)

if __name__ == "__main__":
    unittest.main(verbosity=2)
