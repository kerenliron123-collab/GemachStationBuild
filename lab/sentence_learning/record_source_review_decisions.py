#!/usr/bin/env python3
"""Validate source-preservation decisions without changing the source queue.

A new exact-copy memory record requires five source checks and explicit user
consent or a named human approval. Assistant audits must retain their evidence
provenance and must not be mislabeled as human checks. The canonical queue and
existing approvals file remain read-only; output is always a separate candidate.
"""
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any

ALLOWED_DECISIONS = {None, "approved", "rejected", "needs_clarification"}
REQUIRED_CHECKS = (
    "reference_checked",
    "edition_checked",
    "source_text_checked",
    "license_checked",
    "attribution_checked",
)


def read_jsonl(path: Path, *, allow_missing: bool = False) -> list[dict[str, Any]]:
    if allow_missing and not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}, line {line_no}: invalid JSON: {exc}") from exc
        if not isinstance(item, dict):
            raise ValueError(f"{path}, line {line_no}: each row must be an object.")
        rows.append(item)
    return rows


def _index_unique(rows: list[dict[str, Any]], field: str, label: str) -> dict[str, dict[str, Any]]:
    indexed: dict[str, dict[str, Any]] = {}
    for row in rows:
        key = str(row.get(field, "")).strip()
        if not key or key in indexed:
            raise ValueError(f"{label} contains an empty or duplicate {field}: {key!r}")
        indexed[key] = row
    return indexed


def _required_text(row: dict[str, Any], field: str, label: str) -> str:
    value = row.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} requires a non-empty {field}.")
    return value.strip()


def _validate_verification_provenance(
    provenance: dict[str, Any],
    checks: dict[str, Any],
    consent: dict[str, Any] | None,
    approved_by: str,
    review_id: str,
) -> bool:
    """Validate a traceable assistant audit backed by explicit user exact-copy consent.

    Returns True for an assistant audit. Legacy human-reviewed rows continue to
    use the original five-check path.
    """
    if provenance.get("reviewer_type") != "assistant_independent_source_audit":
        return False
    reviewer_id = _required_text(provenance, "reviewer_id", review_id)
    if reviewer_id != "GPT-6":
        raise ValueError(f"Unsupported source-audit reviewer for {review_id}: {reviewer_id}")
    checked_at = _required_text(provenance, "checked_at", review_id)
    try:
        date.fromisoformat(checked_at)
    except ValueError as exc:
        raise ValueError(f"verification_provenance.checked_at for {review_id} must be YYYY-MM-DD.") from exc
    evidence = provenance.get("evidence_by_check")
    if not isinstance(evidence, dict):
        raise ValueError(f"Assistant source audit for {review_id} requires evidence_by_check.")
    missing = [
        name for name in REQUIRED_CHECKS
        if not isinstance(evidence.get(name), list)
        or not evidence.get(name)
        or any(not isinstance(url, str) or not url.startswith(("https://", "http://")) for url in evidence[name])
    ]
    if missing:
        raise ValueError(
            f"Assistant source audit for {review_id} has missing evidence URLs: "
            + ", ".join(missing)
        )
    limitations = _required_text(provenance, "limitations", review_id)
    canonical_attribution = _required_text(provenance, "canonical_attribution_url", review_id)
    if not canonical_attribution.startswith("https://"):
        raise ValueError(f"Canonical attribution URL for {review_id} must use HTTPS.")
    if not isinstance(consent, dict) or consent.get("received") is not True:
        raise ValueError(f"Assistant source audit for {review_id} requires explicit user consent.")
    if consent.get("scope") != "exact_source_preservation_only":
        raise ValueError(f"Assistant source audit for {review_id} has incorrect consent scope.")
    if approved_by != "user_explicit_chat_approval":
        raise ValueError(
            f"Assistant source audit for {review_id} must use the recorded explicit user approval."
        )
    if provenance.get("source_text_sha256") != consent.get("source_text_sha256"):
        raise ValueError(f"Assistant audit and user consent hashes differ for {review_id}.")
    if not limitations.strip():
        raise ValueError(f"Assistant source audit for {review_id} must state its limitations.")
    return True


def _validate_existing_approvals(rows: list[dict[str, Any]]) -> None:
    indexed = _index_unique(rows, "approval_id", "Existing approvals")
    seen_sources: set[str] = set()
    for approval_id, row in indexed.items():
        if row.get("status") != "approved":
            raise ValueError(f"Existing approval {approval_id} is not explicitly approved.")
        source_id = str(row.get("source_id", "")).strip()
        if source_id and source_id in seen_sources:
            raise ValueError(f"Existing approvals contain duplicate source_id: {source_id}")
        if source_id:
            seen_sources.add(source_id)


def build_approval_candidate(
    queue_rows: list[dict[str, Any]],
    decision_rows: list[dict[str, Any]],
    existing_approvals: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    queue_by_id = _index_unique(queue_rows, "review_id", "Canonical review queue")
    decisions_by_id = _index_unique(decision_rows, "review_id", "Decision file")
    if set(queue_by_id) != set(decisions_by_id):
        missing = sorted(set(queue_by_id) - set(decisions_by_id))
        extra = sorted(set(decisions_by_id) - set(queue_by_id))
        raise ValueError(
            f"Decision IDs must exactly match the queue; missing={missing}, extra={extra}"
        )

    _validate_existing_approvals(existing_approvals)
    existing_ids = {str(row["approval_id"]) for row in existing_approvals}
    existing_sources = {
        str(row.get("source_id", "")).strip()
        for row in existing_approvals if str(row.get("source_id", "")).strip()
    }
    existing_by_id = {
        str(row["approval_id"]): row for row in existing_approvals
    }

    approved_new: list[dict[str, Any]] = []
    counts = {"approved": 0, "rejected": 0, "needs_clarification": 0, "pending": 0, "consented_pending": 0}

    for review_id, source in queue_by_id.items():
        decision = decisions_by_id[review_id]
        if source.get("status") != "pending_human_review" or source.get("human_decision") is not None:
            raise ValueError(f"Canonical queue row {review_id} is not pending and untouched.")
        if decision.get("source_text_sha256") != source.get("source_text_sha256"):
            raise ValueError(f"Source hash mismatch for {review_id}.")
        if "source_text" in decision and decision.get("source_text") != source.get("source_text"):
            raise ValueError(f"Source text was edited in the decision file for {review_id}.")
        selected = decision.get("decision")
        if selected == "approved" and source.get("license_conflict_detected") is True:
            raise ValueError(
                f"Cannot approve {review_id}; license metadata conflict is unresolved."
            )
        if selected not in ALLOWED_DECISIONS:
            raise ValueError(
                f"Unsupported decision for {review_id}: {selected!r}; "
                "use approved, rejected, needs_clarification, or null."
            )
        expected_approval_id = "human-source-preservation-" + review_id
        if expected_approval_id in existing_by_id and selected != "approved":
            raise ValueError(
                f"Decision for {review_id} attempts to change an already-published approval."
            )

        consent = decision.get("user_consent")
        if consent is not None:
            if not isinstance(consent, dict):
                raise ValueError(f"User consent for {review_id} must be an object.")
            if consent.get("received") is not True:
                raise ValueError(f"User consent for {review_id} must be explicitly received.")
            if consent.get("scope") != "exact_source_preservation_only":
                raise ValueError(f"User consent for {review_id} has an unsupported scope.")
            if consent.get("source_text_sha256") != source.get("source_text_sha256"):
                raise ValueError(f"User consent source hash mismatch for {review_id}.")
            received_at = _required_text(consent, "received_at", review_id)
            try:
                date.fromisoformat(received_at)
            except ValueError as exc:
                raise ValueError(f"user_consent.received_at for {review_id} must be YYYY-MM-DD.") from exc
            _required_text(consent, "evidence", review_id)
            if selected is None:
                counts["consented_pending"] += 1

        if selected is None:
            counts["pending"] += 1
            continue
        if selected != "approved":
            counts[str(selected)] += 1
            continue

        checks = decision.get("checks")
        if not isinstance(checks, dict):
            raise ValueError(f"Approved decision {review_id} has no checks object.")
        failed = [name for name in REQUIRED_CHECKS if checks.get(name) is not True]
        if failed:
            raise ValueError(
                f"Cannot approve {review_id}; required source checks are not true: "
                + ", ".join(failed)
            )

        approved_by = _required_text(decision, "approved_by", review_id)
        confirmed_reference = _required_text(decision, "confirmed_reference", review_id)
        confirmed_version = _required_text(decision, "confirmed_version_title", review_id)
        provenance = decision.get("verification_provenance")
        assistant_audit = False
        if provenance is not None:
            if not isinstance(provenance, dict):
                raise ValueError(f"Verification provenance for {review_id} must be an object.")
            assistant_audit = _validate_verification_provenance(
                provenance, checks, consent, approved_by, review_id
            )
        if assistant_audit:
            if source.get("reference_verified_in_source_api") is not True:
                raise ValueError(
                    f"Assistant audit for {review_id} requires a verified source reference, edition, license, and text."
                )
            if source.get("reference_attribution_matches") is not True:
                raise ValueError(
                    f"Assistant audit for {review_id} requires a verified attribution URL."
                )
            canonical_source = _required_text(source, "canonical_attribution_url", review_id)
            if provenance.get("canonical_attribution_url") != canonical_source:
                raise ValueError(
                    f"Assistant audit canonical attribution differs from the validated queue for {review_id}."
                )
            if confirmed_reference != source.get("normalized_reference"):
                raise ValueError(
                    f"Assistant audit reference differs from the normalized API reference for {review_id}."
                )
            if confirmed_version != source.get("verified_version_title"):
                raise ValueError(
                    f"Assistant audit edition differs from the exact API edition for {review_id}."
                )
        else:
            # Legacy human approval remains valid only with a named reviewer.
            if approved_by == "user_explicit_chat_approval" and consent is None:
                raise ValueError(
                    f"User approval for {review_id} has no matching user_consent record."
                )

        if source.get("approval_type") != "exact_source_preservation":
            raise ValueError(f"Unsupported approval type for {review_id}.")
        if source.get("scope") != "exact_source_preservation_only":
            raise ValueError(f"Unsupported approval scope for {review_id}.")
        if source.get("model_rewrite_approval") is not False:
            raise ValueError(f"Model rewrite approval must remain false for {review_id}.")
        source_text = _required_text(source, "source_text", review_id)
        if source.get("proposed_text") != source_text:
            raise ValueError(f"Queue proposed_text differs from canonical source_text for {review_id}.")

        approved_at = _required_text(decision, "approved_at", review_id)
        decision_note = _required_text(decision, "decision_note", review_id)
        try:
            date.fromisoformat(approved_at)
        except ValueError as exc:
            raise ValueError(f"approved_at for {review_id} must be YYYY-MM-DD.") from exc

        source_id = _required_text(source, "source_id", review_id)
        approval_id = expected_approval_id
        if approval_id in existing_by_id:
            previous = existing_by_id[approval_id]
            matches = (
                previous.get("review_id") == review_id
                and previous.get("source_id") == source_id
                and previous.get("source_text_sha256") == source.get("source_text_sha256")
                and previous.get("source_text") == source_text
                and previous.get("approved_text") == source_text
                and previous.get("reference") == confirmed_reference
                and previous.get("version_title") == confirmed_version
                and previous.get("approval_scope") == "exact_source_preservation_only"
                and previous.get("model_rewrite_approval") is False
            )
            if not matches:
                raise ValueError(
                    f"Existing approval {approval_id} does not exactly match the canonical source and decision."
                )
            counts["approved"] += 1
            continue
        if approval_id in existing_ids:
            raise ValueError(f"Approval ID already exists under a different review: {approval_id}")
        if source_id in existing_sources:
            raise ValueError(f"Source already exists in approved memory: {source_id}")

        # The approved text is copied from the immutable canonical queue, never from
        # a user-editable decision field. This approval is exact-source preservation only.
        approval_record = {
            "approval_id": approval_id,
            "status": "approved",
            "approval_type": "exact_source_preservation",
            "source_id": source_id,
            "review_id": review_id,
            "domain": source["domain"],
            "work": source["work"],
            "reference": confirmed_reference,
            "reference_candidate": source.get("reference_candidate"),
            "reference_verified_in_source_api": source.get("reference_verified_in_source_api") is True,
            "version_title": confirmed_version,
            "license": source.get("license"),
            "attribution_url": (
                provenance.get("canonical_attribution_url")
                if assistant_audit else source.get("attribution_url")
            ),
            "source_url": source.get("source_url"),
            "source_text_sha256": source.get("source_text_sha256"),
            "source_text": source_text,
            "approved_text": source_text,
            "required_terms": [],
            "approved_by": approved_by,
            "approved_at": approved_at,
            "decision_note": decision_note,
            "source_checks": {name: True for name in REQUIRED_CHECKS},
            "approval_scope": "exact_source_preservation_only",
            "model_rewrite_approval": False,
        }
        if assistant_audit:
            approval_record["source_verification_provenance"] = provenance
            approval_record["user_consent"] = consent
            approval_record["declared_attribution_url"] = source.get("attribution_url")
        else:
            approval_record["human_checks"] = {name: True for name in REQUIRED_CHECKS}
        approved_new.append(approval_record)
        existing_ids.add(approval_id)
        existing_sources.add(source_id)
        existing_by_id[approval_id] = approval_record
        counts["approved"] += 1

    combined = [dict(row) for row in existing_approvals] + approved_new
    summary = {
        "status": "human_source_decisions_validated",
        "queue_record_count": len(queue_rows),
        "decision_record_count": len(decision_rows),
        "decision_counts": counts,
        "explicit_exact_copy_consents_waiting_for_checks": counts["consented_pending"],
        "new_approved_memory_records_created": len(approved_new),
        "existing_approved_records_preserved": len(existing_approvals),
        "combined_approval_record_count": len(combined),
        "canonical_queue_modified": False,
        "existing_approvals_file_modified": False,
        "source_texts_modified": False,
        "generated_text_approved": False,
        "model_weights_changed": False,
        "note": (
            "Only explicit user consent or a named human approval, together with all five "
            "source checks, becomes an exact-copy memory record. Assistant-audited records "
            "retain provenance and are not mislabeled as human-checked. Rejected, unresolved, "
            "and pending decisions are not exported."
        ),
    }
    return combined, summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--decisions", type=Path, required=True)
    parser.add_argument(
        "--existing-approvals", type=Path,
        default=Path("lab/sentence_learning/human_approvals.jsonl"),
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    try:
        if args.output.resolve() == args.existing_approvals.resolve():
            raise ValueError("Output must be separate; the canonical approvals file is read-only.")
        if args.output.exists() and not args.overwrite:
            raise FileExistsError(
                f"{args.output} already exists; pass --overwrite to replace the candidate output."
            )
        queue_rows = read_jsonl(args.queue)
        decision_rows = read_jsonl(args.decisions)
        existing = read_jsonl(args.existing_approvals, allow_missing=True)
        combined, summary = build_approval_candidate(queue_rows, decision_rows, existing)

        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in combined),
            encoding="utf-8",
        )
        if args.summary:
            args.summary.parent.mkdir(parents=True, exist_ok=True)
            args.summary.write_text(
                json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
            )
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        failure = {
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "new_approved_memory_records_created": 0,
            "canonical_queue_modified": False,
            "existing_approvals_file_modified": False,
        }
        print(json.dumps(failure, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
