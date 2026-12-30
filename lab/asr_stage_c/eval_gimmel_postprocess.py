#!/usr/bin/env python3
"""Evaluate editor-selected Gimmel text correction on the sealed Gemara test set.

Candidate words are built only from the Stage-C train.tsv transcript vocabulary.
Held-out references are read only after decoding/correction, for final WER/CER scoring.
No production editor files or model weights are changed.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HEBREW_TOKEN = re.compile(r"[\u05D0-\u05EA]+")


def normalize_hebrew(text: str) -> str:
    value = unicodedata.normalize("NFKC", str(text)).lower()
    value = "".join(
        ch for ch in value
        if not (0x0591 <= ord(ch) <= 0x05C7
                and unicodedata.category(ch).startswith("M"))
    )
    return " ".join(value.split())


def words_from_text(text: str) -> list[str]:
    return HEBREW_TOKEN.findall(normalize_hebrew(text))


def levenshtein(a: str, b: str, limit: int | None = None) -> int:
    if a == b:
        return 0
    if limit is not None and abs(len(a) - len(b)) > limit:
        return limit + 1
    if len(a) > len(b):
        a, b = b, a
    previous = list(range(len(a) + 1))
    for i, cb in enumerate(b, 1):
        current = [i]
        row_min = i
        for j, ca in enumerate(a, 1):
            value = min(
                current[j - 1] + 1,
                previous[j] + 1,
                previous[j - 1] + (ca != cb),
            )
            current.append(value)
            row_min = min(row_min, value)
        if limit is not None and row_min > limit:
            return limit + 1
        previous = current
    return previous[-1]


def build_lexicon_index(counts: Counter[str]):
    """Build a compact retrieval index from training transcripts only."""
    vocab = {
        word: int(count)
        for word, count in counts.items()
        if 2 <= len(word) <= 16 and count >= 2
    }
    by_length = defaultdict(set)
    by_first = defaultdict(set)
    by_bigram = defaultdict(set)
    for word in vocab:
        by_length[len(word)].add(word)
        by_first[word[0]].add(word)
        for i in range(len(word) - 1):
            by_bigram[word[i:i + 2]].add(word)
    return vocab, by_length, by_first, by_bigram


def candidate_words(word: str, vocab, by_length, by_first, by_bigram,
                    max_candidates: int = 8) -> list[str]:
    """Return [ASR word, close training-vocabulary alternatives] deterministically."""
    word = normalize_hebrew(word)
    if len(word) < 2 or not HEBREW_TOKEN.fullmatch(word):
        return [word]

    max_distance = 1 if len(word) <= 5 else (2 if len(word) <= 11 else 3)
    pool = set(by_first.get(word[0], ()))
    for i in range(len(word) - 1):
        pool.update(by_bigram.get(word[i:i + 2], ()))
    if len(word) <= 3 or not pool:
        for size in range(max(2, len(word) - max_distance),
                          min(16, len(word) + max_distance) + 1):
            pool.update(by_length.get(size, ()))

    ranked = []
    for cand in pool:
        if cand == word or abs(len(cand) - len(word)) > max_distance:
            continue
        distance = levenshtein(word, cand, max_distance)
        if distance <= max_distance:
            ranked.append((distance, -vocab[cand], cand))
    ranked.sort()
    return [word] + [item[2] for item in ranked[:max_candidates]]


def read_train_lexicon(path: Path) -> Counter[str]:
    counts: Counter[str] = Counter()
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = csv.DictReader(handle, delimiter="\t")
        if "transcription_raw" not in (rows.fieldnames or []):
            raise RuntimeError("train.tsv is missing transcription_raw.")
        for row in rows:
            counts.update(words_from_text(row.get("transcription_raw") or ""))
    return counts


def batched(items, size):
    for start in range(0, len(items), size):
        yield items[start:start + size]


def check_model_vectors(tokenizer, session, vectors):
    import numpy as np

    tokenizer_checks = []
    for item in vectors.get("tokenizer", []):
        encoded = tokenizer.encode(item["text"], add_special_tokens=False)
        tokenizer_checks.append(encoded.ids == item["ids"]
                                and encoded.tokens == item["tokens"])
    if tokenizer_checks and not all(tokenizer_checks):
        raise RuntimeError(
            "The selected Gimmel tokenizer differs from its editor vectors: "
            f"{sum(tokenizer_checks)}/{len(tokenizer_checks)} passed."
        )

    queries = []
    expected = []
    for vector in vectors.get("scoring", []):
        for query in vector.get("queries", []):
            queries.append((
                list(query["input_ids"]),
                int(query["position"]),
                int(query["cand_id"]),
            ))
            expected.append(float(query["cand_logp"]))
    actual = [None] * len(queries)
    grouped = defaultdict(list)
    for index, query in enumerate(queries):
        grouped[len(query[0])].append((index, query))
    for seq_len, group in grouped.items():
        for part in batched(group, 64):
            ids = np.asarray([item[1][0] for item in part], dtype=np.int64)
            positions = np.asarray([[item[1][1]] for item in part], dtype=np.int64)
            candidates = np.asarray([[[item[1][2]]] for item in part], dtype=np.int64)
            result = session.run(["cand_logp"], {
                "input_ids": ids,
                "attention_mask": np.ones((len(part), seq_len), dtype=np.int64),
                "positions": positions,
                "cand_ids": candidates,
            })[0]
            for row_index, (original_index, _query) in enumerate(part):
                actual[original_index] = float(result[row_index, 0, 0])
    differences = [abs(a - b) for a, b in zip(actual, expected)] if actual else []
    max_difference = max(differences, default=0.0)
    if differences and max_difference >= 5.0:
        raise RuntimeError(
            "Gimmel ONNX scoring differs from bundled reference vectors: "
            f"max abs diff={max_difference:.4f}."
        )
    return {
        "tokenizer_vectors_passed": sum(tokenizer_checks),
        "tokenizer_vectors_total": len(tokenizer_checks),
        "scoring_queries_checked": len(queries),
        "max_abs_log_probability_difference": round(max_difference, 6),
    }


def prepare_scoring_records(predictions, vocab, by_length, by_first, by_bigram,
                            tokenizer, info):
    cls_id = int(info["cls_id"])
    sep_id = int(info["sep_id"])
    mask_id = int(info["mask_id"])
    unk_id = int(info["unk_id"])
    max_len = int(info.get("max_len", 512))
    query_groups = defaultdict(list)
    candidate_records = []
    row_words = []
    total_candidates = total_queries = 0

    def encode_context(words, target_index, candidate):
        changed = list(words)
        changed[target_index] = candidate
        ids = [cls_id]
        spans = []
        for word in changed:
            pieces = tokenizer.encode(word, add_special_tokens=False).ids
            if not pieces:
                pieces = [unk_id]
            spans.append((len(ids), len(ids) + len(pieces)))
            ids.extend(pieces)
        ids.append(sep_id)
        if len(ids) > max_len:
            raise ValueError("Context exceeds Gimmel max_len.")
        return ids, spans[target_index]

    for row_index, item in enumerate(predictions):
        words = words_from_text(item.get("prediction", ""))
        row_words.append(words)
        for word_index, original in enumerate(words):
            alternatives = candidate_words(
                original, vocab, by_length, by_first, by_bigram,
            )
            if len(alternatives) <= 1:
                continue
            owner = len(candidate_records)
            candidate_records.append({
                "row_index": row_index,
                "word_index": word_index,
                "original": original,
                "candidates": alternatives,
                "piece_counts": [0] * len(alternatives),
                "score_sums": [0.0] * len(alternatives),
            })
            total_candidates += len(alternatives) - 1
            for candidate_index, candidate in enumerate(alternatives):
                ids, (start, end) = encode_context(words, word_index, candidate)
                candidate_records[owner]["piece_counts"][candidate_index] = end - start
                for position in range(start, end):
                    query_ids = list(ids)
                    cand_id = query_ids[position]
                    query_ids[position] = mask_id
                    query_groups[len(query_ids)].append(
                        (query_ids, position, cand_id, owner, candidate_index)
                    )
                    total_queries += 1

    return candidate_records, row_words, query_groups, total_candidates, total_queries


def run_scoring(session, query_groups, candidate_records, batch_size=32):
    import numpy as np

    for seq_len, group in query_groups.items():
        for part in batched(group, batch_size):
            ids = np.asarray([q[0] for q in part], dtype=np.int64)
            positions = np.asarray([[q[1]] for q in part], dtype=np.int64)
            candidates = np.asarray([[[q[2]]] for q in part], dtype=np.int64)
            outputs = session.run(["cand_logp"], {
                "input_ids": ids,
                "attention_mask": np.ones((len(part), seq_len), dtype=np.int64),
                "positions": positions,
                "cand_ids": candidates,
            })[0]
            for index, query in enumerate(part):
                owner, candidate_index = query[3], query[4]
                candidate_records[owner]["score_sums"][candidate_index] += float(
                    outputs[index, 0, 0]
                )


def score_decisions(candidate_records):
    """Use the same sum-of-masked-token log probabilities as the editor."""
    decisions = []
    for record in candidate_records:
        sums = list(record["score_sums"])
        means = [
            total / max(1, pieces)
            for total, pieces in zip(sums, record["piece_counts"])
        ]
        # The production editor's score_candidates() adds each subword's
        # cand_logp and chooses argmax(sum). Do not substitute a mean here.
        best_index = max(range(len(sums)), key=lambda index: sums[index])
        decisions.append({
            "row_index": record["row_index"],
            "word_index": record["word_index"],
            "original": record["original"],
            "candidates": record["candidates"],
            "sum_scores": [round(value, 6) for value in sums],
            "mean_scores_diagnostic_only": [round(value, 6) for value in means],
            "best_candidate": record["candidates"][best_index],
            "best_index": best_index,
            "delta_sum_score": round(sums[best_index] - sums[0], 6),
        })
    return decisions


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--train-manifest", type=Path, required=True)
    parser.add_argument("--baseline-predictions", type=Path, required=True)
    parser.add_argument("--gimmel-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--margins", default="0,0.25,0.5,1,2,4")
    parser.add_argument("--apply-margin", type=float, default=None,
                        help="Write predictions using this preselected score-sum margin; references never affect selection.")
    args = parser.parse_args()

    import onnxruntime as ort
    from tokenizers import Tokenizer
    from stage_c import metrics

    counts = read_train_lexicon(args.train_manifest)
    vocab, by_length, by_first, by_bigram = build_lexicon_index(counts)
    if len(vocab) < 100:
        raise SystemExit(f"Training transcript lexicon is unexpectedly small: {len(vocab)} words.")

    predictions = [
        json.loads(line)
        for line in args.baseline_predictions.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if not predictions:
        raise SystemExit("Baseline prediction file is empty.")
    ids = [str(row["id"]) for row in predictions]
    if len(ids) != len(set(ids)):
        raise SystemExit("Duplicate IDs in baseline predictions.")

    info_path = next(args.gimmel_dir.rglob("model_info.json"), None)
    model_path = next(args.gimmel_dir.rglob("model.onnx"), None)
    tokenizer_path = next(args.gimmel_dir.rglob("tokenizer.json"), None)
    vectors_path = next(args.gimmel_dir.rglob("test_vectors.json"), None)
    if not all((info_path, model_path, tokenizer_path, vectors_path)):
        raise SystemExit("Gimmel package is incomplete; model_info/model/tokenizer/test_vectors required.")

    info = json.loads(info_path.read_text(encoding="utf-8"))
    tokenizer = Tokenizer.from_file(str(tokenizer_path))
    session = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
    actual_inputs = [item.name for item in session.get_inputs()]
    actual_outputs = [item.name for item in session.get_outputs()]
    if set(actual_inputs) != {"input_ids", "attention_mask", "positions", "cand_ids"}:
        raise RuntimeError(f"Unexpected Gimmel inputs: {actual_inputs}")
    if "cand_logp" not in actual_outputs:
        raise RuntimeError(f"Gimmel cand_logp output missing: {actual_outputs}")

    vector_report = check_model_vectors(
        tokenizer, session, json.loads(vectors_path.read_text(encoding="utf-8"))
    )
    print("GIMMEL_REFERENCE_VECTOR_CHECK", json.dumps(vector_report), flush=True)

    records, row_words, query_groups, total_candidates, total_queries = prepare_scoring_records(
        predictions, vocab, by_length, by_first, by_bigram, tokenizer, info
    )
    print(json.dumps({
        "held_out_rows": len(predictions),
        "train_lexicon_words": len(vocab),
        "target_word_occurrences": len(records),
        "alternative_candidates": total_candidates,
        "masked_queries": total_queries,
    }), flush=True)
    run_scoring(session, query_groups, records, batch_size=args.batch_size)
    decisions = score_decisions(records)

    margins = [float(value) for value in args.margins.split(",") if value.strip()]
    references = [row["reference"] for row in predictions]
    base_texts = [row["prediction"] for row in predictions]
    base_metrics = metrics(references, base_texts)
    variants = {}
    corrected_rows = []
    for margin in margins:
        outputs = [list(words) for words in row_words]
        changes = []
        for decision in decisions:
            selected = decision["best_candidate"]
            if selected != decision["original"] and decision["delta_sum_score"] > margin:
                outputs[decision["row_index"]][decision["word_index"]] = selected
                changes.append({
                    "row": decision["row_index"],
                    "word_index": decision["word_index"],
                    "from": decision["original"],
                    "to": selected,
                    "delta_sum_score": decision["delta_sum_score"],
                })
        texts = [" ".join(words) for words in outputs]
        variant_metrics = metrics(references, texts)
        variant_metrics["delta_wer_vs_base"] = variant_metrics["wer"] - base_metrics["wer"]
        variant_metrics["delta_cer_vs_base"] = (
            variant_metrics["cer_no_spaces"] - base_metrics["cer_no_spaces"]
        )
        variant_metrics["changed_word_occurrences"] = len(changes)
        variants[str(margin)] = variant_metrics
        selected_margin = args.apply_margin if args.apply_margin is not None else min(margins)
        if abs(margin - selected_margin) < 1e-9:
            corrected_rows = [
                {
                    "id": str(row["id"]),
                    "reference": row["reference"],
                    "base_raw": row["prediction"],
                    "gimmel_sum": texts[index],
                    "domain": row.get("domain", "unknown"),
                    "recording_hash": row.get("recording_hash", ""),
                }
                for index, row in enumerate(predictions)
            ]

    report = {
        "status": "gimmel_postprocessing_evaluation_complete",
        "acoustic_model": "asfberlin/fast-hebrew-asr",
        "text_model": "editor-selected hebrew-gimmel-model",
        "gimmel_method": "editor-compatible masked pseudo-log-likelihood; sum of subword cand_logp scores, exactly matching editor score_candidates()",
        "candidate_source": "Stage-C train.tsv transcript words only; no held-out reference was used to generate or rank candidates",
        "candidate_generation": "Hebrew character bigram retrieval + bounded Levenshtein distance; only words occurring >=2 times in train split admitted",
        "test_samples": len(predictions),
        "test_recording_groups": len({str(row.get("recording_hash", "")) for row in predictions}),
        "train_lexicon_unique_words": len(vocab),
        "train_lexicon_tokens": sum(counts.values()),
        "target_word_occurrences": len(records),
        "alternative_candidates": total_candidates,
        "masked_queries": total_queries,
        "reference_vector_check": vector_report,
        "base_raw": base_metrics,
        "gimmel_sum_by_score_margin": variants,
        "decisions": decisions,
        "limitations": [
            "This measures text correction only; it does not change acoustic weights.",
            "Candidate vocabulary is a bounded pilot built from training transcripts, not the full Torah/Talmud dictionary.",
            "The dataset's golden transcripts have not all been manually re-audited.",
            "Margins are diagnostic comparisons, not a tuned production threshold.",
            "The held-out test reference is used only for final WER/CER calculation.",
        ],
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "gimmel_postprocess_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    with (args.output_dir / "gimmel_postprocess_predictions.jsonl").open("w", encoding="utf-8") as handle:
        for row in corrected_rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("GIMMEL_POSTPROCESS_REPORT", json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
