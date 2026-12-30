#!/usr/bin/env python3
"""Select licensed exact-source segments for explicit human preservation review.

This tool never approves sources. It writes pending review records only, and keeps
source identity, edition, license, attribution, and unverified locator data.
Input may be extra_text.jsonl or the licensed corpus ZIP artifact.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable, TextIO

DOMAIN_MAP = {
    "Tanakh": "tanakh",
    "Gemara Bavli": "gemara_bavli",
    "Gemara Yerushalmi": "gemara_yerushalmi",
    "Rambam": "rambam",
    "Shulchan Aruch": "shulchan_aruch",
}
ALLOWED_LICENSES = {"Public Domain", "CC0", "CC-BY", "CC-BY-SA"}
EXCLUDED_TEXT_PATTERNS = [
    re.compile(pattern)
    for pattern in (
        r"אשה|אשתו|אשת|אישות|עריות|יבמה|יבמות|נדה|נידה|יולדת|לידה|ביאה|תשמיש|מניקה|נשואה|נישואין|אלמנה|גרושה|סוטה|בעלה|בעל|גיטין|קידושין|כתם|מחזור|טהרה",
        r"גוי|גוים|עכו.?ם|נכרי|נכרית|נוצרי|ישמעאל|עבודה זרה|עבודת כוכבים|פריצות",
    )
]
EXCLUDED_WORK_TERMS = (
    "yevamot", "niddah", "sotah", "avodah zarah", "forbidden intercourse",
)


def _read_lines(handle: TextIO) -> Iterable[dict[str, Any]]:
    for line_number, line in enumerate(handle, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON at input line {line_number}: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"Input line {line_number} must be a JSON object.")
        yield row


def iter_corpus_rows(path: Path) -> Iterable[dict[str, Any]]:
    if path.suffix.lower() == ".zip":
        with zipfile.ZipFile(path) as archive:
            names = [name for name in archive.namelist() if name.endswith("extra_text.jsonl")]
            if len(names) != 1:
                raise ValueError("ZIP must contain exactly one extra_text.jsonl member.")
            with archive.open(names[0]) as raw:
                with io.TextIOWrapper(raw, encoding="utf-8") as handle:
                    yield from _read_lines(handle)
        return
    with path.open("r", encoding="utf-8") as handle:
        yield from _read_lines(handle)


def _hebrew_letter_count(text: str) -> int:
    return sum(1 for char in text if 0x05D0 <= ord(char) <= 0x05EA)


def _is_excluded(text: str) -> bool:
    return any(pattern.search(text) for pattern in EXCLUDED_TEXT_PATTERNS)


def is_eligible(row: dict[str, Any], min_chars: int, max_chars: int) -> bool:
    text = str(row.get("text", ""))
    structure = row.get("source_structure")
    nodes = structure.get("jagged_array_nodes") if isinstance(structure, dict) else None
    domain = row.get("domain")
    if domain not in DOMAIN_MAP:
        return False
    work_lower = str(row.get("work", "")).casefold()
    if any(term in work_lower for term in EXCLUDED_WORK_TERMS):
        return False
    if domain == "Shulchan Aruch" and "Yoreh De'ah" in str(row.get("work", "")):
        return False
    if row.get("license") not in ALLOWED_LICENSES:
        return False
    required = (
        "segment_id", "text_sha256", "work", "version_title",
        "version_source", "source_url",
    )
    if not all(str(row.get(key, "")).strip() for key in required):
        return False
    # This queue intentionally contains only unverified locator candidates.
    if row.get("canonical_ref_verified") is True or row.get("formal_reference_available") is True:
        return False
    if row.get("locator_type") != "source_json_nested_path":
        return False
    if not isinstance(row.get("segment_path"), list) or not row["segment_path"]:
        return False
    if not isinstance(nodes, list) or len(nodes) != 1:
        return False
    node = nodes[0]
    if len(row["segment_path"]) != int(node.get("depth", 0)):
        return False
    if not min_chars <= len(text) <= max_chars:
        return False
    if _hebrew_letter_count(text) < 50 or _is_excluded(text):
        return False
    return True


def to_review_record(row: dict[str, Any], ordinal: int) -> dict[str, Any]:
    domain = DOMAIN_MAP[str(row["domain"])]
    segment_id = str(row["segment_id"])
    structure = row["source_structure"]
    node = structure["jagged_array_nodes"][0]
    source_text = str(row["text"])
    return {
        "review_id": f"source-preservation-{domain}-{segment_id[:16]}",
        "queue_order": ordinal,
        "status": "pending_human_review",
        "approval_type": "exact_source_preservation",
        "source_id": f"{domain}-{segment_id[:20]}",
        "domain": domain,
        "work": str(row["work"]),
        "reference_candidate": str(row.get("canonical_ref_candidate", "")),
        "reference_status": "candidate_unverified",
        "reference_verified_in_source_api": False,
        "formal_reference_available": False,
        "locator_type": str(row["locator_type"]),
        "segment_index": int(row.get("segment_index", -1)),
        "segment_path": [int(value) for value in row["segment_path"]],
        "source_structure": {
            "schema_url": structure.get("schema_url"),
            "schema_status": structure.get("schema_status"),
            "section_names": list(node.get("section_names", [])),
            "address_types": list(node.get("address_types", [])),
            "depth": int(node.get("depth", 0)),
        },
        "version_title": str(row["version_title"]),
        "license": str(row["license"]),
        "attribution_url": str(row["version_source"]),
        "source_url": str(row["source_url"]),
        "corpus_segment_id": segment_id,
        "source_text_sha256": str(row["text_sha256"]),
        "source_text": source_text,
        "proposed_text": source_text,
        "required_terms": [],
        "scope": "exact_source_preservation_only",
        "model_rewrite_approval": False,
        "human_decision": None,
        "approval_note": (
            "Pending human review. Exact source copy is presented only for preservation review. "
            "The reference candidate is not verified. This record is not approved memory."
        ),
    }


def build_queue(
    rows: Iterable[dict[str, Any]],
    per_domain: int = 4,
    min_chars: int = 90,
    max_chars: int = 500,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if per_domain < 1 or per_domain > 20:
        raise ValueError("per_domain must be between 1 and 20.")
    if min_chars < 1 or max_chars < min_chars:
        raise ValueError("Invalid character bounds.")

    candidates: dict[str, list[dict[str, Any]]] = defaultdict(list)
    seen_segments: set[str] = set()
    seen_text_hashes: set[str] = set()
    for row in rows:
        if not is_eligible(row, min_chars, max_chars):
            continue
        segment_id = str(row["segment_id"])
        text_hash = str(row["text_sha256"])
        if segment_id in seen_segments or text_hash in seen_text_hashes:
            continue
        seen_segments.add(segment_id)
        seen_text_hashes.add(text_hash)
        candidates[str(row["domain"])].append(row)

    selected: list[dict[str, Any]] = []
    counts: dict[str, int] = {}
    shortfalls: dict[str, int] = {}
    for raw_domain, domain in DOMAIN_MAP.items():
        pool = sorted(
            candidates.get(raw_domain, []),
            key=lambda row: hashlib.sha256(
                ("torah-source-review-20261223|" + str(row["segment_id"])).encode("utf-8")
            ).hexdigest(),
        )
        chosen: list[dict[str, Any]] = []
        chosen_ids: set[str] = set()
        chosen_works: set[str] = set()
        # Prefer distinct works first; use a second pass if one domain has fewer works.
        for distinct_work_pass in (True, False):
            for row in pool:
                segment_id = str(row["segment_id"])
                work = str(row["work"])
                if segment_id in chosen_ids:
                    continue
                if distinct_work_pass and work in chosen_works:
                    continue
                chosen.append(row)
                chosen_ids.add(segment_id)
                chosen_works.add(work)
                if len(chosen) >= per_domain:
                    break
            if len(chosen) >= per_domain:
                break
        counts[domain] = len(chosen)
        shortfalls[domain] = max(0, per_domain - len(chosen))
        selected.extend(chosen)

    output = [to_review_record(row, index) for index, row in enumerate(selected, 1)]
    report = {
        "status": "pending_source_review_queue_created" if output else "empty_queue",
        "selected_count": len(output),
        "requested_per_domain": per_domain,
        "counts_by_domain": counts,
        "shortfall_by_domain": {key: value for key, value in shortfalls.items() if value},
        "all_records_pending": all(row["status"] == "pending_human_review" for row in output),
        "all_references_unverified": all(row["reference_status"] == "candidate_unverified" for row in output),
        "approved_memory_records_created": 0,
        "selection_policy": {
            "allowed_licenses": sorted(ALLOWED_LICENSES),
            "distinct_works_preferred": True,
            "exact_source_text_preserved": True,
            "short_text_range": [min_chars, max_chars],
            "topic_exclusions_applied": True,
            "reference_verification_required_before_approval": True,
        },
        "note": (
            "Review queue only: no source is approved, no reference is asserted as verified, "
            "and no record is eligible for approved memory until explicit human approval."
        ),
    }
    return output, report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True,
                        help="extra_text.jsonl or licensed corpus ZIP containing it.")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--per-domain", type=int, default=4)
    parser.add_argument("--min-chars", type=int, default=90)
    parser.add_argument("--max-chars", type=int, default=500)
    args = parser.parse_args()
    try:
        queue, report = build_queue(
            iter_corpus_rows(args.input), args.per_domain, args.min_chars, args.max_chars
        )
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in queue),
            encoding="utf-8",
        )
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if queue and not report["shortfall_by_domain"] else 2
    except Exception as exc:
        print(json.dumps({"status": "failed", "error": f"{type(exc).__name__}: {exc}"},
                         ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
