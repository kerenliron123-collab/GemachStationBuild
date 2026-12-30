import json
import tempfile
import unittest
from pathlib import Path

from prepare_blind_review_html import load_packet, render_html


class BlindReviewHtmlTests(unittest.TestCase):
    def test_builds_self_contained_blind_page_without_private_mapping(self):
        rows = [
            {
                "blind_id": "BLIND-0001", "pair_code": "PAIR-001",
                "candidate_label": "A", "source_reference": "ברכות ב׳ ע״א",
                "source_text": "מאימתי קורין את שמע בערבין",
                "candidate_text": "הצעה א",
            },
            {
                "blind_id": "BLIND-0002", "pair_code": "PAIR-001",
                "candidate_label": "B", "source_reference": "ברכות ב׳ ע״א",
                "source_text": "מאימתי קורין את שמע בערבין",
                "candidate_text": "הצעה ב",
            },
        ]
        page = render_html(rows, "בדיקה")
        self.assertIn("הצעה א", page)
        self.assertIn("הצעה ב", page)
        self.assertIn("BLIND-0001", page)
        self.assertIn("blind-ratings.jsonl", page)
        self.assertNotIn('"arm"', page)
        self.assertNotIn("generator_model", page)
        self.assertNotIn("approved_memory_examples_in_prompt", page)

    def test_rejects_private_fields_in_reviewer_packet(self):
        row = {
            "blind_id": "BLIND-0001", "pair_code": "PAIR-001",
            "candidate_label": "A", "source_reference": "מקור",
            "source_text": "טקסט מקור", "candidate_text": "הצעה",
            "arm": "memory",
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "packet.jsonl"
            path.write_text(json.dumps(row, ensure_ascii=False)+"\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "private fields"):
                load_packet(path)

    def test_rejects_unpaired_or_mismatched_sources(self):
        rows = [
            {
                "blind_id": "BLIND-0001", "pair_code": "PAIR-001",
                "candidate_label": "A", "source_reference": "מקור",
                "source_text": "טקסט אחד", "candidate_text": "הצעה א",
            },
            {
                "blind_id": "BLIND-0002", "pair_code": "PAIR-001",
                "candidate_label": "B", "source_reference": "מקור",
                "source_text": "טקסט אחר", "candidate_text": "הצעה ב",
            },
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "packet.jsonl"
            path.write_text("".join(json.dumps(row, ensure_ascii=False)+"\n" for row in rows), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "same source text"):
                load_packet(path)

    def test_escapes_script_terminators_inside_source_text(self):
        rows = [
            {
                "blind_id": "BLIND-0001", "pair_code": "PAIR-001",
                "candidate_label": "A", "source_reference": "",
                "source_text": "</script><script>alert(1)</script>",
                "candidate_text": "הצעה א",
            },
            {
                "blind_id": "BLIND-0002", "pair_code": "PAIR-001",
                "candidate_label": "B", "source_reference": "",
                "source_text": "</script><script>alert(1)</script>",
                "candidate_text": "הצעה ב",
            },
        ]
        page = render_html(rows)
        self.assertNotIn("</script><script>alert(1)</script>", page)
        self.assertIn(r"\u003c/script\u003e", page)


if __name__ == "__main__":
    unittest.main(verbosity=2)
