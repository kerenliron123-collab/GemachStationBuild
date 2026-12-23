#!/usr/bin/env python3
"""Run strict source-fidelity proposals with optional Gimmel fluency scoring on curated Torah sources.

All candidates remain pending. Gimmel is a masked-LM fluency signal only; it
cannot approve a candidate or verify its meaning.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from sentence_lab import (
    DEFAULT_ENDPOINT,
    DEFAULT_MODEL,
    GimmelSentenceScorer,
    OpenAICompatibleClient,
    SentenceStore,
    create_sentence_proposals,
)

CORE_DOMAINS = {"tanakh", "gemara_bavli", "shulchan_aruch"}
OPTIONAL_DOMAINS = {"gemara_yerushalmi", "rambam"}


def load_sources(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        item = json.loads(line)
        required = ("source_id", "domain", "work", "reference", "text")
        missing = [key for key in required if not str(item.get(key, "")).strip()]
        if missing:
            raise ValueError(f"Source line {line_no} is missing: {', '.join(missing)}")
        domain = str(item["domain"]).strip().lower()
        if domain not in CORE_DOMAINS | OPTIONAL_DOMAINS:
            raise ValueError(f"Source line {line_no} has unsupported domain: {domain}")
        rows.append(item)
    if not 3 <= len(rows) <= 10:
        raise ValueError(f"Expected between 3 and 10 curated source rows; found {len(rows)}.")
    source_ids = [str(row["source_id"]) for row in rows]
    if len(set(source_ids)) != len(source_ids):
        raise ValueError("Source IDs must be unique; duplicate source rows are not allowed.")
    domains = {str(row["domain"]).strip().lower() for row in rows}
    if not CORE_DOMAINS.issubset(domains):
        raise ValueError(f"Expected the core domains {sorted(CORE_DOMAINS)}; found {sorted(domains)}")
    return rows


def run_batch(
    sources: list[dict[str, Any]],
    store: SentenceStore,
    client: Any,
    endpoint: str,
    model: str,
    gimmel_scorer: GimmelSentenceScorer | None = None,
) -> dict[str, Any]:
    output = []
    for source in sources:
        source_text = str(source["text"])
        context = (
            "Faithfulness trial. Treat the supplied source as the sole authority. "
            "Do not add explanation, commentary, interpretation, or facts. "
            "If a faithful wording change is not safe, return no candidates. "
            "Preserve every required phrase exactly."
        )
        reference_status = str(source.get("reference_status", "operator_supplied_reference"))
        source_ref = (
            f'{source["work"]} — {source["reference"]} '
            f'[{reference_status}] | {source.get("version_title", "")} | '
            f'{source.get("source_url", "")}'
        )

        source_gimmel_score: dict[str, Any] | None = None
        if gimmel_scorer is not None:
            try:
                source_gimmel_score = gimmel_scorer.score(source_text)
            except Exception as exc:
                source_gimmel_score = {
                    "scoring_error": f"{type(exc).__name__}: {exc}",
                }

        result = create_sentence_proposals(
            store=store,
            client=client,
            source_text=source_text,
            domain=str(source["domain"]),
            source_ref=source_ref,
            context=context,
            count=2,
            gimmel_scorer=gimmel_scorer,
            required_terms=list(source.get("required_terms", [])),
            strict_source_fidelity=True,
        )
        by_id = {int(row["id"]): row for row in store.list_variants("all", limit=1000)}
        candidates = []
        for variant_id in result.get("saved_ids", []):
            row = by_id.get(int(variant_id))
            if not row:
                continue
            review = json.loads(row.get("review_json") or "{}")
            candidate_score = None
            delta_from_source = None
            if row.get("gimmel_mean") is not None:
                candidate_score = {
                    "pll_sum": row.get("gimmel_sum"),
                    "pll_mean": row.get("gimmel_mean"),
                    "metric_role": "fluency_signal_only",
                }
                if source_gimmel_score and source_gimmel_score.get("pll_mean") is not None:
                    delta_from_source = round(
                        float(row["gimmel_mean"]) - float(source_gimmel_score["pll_mean"]),
                        6,
                    )
            candidates.append({
                "variant_id": int(variant_id),
                "version": int(row["version"]),
                "status": row["status"],
                "text": row["variant_text"],
                "gimmel_score": candidate_score,
                "gimmel_mean_delta_vs_source": delta_from_source,
                "strict_source_fidelity": review.get("strict_source_fidelity") is True,
                "advisory_review": review,
                "mechanical_gates_passed": review.get("mechanical_gates_passed"),
                "mechanical_gate_failures": review.get("mechanical_gate_failures", []),
                "model_review_role": review.get("model_review_role", "unknown"),
                "human_approval_required": True,
            })

        output.append({
            "source_id": source["source_id"],
            "domain": source["domain"],
            "work": source["work"],
            "reference": source["reference"],
            "reference_status": reference_status,
            "version_title": source.get("version_title"),
            "license": source.get("license"),
            "attribution": source.get("attribution"),
            "source_url": source.get("source_url"),
            "source_segment_path": source.get("segment_path"),
            "source_text": source_text,
            "required_terms": list(source.get("required_terms", [])),
            "strict_source_fidelity": True,
            "source_gimmel_score": source_gimmel_score,
            "result": result,
            "candidates": candidates,
            "human_approval_required": True,
            "gimmel_is_semantic_verifier": False,
        })

    candidate_rows = [candidate for item in output for candidate in item["candidates"]]
    gate_failures = [
        {
            "source_id": item["source_id"],
            "variant_id": candidate["variant_id"],
            "failed_gates": candidate["mechanical_gate_failures"],
        }
        for item in output for candidate in item["candidates"]
        if candidate["mechanical_gate_failures"]
    ]
    return {
        "status": "source_batch_completed",
        "generator_model": model,
        "endpoint": endpoint,
        "source_count": len(output),
        "domains": sorted({str(row["domain"]) for row in output}),
        "candidate_count": len(candidate_rows),
        "candidates_with_mechanical_gate_failures": len(gate_failures),
        "mechanical_gate_failures": gate_failures,
        "model_self_review_is_independent_evidence": False,
        "strict_source_fidelity_enforced": all(
            row.get("strict_source_fidelity") is True for row in output
        ),
        "source_fidelity_mode": (
            "strict_exact_unicode_text_plus_ordered_hebrew_letters_niqqud_taamim_and_anchor_gates"
        ),
        "sources_without_saved_candidates": [
            row["source_id"] for row in output if not row["candidates"]
        ],
        "all_candidates_pending": all(row["status"] == "pending" for row in candidate_rows),
        "model_roles": {
            "DictaLM": "candidate generation and advisory self-review",
            "hebrew-gimmel-model": (
                "independent masked-LM pseudo-likelihood fluency signal only; "
                "not a meaning, factual, or halakhic verifier"
            ) if gimmel_scorer is not None else "not enabled",
            "human": "required for every approval decision",
        },
        "quality_claim": (
            "Not evaluated. Gimmel scores are fluency diagnostics, not semantic evidence. "
            "All proposals remain pending and require direct human comparison with the cited source."
        ),
        "sources": output,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, default=Path("lab/sentence_learning/initial_test_sources.jsonl"))
    parser.add_argument("--db", type=Path, default=Path("smoke/torah-source-batch.sqlite3"))
    parser.add_argument("--output", type=Path, default=Path("torah-source-batch-result.json"))
    parser.add_argument("--endpoint", default=DEFAULT_ENDPOINT)
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--gimmel-dir", type=Path)
    args = parser.parse_args()
    try:
        sources = load_sources(args.sources)
        args.db.parent.mkdir(parents=True, exist_ok=True)
        store = SentenceStore(args.db)
        client = OpenAICompatibleClient(endpoint=args.endpoint, model=args.model)
        gimmel_scorer = GimmelSentenceScorer(args.gimmel_dir) if args.gimmel_dir else None
        report = run_batch(
            sources, store, client, args.endpoint, args.model, gimmel_scorer
        )
        if not report["all_candidates_pending"]:
            raise RuntimeError("A model proposal was not left pending.")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        report = {
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "quality_claim": "No quality claim may be made from a failed run.",
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
