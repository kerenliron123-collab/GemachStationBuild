import json
import tempfile
import unittest
from pathlib import Path

from validate_blind_ratings import validate_packet, validate_submissions


def make_packet(source_count=20):
    rows = []
    for i in range(source_count):
        for label in ("A", "B"):
            rows.append({
                "blind_id": f"BLIND-{i * 2 + (1 if label == 'A' else 2):04d}",
                "pair_code": f"PAIR-{i + 1:03d}",
                "candidate_label": label,
                "source_reference": f"Source {i + 1}",
                "source_text": f"Exact source text {i + 1}",
                "candidate_text": f"Candidate {label} for source {i + 1}",
            })
    return rows


def make_ratings(packet, reviewer_id):
    return [{
        "blind_id": row["blind_id"],
        "reviewer_id": reviewer_id,
        "faithfulness": 4,
        "clarity": 4,
        "terminology": 4,
        "approved": True,
        "edits_required": 0,
    } for row in packet]


class BlindRatingsValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.packet = make_packet()
        self.packet_path = self.root / "packet.jsonl"
        self.packet_path.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in self.packet),
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp.cleanup()

    def write_ratings(self, name, rows):
        path = self.root / name
        path.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
            encoding="utf-8",
        )
        return path

    def test_accepts_two_complete_independent_reviewers(self):
        first = self.write_ratings("reviewer-1.jsonl", make_ratings(self.packet, "reviewer-01"))
        second = self.write_ratings("reviewer-2.jsonl", make_ratings(self.packet, "reviewer-02"))
        combined, summary = validate_submissions(self.packet_path, [first, second])
        self.assertEqual(len(combined), 80)
        self.assertEqual(summary["reviewer_count"], 2)
        self.assertEqual(summary["source_count"], 20)
        self.assertFalse(summary["arm_mapping_accessed"])
        self.assertFalse(summary["quality_score_calculated"])

    def test_rejects_only_one_reviewer(self):
        first = self.write_ratings("reviewer-1.jsonl", make_ratings(self.packet, "reviewer-01"))
        with self.assertRaisesRegex(ValueError, "At least 2 separate reviewer files"):
            validate_submissions(self.packet_path, [first])

    def test_rejects_incomplete_reviewer_submission(self):
        rows = make_ratings(self.packet, "reviewer-01")[:-1]
        first = self.write_ratings("incomplete.jsonl", rows)
        second = self.write_ratings("reviewer-2.jsonl", make_ratings(self.packet, "reviewer-02"))
        with self.assertRaisesRegex(ValueError, "expected exactly 40 ratings"):
            validate_submissions(self.packet_path, [first, second])

    def test_rejects_duplicate_blind_id(self):
        rows = make_ratings(self.packet, "reviewer-01")
        rows[-1]["blind_id"] = rows[0]["blind_id"]
        first = self.write_ratings("duplicate.jsonl", rows)
        second = self.write_ratings("reviewer-2.jsonl", make_ratings(self.packet, "reviewer-02"))
        with self.assertRaisesRegex(ValueError, "duplicate rating"):
            validate_submissions(self.packet_path, [first, second])

    def test_rejects_unknown_blind_id(self):
        rows = make_ratings(self.packet, "reviewer-01")
        rows[0]["blind_id"] = "BLIND-UNKNOWN"
        first = self.write_ratings("unknown.jsonl", rows)
        second = self.write_ratings("reviewer-2.jsonl", make_ratings(self.packet, "reviewer-02"))
        with self.assertRaisesRegex(ValueError, "unknown blind_id"):
            validate_submissions(self.packet_path, [first, second])

    def test_rejects_same_reviewer_submitting_two_files(self):
        first = self.write_ratings("reviewer-1.jsonl", make_ratings(self.packet, "reviewer-01"))
        second = self.write_ratings("reviewer-2.jsonl", make_ratings(self.packet, "reviewer-01"))
        with self.assertRaisesRegex(ValueError, "more than one submission file"):
            validate_submissions(self.packet_path, [first, second])

    def test_rejects_multiple_reviewers_inside_one_file(self):
        rows = make_ratings(self.packet, "reviewer-01")
        rows[-1]["reviewer_id"] = "reviewer-02"
        first = self.write_ratings("mixed.jsonl", rows)
        second = self.write_ratings("reviewer-3.jsonl", make_ratings(self.packet, "reviewer-03"))
        with self.assertRaisesRegex(ValueError, "exactly one reviewer"):
            validate_submissions(self.packet_path, [first, second])

    def test_rejects_invalid_score_or_approval_field(self):
        rows = make_ratings(self.packet, "reviewer-01")
        rows[0]["faithfulness"] = 6
        first = self.write_ratings("invalid.jsonl", rows)
        second = self.write_ratings("reviewer-2.jsonl", make_ratings(self.packet, "reviewer-02"))
        with self.assertRaisesRegex(ValueError, "integer from 1 to 5"):
            validate_submissions(self.packet_path, [first, second])

    def test_rejects_malformed_pair_packet(self):
        rows = make_packet()
        rows[0]["source_text"] = "Different source text"
        with self.assertRaisesRegex(ValueError, "do not share source_text"):
            validate_packet(rows)

    def test_rejects_packet_that_is_not_twenty_pairs(self):
        with self.assertRaisesRegex(ValueError, "exactly 40 rows"):
            validate_packet(make_packet(source_count=19))


if __name__ == "__main__":
    unittest.main(verbosity=2)
