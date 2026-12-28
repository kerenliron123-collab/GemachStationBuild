#!/usr/bin/env python3
"""Validate Tanach.us publisher training permission without authorizing a project run."""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any

EXPECTED_SOURCE_SHA256 = "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3"
EXPECTED_INDEX_SHA256 = "572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e"
EXPECTED_ATTRIBUTION = (
    "Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), Tanach.us Inc., "
    "West Redding, CT, USA, Oct 2026."
)
EXPECTED_QUESTIONS = {
    "Use of biblical Hebrew text as machine-learning training data, including SFT and LoRA",
    "Updating model weights based on such training",
    "Commercial use and distribution of a model trained on the text, including distribution of model weights",
    "The same Tanach.us source attribution for those uses",
}
FALSE_EXECUTION_FLAGS = (
    "dataset_created", "training_started", "blind_quality_gate_passed",
    "model_weights_changed", "project_training_run_authorized",
)


def _require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def validate_authorization(document: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    _require(document.get("schema_version") == "tanach-us-rights-confirmation-v1",
             "unsupported_authorization_schema", errors)
    _require(document.get("source_provider") == "Tanach.us Inc.",
             "unexpected_source_provider", errors)

    evidence = document.get("authorization_evidence") or {}
    _require(evidence.get("type") == "email_written_confirmation",
             "written_publisher_confirmation_missing", errors)
    _require(evidence.get("sender") == "mail@cvkimball.com",
             "publisher_sender_does_not_match_record", errors)
    _require(evidence.get("subject") == "Re: Clarification of Tanach.us Hebrew text reuse for model training",
             "publisher_email_subject_mismatch", errors)
    try:
        parsed = datetime.fromisoformat(str(evidence.get("received_at_utc")).replace("Z", "+00:00"))
        _require(parsed.tzinfo is not None, "publisher_email_timestamp_must_be_utc", errors)
    except ValueError:
        errors.append("publisher_email_timestamp_invalid")
    reply = evidence.get("exact_reply")
    _require(isinstance(reply, str) and "No problem with points 1 through 4." in reply
             and "source attribution is the same for all" in reply,
             "email_reply_does_not_confirm_all_four_requested_uses", errors)
    questions = evidence.get("questions_confirmed")
    _require(isinstance(questions, list) and set(questions) == EXPECTED_QUESTIONS,
             "confirmed_permission_scope_does_not_match_the_four_requested_uses", errors)
    not_confirmed = str(evidence.get("not_confirmed") or "").casefold()
    _require("sefaria" in not_confirmed and ("version" in not_confirmed or "build" in not_confirmed),
             "historical_sefaria_version_limitation_not_recorded", errors)

    license_info = document.get("official_license") or {}
    _require(license_info.get("url") == "https://www.tanach.us/License.html",
             "official_license_url_mismatch", errors)
    license_statement = str(license_info.get("statement") or "").casefold()
    _require("biblical hebrew text" in license_statement and "without restriction" in license_statement,
             "official_license_statement_missing", errors)
    _require(license_info.get("attribution_requested") is True,
             "source_attribution_requirement_missing", errors)
    _require(license_info.get("attribution_text") == EXPECTED_ATTRIBUTION,
             "source_attribution_text_mismatch", errors)
    exclusions_text = " ".join(str(item).casefold() for item in (license_info.get("exclusions") or []))
    _require("fonts" in exclusions_text and "look-and-feel" in exclusions_text,
             "third_party_font_and_site_design_exclusions_not_preserved", errors)

    snapshot = document.get("authorized_source_snapshot") or {}
    _require(snapshot.get("url") == "https://www.tanach.us/Books/Tanach.xml.zip",
             "authorized_source_is_not_the_official_direct_snapshot", errors)
    _require(snapshot.get("text_version") == "UXLC 2.6" and snapshot.get("build") == "27.7",
             "authorized_uxlc_version_or_build_mismatch", errors)
    _require(snapshot.get("archive_bytes") == 2395050, "authorized_snapshot_size_mismatch", errors)
    _require(snapshot.get("archive_sha256") == EXPECTED_SOURCE_SHA256,
             "authorized_snapshot_sha256_mismatch", errors)
    _require(snapshot.get("only_direct_official_snapshot_is_in_scope") is True,
             "direct_official_snapshot_scope_not_enforced", errors)
    _require(snapshot.get("historical_sefaria_snapshot_match_verified") is False,
             "unverified_historical_sefaria_text_was_included", errors)

    scopes = document.get("authorized_scopes") or {}
    for flag in ("sft", "lora", "model_weight_updates", "commercial_model_use",
                 "model_weight_distribution", "attribution_required"):
        _require(scopes.get(flag) is True, f"publisher_permission_{flag}_not_confirmed", errors)

    limits = document.get("scope_limits") or {}
    _require(limits.get("only_biblical_hebrew_text") is True,
             "authorization_scope_not_limited_to_biblical_hebrew_text", errors)
    _require(limits.get("website_design_and_site_files_included") is False,
             "site_design_or_site_files_must_remain_excluded", errors)
    _require(limits.get("third_party_fonts_included") is False,
             "third_party_fonts_must_remain_excluded", errors)
    _require(limits.get("dh_marked_files_automatically_included") is False,
             "dh_marked_files_must_not_be_auto_included", errors)
    _require(limits.get("unmarked_book_files_candidate_scope") ==
             "39 canonical unmarked book XML files from the verified snapshot",
             "candidate_book_scope_mismatch", errors)

    execution = document.get("project_quality_and_execution") or {}
    _require(execution.get("rights_holder_scope_confirmed") is True,
             "publisher_scope_confirmation_not_recorded", errors)
    _require(execution.get("exact_snapshot_integrity_verified") is True,
             "exact_snapshot_integrity_not_verified", errors)
    for flag in FALSE_EXECUTION_FLAGS:
        _require(execution.get(flag) is False, f"project_execution_flag_must_remain_false:{flag}", errors)

    status = document.get("project_training_rights_status") or {}
    _require(status.get("rights_holder_permission_for_sft_lora_and_weight_distribution") ==
             "written_confirmation_received_for_questions_1_through_4",
             "training_rights_status_does_not_record_written_confirmation", errors)
    _require(status.get("source_archive_sha256") == EXPECTED_SOURCE_SHA256,
             "training_rights_status_snapshot_hash_mismatch", errors)
    _require(status.get("exact_verse_index_records") == 23213 and
             status.get("exact_verse_index_chapters") == 929 and
             status.get("exact_verse_index_books") == 39,
             "exact_verse_index_counts_mismatch", errors)
    _require(status.get("exact_verse_index_sha256") == EXPECTED_INDEX_SHA256,
             "exact_verse_index_sha256_mismatch", errors)
    _require(status.get("historical_sefaria_snapshot_match_verified") is False,
             "training_rights_status_overstates_historical_sefaria_match", errors)
    for flag in FALSE_EXECUTION_FLAGS:
        _require(status.get(flag) is False, f"duplicated_project_execution_flag_must_remain_false:{flag}", errors)

    if errors:
        raise ValueError("Tanach.us permission preflight failed: " + "; ".join(errors))

    return {
        "schema_version": "tanach-us-training-permission-preflight-v1",
        "status": "publisher_training_permission_verified_project_execution_still_blocked",
        "publisher_training_permission_verified": True,
        "exact_authorized_snapshot_verified": True,
        "authorized_snapshot": {
            "version": "UXLC 2.6", "build": "27.7",
            "sha256": EXPECTED_SOURCE_SHA256, "candidate_canonical_books": 39,
        },
        "publisher_confirmed_uses": [
            "SFT training data", "LoRA training data", "model-weight updates",
            "commercial use and distribution of the trained model",
            "distribution of model weights",
        ],
        "attribution_required": True,
        "excluded_material": [
            "historical Sefaria text versions not matched to this UXLC snapshot",
            "website design and other site files", "third-party fonts",
            "DH-marked files not included in the verified 39-book scope",
        ],
        "project_training_run_authorized": False,
        "blind_quality_gate_passed": False,
        "dataset_created": False,
        "training_started": False,
        "model_weights_changed": False,
        "next_blockers": [
            "separate explicit project authorization to start a training run",
            "the existing blind quality gate",
            "separate training-rights approval for any additional source",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorization", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    document = json.loads(args.authorization.read_text(encoding="utf-8"))
    report = validate_authorization(document)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                           encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
