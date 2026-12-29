#!/usr/bin/env python3
"""Prepare blinded paired human-review packets for baseline-vs-memory experiments.

The reviewer-facing packet contains source/candidate text and opaque IDs only.
The arm/model/prompt mapping is written separately and must not be shared with
the reviewer until ratings have been submitted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path
from typing import Any

from validate_blind_evaluation_permissions import validate_blind_evaluation_permissions, validate_report_source_permission


def read_reports(path: Path) -> list[dict[str, Any]]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: experiment report must be a JSON object.")
    if value.get("status") == "approved_memory_comparison_completed":
        return [value]
    if value.get("status") in {
        "multi_source_memory_comparison_completed",
        "multi_source_memory_comparison_partial",
    }:
        reports = value.get("reports")
        if not isinstance(reports, list) or not reports:
            raise ValueError(f"{path}: multi-source report contains no completed source pairs.")
        if any(
            not isinstance(row, dict)
            or row.get("status") != "approved_memory_comparison_completed"
            for row in reports
        ):
            raise ValueError(f"{path}: multi-source bundle contains an invalid completed source report.")
        return reports
    raise ValueError(f"{path}: report is not a completed baseline/memory comparison.")


def first_candidate(arm_data: dict[str, Any]) -> str | None:
    rows = arm_data.get("model_generated_candidates")
    if not isinstance(rows, list):
        rows = arm_data.get("candidates", [])
    if not isinstance(rows, list):
        return None
    for item in rows:
        value = item.get("text", "") if isinstance(item, dict) else item
        text = str(value).strip()
        token = " ".join(text.casefold().replace("_", " ").split())
        if not text or token in {"cannot rewrite", "none", "null"}:
            continue
        return text
    return None



def build_reviewer_provenance(permission: dict[str, Any]) -> dict[str, Any]:
    """Expose only verified source/edition/license evidence needed by a private reviewer."""
    required = ("version_title", "license", "source_url", "attribution_url", "rights_evidence_urls")
    missing = [name for name in required if not str(permission.get(name, "")).strip()]
    if missing:
        raise ValueError("Blind reviewer provenance is incomplete: " + ", ".join(missing))

    source_url = str(permission["source_url"]).strip()
    attribution_url = str(permission["attribution_url"]).strip()
    evidence_urls = permission["rights_evidence_urls"]
    if not isinstance(evidence_urls, list) or not evidence_urls:
        raise ValueError("Blind reviewer provenance requires source-specific rights evidence URLs.")
    evidence_urls = list(dict.fromkeys(str(url).strip() for url in evidence_urls))
    if any(not url.startswith("https://") for url in [source_url, attribution_url, *evidence_urls]):
        raise ValueError("Blind reviewer provenance links must all use HTTPS.")
    if source_url not in evidence_urls or attribution_url not in evidence_urls:
        raise ValueError("Blind reviewer provenance must retain both the exact source and attribution evidence.")

    return {
        "source_edition": str(permission["version_title"]).strip(),
        "source_license": str(permission["license"]).strip(),
        "source_url": source_url,
        "attribution_url": attribution_url,
        "license_version_note": (
            "תווית הרישיון מוצגת כפי שנרשמה במרשם ההרשאות. "
            "אין להסיק מספר גרסה שאינו מצוין במפורש באסמכתאות המקור."
        ),
        "license_reference_urls": [
            {"label": "מקור הטקסט והמהדורה", "url": source_url},
            {"label": "ייחוס / רשומת קטלוג", "url": attribution_url},
        ],
        "license_evidence_urls": evidence_urls,
    }


def build_blind_packet(
    input_paths: list[Path],
    study_id: str,
    seed: int = 42,
    blind_permissions: dict[str, dict[str, Any]] | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if not study_id.strip():
        raise ValueError("A non-empty study_id is required.")
    if not input_paths:
        raise ValueError("At least one experiment report is required.")
    if not isinstance(blind_permissions, dict):
        raise ValueError("A separate blind-evaluation permission registry is required.")

    rng = random.Random(seed)
    packet: list[dict[str, Any]] = []
    excluded: list[dict[str, str]] = []
    model_versions: set[tuple[str, str]] = set()
    source_ids_seen: set[str] = set()
    input_coverage: list[dict[str, Any]] = []

    for path in input_paths:
        outer = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(outer, dict) and outer.get("status") in {
            "multi_source_memory_comparison_completed",
            "multi_source_memory_comparison_partial",
        }:
            input_coverage.append({
                "input": path.name,
                "status": outer.get("status"),
                "selected_source_count": outer.get("selected_source_count"),
                "attempted_source_count": outer.get("attempted_source_count"),
                "completed_source_count": outer.get("completed_source_count"),
                "failed_source_count": outer.get("failed_source_count"),
            })
            for failure in outer.get("failures", []):
                if isinstance(failure, dict):
                    excluded.append({
                        "source_id": str(failure.get("approval_id", "")),
                        "reason": "paired_experiment_failed: " + str(failure.get("error", "unknown error")),
                    })
        else:
            input_coverage.append({
                "input": path.name,
                "status": "single_source_pair",
                "selected_source_count": 1,
                "attempted_source_count": 1,
                "completed_source_count": 1,
                "failed_source_count": 0,
            })
        for report in read_reports(path):
            baseline = report.get("baseline", {})
            memory = report.get("memory", {})
            source = report.get("source", {})
            if not isinstance(baseline, dict) or not isinstance(memory, dict):
                raise ValueError(f"{path}: missing baseline/memory arms.")
            if baseline.get("source_fingerprint") != memory.get("source_fingerprint"):
                raise ValueError(f"{path}: source fingerprints differ between arms.")

            controls = report.get("controls", {})
            required_controls = (
                "same_source_fingerprint",
                "same_generator_model",
                "same_prompt_version",
                "same_generation_temperature",
                "memory_injection_verified",
                "strict_source_fidelity_enabled_in_both_arms",
            )
            missing_controls = [
                field for field in required_controls
                if controls.get(field) is not True
            ]
            if missing_controls:
                raise ValueError(
                    f"{path}: blind review accepts only verified strict-fidelity "
                    f"paired experiments; missing controls: {', '.join(missing_controls)}."
                )
            if baseline.get("strict_source_fidelity") is not True or memory.get("strict_source_fidelity") is not True:
                raise ValueError(
                    f"{path}: both baseline and memory arms must explicitly use strict source fidelity."
                )
            if baseline.get("approved_memory_examples_in_prompt") != 0:
                raise ValueError(
                    f"{path}: baseline arm must have zero approved-memory examples."
                )
            if memory.get("approved_memory_examples_in_prompt") != 1:
                raise ValueError(
                    f"{path}: memory arm must have exactly one approved-memory example."
                )

            baseline_model = str(baseline.get("generator_model", "")).strip()
            memory_model = str(memory.get("generator_model", "")).strip()
            baseline_prompt = str(baseline.get("prompt_version", "")).strip()
            memory_prompt = str(memory.get("prompt_version", "")).strip()
            if not baseline_model or baseline_model != memory_model:
                raise ValueError(f"{path}: generator model is missing or differs between arms.")
            if not baseline_prompt or baseline_prompt != memory_prompt:
                raise ValueError(f"{path}: prompt version is missing or differs between arms.")
            model_versions.add((baseline_model, baseline_prompt))

            source_text = str(source.get("text", ""))
            if not source_text.strip():
                excluded.append({"source_id": str(report.get("approval_id", "")), "reason": "source_text_missing"})
                continue
            evaluation_permission = validate_report_source_permission(report, source, source_text, blind_permissions)
            source_id = str(evaluation_permission["source_id"])
            reviewer_metadata = build_reviewer_provenance(evaluation_permission)
            if source_id in source_ids_seen:
                raise ValueError(f"{path}: duplicate source supplied more than once.")
            source_ids_seen.add(source_id)
            source_fingerprint = str(baseline.get("source_fingerprint", "")).strip()
            reference = " — ".join(
                str(source.get(key, "")).strip()
                for key in ("work", "reference")
                if str(source.get(key, "")).strip()
            )
            baseline_text = first_candidate(baseline)
            memory_text = first_candidate(memory)
            if baseline_text is None or memory_text is None:
                excluded.append({
                    "source_id": source_id,
                    "reason": "one_or_both_arms_abstained_or_returned_no_candidate",
                })
                continue

            pair = [
                {"source_id": source_id, "source_reference": reference,
                 "source_text": source_text, "candidate_text": baseline_text,
                 **reviewer_metadata,
                 "_arm": "baseline", "_model": baseline_model, "_prompt": baseline_prompt,
                 "_source_experiment_id": str(report.get("experiment_id", "")),
                 "_evaluation_permission_id": evaluation_permission["evaluation_permission_id"],
                 "_source_approval_id": evaluation_permission["source_approval_id"],
                 "_source_text_sha256": evaluation_permission["source_text_sha256"],
                 "_source_fingerprint": source_fingerprint},
                {"source_id": source_id, "source_reference": reference,
                 "source_text": source_text, "candidate_text": memory_text,
                 **reviewer_metadata,
                 "_arm": "memory", "_model": memory_model, "_prompt": memory_prompt,
                 "_source_experiment_id": str(report.get("experiment_id", "")),
                 "_evaluation_permission_id": evaluation_permission["evaluation_permission_id"],
                 "_source_approval_id": evaluation_permission["source_approval_id"],
                 "_source_text_sha256": evaluation_permission["source_text_sha256"],
                 "_source_fingerprint": source_fingerprint},
            ]
            rng.shuffle(pair)
            packet.extend(pair)

    if len(model_versions) > 1:
        raise ValueError(
            "All source comparisons in one blind study must use the same generator model "
            "and prompt version."
        )
    if not packet:
        raise ValueError("No complete paired sources were available for blind review.")

    rng.shuffle(packet)
    ids = [f"BLIND-{index:04d}" for index in range(1, len(packet) + 1)]
    output_packet: list[dict[str, Any]] = []
    output_key: list[dict[str, Any]] = []
    seen_arm_per_source: dict[str, set[str]] = {}
    pair_codes: dict[str, str] = {}
    pair_label_counts: dict[str, int] = {}
    for blind_id, row in zip(ids, packet):
        arm = row.pop("_arm")
        model = row.pop("_model")
        prompt = row.pop("_prompt")
        source_experiment_id = row.pop("_source_experiment_id")
        evaluation_permission_id = row.pop("_evaluation_permission_id")
        source_approval_id = row.pop("_source_approval_id")
        source_text_sha256 = row.pop("_source_text_sha256")
        source_fingerprint = row.pop("_source_fingerprint")
        source_id = row["source_id"]
        if source_id not in pair_codes:
            pair_codes[source_id] = f"PAIR-{len(pair_codes) + 1:03d}"
            pair_label_counts[source_id] = 0
        pair_label_counts[source_id] += 1
        if pair_label_counts[source_id] > 2:
            raise RuntimeError("Internal error: a source produced more than two blind rows.")
        pair_code = pair_codes[source_id]
        candidate_label = "A" if pair_label_counts[source_id] == 1 else "B"
        output_packet.append({
            "blind_id": blind_id,
            "pair_code": pair_code,
            "candidate_label": candidate_label,
            "source_reference": row["source_reference"],
            "source_text": row["source_text"],
            "candidate_text": row["candidate_text"],
            "source_edition": row["source_edition"],
            "source_license": row["source_license"],
            "source_url": row["source_url"],
            "attribution_url": row["attribution_url"],
            "license_version_note": row["license_version_note"],
            "license_reference_urls": row["license_reference_urls"],
            "license_evidence_urls": row["license_evidence_urls"],
        })
        output_key.append({
            "blind_id": blind_id,
            "pair_code": pair_code,
            "candidate_label": candidate_label,
            "source_id": source_id,
            "arm": arm,
            "generator_model": model,
            "prompt_version": prompt,
            "source_experiment_id": source_experiment_id,
            "blind_evaluation_permission_id": evaluation_permission_id,
            "source_approval_id": source_approval_id,
            "source_text_sha256": source_text_sha256,
            "source_fingerprint": source_fingerprint,
        })
        seen_arm_per_source.setdefault(source_id, set()).add(arm)

    if any(arms != {"baseline", "memory"} for arms in seen_arm_per_source.values()):
        raise RuntimeError("Internal error: a source did not produce exactly one row per arm.")

    key = {
        "study_id": study_id,
        "seed": int(seed),
        "source_count": len(seen_arm_per_source),
        "rating_count": len(output_packet),
        "blind_mapping": output_key,
        "excluded_sources": excluded,
        "input_coverage": input_coverage,
        "quality_claim_gate": {
            "minimum_paired_sources": 20,
            "paired_sources_in_packet": len(seen_arm_per_source),
            "enough_sources_for_positive_quality_claim": len(seen_arm_per_source) >= 20,
            "note": (
                "A partial packet can be used for diagnostic human review. "
                "Fewer than 20 complete paired sources cannot support the predefined positive quality claim."
            ),
        },
        "privacy_note": (
            "Keep this mapping private until blind ratings are complete. "
            "It reveals which candidate came from baseline or approved memory."
        ),
    }
    return output_packet, key


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, action="append", required=True,
                        help="Completed single-source or multi-source paired experiment report; repeat for additional reports.")
    parser.add_argument("--study-id", required=True)
    parser.add_argument("--packet", type=Path, required=True,
                        help="Reviewer-facing JSONL. Do not include the mapping key.")
    parser.add_argument("--key", type=Path, required=True,
                        help="Private mapping JSON. Do not share with the reviewer.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--blind-permissions", type=Path, default=Path("lab/sentence_learning/blind_evaluation_source_permissions.json"))
    parser.add_argument("--source-approvals", type=Path, default=Path("lab/sentence_learning/human_approvals.jsonl"))
    parser.add_argument("--source-registry", type=Path, default=Path("lab/sentence_learning/approved_runtime_source_memory_data.js"))
    args = parser.parse_args()
    try:
        permission_summary = validate_blind_evaluation_permissions(args.blind_permissions, args.source_approvals, args.source_registry)
        permission_doc = json.loads(args.blind_permissions.read_text(encoding="utf-8"))
        permission_by_approval = {row["source_approval_id"]: row for row in permission_doc["permissions"]}
        packet, key = build_blind_packet(args.input, args.study_id, args.seed, blind_permissions=permission_by_approval)
        write_jsonl(args.packet, packet)
        args.key.parent.mkdir(parents=True, exist_ok=True)
        args.key.write_text(json.dumps(key, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({
            "status": "blind_packet_created",
            "study_id": args.study_id,
            "source_count": key["source_count"],
            "rating_count": key["rating_count"],
            "excluded_sources": key["excluded_sources"],
            "packet": str(args.packet),
            "private_key": str(args.key),
            "blind_evaluation_permissions_validated": permission_summary["approved_blind_evaluation_sources"],
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "failed", "error": f"{type(exc).__name__}: {exc}"},
                         ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
