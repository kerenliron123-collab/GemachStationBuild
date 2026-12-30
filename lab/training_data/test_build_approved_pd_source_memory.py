import hashlib
import unittest

from build_approved_pd_source_memory import build_records


def approved_record(
    *,
    source_id="shulchan_aruch-8b59fda9120fb9e9f49d",
    reference="Shulchan Arukh, Orach Chayim 117:4",
    license_label="Public Domain",
):
    text = "טקסט מקור מדויק לדוגמה"
    return {
        "approval_id": "approval-" + source_id,
        "status": "approved",
        "approval_type": "exact_source_preservation",
        "source_id": source_id,
        "domain": "shulchan_aruch",
        "work": "Shulchan Arukh, Orach Chayim",
        "reference": reference,
        "version_title": "Maginei Eretz, Lemberg, 1893",
        "license": license_label,
        "source_url": "https://example.org/source.json",
        "attribution_url": "https://example.org/catalogue",
        "source_text": text,
        "approved_text": text,
        "source_text_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
        "approved_by": "user_explicit_chat_approval",
        "approved_at": "2026-12-24",
        "approval_scope": "exact_source_preservation_only",
        "source_checks": {
            "reference_checked": True,
            "edition_checked": True,
            "source_text_checked": True,
            "license_checked": True,
            "attribution_checked": True,
        },
        "user_consent": {"received": True},
    }


class ApprovedPdSourceMemoryTests(unittest.TestCase):
    def test_only_approved_public_domain_exact_copies_are_included(self):
        pd = approved_record()
        cc = approved_record(source_id="cc-source", license_label="CC-BY-SA")
        pending = approved_record(source_id="pending-source")
        pending["status"] = "pending"
        included, summary = build_records([pd, cc, pending], [])
        self.assertEqual([row["source_id"] for row in included], [pd["source_id"]])
        self.assertEqual(summary["training_authorized_count"], 0)
        self.assertFalse(included[0]["sft_eligible"])
        self.assertTrue(included[0]["runtime_retrieval_allowed"])
        self.assertEqual(included[0]["reference_aliases"], ["אורח חיים קי״ז:ד׳", "שולחן ערוך אורח חיים קי״ז:ד׳"])

    def test_user_excluded_record_is_not_reintroduced(self):
        pd = approved_record()
        exclusion = {
            "approval_id": pd["approval_id"],
            "status": "excluded_by_user_request",
            "exclusion_scope": "exclude_from_sft_training_candidates_only",
        }
        included, summary = build_records([pd], [exclusion])
        self.assertEqual(included, [])
        self.assertEqual(summary["rejected_records"][0]["reason"], "excluded_by_user_request")

    def test_unknown_approved_source_has_no_reference_aliases_by_default(self):
        pd = approved_record(source_id="another-approved-source")
        included, _ = build_records([pd], [])
        self.assertEqual(included[0]["reference_aliases"], [])

    def test_source_hash_mismatch_is_rejected(self):
        pd = approved_record()
        pd["source_text_sha256"] = "0" * 64
        included, summary = build_records([pd], [])
        self.assertEqual(included, [])
        self.assertIn("source_sha256_mismatch", summary["rejected_records"][0]["reason"])

    def test_changed_or_unchecked_text_is_rejected(self):
        pd = approved_record()
        pd["approved_text"] += " שינוי"
        included, summary = build_records([pd], [])
        self.assertEqual(included, [])
        self.assertIn("approved_text_is_not_exact_source_copy", summary["rejected_records"][0]["reason"])


if __name__ == "__main__":
    unittest.main()
