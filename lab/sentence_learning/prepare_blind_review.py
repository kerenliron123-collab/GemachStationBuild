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
import re
from pathlib import Path
from typing import Any

from validate_blind_evaluation_permissions import validate_blind_evaluation_source_permissions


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


DEFAULT_BLIND_PERMISSIONS = Path("lab/sentence_learning/blind_evaluation_source_permissions.json")
WIKISOURCE_LICENSE_POLICY_URL = "https://en.wikisource.org/wiki/Wikisource:Licensing"
CREATIVE_COMMONS_OVERVIEW_URL = "https://creativecommons.org/cc-licenses/"
SEFARIA_LICENSE_GUIDANCE_URL = (
    "https://help.sefaria.org/hc/en-us/articles/18490043237148-"
    "How-to-Find-and-Understand-Licensing-or-Copyright-Information"
)


def _https_url(value: Any, label: str) -> str:
    text = str(value or "").strip()
    if not text.startswith("https://"):
        raise ValueError(f"{label} must be an HTTPS URL.")
    return text


def load_blind_source_permissions(path: Path = DEFAULT_BLIND_PERMISSIONS) -> dict[str, dict[str, Any]]:
    """Validate the complete permission chain, then load reviewer-safe source metadata."""
    validation = validate_blind_evaluation_source_permissions(permissions_path=path)
    if validation.get("status") != "validated":
        raise ValueError("Blind-evaluation source-permission chain did not validate.")
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Could not read blind-evaluation permissions: {exc}") from exc
    if document.get("schema_version") != 1 or document.get("approval_scope") != "private_blind_evaluation_only":
        raise ValueError("Blind-evaluation permission registry has an unsupported schema or scope.")
    rows = document.get("permissions")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Blind-evaluation permission registry is empty.")
    by_approval: dict[str, dict[str, Any]] = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Every blind-evaluation permission must be an object.")
        approval_id = str(row.get("source_approval_id", "")).strip()
        if not approval_id or approval_id in by_approval:
            raise ValueError("Missing or duplicate source_approval_id in blind-evaluation permissions.")
        required = (
            "source_id", "source_text_sha256", "work", "reference", "version_title",
            "license", "source_url", "attribution_url", "rights_evidence_urls",
            "rights_status", "source_checks", "private_blind_holdout_eligible",
            "public_test_overlap", "permission_status", "usage_scope", "blind_evaluation_allowed",
            "sft_eligible", "lora_eligible", "model_rewrite_allowed",
            "model_weights_update_allowed",
        )
        missing = [field for field in required if field not in row or row[field] in (None, "")]
        if missing:
            raise ValueError(f"{approval_id} is missing permission metadata: {', '.join(missing)}.")
        if row["permission_status"] != "approved" or row["usage_scope"] != "private_blind_evaluation_only":
            raise ValueError(f"{approval_id} is not approved for private blind evaluation.")
        if (
            row["blind_evaluation_allowed"] is not True
            or row["private_blind_holdout_eligible"] is not True
            or row["public_test_overlap"] is not False
            or row["rights_status"] != "verified"
            or not isinstance(row["source_checks"], dict)
            or any(row["source_checks"].get(name) is not True for name in (
                "reference_checked", "edition_checked", "source_text_checked",
                "license_checked", "attribution_checked",
            ))
            or any(
                row[field] is not False for field in (
                "sft_eligible", "lora_eligible", "model_rewrite_allowed",
                "model_weights_update_allowed",
                )
            )
        ):
            raise ValueError(f"{approval_id} has invalid blind-evaluation or locked training flags.")
        if not re.fullmatch(r"[a-f0-9]{64}", str(row["source_text_sha256"])):
            raise ValueError(f"{approval_id} has an invalid source text SHA-256.")
        source_url = _https_url(row["source_url"], "source_url")
        attribution_url = _https_url(row["attribution_url"], "attribution_url")
        evidence = row["rights_evidence_urls"]
        if not isinstance(evidence, list) or not evidence:
            raise ValueError(f"{approval_id} has no rights evidence URLs.")
        evidence_urls = [_https_url(url, "rights_evidence_url") for url in evidence]
        if source_url not in evidence_urls or attribution_url not in evidence_urls:
            raise ValueError(f"{approval_id} must retain both source and attribution evidence URLs.")

        license_key = str(row["license"]).strip().casefold()
        if license_key == "cc-by-sa 4.0":
            license_note = (
                "הרישיון המדויק הוא CC BY-SA 4.0; מספר הגרסה מופיע בדף המקור עצמו. "
                "יש לשמור על ייחוס המקור ולפעול לפי תנאי הרישיון המקושרים."
            )
            license_links = [
                {"label": "תנאי CC BY-SA 4.0", "url": "https://creativecommons.org/licenses/by-sa/4.0/"},
                {"label": "מדיניות הרישוי של Wikisource", "url": WIKISOURCE_LICENSE_POLICY_URL},
            ]
        elif license_key == "cc-by-sa":
            license_note = (
                "הסיווג במרשם הוא CC-BY-SA, אך מספר גרסת הרישיון לא צוין ברשומת המקור. "
                "הקישור ל-Creative Commons הוא הסבר כללי בלבד ואינו קובע גרסת רישיון; "
                "יש להסתמך על רשומת המקור המדויקת ועל ראיות הזכויות המצורפות."
            )
            license_links = [
                {"label": "מדיניות הרישוי של Wikisource", "url": WIKISOURCE_LICENSE_POLICY_URL},
                {"label": "הסבר כללי על רישיונות Creative Commons (ללא קביעת גרסה)", "url": CREATIVE_COMMONS_OVERVIEW_URL},
            ]
        elif license_key == "cc-by":
            license_note = (
                "הסיווג במרשם הוא CC-BY; מספר גרסת הרישיון לא צוין ברשומת המקור. "
                "הקישור מוביל להנחיות Sefaria לבדיקת רישיון נפרד לכל מהדורה."
            )
            license_links = [
                {"label": "הנחיות Sefaria לרישוי לפי מהדורה", "url": SEFARIA_LICENSE_GUIDANCE_URL},
                {"label": "הסבר כללי על רישיונות Creative Commons (ללא קביעת גרסה)", "url": CREATIVE_COMMONS_OVERVIEW_URL},
                {"label": "קובץ המקור המדויק ורשומת הגרסה", "url": source_url},
            ]
        elif license_key == "public domain":
            license_note = (
                "המקור מסומן Public Domain ברשומה המדויקת; קישור הייחוס מוביל לרשומת הקטלוג "
                "שבה מוצגים תנאי השימוש."
            )
            license_links = [
                {"label": "רשומת הקטלוג ותנאי השימוש", "url": attribution_url},
            ]
        else:
            raise ValueError(f"{approval_id} has an unsupported license label: {row['license']}.")

        by_approval[approval_id] = {
            "source_edition": str(row["version_title"]),
            "source_license": str(row["license"]),
            "source_url": source_url,
            "attribution_url": attribution_url,
            "license_version_note": license_note,
            "license_reference_urls": license_links,
            "license_evidence_urls": evidence_urls,
            # This is reviewer-facing provenance only; internal IDs and arm mapping stay private.
            "_source_id": str(row["source_id"]),
            "_source_text_sha256": str(row["source_text_sha256"]),
            "_work": str(row["work"]),
            "_reference": str(row["reference"]),
        }
    return by_approval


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


def build_blind_packet(
    input_paths: list[Path],
    study_id: str,
    seed: int = 42,
    source_permissions: dict[str, dict[str, Any]] | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if not study_id.strip():
        raise ValueError("A non-empty study_id is required.")
    if not input_paths:
        raise ValueError("At least one experiment report is required.")
    if not isinstance(source_permissions, dict) or not source_permissions:
        raise ValueError("A validated source-permission map is required to build the reviewer packet.")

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

            source_id = str(baseline.get("source_fingerprint", "")).strip()
            if not source_id:
                source_text = str(source.get("text", ""))
                source_id = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
            if source_id in source_ids_seen:
                raise ValueError(f"{path}: duplicate source supplied more than once.")
            source_ids_seen.add(source_id)

            source_text_raw = str(source.get("text", ""))
            source_text = source_text_raw.strip()
            if not source_text:
                excluded.append({"source_id": source_id, "reason": "source_text_missing"})
                continue
            reference = " — ".join(
                str(source.get(key, "")).strip()
                for key in ("work", "reference")
                if str(source.get(key, "")).strip()
            )
            approval_id = str(report.get("approval_id", "")).strip()
            permission = source_permissions.get(approval_id)
            if permission is None:
                raise ValueError(
                    f"{path}: no separate private blind-evaluation permission matches "
                    f"approval_id {approval_id or '<missing>'}."
                )
            exact_digest = hashlib.sha256(source_text_raw.encode("utf-8")).hexdigest()
            if exact_digest != permission["_source_text_sha256"]:
                raise ValueError(f"{path}: source text SHA-256 does not match the blind permission.")
            if (
                str(source.get("work", "")).strip() != permission["_work"]
                or str(source.get("reference", "")).strip() != permission["_reference"]
            ):
                raise ValueError(f"{path}: source work/reference does not match the blind permission.")
            reviewer_metadata = {
                key: permission[key]
                for key in (
                    "source_edition", "source_license", "source_url", "attribution_url",
                    "license_version_note", "license_reference_urls", "license_evidence_urls",
                )
            }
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
                 "_source_experiment_id": str(report.get("experiment_id", ""))},
                {"source_id": source_id, "source_reference": reference,
                 "source_text": source_text, "candidate_text": memory_text,
                 **reviewer_metadata,
                 "_arm": "memory", "_model": memory_model, "_prompt": memory_prompt,
                 "_source_experiment_id": str(report.get("experiment_id", ""))},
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
    parser.add_argument(
        "--source-permissions", type=Path, default=DEFAULT_BLIND_PERMISSIONS,
        help="Separate, source-specific private blind-evaluation permission registry.",
    )
    args = parser.parse_args()
    try:
        source_permissions = load_blind_source_permissions(args.source_permissions)
        packet, key = build_blind_packet(
            args.input, args.study_id, args.seed, source_permissions=source_permissions
        )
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
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "failed", "error": f"{type(exc).__name__}: {exc}"},
                         ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
