"""Read-only CLI to inspect DictaLM source gates without loading a model."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from dictalm_research_gate_loader import load_dictalm_research_permission_gate


def build_read_only_preflight_report(repository_root: str | Path) -> dict[str, Any]:
    gate = load_dictalm_research_permission_gate(repository_root)
    rows = gate.permission_document["permissions"]
    results = []
    for row in rows:
        source_id = row["source_id"]
        source_sha = row["source_text_sha256"]
        state = gate.gate_state_provider(source_id, source_sha)
        authorization_allowed = gate.authorize(source_id, source_sha)
        results.append({
            "source_id": source_id,
            "source_text_sha256_prefix": source_sha[:12],
            "user_approval_status": row.get("user_approval_status"),
            "inference_execution_allowed_in_registry": row.get("inference_execution_allowed") is True,
            "authorization_allowed_by_gate": authorization_allowed,
            "gate_state": {
                name: state[name]
                for name in (
                    "source_authority_approved",
                    "private_blind_scope_active",
                    "final_split_locked",
                    "runtime_preflight_passed",
                    "sampling_policy_pinned",
                )
            },
        })

    allowed = sum(1 for item in results if item["authorization_allowed_by_gate"] is True)
    return {
        "schema_version": 1,
        "mode": "read_only_permission_preflight",
        "status": "READY_FOR_REVIEW" if allowed == len(results) and results else "BLOCKED",
        "repository_root": str(Path(repository_root).resolve()),
        "study_id": gate.permission_document.get("study_id"),
        "source_count": len(results),
        "authorized_source_count": allowed,
        "denied_source_count": len(results) - allowed,
        "active_inference_execution_count_in_registry": gate.permission_document.get("execution_allowed_count"),
        "final_split_manifest_loaded": gate.gate_state_provider.final_split_manifest is not None,
        "model_loaded": False,
        "inference_invoked": False,
        "blind_key_opened": False,
        "weights_changed": False,
        "sources": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only DictaLM permission preflight; does not load or call a model."
    )
    parser.add_argument(
        "--repository-root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="Repository root containing lab/sentence_learning research registry JSON files.",
    )
    args = parser.parse_args(argv)
    try:
        report = build_read_only_preflight_report(args.repository_root)
    except Exception as exc:
        report = {
            "schema_version": 1,
            "mode": "read_only_permission_preflight",
            "status": "BLOCKED_REGISTRY_LOAD_ERROR",
            "error": f"{type(exc).__name__}: {exc}",
            "model_loaded": False,
            "inference_invoked": False,
            "blind_key_opened": False,
            "weights_changed": False,
        }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report.get("status") in ("BLOCKED", "READY_FOR_REVIEW", "BLOCKED_REGISTRY_LOAD_ERROR") else 1


if __name__ == "__main__":
    raise SystemExit(main())
