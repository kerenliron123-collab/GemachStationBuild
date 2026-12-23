#!/usr/bin/env python3
"""Run DictaLM against the three curated Torah-domain source samples.

All proposals remain pending. This runner never approves or exports model text.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from sentence_lab import DEFAULT_ENDPOINT, DEFAULT_MODEL, OpenAICompatibleClient, SentenceStore, create_sentence_proposals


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
        rows.append(item)
    if len(rows) != 3:
        raise ValueError(f"Expected exactly 3 curated source rows; found {len(rows)}.")
    source_ids = [str(row["source_id"]) for row in rows]
    if len(set(source_ids)) != len(source_ids):
        raise ValueError("Source IDs must be unique; duplicate source rows are not allowed.")
    domains = {str(row["domain"]) for row in rows}
    if not {"tanakh", "gemara_bavli", "shulchan_aruch"}.issubset(domains):
        raise ValueError(f"Expected Tanakh, Bavli and Shulchan Aruch; found {sorted(domains)}")
    return rows


def run_batch(
    sources: list[dict[str, Any]], store: SentenceStore, client: Any,
    endpoint: str, model: str,
) -> dict[str, Any]:
    output = []
    for source in sources:
        context = (
            "Faithfulness trial. Treat the supplied source as the sole authority. "
            "Do not add explanation, commentary, interpretation, or facts. "
            "If a faithful wording change is not safe, return no candidates."
        )
        result = create_sentence_proposals(
            store=store,
            client=client,
            source_text=str(source["text"]),
            domain=str(source["domain"]),
            source_ref=f'{source["work"]} — {source["reference"]}',
            context=context,
            count=2,
            required_terms=list(source.get("required_terms", [])),
        )
        by_id = {int(row["id"]): row for row in store.list_variants("all", limit=500)}
        candidates = []
        for variant_id in result.get("saved_ids", []):
            row = by_id.get(int(variant_id))
            if row:
                review = json.loads(row.get("review_json") or "{}")
                candidates.append({
                    "variant_id": int(variant_id),
                    "version": int(row["version"]),
                    "status": row["status"],
                    "text": row["variant_text"],
                    "advisory_review": review,
                })
        output.append({
            "source_id": source["source_id"],
            "domain": source["domain"],
            "work": source["work"],
            "reference": source["reference"],
            "source_text": source["text"],
            "required_terms": list(source.get("required_terms", [])),
            "result": result,
            "candidates": candidates,
            "human_approval_required": True,
        })
    return {
        "status": "source_batch_completed",
        "generator_model": model,
        "endpoint": endpoint,
        "source_count": len(output),
        "all_candidates_pending": all(
            candidate["status"] == "pending"
            for item in output for candidate in item["candidates"]
        ),
        "quality_claim": (
            "Not evaluated. Model outputs are proposals only; no candidate was approved. "
            "A human must compare each candidate directly with its cited source."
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
    args = parser.parse_args()
    try:
        sources = load_sources(args.sources)
        args.db.parent.mkdir(parents=True, exist_ok=True)
        store = SentenceStore(args.db)
        client = OpenAICompatibleClient(endpoint=args.endpoint, model=args.model)
        report = run_batch(sources, store, client, args.endpoint, args.model)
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
