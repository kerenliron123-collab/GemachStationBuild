import gzip
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from adapt_training_corpus_to_sft import CORPUS_DOMAIN, TRAINING_SCOPE, adapt_corpus_to_sft

DOMAINS = tuple(CORPUS_DOMAIN)


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def approval(text, approval_id):
    return {
        "approval_id": approval_id,
        "approved_for_training": True,
        "approved_by_human": True,
        "reviewer_type": "human",
        "reviewer_id": "human-reviewer",
        "approved_at": "2026-12-26",
        "approval_evidence_url": "https://example.org/evidence/" + approval_id,
        "rights_basis": "Separate written model-training permission.",
        "attribution_plan": "Preserve exact source and attribution.",
        "task_type": "copy_exact_source",
        "scope": TRAINING_SCOPE,
        "source_text_sha256": sha(text),
        "source_verified": True,
        "license_verified": True,
        "attribution_verified": True,
        "training_rights_verified": True,
        "license_version": "4.0",
        "sharealike_plan": "Meet applicable ShareAlike obligations before distribution.",
    }


def fixture(root, authorized=False):
    corpus = root / "corpus"
    corpus.mkdir()
    train, queue = [], []
    for domain in DOMAINS:
        for group_no in range(5):
            work = "Work " + domain
            group_key = f"{CORPUS_DOMAIN[domain]}|{work}|{group_no}"
            for item_no in range(3):
                text = f"קטע מקור {domain} {group_no} {item_no}"
                ref = f"{work} {group_no + 1}.{item_no + 1}"
                digest = sha(text)
                train.append({
                    "text": text, "text_sha256": digest, "domain": CORPUS_DOMAIN[domain],
                    "work": work, "reference": ref, "version_title": "Wikisource Talmud Bavli",
                    "license": "CC-BY-SA", "source_group_key": group_key,
                })
                row = {
                    "approval_id": f"copy-{domain}-{group_no}-{item_no}",
                    "domain": domain, "work": work, "reference": ref,
                    "edition": "Wikisource Talmud Bavli", "license": "CC-BY-SA",
                    "source_url": "https://example.org/source",
                    "attribution_url": "https://example.org/attribution",
                    "source_text": text, "source_text_sha256": digest,
                    "training_rights_route": "cc_version_attribution_and_sharealike_review_required",
                    "training_authorized": authorized,
                    "training_decision": "approved" if authorized else "pending",
                }
                if authorized:
                    row["training_approval"] = approval(text, f"train-{domain}-{group_no}-{item_no}")
                queue.append(row)
    with gzip.open(corpus / "train.jsonl.gz", "wt", encoding="utf-8") as out:
        for row in train:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    with gzip.open(corpus / "validation.jsonl.gz", "wt", encoding="utf-8"):
        pass
    manifest = {
        "schema_version": "torah-source-corpus-split-v1",
        "test_partition_reserved": True,
        "split_text_leakage_counts": {"train_validation": 0, "train_test": 0, "validation_test": 0},
        "split_record_counts": {"train": len(train), "validation": 0, "test": 123},
        "training_started": False,
        "model_weights_changed": False,
    }
    (corpus / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    queue_path = root / "rights.jsonl"
    queue_path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in queue), encoding="utf-8")
    return corpus, queue_path, queue


class AdapterTests(unittest.TestCase):
    def test_pending_rights_block_without_dataset(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            corpus, rights, _ = fixture(root)
            report = adapt_corpus_to_sft(corpus, rights, root / "out")
            self.assertEqual(report["status"], "blocked_no_training_authorizations")
            self.assertEqual(report["eligible_training_examples"], 0)
            self.assertEqual(report["matched_but_pending_training_rights"], 60)
            self.assertFalse(report["dataset_prepared"])
            self.assertFalse((root / "out" / "dataset").exists())
            self.assertFalse(report["corpus_test_partition_read"])
            self.assertFalse(report["blind_test_answer_key_read"])

    def test_separately_authorized_verbatim_examples_prepare_disjoint_splits(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            corpus, rights, _ = fixture(root, authorized=True)
            report = adapt_corpus_to_sft(corpus, rights, root / "out")
            self.assertEqual(report["status"], "sft_dataset_prepared")
            self.assertEqual(report["eligible_training_examples"], 60)
            self.assertEqual(report["eligible_unique_source_groups"], 20)
            self.assertTrue(report["source_groups_are_disjoint"])
            manifest = json.loads((root / "out" / "dataset" / "manifest.json").read_text(encoding="utf-8"))
            self.assertFalse(manifest["training_started"])
            self.assertTrue(manifest["test_split_reserved_for_final_evaluation"])
            rows = []
            for split in ("train", "validation", "test"):
                rows.extend(json.loads(line) for line in (root / "out" / "dataset" / f"{split}.jsonl").read_text(encoding="utf-8").splitlines())
            self.assertEqual(len(rows), 60)
            for row in rows:
                source = row["prompt"][1]["content"].split("המקור:\n", 1)[1]
                self.assertEqual(row["completion"][0]["content"], source)
            self.assertFalse(report["corpus_test_partition_read"])

    def test_training_permission_must_bind_to_exact_source_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            corpus, rights, rows = fixture(root, authorized=True)
            rows[0]["training_approval"]["source_text_sha256"] = "0" * 64
            rights.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
            report = adapt_corpus_to_sft(corpus, rights, root / "out")
            self.assertEqual(report["eligible_training_examples"], 59)
            self.assertEqual(report["excluded_reasons"]["training_approval_source_hash_mismatch"], 1)

    def test_sharealike_route_requires_separate_plan(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            corpus, rights, rows = fixture(root, authorized=True)
            rows[0]["training_approval"].pop("sharealike_plan")
            rights.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
            report = adapt_corpus_to_sft(corpus, rights, root / "out")
            self.assertEqual(report["eligible_training_examples"], 59)
            self.assertEqual(report["excluded_reasons"]["sharealike_plan_missing"], 1)

    def test_rewrite_and_summary_tasks_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            corpus, rights, rows = fixture(root, authorized=True)
            rows[0]["training_approval"]["task_type"] = "summarize_source"
            rights.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
            report = adapt_corpus_to_sft(corpus, rights, root / "out")
            self.assertEqual(report["eligible_training_examples"], 59)
            self.assertEqual(report["excluded_reasons"]["only_verbatim_copy_task_is_supported"], 1)

    def test_blind_test_file_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            corpus, rights, _ = fixture(root)
            (corpus / "test.jsonl.gz").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "Blind-test questions or answer material"):
                adapt_corpus_to_sft(corpus, rights, root / "out")

    def test_queue_text_hash_must_match(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            corpus, rights, rows = fixture(root, authorized=True)
            rows[0]["source_text"] += " שינוי"
            rights.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "source_text/hash mismatch"):
                adapt_corpus_to_sft(corpus, rights, root / "out")


if __name__ == "__main__":
    unittest.main(verbosity=2)
