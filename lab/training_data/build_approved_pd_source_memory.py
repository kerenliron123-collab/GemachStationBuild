#!/usr/bin/env python3
"""Build a retrieval-only index from already approved Public Domain source copies.

This is deliberately NOT an SFT/LoRA dataset and never authorizes model-weight changes.
Only exact-source-preservation approvals with Public Domain metadata and complete
source checks are eligible. Sources on the explicit exclusion list stay out.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

REQUIRED_CHECKS = (
    "reference_checked",
    "edition_checked",
    "source_text_checked",
    "license_checked",
    "attribution_checked",
)
PUBLIC_DOMAIN_LABELS = {"public domain", "public-domain", "public_domain"}
REFERENCE_ALIASES = {
    "shulchan_aruch-8b59fda9120fb9e9f49d": [
        "אורח חיים קי״ז:ד׳",
        "שולחן ערוך אורח חיים קי״ז:ד׳",
    ],
}


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(path)
    rows: list[dict[str, Any]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{number}: invalid JSON: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{path}:{number}: expected a JSON object")
        rows.append(row)
    return rows


def build_records(
    approvals: list[dict[str, Any]],
    exclusions: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    excluded_ids = {
        str(row.get("approval_id"))
        for row in exclusions
        if row.get("status") == "excluded_by_user_request" and row.get("approval_id")
    }
    included: list[dict[str, Any]] = []
    rejected: list[dict[str, str]] = []
    seen: set[str] = set()

    for row in approvals:
        approval_id = str(row.get("approval_id", ""))
        license_label = str(row.get("license", "")).strip().casefold()
        if row.get("status") != "approved":
            continue
        if row.get("approval_type") != "exact_source_preservation":
            continue
        if license_label not in PUBLIC_DOMAIN_LABELS:
            continue
        if approval_id in excluded_ids:
            rejected.append({"approval_id": approval_id, "reason": "excluded_by_user_request"})
            continue

        source_id = str(row.get("source_id", ""))
        source_text = row.get("source_text")
        approved_text = row.get("approved_text")
        checks = row.get("source_checks") or {}
        consent = row.get("user_consent") or {}
        problems: list[str] = []
        if not approval_id or not source_id:
            problems.append("missing_approval_or_source_id")
        if source_id in seen:
            problems.append("duplicate_source_id")
        if not isinstance(source_text, str) or not source_text:
            problems.append("missing_source_text")
        if approved_text != source_text:
            problems.append("approved_text_is_not_exact_source_copy")
        if any(checks.get(name) is not True for name in REQUIRED_CHECKS):
            problems.append("incomplete_source_checks")
        if consent.get("received") is not True:
            problems.append("missing_explicit_user_consent")
        expected_hash = str(row.get("source_text_sha256", ""))
        actual_hash = hashlib.sha256(source_text.encode("utf-8")).hexdigest() if isinstance(source_text, str) else ""
        if not expected_hash or actual_hash != expected_hash:
            problems.append("source_sha256_mismatch")
        if not row.get("source_url") or not row.get("attribution_url") or not row.get("version_title"):
            problems.append("missing_source_version_or_attribution")
        if problems:
            rejected.append({"approval_id": approval_id or "(missing)", "reason": ",".join(problems)})
            continue

        seen.add(source_id)
        included.append({
            "record_type": "approved_public_domain_source_memory",
            "usage_scope": "read_only_exact_source_retrieval",
            "source_id": source_id,
            "approval_id": approval_id,
            "domain": row["domain"],
            "work": row["work"],
            "reference": row["reference"],
            "reference_aliases": REFERENCE_ALIASES.get(source_id, []),
            "version_title": row["version_title"],
            "license": row["license"],
            "source_url": row["source_url"],
            "attribution_url": row["attribution_url"],
            "source_text_sha256": expected_hash,
            "source_text": source_text,
            "approved_by": row["approved_by"],
            "approved_at": row["approved_at"],
            "approval_scope": row.get("approval_scope", "exact_source_preservation_only"),
            "source_checks": {name: checks[name] for name in REQUIRED_CHECKS},
            "runtime_retrieval_allowed": True,
            "sft_eligible": False,
            "lora_eligible": False,
            "model_rewrite_approved": False,
            "model_weights_update_allowed": False,
        })

    included.sort(key=lambda row: (row["domain"], row["work"], row["reference"]))
    summary = {
        "status": "approved_public_domain_source_memory_built",
        "approval_records_scanned": len(approvals),
        "approved_public_domain_records_included": len(included),
        "rejected_public_domain_records": len(rejected),
        "included_source_ids": [row["source_id"] for row in included],
        "usage_scope": "read_only_exact_source_retrieval",
        "sft_eligible_count": 0,
        "lora_eligible_count": 0,
        "training_authorized_count": 0,
        "dataset_created": False,
        "training_started": False,
        "model_weights_changed": False,
        "rejected_records": rejected,
        "note_he": (
            "המאגר כולל רק העתקי מקור מדויקים שאושרו במפורש, סומנו Public Domain, "
            "עברו את כל חמש בדיקות המקור, ושאינם ברשימת ההחרגות. השימוש הוא שליפה "
            "מדויקת לקריאה בלבד; אין כאן אישור לשכתוב, SFT/LoRA או שינוי משקולות."
        ),
    }
    return included, summary


def render_browser_module(records: list[dict[str, Any]]) -> str:
    """Render a self-contained browser data module from the verified index."""
    payload = json.dumps(records, ensure_ascii=False, indent=2)
    return "\n".join([
        "'use strict';",
        "(function attach(root) {",
        f"  const records = Object.freeze({payload});",
        "  if (typeof module !== 'undefined' && module.exports) module.exports = records;",
        "  if (root) root.ApprovedPdSourceMemory = records;",
        "})(typeof globalThis !== 'undefined' ? globalThis : this);",
        "",
    ])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--approvals", type=Path, default=Path("lab/sentence_learning/human_approvals.jsonl"))
    parser.add_argument("--exclusions", type=Path, default=Path("lab/training_data/sft_source_exclusions.jsonl"))
    parser.add_argument("--output", type=Path, default=Path("approved_pd_source_memory.jsonl"))
    parser.add_argument("--report", type=Path, default=Path("approved_pd_source_memory_summary.json"))
    parser.add_argument("--browser-js", type=Path, help="Optional self-contained browser data module output")
    args = parser.parse_args()

    records, summary = build_records(read_jsonl(args.approvals), read_jsonl(args.exclusions))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in records),
        encoding="utf-8",
    )
    args.report.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.browser_js:
        args.browser_js.parent.mkdir(parents=True, exist_ok=True)
        args.browser_js.write_text(render_browser_module(records), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
