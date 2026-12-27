#!/usr/bin/env python3
"""Run an independent Public Domain source-group metadata audit.

The manifest is based on explicitly displayed National Library of Israel catalogue
rights statements reviewed on 2026-12-27. This script partitions groups and validates
the evidence/credit metadata. It does not fetch scans, transcribe, verify the exact
text or edition, authorize training, or create a dataset.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

DOMAINS = {
    "tanakh", "gemara_bavli", "gemara_yerushalmi", "shulchan_aruch", "rambam"
}
REQUIRED = {
    "candidate_id", "domain", "work", "nli_record_id", "record_url", "record_title",
    "rights_class", "rights_label", "commercial_use_explicit", "attribution_required",
    "attribution_text", "content_layer", "evidence_method", "evidence_reference",
    "status", "training_authorized", "dataset_imported"
}


def read_manifest(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen: set[str] = set()
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Line {line_no}: invalid JSON: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"Line {line_no}: expected an object.")
        missing = REQUIRED - set(row)
        if missing:
            raise ValueError(f"Line {line_no}: missing {sorted(missing)}")
        candidate_id = row["candidate_id"]
        if not isinstance(candidate_id, str) or not candidate_id or candidate_id in seen:
            raise ValueError(f"Line {line_no}: missing or duplicate candidate_id.")
        seen.add(candidate_id)
        if row["domain"] not in DOMAINS:
            raise ValueError(f"Line {line_no}: unsupported domain {row['domain']!r}.")
        for key in ("record_url", "evidence_reference"):
            value = row[key]
            if not isinstance(value, str) or not value.startswith("https://www.nli.org.il/"):
                raise ValueError(f"Line {line_no}: {key} must be an NLI HTTPS record URL.")
        if row["record_url"] != row["evidence_reference"]:
            raise ValueError(f"Line {line_no}: evidence URL must match the catalogue record.")
        if row["training_authorized"] is not False or row["dataset_imported"] is not False:
            raise ValueError(f"Line {line_no}: candidate manifest cannot authorize or import data.")
        if row["rights_class"] == "public_domain_unrestricted":
            if row["rights_label"] != "נחלת הכלל – שימוש חופשי":
                raise ValueError(f"Line {line_no}: unrestricted rights label is inconsistent.")
            if row["commercial_use_explicit"] is not True:
                raise ValueError(f"Line {line_no}: unrestricted candidate lacks explicit commercial-use statement.")
            if row["status"] != "metadata_only_pending_text_edition_and_reference_audit":
                raise ValueError(f"Line {line_no}: candidate status is inconsistent.")
            if row["attribution_required"] is True and not str(row["attribution_text"]).strip():
                raise ValueError(f"Line {line_no}: attribution line is required but empty.")
        elif row["rights_class"] == "public_domain_noncommercial_only":
            if row["rights_label"] != "נחלת הכלל – שימוש לא מסחרי בלבד":
                raise ValueError(f"Line {line_no}: noncommercial rights label is inconsistent.")
            if row["commercial_use_explicit"] is not False:
                raise ValueError(f"Line {line_no}: noncommercial exclusion must not claim commercial rights.")
            if row["status"] != "excluded_noncommercial_restriction":
                raise ValueError(f"Line {line_no}: exclusion status is inconsistent.")
        else:
            raise ValueError(f"Line {line_no}: unresolved rights classes are not admitted to this run.")
        rows.append(row)
    if not rows:
        raise ValueError("Manifest is empty.")
    return rows


def run_group(rows: list[dict[str, Any]], domain: str) -> dict[str, Any]:
    if domain not in DOMAINS:
        raise ValueError(f"Unsupported domain: {domain}")
    group = [row for row in rows if row["domain"] == domain]
    if not group:
        raise ValueError(f"No candidate records found for {domain}.")
    eligible = [row for row in group if row["rights_class"] == "public_domain_unrestricted"]
    excluded = [row for row in group if row["rights_class"] == "public_domain_noncommercial_only"]
    layer_counts = Counter(row["content_layer"] for row in eligible)
    return {
        "status": "public_domain_group_metadata_audit_completed",
        "domain": domain,
        "manifest_records_in_group": len(group),
        "public_domain_unrestricted_metadata_candidates": len(eligible),
        "excluded_noncommercial_records": len(excluded),
        "records_requiring_text_edition_and_locator_audit": len(eligible),
        "records_requiring_text_layer_separation": sum(
            bool(row.get("requires_text_layer_separation")) for row in eligible
        ),
        "counts_by_content_layer": dict(sorted(layer_counts.items())),
        "candidates": eligible,
        "excluded": excluded,
        "training_authorized_count": 0,
        "dataset_created": False,
        "dataset_imported_count": 0,
        "model_weights_changed": False,
        "note": (
            "This independent group run validates the recorded NLI catalogue rights "
            "metadata and required credit lines only. It does not read/download source "
            "scans, validate exact editions, transcribe text, or grant SFT/LoRA permission. "
            "Every candidate remains blocked until text, edition, locator, source component, "
            "attribution, jurisdiction and training-scope checks are completed."
        )
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--domain", required=True, choices=sorted(DOMAINS))
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    rows = read_manifest(args.input)
    report = run_group(rows, args.domain)
    if report["manifest_records_in_group"] == 0:
        raise SystemExit(f"No candidate records found for {args.domain}.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "domain": report["domain"],
        "metadata_candidates": report["public_domain_unrestricted_metadata_candidates"],
        "noncommercial_exclusions": report["excluded_noncommercial_records"],
        "text_edition_reviews_pending": report["records_requiring_text_edition_and_locator_audit"],
        "training_authorized_count": report["training_authorized_count"],
        "dataset_created": report["dataset_created"]
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
