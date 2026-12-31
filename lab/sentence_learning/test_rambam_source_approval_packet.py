import json
import tempfile
import unittest
from pathlib import Path

from validate_rambam_source_approval_packet import validate_packet

FILES = (
    "blind_evaluation_split_clean_candidates.json",
    "blind_evaluation_split_clean_candidate_requests.jsonl",
    "pending_source_preservation_reviews.jsonl",
    "rambam_13_source_permission_request_matrix_2026-12-31.json",
    "blind_evaluation_source_permissions.json",
    "human_approvals.jsonl",
)

class RambamSourceApprovalPacketTests(unittest.TestCase):
    def copy_inputs(self, root):
        source_root = Path(__file__).resolve().parent
        for name in FILES:
            (root / name).write_bytes((source_root / name).read_bytes())
        return root

    def test_repository_packet_is_hash_consistent_and_pending(self):
        result = validate_packet(Path(__file__).resolve().parent)
        self.assertEqual(result["status"], "validated_pending_approval")
        self.assertEqual(result["rambam_sources"], 13)
        self.assertEqual(result["source_hashes_verified"], 13)
        corrected = next(
            item for item in result["sources"]
            if item["reference"] == "Mishneh Torah, Slaves 1:6"
        )
        self.assertEqual(
            corrected["source_text_sha256"],
            "898732928ef72dc0f130e6dfad2ca9a08081cea2677406c8811e13f1c963a8ab",
        )
        self.assertEqual(result["active_permissions_granted"], 0)
        self.assertEqual(result["training_authorized_sources"], 0)
        self.assertFalse(result["model_weights_changed"])

    def test_modified_source_text_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy_inputs(Path(tmp))
            path = root / "pending_source_preservation_reviews.jsonl"
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
            for row in rows:
                if row.get("reference") == "Mishneh Torah, Slaves 1:6":
                    row["source_text"] += " שינוי"
                    break
            path.write_text("\n".join(json.dumps(row, ensure_ascii=False) for row in rows) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "mismatched source SHA-256"):
                validate_packet(root)

    def test_permission_cannot_be_marked_approved_in_pending_matrix(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = self.copy_inputs(Path(tmp))
            path = root / "rambam_13_source_permission_request_matrix_2026-12-31.json"
            matrix = json.loads(path.read_text(encoding="utf-8"))
            matrix["sources"][0]["permissions"]["private_blind_evaluation_only"] = "approved"
            path.write_text(json.dumps(matrix), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "non-pending permission"):
                validate_packet(root)

if __name__ == "__main__":
    unittest.main(verbosity=2)
