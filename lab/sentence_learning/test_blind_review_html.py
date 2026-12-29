import json
import tempfile
import unittest
from pathlib import Path

from prepare_blind_review_html import load_packet, render_html


def source_metadata():
    return {
        "source_edition": "מהדורת בדיקה",
        "source_license": "CC-BY-SA",
        "source_url": "https://example.org/source.json",
        "attribution_url": "https://example.org/attribution",
        "license_version_note": "רשומת המקור אינה כוללת מספר גרסה.",
        "license_reference_urls": [
            {"label": "מדיניות רישוי", "url": "https://example.org/license"},
        ],
        "license_evidence_urls": [
            "https://example.org/source.json",
            "https://example.org/attribution",
        ],
    }


class BlindReviewHtmlTests(unittest.TestCase):
    def test_builds_self_contained_blind_page_without_private_mapping(self):
        rows = [
            {
                "blind_id": "BLIND-0001", "pair_code": "PAIR-001",
                "candidate_label": "A", "source_reference": "ברכות ב׳ ע״א",
                "source_text": "מאימתי קורין את שמע בערבין",
                "candidate_text": "הצעה א",
                **source_metadata(),
            },
            {
                "blind_id": "BLIND-0002", "pair_code": "PAIR-001",
                "candidate_label": "B", "source_reference": "ברכות ב׳ ע״א",
                "source_text": "מאימתי קורין את שמע בערבין",
                "candidate_text": "הצעה ב",
                **source_metadata(),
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
        self.assertIn("מהדורת בדיקה", page)
        self.assertIn("רישיון כפי שנרשם במקור: ", page)
        self.assertIn("CC-BY-SA", page)
        self.assertIn("https://example.org/attribution", page)
        self.assertIn("https://example.org/license", page)

    def test_rejects_private_fields_in_reviewer_packet(self):
        row = {
            "blind_id": "BLIND-0001", "pair_code": "PAIR-001",
            "candidate_label": "A", "source_reference": "מקור",
            "source_text": "טקסט מקור", "candidate_text": "הצעה",
            **source_metadata(),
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
                **source_metadata(),
            },
            {
                "blind_id": "BLIND-0002", "pair_code": "PAIR-001",
                "candidate_label": "B", "source_reference": "מקור",
                "source_text": "טקסט אחר", "candidate_text": "הצעה ב",
                **source_metadata(),
            },
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "packet.jsonl"
            path.write_text("".join(json.dumps(row, ensure_ascii=False)+"\n" for row in rows), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "same source text"):
                load_packet(path)

    def test_rejects_packets_without_license_or_attribution_metadata(self):
        row = {
            "blind_id": "BLIND-0001", "pair_code": "PAIR-001",
            "candidate_label": "A", "source_reference": "מקור",
            "source_text": "טקסט מקור", "candidate_text": "הצעה",
            **source_metadata(),
        }
        row.pop("source_license")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "packet.jsonl"
            path.write_text(json.dumps(row, ensure_ascii=False)+"\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing fields: source_license"):
                load_packet(path)

    def test_rejects_non_https_provenance_links(self):
        rows = [
            {
                "blind_id": "BLIND-0001", "pair_code": "PAIR-001",
                "candidate_label": "A", "source_reference": "מקור",
                "source_text": "טקסט מקור", "candidate_text": "הצעה א",
                **source_metadata(),
            },
            {
                "blind_id": "BLIND-0002", "pair_code": "PAIR-001",
                "candidate_label": "B", "source_reference": "מקור",
                "source_text": "טקסט מקור", "candidate_text": "הצעה ב",
                **source_metadata(),
            },
        ]
        rows[0]["attribution_url"] = "javascript:alert(1)"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "packet.jsonl"
            path.write_text("".join(json.dumps(row, ensure_ascii=False)+"\n" for row in rows), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "HTTPS URL"):
                load_packet(path)

    def test_escapes_script_terminators_inside_source_text(self):
        rows = [
            {
                "blind_id": "BLIND-0001", "pair_code": "PAIR-001",
                "candidate_label": "A", "source_reference": "",
                "source_text": "</script><script>alert(1)</script>",
                "candidate_text": "הצעה א",
                **source_metadata(),
            },
            {
                "blind_id": "BLIND-0002", "pair_code": "PAIR-001",
                "candidate_label": "B", "source_reference": "",
                "source_text": "</script><script>alert(1)</script>",
                "candidate_text": "הצעה ב",
                **source_metadata(),
            },
        ]
        page = render_html(rows)
        self.assertNotIn("</script><script>alert(1)</script>", page)
        self.assertIn(r"\u003c/script\u003e", page)


if __name__ == "__main__":
    unittest.main(verbosity=2)
