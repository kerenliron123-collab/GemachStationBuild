#!/usr/bin/env python3
"""Validate Tanach.us source-group evidence without authorizing training."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

CANONICAL = {
    "Amos": "תרי עשר", "Daniel": "דניאל", "Deuteronomy": "דברים",
    "Ecclesiastes": "קהלת", "Esther": "אסתר", "Exodus": "שמות",
    "Ezekiel": "יחזקאל", "Ezra": "עזרא–נחמיה", "Genesis": "בראשית",
    "Habakkuk": "תרי עשר", "Haggai": "תרי עשר", "Hosea": "תרי עשר",
    "I Chronicles": "דברי הימים", "I Kings": "מלכים", "I Samuel": "שמואל",
    "Isaiah": "ישעיהו", "Jeremiah": "ירמיהו", "Job": "איוב", "Joel": "תרי עשר",
    "Jonah": "תרי עשר", "Joshua": "יהושע", "Judges": "שופטים",
    "II Chronicles": "דברי הימים", "II Kings": "מלכים", "II Samuel": "שמואל",
    "Lamentations": "איכה", "Leviticus": "ויקרא", "Malachi": "תרי עשר",
    "Micah": "תרי עשר", "Nahum": "תרי עשר", "Nehemiah": "עזרא–נחמיה",
    "Numbers": "במדבר", "Obadiah": "תרי עשר", "Proverbs": "משלי",
    "Psalms": "תהלים", "Ruth": "רות", "Song of Songs": "שיר השירים",
    "Zechariah": "תרי עשר", "Zephaniah": "תרי עשר",
}
EXPECTED_GROUPS = {
    "tanach-full-book": ("Tanach with Text Only", 39),
    "tanach-with-nikkud": ("Tanach with Nikkud", 2),
}
SOURCE_POINTER = "http://www.tanach.us/Tanach.xml"

def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path.name}:{line_no}: invalid JSON: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"{path.name}:{line_no}: expected JSON object")
        rows.append(row)
    return rows

def validate(candidates: list[dict[str, Any]], audit: dict[str, Any]) -> dict[str, Any]:
    if audit.get("schema_version") != "torah-tanakh-public-domain-source-group-audit-v1":
        raise ValueError("Unsupported Tanach source audit schema.")
    if audit.get("source_text_license", {}).get("license_statement") != (
        "All biblical Hebrew text, in any format, may be viewed or copied without restriction."
    ):
        raise ValueError("The source-text license statement must match the publisher's recorded wording.")
    if audit.get("training_scope_review", {}).get("training_authorized") is not False:
        raise ValueError("Source copying terms must never imply training authorization.")
    if audit.get("training_scope_review", {}).get("dataset_created") is not False:
        raise ValueError("This audit must not create a training dataset.")
    if audit.get("training_scope_review", {}).get("model_weights_changed") is not False:
        raise ValueError("This audit must not modify model weights.")

    tanakh_candidates = [row for row in candidates if row.get("domain") == "tanakh"]
    if len(tanakh_candidates) != 41:
        raise ValueError(f"Expected 41 Tanakh candidates in the shared manifest, got {len(tanakh_candidates)}")
    by_group: dict[str, list[dict[str, Any]]] = {}
    seen_ids = set()
    for row in tanakh_candidates:
        cid = row.get("candidate_id")
        if not isinstance(cid, str) or cid in seen_ids:
            raise ValueError(f"Missing or duplicate candidate_id: {cid!r}")
        seen_ids.add(cid)
        group_id = row.get("source_group_id")
        by_group.setdefault(group_id, []).append(row)
        raw = row.get("source_text")
        digest = hashlib.sha256(raw.encode("utf-8")).hexdigest() if isinstance(raw, str) else None
        if digest != row.get("source_text_sha256"):
            raise ValueError(f"Source text SHA-256 mismatch for {cid}")
        if row.get("source_url") != SOURCE_POINTER or row.get("version_source_url") != SOURCE_POINTER:
            raise ValueError(f"Unexpected source pointer for {cid}")
        if row.get("license") != "Public Domain" or row.get("source_language") != "he":
            raise ValueError(f"Unexpected license/language for {cid}")
        for flag in (
            "api_reference_verified", "api_exact_version_found", "api_license_matches",
            "api_language_matches", "source_text_returned_from_exact_api_version",
        ):
            if row.get(flag) is not True:
                raise ValueError(f"{cid} is missing exact-version API check: {flag}")
        if row.get("training_authorized") is not False or row.get("dataset_imported") is not False:
            raise ValueError(f"{cid} must remain unauthorized and unimported.")
        if row.get("model_weights_changed") is not False:
            raise ValueError(f"{cid} must not change model weights.")

    if set(by_group) != set(EXPECTED_GROUPS):
        raise ValueError(f"Unexpected Tanach source groups: {sorted(by_group)}")
    for group_id, (edition, expected_count) in EXPECTED_GROUPS.items():
        rows = by_group[group_id]
        if len(rows) != expected_count:
            raise ValueError(f"{group_id}: expected {expected_count} candidate entries, got {len(rows)}")
        if any(row.get("edition") != edition for row in rows):
            raise ValueError(f"{group_id}: edition title mismatch")
        if any(row.get("domain") != "tanakh" for row in rows):
            raise ValueError(f"{group_id}: non-Tanakh candidate found")

    full_rows = by_group["tanach-full-book"]
    refs = {row.get("reference") for row in full_rows}
    if refs != set(CANONICAL):
        missing = sorted(set(CANONICAL) - refs)
        extra = sorted(refs - set(CANONICAL))
        raise ValueError(f"Full-book Tanach reference set mismatch; missing={missing}, extra={extra}")
    canonical_sefarim = {CANONICAL[ref] for ref in refs}
    if len(canonical_sefarim) != 24:
        raise ValueError(f"Expected 24 canonical Sefarim, found {len(canonical_sefarim)}")
    nikkud_refs = {row.get("reference") for row in by_group["tanach-with-nikkud"]}
    if nikkud_refs != {"Isaiah 1:1", "Psalms 119:1"}:
        raise ValueError(f"Unexpected Nikkud excerpt references: {sorted(nikkud_refs)}")

    if audit.get("matching_and_fidelity", {}).get("current_site_snapshot_match") != "pending":
        raise ValueError("Exact match to current Tanach.us snapshot must remain pending.")
    if audit.get("training_scope_review", {}).get("exact_sft_lora_training_scope_explicitly_named") is not False:
        raise ValueError("The audit must not claim an explicit SFT/LoRA grant.")
    if audit.get("training_scope_review", {}).get("permission_to_update_model_weights_explicitly_named") is not False:
        raise ValueError("The audit must not claim explicit permission to update model weights.")

    return {
        "schema_version": "torah-tanakh-source-group-audit-report-v1",
        "status": "source_text_copying_terms_documented_pending_exact_snapshot_and_training_scope_review",
        "candidate_count": len(tanakh_candidates),
        "groups": {
            group_id: {
                "edition": EXPECTED_GROUPS[group_id][0],
                "candidate_count": len(rows),
                "canonical_sefarim_count": 24 if group_id == "tanach-full-book" else 0,
                "references": sorted(row.get("reference", "") for row in rows),
            }
            for group_id, rows in sorted(by_group.items())
        },
        "full_book_reference_count": len(refs),
        "canonical_sefarim_count": len(canonical_sefarim),
        "source_license_wording_verified_in_audit": True,
        "current_site_snapshot_match": "pending",
        "exact_sft_lora_training_scope_explicitly_named": False,
        "permission_to_update_model_weights_explicitly_named": False,
        "training_authorized_count": 0,
        "dataset_created": False,
        "training_started": False,
        "model_weights_changed": False,
        "blind_test_accessed": False,
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--audit", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    candidates = read_jsonl(args.input)
    audit = json.loads(args.audit.read_text(encoding="utf-8"))
    report = validate(candidates, audit)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
