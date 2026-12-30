#!/usr/bin/env python3
"""Build an exact-locator, pending-only segment index from the verified Public Domain corpus."""
from __future__ import annotations
import argparse, hashlib, json
from collections import Counter
from pathlib import Path
from typing import Any

DOMAINS = {"tanakh", "shulchan_aruch"}
PENDING = "pending_source_and_rights_review"

def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def flatten_structure(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value]
    if isinstance(value, list):
        result: list[str] = []
        for child in value:
            result.extend(flatten_structure(child))
        return result
    if value is None:
        return [""]
    raise ValueError(f"Unexpected source node: {type(value).__name__}")

def load_parents(path: Path) -> list[dict[str, Any]]:
    rows, seen = [], set()
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        row = json.loads(raw)
        cid = row.get("candidate_id")
        if not isinstance(cid, str) or not cid or cid in seen:
            raise ValueError(f"Missing or duplicate candidate_id at line {line_no}")
        seen.add(cid)
        rows.append(row)
    if not rows:
        raise ValueError("Parent corpus is empty")
    return rows

def validate_parent(row: dict[str, Any]) -> None:
    cid = row.get("candidate_id", "<unknown>")
    domain = row.get("domain")
    if domain not in DOMAINS:
        raise ValueError(f"{cid}: unsupported domain {domain!r}")
    if row.get("license") != "Public Domain":
        raise ValueError(f"{cid}: only Public Domain API records may be indexed")
    for flag in ("api_reference_verified", "api_exact_version_found", "api_license_matches",
                 "api_language_matches", "source_text_returned_from_exact_api_version"):
        if row.get(flag) is not True:
            raise ValueError(f"{cid}: required API evidence flag {flag} is false")
    if row.get("source_language") != "he":
        raise ValueError(f"{cid}: source language is not confirmed Hebrew")
    if row.get("human_review_status") != PENDING:
        raise ValueError(f"{cid}: source must remain pending")
    for flag in ("training_rights_verified", "training_authorized", "dataset_imported", "model_weights_changed"):
        if row.get(flag) is not False:
            raise ValueError(f"{cid}: forbidden state {flag}={row.get(flag)!r}")
    for key in ("reference", "edition", "source_url", "version_source_url", "source_text"):
        if not isinstance(row.get(key), str) or not row[key]:
            raise ValueError(f"{cid}: missing {key}")
    source_text = row["source_text"]
    if sha256(source_text) != row.get("source_text_sha256"):
        raise ValueError(f"{cid}: parent source SHA-256 mismatch")
    structure = row.get("source_text_structure")
    leaves = flatten_structure(structure)
    if "\n".join(leaves) != source_text:
        raise ValueError(f"{cid}: nested structure does not reconstruct source text exactly")
    if len(source_text) != row.get("source_character_count"):
        raise ValueError(f"{cid}: character count mismatch")
    if sum(1 for leaf in leaves if leaf != "") != row.get("source_segment_count"):
        raise ValueError(f"{cid}: segment count mismatch")
    schema = row.get("reference_structure") or {}
    if schema.get("node_type") != "JaggedArrayNode" or schema.get("depth") != 2:
        raise ValueError(f"{cid}: expected depth-2 JaggedArrayNode")
    expected_sections = ["Chapter", "Verse"] if domain == "tanakh" else ["Siman", "Seif"]
    if schema.get("section_names") != expected_sections:
        raise ValueError(f"{cid}: unexpected section names")
    addresses = schema.get("address_types") or []
    if domain == "shulchan_aruch" and addresses != ["Siman", "Seif"]:
        raise ValueError(f"{cid}: unexpected Shulchan Arukh address types")
    if domain == "tanakh" and addresses not in (["Perek", "Pasuk"], ["Integer", "Integer"]):
        raise ValueError(f"{cid}: unexpected Tanakh address types")

def iter_segments(row: dict[str, Any]):
    domain, root_ref, structure = row["domain"], row["reference"], row["source_text_structure"]
    if isinstance(structure, str):
        yield root_ref, {"source_locator_type": "single_segment"}, structure
        return
    if not isinstance(structure, list) or ":" in root_ref:
        raise ValueError(f'{row["candidate_id"]}: malformed full-text root')
    for outer, section in enumerate(structure, 1):
        if not isinstance(section, list):
            raise ValueError(f'{row["candidate_id"]}: first-level index {outer} is not an array')
        for inner, text in enumerate(section, 1):
            if text is None or text == "":
                continue
            if not isinstance(text, str):
                raise ValueError(f'{row["candidate_id"]}: non-string leaf at {outer}:{inner}')
            locator = f"{root_ref} {outer}:{inner}"
            if domain == "tanakh":
                fields = {"chapter": outer, "verse": inner, "source_locator_type": "chapter_verse"}
            else:
                fields = {"siman": outer, "seif": inner, "source_locator_type": "siman_seif"}
            yield locator, fields, text

def build_index(parents: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    segments, counts, chars, parent_counts = [], Counter(), Counter(), Counter()
    seen = set()
    for parent in parents:
        validate_parent(parent)
        domain, produced = parent["domain"], 0
        for reference, locator_fields, text in iter_segments(parent):
            if not text:
                continue
            key = (domain, parent["edition"], reference, parent["candidate_id"])
            if key in seen:
                raise ValueError(f"Duplicate exact locator: {key}")
            seen.add(key)
            segment_hash = sha256(text)
            segments.append({
                "segment_id": f'{parent["candidate_id"]}::{reference}',
                "source_candidate_id": parent["candidate_id"],
                "domain": domain,
                "work": parent.get("work") or domain,
                "parent_reference": parent["reference"],
                "reference": reference,
                "edition": parent["edition"],
                "license": "Public Domain",
                "license_evidence": parent["license_evidence"],
                "source_url": parent["source_url"],
                "version_source_url": parent["version_source_url"],
                "source_text": text,
                "source_text_sha256": segment_hash,
                "parent_source_text_sha256": parent["source_text_sha256"],
                "source_language": "he",
                "api_reference_verified": True,
                "api_exact_version_found": True,
                "api_license_matches": True,
                "api_language_matches": True,
                "source_text_returned_from_exact_api_version": True,
                "human_review_status": PENDING,
                "training_rights_verified": False,
                "training_authorized": False,
                "dataset_imported": False,
                "model_weights_changed": False,
                "source_group_id": parent.get("source_group_id"),
                "source_locator": locator_fields,
            })
            produced += 1
            counts[domain] += 1
            chars[domain] += len(text)
        if produced != parent["source_segment_count"]:
            raise ValueError(f'{parent["candidate_id"]}: emitted {produced}, expected {parent["source_segment_count"]}')
        parent_counts[domain] += 1
    ids = [row["segment_id"] for row in segments]
    if len(ids) != len(set(ids)):
        raise ValueError("Segment IDs are not unique")
    summary = {
        "status": "pending_source_segment_index_built",
        "parent_candidate_count": len(parents),
        "segment_count": len(segments),
        "segment_character_count": sum(len(row["source_text"]) for row in segments),
        "counts_by_domain": dict(sorted(counts.items())),
        "characters_by_domain": dict(sorted(chars.items())),
        "parents_by_domain": dict(sorted(parent_counts.items())),
        "segment_source_hashes_verified": True,
        "nested_structure_hashes_verified": True,
        "exact_locators_preserved": True,
        "unicode_text_preserved_without_normalization": True,
        "all_candidates_pending": True,
        "training_rights_verified_count": 0,
        "training_authorized_count": 0,
        "dataset_created": False,
        "model_weights_changed": False,
        "note": "Pending source segment index only. Exact source text is preserved; no SFT dataset or model training is created."
    }
    return segments, summary

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--summary", type=Path, required=True)
    args = p.parse_args()
    parents = load_parents(args.input)
    segments, summary = build_index(parents)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as handle:
        for row in segments:
            handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    args.summary.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
