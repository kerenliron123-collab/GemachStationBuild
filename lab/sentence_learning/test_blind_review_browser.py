from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright

from prepare_blind_review_html import render_html
from prepare_private_blind_page import create_locked_page


class BlindReviewBrowserFlowTests(unittest.TestCase):
    def test_offline_unlock_rating_and_jsonl_download(self):
        rows = [
            {
                "blind_id": "BLIND-A-001",
                "pair_code": "PAIR-001",
                "candidate_label": "A",
                "source_reference": "בדיקת דפדפן",
                "source_text": "טקסט מקור לבדיקת זרימת הערכה עיוורת",
                "candidate_text": "הצעת בדיקה א",
            },
            {
                "blind_id": "BLIND-B-001",
                "pair_code": "PAIR-001",
                "candidate_label": "B",
                "source_reference": "בדיקת דפדפן",
                "source_text": "טקסט מקור לבדיקת זרימת הערכה עיוורת",
                "candidate_text": "הצעת בדיקה ב",
            },
        ]
        reviewer_passphrase = "browser-ci-reviewer-passphrase-2026"
        wrong_passphrase = "browser-ci-wrong-passphrase-2026"

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            plain_page = root / "review.html"
            locked_page = root / "reviewer-access.html"
            ratings_path = root / "blind-ratings.jsonl"

            plain_page.write_text(
                render_html(rows, "browser security test"),
                encoding="utf-8",
            )
            encrypted = create_locked_page(
                plain_page,
                locked_page,
                reviewer_passphrase,
            )
            self.assertEqual(encrypted["status"], "encrypted")
            locked_html = locked_page.read_text(encoding="utf-8")
            for secret_text in (
                "טקסט מקור לבדיקת זרימת הערכה עיוורת",
                "הצעת בדיקה א",
                "הצעת בדיקה ב",
            ):
                self.assertNotIn(secret_text, locked_html)

            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                try:
                    page = browser.new_page(accept_downloads=True)
                    page.goto(locked_page.resolve().as_uri(), wait_until="load")

                    # The outer offline file must not reveal the source/candidates.
                    for secret_text in (
                        "טקסט מקור לבדיקת זרימת הערכה עיוורת",
                        "הצעת בדיקה א",
                        "הצעת בדיקה ב",
                    ):
                        self.assertNotIn(secret_text, page.content())
                    self.assertFalse(page.locator("#review").is_visible())

                    # A wrong passphrase must not unlock the review page.
                    page.locator("#passphrase").fill(wrong_passphrase)
                    page.locator("#unlock").click()
                    page.get_by_text("הסיסמה שגויה", exact=False).wait_for(
                        state="visible",
                        timeout=15_000,
                    )
                    self.assertFalse(page.locator("#review").is_visible())

                    # The correct passphrase unlocks the self-contained page offline.
                    page.locator("#passphrase").fill(reviewer_passphrase)
                    page.locator("#unlock").click()
                    page.get_by_text("הדף נפתח מקומית", exact=False).wait_for(
                        state="visible",
                        timeout=20_000,
                    )
                    page.locator("#review").wait_for(state="visible")

                    review = page.frame_locator("#review")
                    review.locator("#reviewer").fill("reviewer-browser-ci")
                    scores = {"BLIND-A-001": "5", "BLIND-B-001": "4"}
                    for blind_id, score in scores.items():
                        for field in ("faithfulness", "clarity", "terminology"):
                            review.locator(
                                f'input[name="{blind_id}-{field}"][value="{score}"]'
                            ).check()
                        review.locator(
                            f'select[name="{blind_id}-approved"]'
                        ).select_option("true")
                        review.locator(
                            f'input[name="{blind_id}-edits_required"]'
                        ).fill("0")

                    self.assertTrue(review.locator("#download").is_enabled())
                    with page.expect_download(timeout=20_000) as download_info:
                        review.locator("#download").click()
                    download_info.value.save_as(str(ratings_path))

                    records = [
                        json.loads(line)
                        for line in ratings_path.read_text(encoding="utf-8").splitlines()
                        if line.strip()
                    ]
                    self.assertEqual(len(records), 2)
                    self.assertEqual(
                        {record["blind_id"] for record in records},
                        {"BLIND-A-001", "BLIND-B-001"},
                    )
                    self.assertEqual(
                        {record["reviewer_id"] for record in records},
                        {"reviewer-browser-ci"},
                    )
                    self.assertTrue(all(record["approved"] is True for record in records))
                    self.assertTrue(all(record["edits_required"] == 0 for record in records))
                    self.assertTrue(all("arm" not in record for record in records))
                finally:
                    browser.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
