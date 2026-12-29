import gzip
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from audit_split_content_collisions import build_audit, normalize_text, open_jsonl


class NormalizationTests(unittest.TestCase):
    def test_removes_niqqud_taamim_and_punctuation(self):
        self.assertEqual(normalize_text("בְּרֵאשִׁ֖ית, אָמֵן!"), normalize_text("בראשית אמן"))

    def test_nfkc_and_html_entities(self):
        self.assertEqual(normalize_text("Ａ&amp;B"), "a b")

    def test_does_not_merge_word_boundaries(self):
        self.assertNotEqual(normalize_text("אב גד"), normalize_text("אבגד"))


class InputHandlingTests(unittest.TestCase):
    def test_reads_gzip_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "train.jsonl.gz"
            with gzip.open(p, "wt", encoding="utf-8") as f:
                f.write(json.dumps({"text": "שלום"}, ensure_ascii=False) + "\n")
            with open_jsonl(p, "train") as f:
                self.assertEqual(json.loads(next(f))["text"], "שלום")

    def test_blind_zip_reads_questions_jsonl_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "questions.zip"
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("questions.jsonl", json.dumps({"question_id":"q1","question_type":"reference_lookup_exact_excerpt","question":"prompt:\nשלום"}, ensure_ascii=False) + "\n")
                z.writestr("answer_key.jsonl", "THIS MUST NOT BE READ")
            with open_jsonl(p, "blind") as f:
                self.assertEqual(json.loads(next(f))["question_id"], "q1")

    def test_blind_nested_zip_wrapper_reads_questions_only(self):
        import io
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "torah-blind-test-questions.zip"
            nested_buffer = io.BytesIO()
            with zipfile.ZipFile(nested_buffer, "w") as nested:
                nested.writestr("manifest.json", "{}")
                nested.writestr(
                    "questions.jsonl",
                    json.dumps({"question_id": "nested-q", "question_type": "reference_lookup_exact_excerpt", "question": "instruction:\\nקטע"}, ensure_ascii=False) + "\\n",
                )
                # Deliberately invalid JSON: success proves this member is not read.
                nested.writestr("answer_key.jsonl", "THIS IS NOT JSON AND MUST NOT BE OPENED")
            with zipfile.ZipFile(p, "w") as outer:
                outer.writestr("torah-blind-test-questions.zip", nested_buffer.getvalue())
            with open_jsonl(p, "blind") as stream:
                self.assertEqual(json.loads(next(stream))["question_id"], "nested-q")

    def test_rejects_answer_key_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "answer_key.jsonl"
            p.write_text("{}\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "answer-key files are not accepted"):
                with open_jsonl(p, "blind"):
                    pass


class CollisionAuditTests(unittest.TestCase):
    def test_finds_normalized_and_exact_cross_split_collisions(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            train = tmp / "train.jsonl"
            validation = tmp / "validation.jsonl"
            questions = tmp / "questions.jsonl"
            train.write_text(json.dumps({"record_id":"t1","text":"בְּרֵאשִׁית, בָּרָא","reference":"Genesis 1:1"}, ensure_ascii=False)+"\n", encoding="utf-8")
            validation.write_text(json.dumps({"record_id":"v1","text":"שמות","reference":"Exodus 1:1"}, ensure_ascii=False)+"\n", encoding="utf-8")
            questions.write_text(json.dumps({"question_id":"q1","question_type":"reference_lookup_exact_excerpt","domain":"Torah","question":"מצא מראה מקום:\nבראשית ברא"}, ensure_ascii=False)+"\n", encoding="utf-8")
            questions.write_text(questions.read_text(encoding="utf-8") + json.dumps({"question_id":"q2","question_type":"verbatim_retrieval_exact_reference","question":"הבא את המקור: Genesis 1:1"}, ensure_ascii=False)+"\n", encoding="utf-8")
            report = build_audit(str(train), str(validation), str(questions))
            self.assertEqual(report["cross_split_normalized_pair_counts"]["train_blind"], 1)
            self.assertEqual(report["cross_split_exact_raw_pair_counts"]["train_blind"], 0)
            self.assertEqual(report["counts"]["blind_reference_lookup_questions"], 1)
            self.assertEqual(report["diagnostics"]["blind"]["ignored_prompt_types"], 1)
            self.assertNotIn("skipped_empty_or_unusable", report["diagnostics"]["blind"])

    def test_train_validation_duplicate_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "train.jsonl").write_text(json.dumps({"record_id":"t","text":"נוסח זהה"}, ensure_ascii=False)+"\n", encoding="utf-8")
            (tmp / "validation.jsonl").write_text(json.dumps({"record_id":"v","text":"נוסח, זהה"}, ensure_ascii=False)+"\n", encoding="utf-8")
            (tmp / "questions.jsonl").write_text("", encoding="utf-8")
            report = build_audit(str(tmp / "train.jsonl"), str(tmp / "validation.jsonl"), str(tmp / "questions.jsonl"))
            self.assertEqual(report["cross_split_normalized_pair_counts"]["train_validation"], 1)


if __name__ == "__main__":
    unittest.main()
