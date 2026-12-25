import json
import tempfile
import unittest
from pathlib import Path

from run_source_batch import run_batch
from sentence_lab import GENERATION_SYSTEM, SentenceStore


class MalformedThenValidClient:
    model = "fake-source-batch-model"

    def __init__(self, permanently_bad: set[str] | None = None) -> None:
        self.permanently_bad = permanently_bad or set()
        self.calls_by_source: dict[str, int] = {}

    def complete(self, system, user, temperature=0.2):
        if system.startswith(GENERATION_SYSTEM):
            prompt = json.loads(user)
            source = prompt["source_text_to_rewrite"]
            count = self.calls_by_source.get(source, 0) + 1
            self.calls_by_source[source] = count
            if source in self.permanently_bad or (source == "מקור לתיקון" and count == 1):
                return '{"candidates":[{"text":"פלט לא הושלם"'
            return json.dumps({
                "candidates": [{"text": source, "style": "exact-copy"}],
                "cannot_rewrite": False,
                "note": "",
            }, ensure_ascii=False)
        return json.dumps({"reviews": []}, ensure_ascii=False)


class SourceBatchRetryTests(unittest.TestCase):
    def test_malformed_json_gets_one_retry_and_recovers(self):
        with tempfile.TemporaryDirectory() as tmp:
            client = MalformedThenValidClient()
            store = SentenceStore(Path(tmp) / "memory.sqlite3")
            report = run_batch(
                [{
                    "source_id": "tanakh-a",
                    "domain": "tanakh",
                    "work": "בראשית",
                    "reference": "א׳:א׳",
                    "text": "מקור לתיקון",
                }],
                store,
                client,
                "http://127.0.0.1:8080/v1/chat/completions",
                client.model,
            )

        self.assertEqual(report["status"], "source_batch_completed")
        self.assertEqual(report["source_generation_status"], "complete")
        self.assertEqual(report["failed_source_count"], 0)
        source = report["sources"][0]
        self.assertEqual(source["generation_status"], "completed")
        self.assertEqual(len(source["generation_attempts"]), 2)
        self.assertEqual(source["generation_attempts"][0]["status"], "malformed_json")
        self.assertEqual(source["generation_attempts"][1]["status"], "valid_json")
        self.assertEqual(report["candidate_count"], 1)
        self.assertTrue(report["all_candidates_pending"])

    def test_permanent_failure_is_recorded_and_next_source_continues(self):
        with tempfile.TemporaryDirectory() as tmp:
            client = MalformedThenValidClient(permanently_bad={"מקור תקול"})
            store = SentenceStore(Path(tmp) / "memory.sqlite3")
            report = run_batch(
                [
                    {
                        "source_id": "tanakh-bad",
                        "domain": "tanakh",
                        "work": "בראשית",
                        "reference": "א׳:ב׳",
                        "text": "מקור תקול",
                    },
                    {
                        "source_id": "bavli-good",
                        "domain": "gemara_bavli",
                        "work": "ברכות",
                        "reference": "ב׳ ע״א",
                        "text": "מקור תקין",
                    },
                ],
                store,
                client,
                "http://127.0.0.1:8080/v1/chat/completions",
                client.model,
            )
            stored_variants = store.list_variants("pending")

        self.assertEqual(report["status"], "source_batch_completed")
        self.assertEqual(report["source_generation_status"], "partial")
        self.assertTrue(report["all_sources_attempted"])
        self.assertEqual(report["source_count"], 2)
        self.assertEqual(report["successful_source_count"], 1)
        self.assertEqual(report["failed_source_count"], 1)
        self.assertEqual(report["sources"][0]["generation_status"], "failed")
        self.assertEqual(report["sources"][1]["generation_status"], "completed")
        failure = report["generation_failures"][0]
        self.assertEqual(len(failure["attempts"]), 2)
        self.assertTrue(failure["attempts"][0]["response_excerpt"])
        self.assertTrue(report["all_candidates_pending"])
        self.assertEqual(len(stored_variants), 1)
        self.assertEqual(stored_variants[0]["variant_text"], "מקור תקין")


if __name__ == "__main__":
    unittest.main(verbosity=2)
