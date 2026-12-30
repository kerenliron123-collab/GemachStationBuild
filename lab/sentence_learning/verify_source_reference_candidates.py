#!/usr/bin/env python3
"""Verify candidate refs and exact editions against Sefaria's Ref and Texts v3 APIs.

This utility writes a separate validation report only. It never edits source queue
records, grants human approval, or adds records to approved memory.
"""
from __future__ import annotations

import argparse
import json
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable


BASE_URL = "https://www.sefaria.org"
ALLOWED_LICENSE_FAMILIES = {
    "CC-BY": "cc-by",
    "CC-BY-SA": "cc-by-sa",
    "Public Domain": "public-domain",
}


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            item = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Line {line_number}: invalid JSON: {exc}") from exc
        if not isinstance(item, dict):
            raise ValueError(f"Line {line_number}: expected a JSON object.")
        rows.append(item)
    if not rows:
        raise ValueError("The source review queue is empty.")
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
        encoding="utf-8",
    )


def fetch_json(
    url: str,
    timeout: int = 30,
    opener: Callable[..., Any] = urllib.request.urlopen,
) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "GemachStation-SourceReferenceValidator/1.0",
        },
        method="GET",
    )
    with opener(request, timeout=timeout) as response:
        status = getattr(response, "status", 200)
        if status != 200:
            raise RuntimeError(f"Sefaria returned HTTP {status} for {url}")
        payload = json.loads(response.read().decode("utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Sefaria returned a non-object JSON response for {url}")
    return payload


def fetch_json_with_retry(
    url: str,
    timeout: int = 30,
    attempts: int = 3,
    opener: Callable[..., Any] = urllib.request.urlopen,
    sleeper: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            return fetch_json(url, timeout=timeout, opener=opener)
        except urllib.error.HTTPError as exc:
            # Do not retry client errors such as an invalid Ref or a missing edition.
            if 400 <= exc.code < 500 and exc.code != 429:
                raise
            last_error = exc
        except (urllib.error.URLError, TimeoutError, RuntimeError, ValueError) as exc:
            last_error = exc
        if attempt + 1 < attempts:
            sleeper(0.5 * (2 ** attempt))
    if last_error is None:
        raise RuntimeError("Sefaria API request failed without an exception.")
    raise RuntimeError(f"Sefaria API request failed after {attempts} attempts: {last_error}")


def _license_family(value: str) -> str:
    value = str(value or "").strip().casefold().replace("_", "-").replace(" ", "-")
    if value.startswith("cc-by-sa"):
        return "cc-by-sa"
    if value.startswith("cc-by"):
        return "cc-by"
    if "public-domain" in value or value == "publicdomain":
        return "public-domain"
    if value == "cc0" or value.startswith("cc-zero"):
        return "cc0"
    return value


def _normalise_source_text(value: str) -> str:
    """Normalise only Unicode composition and whitespace; preserve all Hebrew marks."""
    value = unicodedata.normalize("NFC", str(value))
    return " ".join(value.split())


def _canonical_transport_url(value: str) -> str:
    """Use the verified HTTPS page for Wikisource's legacy HTTP versionSource URLs."""
    parts = urllib.parse.urlsplit(str(value or "").strip())
    if (
        parts.scheme.casefold() == "http"
        and parts.netloc.casefold() == "he.wikisource.org"
        and parts.path.startswith("/wiki/")
    ):
        parts = parts._replace(scheme="https")
    return urllib.parse.urlunsplit(parts)


def _normalise_url(value: str) -> str:
    """Compare URL aliases after safe Wikisource HTTP-to-HTTPS canonicalization."""
    parts = urllib.parse.urlsplit(_canonical_transport_url(value))
    path = urllib.parse.unquote(parts.path).rstrip("/")
    return urllib.parse.urlunsplit((
        parts.scheme.casefold(),
        parts.netloc.casefold(),
        path,
        parts.query,
        "",
    ))


def resolve_source_url(
    url: str,
    timeout: int = 30,
    opener: Callable[..., Any] = urllib.request.urlopen,
) -> str:
    """Follow HTTP redirects and MediaWiki page redirects to a canonical source URL."""
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "GemachStation-SourceReferenceValidator/1.0"},
        method="GET",
    )
    with opener(request, timeout=timeout) as response:
        final_url = response.geturl()
    if not isinstance(final_url, str) or not final_url.strip():
        raise ValueError(f"Attribution URL did not resolve to a final URL: {url}")

    final_url = _canonical_transport_url(final_url)
    parts = urllib.parse.urlsplit(final_url)
    if (
        parts.netloc.casefold().endswith("wikisource.org")
        and parts.path.startswith("/wiki/")
    ):
        # MediaWiki page moves often leave an in-wiki redirect (HTTP 200),
        # which a normal HTTP redirect handler cannot see. Ask MediaWiki itself.
        requested_title = urllib.parse.unquote(parts.path[len("/wiki/"):]).replace("_", " ")
        api_query = urllib.parse.urlencode({
            "action": "query",
            "redirects": "1",
            "titles": requested_title,
            "format": "json",
        })
        api_url = urllib.parse.urlunsplit((
            parts.scheme,
            parts.netloc,
            "/w/api.php",
            api_query,
            "",
        ))
        api_data = fetch_json(api_url, timeout=timeout, opener=opener)
        pages = (api_data.get("query") or {}).get("pages") or {}
        page_values = [value for value in pages.values() if isinstance(value, dict)]
        if page_values:
            canonical_title = str(page_values[0].get("title", "")).strip()
            if canonical_title:
                canonical_path = "/wiki/" + urllib.parse.quote(
                    canonical_title.replace(" ", "_"), safe="/:()"
                )
                return urllib.parse.urlunsplit((
                    parts.scheme,
                    parts.netloc,
                    canonical_path,
                    "",
                    "",
                ))
    return final_url


def _single_text_leaf(value: Any) -> str | None:
    leaves: list[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, str):
            leaves.append(node)
        elif isinstance(node, list):
            for child in node:
                walk(child)

    walk(value)
    return leaves[0] if len(leaves) == 1 else None


def _ref_url(candidate: str) -> str:
    return f"{BASE_URL}/api/ref/{urllib.parse.quote(candidate, safe='')}"


def _text_url(candidate: str, version_title: str) -> str:
    query = urllib.parse.urlencode({
        "version": f"hebrew|{version_title}",
        "return_format": "text_only",
        "fill_in_missing_segments": "0",
    })
    return f"{BASE_URL}/api/v3/texts/{urllib.parse.quote(candidate, safe='')}?{query}"


def _expected_api_address_types(node: dict[str, Any]) -> list[str]:
    """Translate export's generic Integer addresses to Sefaria's semantic Ref types."""
    names = list(node.get("section_names") or [])
    source_types = list(node.get("address_types") or [])
    if len(names) != len(source_types):
        return []
    integer_aliases = {
        "Chapter": "Perek",
        "Verse": "Pasuk",
        "Line": "Integer",
        "Segment": "Integer",
        "Halakhah": "Halakhah",
        "Siman": "Siman",
        "Seif": "Seif",
    }
    expected: list[str] = []
    for section_name, source_type in zip(names, source_types):
        if source_type == "Integer":
            expected.append(integer_aliases.get(section_name, source_type))
        else:
            expected.append(source_type)
    return expected


def verify_one(
    row: dict[str, Any],
    timeout: int = 30,
    fetcher: Callable[..., dict[str, Any]] = fetch_json_with_retry,
    source_resolver: Callable[..., str] = resolve_source_url,
) -> dict[str, Any]:
    review_id = str(row.get("review_id", "")).strip()
    candidate = str(row.get("reference_candidate", "")).strip()
    edition = str(row.get("version_title", "")).strip()
    source_text = str(row.get("source_text", ""))
    structure = row.get("source_structure")
    structure = structure if isinstance(structure, dict) else {}
    expected_nodes = structure.get("jagged_array_nodes") or []
    if len(expected_nodes) == 1 and isinstance(expected_nodes[0], dict):
        expected_node = expected_nodes[0]
    elif all(key in structure for key in ("depth", "section_names", "address_types")):
        # The approval-queue builder deliberately flattens the single-node schema
        # into these fields; accept that exact queue representation as well.
        expected_node = structure
    else:
        expected_node = {}

    result: dict[str, Any] = {
        "review_id": review_id,
        "source_id": str(row.get("source_id", "")),
        "domain": str(row.get("domain", "")),
        "work": str(row.get("work", "")),
        "reference_candidate": candidate,
        "version_title_requested": edition,
        "source_license_declared": str(row.get("license", "")),
        "api_status": "not_checked",
        "is_ref": False,
        "normalized_reference": None,
        "node_type": None,
        "structure_matches": False,
        "version_found": False,
        "version_title_returned": None,
        "license_returned": None,
        "license_matches": False,
        "source_text_matches_exactly": False,
        "version_source_declared": str(row.get("attribution_url", "") or "").strip() or None,
        "version_source_returned": None,
        "version_source_resolved": None,
        "version_source_matches": False,
        "verified_against_ref_and_exact_version": False,
        "requires_human_review": True,
        "failure_reasons": [],
    }

    if row.get("status") != "pending_human_review":
        result["failure_reasons"].append("input_record_is_not_pending_human_review")
        result["api_status"] = "input_rejected"
        return result
    if not candidate or not edition or not source_text:
        result["failure_reasons"].append("missing_reference_candidate_edition_or_source_text")
        result["api_status"] = "input_incomplete"
        return result

    try:
        ref_data = fetcher(_ref_url(candidate), timeout=timeout)
    except Exception as exc:
        result["api_status"] = "ref_api_error"
        result["failure_reasons"].append(f"ref_api_error:{type(exc).__name__}:{exc}")
        return result

    result["api_status"] = "ref_api_checked"
    result["is_ref"] = ref_data.get("is_ref") is True
    result["normalized_reference"] = ref_data.get("normalized")
    result["node_type"] = ref_data.get("node_type")
    if not result["is_ref"]:
        result["failure_reasons"].append("sefaria_ref_api_rejected_candidate")
        return result
    if result["node_type"] != "JaggedArrayNode":
        result["failure_reasons"].append("reference_is_not_a_jagged_array_text_node")
        return result

    expected_depth = expected_node.get("depth")
    returned_depth = ref_data.get("depth")
    expected_sections = expected_node.get("section_names") or []
    returned_sections = ref_data.get("section_names") or ref_data.get("sectionNames") or []
    expected_addresses = _expected_api_address_types(expected_node)
    returned_addresses = ref_data.get("address_types") or ref_data.get("addressTypes") or []
    structure_ok = (
        isinstance(expected_depth, int)
        and returned_depth == expected_depth
        and list(returned_sections) == list(expected_sections)
        and list(returned_addresses) == list(expected_addresses)
    )
    result["structure_matches"] = bool(structure_ok)
    result["returned_depth"] = returned_depth
    result["returned_section_names"] = list(returned_sections)
    result["expected_api_address_types"] = list(expected_addresses)
    result["returned_address_types"] = list(returned_addresses)
    if not structure_ok:
        result["failure_reasons"].append("sefaria_ref_structure_differs_from_source_export_schema")

    try:
        text_data = fetcher(_text_url(candidate, edition), timeout=timeout)
    except Exception as exc:
        result["api_status"] = "text_api_error"
        result["failure_reasons"].append(f"text_api_error:{type(exc).__name__}:{exc}")
        return result

    versions = text_data.get("versions")
    if not isinstance(versions, list):
        versions = []
    selected = [
        version for version in versions
        if isinstance(version, dict)
        and str(version.get("versionTitle", "")).strip() == edition
    ]
    if len(selected) != 1:
        result["failure_reasons"].append(
            "exact_requested_edition_missing_or_ambiguous_in_text_api"
        )
        return result

    version = selected[0]
    result["version_found"] = True
    result["version_title_returned"] = version.get("versionTitle")
    result["license_returned"] = version.get("license")
    returned_license_family = _license_family(str(version.get("license", "")))
    declared_license_family = _license_family(str(row.get("license", "")))
    result["license_matches"] = bool(
        declared_license_family
        and returned_license_family == declared_license_family
    )
    if not result["license_matches"]:
        result["failure_reasons"].append("api_license_does_not_match_corpus_license")

    returned_source = str(version.get("versionSource", version.get("heversionSource", "")) or "").strip()
    declared_source = str(row.get("attribution_url", "") or "").strip()
    result["version_source_returned"] = returned_source or None
    if returned_source and declared_source:
        if _normalise_url(returned_source) == _normalise_url(declared_source):
            result["version_source_resolved"] = _canonical_transport_url(declared_source)
            result["version_source_matches"] = True
        else:
            try:
                resolved_source = source_resolver(declared_source, timeout=timeout)
                result["version_source_resolved"] = resolved_source
                result["version_source_matches"] = (
                    _normalise_url(resolved_source) == _normalise_url(returned_source)
                )
            except Exception as exc:
                result["version_source_resolution_error"] = (
                    f"{type(exc).__name__}: {exc}"
                )
        if not result["version_source_matches"]:
            result["failure_reasons"].append(
                "declared_attribution_url_does_not_resolve_to_api_version_source"
            )
    else:
        result["failure_reasons"].append("missing_declared_or_api_attribution_source")

    api_text = _single_text_leaf(version.get("text"))
    if api_text is None:
        result["failure_reasons"].append("text_api_did_not_return_one_unambiguous_segment")
    else:
        text_matches = (
            _normalise_source_text(api_text)
            == _normalise_source_text(source_text)
        )
        result["source_text_matches_exactly"] = bool(text_matches)
        if not text_matches:
            result["failure_reasons"].append("api_segment_text_differs_from_corpus_source")

    verified = (
        result["is_ref"]
        and result["node_type"] == "JaggedArrayNode"
        and result["structure_matches"]
        and result["version_found"]
        and result["license_matches"]
        and result["version_source_matches"] is True
        and result["source_text_matches_exactly"]
    )
    result["verified_against_ref_and_exact_version"] = bool(verified)
    result["requires_human_review"] = True
    if verified:
        result["api_status"] = "reference_and_exact_version_verified"
        result["failure_reasons"] = []
    else:
        result["api_status"] = "requires_human_review"
    return result


def build_report(
    rows: list[dict[str, Any]],
    timeout: int = 30,
    fetcher: Callable[..., dict[str, Any]] = fetch_json_with_retry,
    sleeper: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    if not rows:
        raise ValueError("No source-review queue rows were supplied.")
    results: list[dict[str, Any]] = []
    for index, row in enumerate(rows):
        result = verify_one(row, timeout=timeout, fetcher=fetcher)
        results.append(result)
        # Keep requests serial and gentle; the same origin receives both API calls per row.
        if index + 1 < len(rows):
            sleeper(0.2)

    verified = sum(1 for row in results if row["verified_against_ref_and_exact_version"])
    return {
        "status": "source_reference_validation_completed",
        "source_count": len(rows),
        "reference_and_exact_version_verified_count": verified,
        "requires_human_review_count": len(results),
        "approved_memory_records_created": 0,
        "source_queue_records_modified": False,
        "all_references_remain_pending_human_review": all(
            str(row.get("status")) == "pending_human_review" for row in rows
        ),
        "verification_policy": {
            "checks": [
                "Sefaria /api/ref accepts the candidate and returns a text node",
                "Ref node depth, section names and address types match the exported source schema",
                "Sefaria /api/v3/texts returns the exact requested edition title",
                "API version license family matches the corpus license",
                "Declared attribution URL resolves to the API versionSource URL (including HTTP redirects)",
                "API segment text matches the corpus source after NFC composition and whitespace-only normalization",
            ],
            "niqqud_and_taamim_preserved_during_text_comparison": True,
            "no_automatic_human_approval": True,
        },
        "results": results,
        "note": (
            "This report validates the reference, exact Sefaria edition, license family, attribution URL, "
            "and source text. All source records remain pending human review; it does not approve text for memory."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=30)
    args = parser.parse_args()
    try:
        report = build_report(read_jsonl(args.input), timeout=args.timeout)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps({
            "status": report["status"],
            "source_count": report["source_count"],
            "reference_and_exact_version_verified_count": report["reference_and_exact_version_verified_count"],
            "requires_human_review_count": report["requires_human_review_count"],
            "approved_memory_records_created": report["approved_memory_records_created"],
            "output": str(args.output),
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        report = {
            "status": "failed",
            "error": f"{type(exc).__name__}: {exc}",
            "approved_memory_records_created": 0,
            "claim_limit": "No reference verification or source approval may be claimed from a failed run.",
        }
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
