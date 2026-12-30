#!/usr/bin/env python3
"""Diagnose unresolved Sefaria source candidates against available Hebrew editions.

This is a diagnostic only. It does not rewrite source rows, select a new canonical
edition, approve content, or add any record to approved memory.
"""
from __future__ import annotations

import argparse
import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable

BASE_URL = "https://www.sefaria.org"
MAX_EDITION_PROBES = 15
RELEVANT_TERMS = (
    "lemberg", "1893", "1898", "maginei", "shulhan arukh",
    "shulchan arukh", "hoshen", "choshen", "orach chayim",
)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        item = json.loads(line)
        if not isinstance(item, dict):
            raise ValueError(f"Line {number} must be a JSON object.")
        rows.append(item)
    if not rows:
        raise ValueError("The source queue is empty.")
    return rows


def _request_json(url: str, timeout: int = 30,
                  opener: Callable[..., Any] = urllib.request.urlopen) -> Any:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "GemachStation-EditionDiagnostic/1.0",
        },
        method="GET",
    )
    with opener(request, timeout=timeout) as response:
        status = getattr(response, "status", 200)
        if status != 200:
            raise RuntimeError(f"Sefaria returned HTTP {status} for {url}")
        return json.loads(response.read().decode("utf-8"))


def _request_with_retry(url: str, timeout: int = 30, attempts: int = 3,
                        opener: Callable[..., Any] = urllib.request.urlopen,
                        sleeper: Callable[[float], None] = time.sleep) -> Any:
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            return _request_json(url, timeout=timeout, opener=opener)
        except urllib.error.HTTPError as exc:
            if 400 <= exc.code < 500 and exc.code != 429:
                raise
            last_error = exc
        except (urllib.error.URLError, TimeoutError, RuntimeError, ValueError) as exc:
            last_error = exc
        if attempt + 1 < attempts:
            sleeper(0.5 * (2 ** attempt))
    raise RuntimeError(f"Sefaria request failed after {attempts} attempts: {last_error}")


def _versions_url(index_title: str) -> str:
    return f"{BASE_URL}/api/texts/versions/{urllib.parse.quote(index_title, safe='')}"


def _text_url(tref: str, version_title: str) -> str:
    query = urllib.parse.urlencode({
        "version": f"hebrew|{version_title}",
        "return_format": "text_only",
        "fill_in_missing_segments": "0",
    })
    return f"{BASE_URL}/api/v3/texts/{urllib.parse.quote(tref, safe='')}?{query}"


def _extract_versions(payload: Any) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        versions = payload
    elif isinstance(payload, dict):
        versions = payload.get("versions", payload.get("available_versions", []))
    else:
        versions = []
    return [row for row in versions if isinstance(row, dict)]


def _single_leaf(value: Any) -> str | None:
    leaves: list[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, str):
            leaves.append(node)
        elif isinstance(node, list):
            for child in node:
                walk(child)

    walk(value)
    return leaves[0] if len(leaves) == 1 else None


def _normalise_text(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).split())


def _normalise_punctuation_spacing(value: str) -> str:
    # Diagnostic-only comparison: preserve all letters, marks and punctuation,
    # while removing whitespace immediately before punctuation.
    return re.sub(r"\s+([,.;:!?׃])", r"\1", _normalise_text(value))


def _is_hebrew_version(row: dict[str, Any]) -> bool:
    language = str(row.get("language", "")).strip().casefold()
    return language in {"he", "hebrew"} or language.startswith("he-")


def _diff_summary(api_text: str, source_text: str) -> dict[str, Any]:
    api_normal = _normalise_text(api_text)
    source_normal = _normalise_text(source_text)
    common = min(len(api_normal), len(source_normal))
    first_diff = next(
        (index for index in range(common) if api_normal[index] != source_normal[index]),
        common if len(api_normal) != len(source_normal) else None,
    )
    if first_diff is None:
        return {
            "api_text_length": len(api_normal),
            "source_text_length": len(source_normal),
            "first_difference_index": None,
        }
    start = max(0, first_diff - 45)
    end_api = min(len(api_normal), first_diff + 75)
    end_source = min(len(source_normal), first_diff + 75)
    return {
        "api_text_length": len(api_normal),
        "source_text_length": len(source_normal),
        "first_difference_index": first_diff,
        "api_context": api_normal[start:end_api],
        "source_context": source_normal[start:end_source],
    }


def _rank_version(version: dict[str, Any], requested_title: str) -> tuple[int, str]:
    title = str(version.get("versionTitle", "")).strip()
    folded = title.casefold()
    requested = requested_title.casefold()
    if title == requested_title:
        score = 1000
    else:
        score = sum(10 for term in RELEVANT_TERMS if term in folded)
        if "lemberg" in folded:
            score += 15
        if any(year in folded for year in ("1893", "1898")):
            score += 10
        if requested and requested in folded:
            score += 50
    return score, folded


def diagnose_one(
    row: dict[str, Any],
    fetcher: Callable[[str], Any] = _request_with_retry,
    max_probes: int = MAX_EDITION_PROBES,
) -> dict[str, Any]:
    index_title = str(row.get("work", "")).strip()
    tref = str(row.get("normalized_reference") or row.get("reference_candidate") or "").strip()
    requested_title = str(row.get("version_title", "")).strip()
    source_text = str(row.get("source_text", ""))
    result: dict[str, Any] = {
        "review_id": row.get("review_id"),
        "index_title": index_title,
        "reference": tref,
        "requested_version_title": requested_title,
        "diagnostic_status": "not_checked",
        "available_hebrew_version_count": 0,
        "versions_probed": [],
        "exact_source_text_matches": [],
        "requested_edition_found_in_versions_api": False,
        "requested_edition_text_matches": None,
        "source_queue_changed": False,
        "human_approval_created": False,
        "note": (
            "Metadata and text comparison only. An alternative edition match is a lead "
            "for human review, not permission to replace the declared edition or approve memory."
        ),
    }
    if not all((index_title, tref, requested_title, source_text)):
        result["diagnostic_status"] = "input_incomplete"
        return result

    try:
        payload = fetcher(_versions_url(index_title))
        versions = [v for v in _extract_versions(payload) if _is_hebrew_version(v)]
    except Exception as exc:
        result["diagnostic_status"] = "versions_api_error"
        result["error"] = f"{type(exc).__name__}: {exc}"
        return result

    result["available_hebrew_version_count"] = len(versions)
    result["requested_edition_found_in_versions_api"] = any(
        str(v.get("versionTitle", "")).strip() == requested_title for v in versions
    )
    result["available_hebrew_versions"] = [
        {
            "version_title": str(v.get("versionTitle", "")).strip(),
            "license": v.get("license"),
            "version_source": v.get("versionSource"),
        }
        for v in versions if str(v.get("versionTitle", "")).strip()
    ]

    ranked = sorted(
        [v for v in versions if str(v.get("versionTitle", "")).strip()],
        key=lambda v: _rank_version(v, requested_title),
        reverse=True,
    )
    # Probe every Hebrew edition when the index has at most max_probes editions.
    # If there are more, rank likely editions but retain a hard request cap.
    selected = ranked[:max_probes]

    for version in selected:
        title = str(version.get("versionTitle", "")).strip()
        entry = {
            "version_title": title,
            "license": version.get("license"),
            "version_source": version.get("versionSource"),
            "text_match": False,
            "matches_after_punctuation_whitespace_normalization": False,
            "text_difference_classification": "not_compared",
            "text_available_as_single_segment": False,
        }
        try:
            text_data = fetcher(_text_url(tref, title))
            returned = [
                item for item in (text_data.get("versions") or [])
                if isinstance(item, dict)
                and str(item.get("versionTitle", "")).strip() == title
            ]
            if len(returned) == 1:
                api_text = _single_leaf(returned[0].get("text"))
                if api_text is not None:
                    entry["text_available_as_single_segment"] = True
                    entry["text_match"] = (
                        _normalise_text(api_text) == _normalise_text(source_text)
                    )
                    entry["matches_after_punctuation_whitespace_normalization"] = (
                        _normalise_punctuation_spacing(api_text)
                        == _normalise_punctuation_spacing(source_text)
                    )
                    entry["text_difference_classification"] = (
                        "exact_after_NFC_and_whitespace_normalization"
                        if entry["text_match"] else
                        "punctuation_adjacent_whitespace_only"
                        if entry["matches_after_punctuation_whitespace_normalization"] else
                        "substantive_or_other_text_difference"
                    )
                    entry["text_diff"] = _diff_summary(api_text, source_text)
                    entry["api_text_sha256"] = __import__("hashlib").sha256(
                        _normalise_text(api_text).encode("utf-8")
                    ).hexdigest()
        except Exception as exc:
            entry["api_error"] = f"{type(exc).__name__}: {exc}"
        result["versions_probed"].append(entry)
        if entry["text_match"]:
            result["exact_source_text_matches"].append(title)

    requested_rows = [
        v for v in result["versions_probed"]
        if v["version_title"] == requested_title
    ]
    if requested_rows:
        result["requested_edition_text_matches"] = requested_rows[0]["text_match"]

    result["punctuation_spacing_only_matches"] = [
        item["version_title"] for item in result["versions_probed"]
        if item.get("matches_after_punctuation_whitespace_normalization") is True
        and item.get("text_match") is not True
    ]
    if result["exact_source_text_matches"]:
        result["diagnostic_status"] = "one_or_more_editions_match_source"
    elif result["punctuation_spacing_only_matches"]:
        result["diagnostic_status"] = "punctuation_spacing_only_difference"
    elif result["versions_probed"]:
        result["diagnostic_status"] = "no_match_in_probed_editions"
    else:
        result["diagnostic_status"] = "no_relevant_hebrew_editions_probed"
    return result


def build_report(
    queue_rows: list[dict[str, Any]],
    fetcher: Callable[[str], Any] = _request_with_retry,
    sleeper: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    unresolved = [
        row for row in queue_rows
        if row.get("reference_verified_in_source_api") is not True
    ]
    results = []
    unique_indexes: set[str] = set()
    for row in unresolved:
        index_title = str(row.get("work", "")).strip()
        if index_title not in unique_indexes:
            unique_indexes.add(index_title)
        results.append(diagnose_one(row, fetcher=fetcher))
        sleeper(0.2)
    return {
        "status": "unresolved_source_version_diagnostic_completed",
        "queue_record_count": len(queue_rows),
        "unresolved_record_count": len(unresolved),
        "diagnosed_record_count": len(results),
        "results": results,
        "source_queue_modified": False,
        "approval_records_created": 0,
        "human_approval_required": True,
        "note": (
            "The diagnostic enumerates available Hebrew editions and tests every edition "
            "when the index has no more than the configured cap; otherwise it tests the "
            "highest-ranked candidates. It separately classifies punctuation-adjacent "
            "whitespace differences without treating them as exact matches. Mismatch "
            "summaries include only short local contexts. It does not change a "
            "reference, edition, license, approval status, or memory record."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        report = build_report(read_jsonl(args.queue))
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({
            "status": report["status"],
            "unresolved_record_count": report["unresolved_record_count"],
            "diagnosed_record_count": report["diagnosed_record_count"],
            "exact_match_records": sum(
                bool(row["exact_source_text_matches"]) for row in report["results"]
            ),
            "punctuation_spacing_only_records": sum(
                bool(row.get("punctuation_spacing_only_matches")) for row in report["results"]
            ),
            "source_queue_modified": report["source_queue_modified"],
            "approval_records_created": report["approval_records_created"],
            "output": str(args.output),
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        report = {
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "source_queue_modified": False,
            "approval_records_created": 0,
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
