import json
import tempfile
import unittest
from pathlib import Path

from validate_rambam_source_approval_packet import validate_packet

FILES = (
    "blind_evaluation_split_clean_candidates.json",
    "human_approvals.jsonl",
    "approved_exact_source_preservation_data.js",
    "approved_runtime_source_memory_data.js",
    "runtime_memory_permissions.jsonl",
    "blind_evaluation_split_clean_candidate_requests.jsonl",
    "pending_source_preservation_reviews.jsonl",
    "rambam_13_source_permission_request_matrix_2026-12-31.json",
    "blind_evaluation_source_permissions.json",
)

class RambamSourceApprovalPacketTests(unittest.TestCase):
    def copy_inputs(self, root):
        source_root = Path(__file__).resolve().parent
        for name in FILES:
            (root / name).write_bytes((source_root / name).read_bytes())
        return root

    def test_all_four_user_scopes_are_recorded_with_only_two_activated(self):
        result = validate_packet(Path(__file__).resolve().parent)
        self.assertEqual(result["status"], "validated_user_approved_with_activation_gates")
        self.assertEqual(result["sources"], 13)
        self.assertEqual(result["user_approved_scope_decisions"], 52)
        self.assertEqual(result["activated_scopes"], 26)
        self.assertEqual(result["exact_source_preservation_approvals_active"], 13)
        self.assertEqual(result["read_only_retrieval_permissions_active"], 13)
        self.assertEqual(result["inference_permissions_approved_but_blocked"], 13)
        self.assertEqual(result["blind_permissions_approved_but_blocked"], 13)
        self.assertEqual(result["new_active_private_blind_permissions"], 0)
        self.assertEqual(result["training_authorized_sources"], 0)
        self.assertFalse(result["model_weights_changed"])

    def test_five_slaves_candidates_have_page_location_evidence_but_not_full_source_clearance(self):
        result = validate_packet(Path(__file__).resolve().parent)
        self.assertEqual(result["sources"], 13)
        expected = {
            "Mishneh Torah, Slaves 1:1": ([61], [341]),
            "Mishneh Torah, Slaves 1:2": ([61], [341]),
            "Mishneh Torah, Slaves 1:4": ([61], [341]),
            "Mishneh Torah, Slaves 1:5": ([61], [341]),
            "Mishneh Torah, Slaves 1:6": ([61, 62], [341, 342]),
        }
        source_rows = {row["reference"]: row for row in result["source_rows"]}
        for reference, (pages, leaves) in expected.items():
            row = source_rows[reference]
            self.assertEqual(row["scan_status"], "verified_page_location_only")
            self.assertEqual(row["print_page_numbers"], pages)
            self.assertEqual(row["scan_leaf_numbers"], leaves)
            self.assertFalse(row["transcription_proofread"])
            self.assertFalse(row["character_for_character_identity_claimed"])
            self.assertEqual(row["source_authority_review_status"], "pending_unreviewed_source_page")

    def test_modified_approved_source_text_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy_inputs(Path(tmp))
            path = root / "human_approvals.jsonl"
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
            for row in rows:
                if row.get("domain") == "rambam" and row.get("reference") == "Mishneh Torah, Slaves 1:6":
                    row["source_text"] += " שינוי"
                    break
            path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "source SHA-256 mismatch"):
                validate_packet(root)

    def test_inference_scope_cannot_be_activated_before_source_and_model_gates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy_inputs(Path(tmp))
            path = root / "rambam_13_source_permission_request_matrix_2026-12-31.json"
            matrix = json.loads(path.read_text(encoding="utf-8"))
            row = next(x for x in matrix["scope_decisions"] if x["scope"] == "inference_for_new_blind_study_only")
            row["activated"] = True
            path.write_text(json.dumps(matrix, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "incorrect activation state"):
                validate_packet(root)

    def test_new_source_cannot_enter_active_blind_registry_before_clearance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy_inputs(Path(tmp))
            path = root / "blind_evaluation_source_permissions.json"
            doc = json.loads(path.read_text(encoding="utf-8"))
            candidate = json.loads((root / "blind_evaluation_split_clean_candidate_requests.jsonl").read_text(encoding="utf-8").splitlines()[0])
            # The validator must reject a target Rambam source regardless of permission fields.
            approvals = [json.loads(line) for line in (root / "human_approvals.jsonl").read_text(encoding="utf-8").splitlines()]
            source_id = next(x["source_id"] for x in approvals if x.get("domain") == "rambam" and x.get("reference") == "Mishneh Torah, Slaves 1:6")
            doc["permissions"].append({"source_id": source_id})
            path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "active blind-permission registry"):
                validate_packet(root)

if __name__ == "__main__":
    unittest.main(verbosity=2)
