#!/usr/bin/env python3
"""Read-only Sefaria version-metadata probe for the 15 pending rights records.

The script stores metadata and response hashes only. It deliberately does not
persist, print, or include passage text, and it never reads Blind or a dataset.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

API_BASE = "https://www.sefaria.org/api/texts/versions/"
USER_AGENT = "TorahSourceRightsAudit/1.0 (read-only metadata probe)"

TARGETS = [
    {
        "source_id": "tanakh-d898ea63697883bb01a8",
        "domain": "tanakh",
        "reference": "Genesis 31:39",
        "expected_version_title": "Miqra according to the Masorah",
        "expected_license": "CC-BY-SA",
    },
    {
        "source_id": "tanakh-75c8b23f534463c7b0c9",
        "domain": "tanakh",
        "reference": "Ezekiel 27:11",
        "expected_version_title": "Miqra according to the Masorah",
        "expected_license": "CC-BY-SA",
    },
    {
        "source_id": "tanakh-f0dc58c811cecc5be9c1",
        "domain": "tanakh",
        "reference": "Isaiah 11:14",
        "expected_version_title": "Miqra according to the Masorah",
        "expected_license": "CC-BY-SA",
    },
    {
        "source_id": "tanakh-93f55d26fbecc1ba3654",
        "domain": "tanakh",
        "reference": "Jeremiah 38:10",
        "expected_version_title": "Miqra according to the Masorah",
        "expected_license": "CC-BY-SA",
    },
    {
        "source_id": "tanakh-genesis-1-3-additional-20261224",
        "domain": "tanakh",
        "reference": "Genesis 1:3",
        "expected_version_title": "Miqra according to the Masorah",
        "expected_license": "CC-BY-SA",
    },
    {
        "source_id": "gemara_bavli-867f1ff2dafcfcdc9b58",
        "domain": "gemara_bavli",
        "reference": "Yoma 38a:6",
        "expected_version_title": "Wikisource Talmud Bavli",
        "expected_license": "CC-BY-SA",
    },
    {
        "source_id": "gemara_bavli-8c6b91ce92d51402d086",
        "domain": "gemara_bavli",
        "reference": "Berakhot 36b:17",
        "expected_version_title": "Wikisource Talmud Bavli",
        "expected_license": "CC-BY-SA",
    },
    {
        "source_id": "gemara_bavli-65c3bb2dddb2b69356ff",
        "domain": "gemara_bavli",
        "reference": "Sanhedrin 7a:8",
        "expected_version_title": "Wikisource Talmud Bavli",
        "expected_license": "CC-BY-SA",
    },
    {
        "source_id": "gemara_bavli-c9ed9b3aae6acfa0a814",
        "domain": "gemara_bavli",
        "reference": "Chullin 94a:7",
        "expected_version_title": "Wikisource Talmud Bavli",
        "expected_license": "CC-BY-SA",
    },
    {
        "source_id": "gemara_yerushalmi-2722de7dd33de4e4859a",
        "domain": "gemara_yerushalmi",
        "reference": "Jerusalem Talmud Terumot 11:4:3",
        "expected_version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
        "expected_license": "CC-BY",
    },
    {
        "source_id": "gemara_yerushalmi-6999f28370d328260dc0",
        "domain": "gemara_yerushalmi",
        "reference": "Jerusalem Talmud Sukkah 2:7:1",
        "expected_version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
        "expected_license": "CC-BY",
    },
    {
        "source_id": "gemara_yerushalmi-96b8fa495c67294126ae",
        "domain": "gemara_yerushalmi",
        "reference": "Jerusalem Talmud Pesachim 6:1:16",
        "expected_version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
        "expected_license": "CC-BY",
    },
    {
        "source_id": "gemara_yerushalmi-0cea43ba30caedb73342",
        "domain": "gemara_yerushalmi",
        "reference": "Jerusalem Talmud Bava Kamma 5:2:2",
        "expected_version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
        "expected_license": "CC-BY",
    },
    {
        "source_id": "shulchan_aruch-8b59fda9120fb9e9f49d",
        "domain": "shulchan_aruch",
        "reference": "Shulchan Arukh, Orach Chayim 117:4",
        "expected_version_title": "Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893",
        "expected_license": "Public Domain",
    },
    {
        "source_id": "gemara_bavli-86c745d083600e77c26b",
        "domain": "gemara_bavli",
        "reference": "Bava Metzia 27a:1",
        "expected_version_title": "Wikisource Talmud Bavli",
        "expected_license": "CC-BY-SA",
    },
]

METADATA_FIELDS = (
    "title",
    "versionTitle",
    "versionTitleInHebrew",
    "versionSource",
    "language",
    "license",
    "status",
    "versionNotes",
    "versionNotesInHebrew",
    "extendedNotes",
    "extendedNotesHebrew",
    "digitizedBySefaria",
    "firstSectionRef",
)


def _metadata_only(item: dict[str, Any]) -> dict[str, Any]:
    """Copy only metadata fields; never retain passage text or unrelated API fields."""
    return {key: item.get(key) for key in METADATA_FIELDS if key in item}


def _fetch_versions(reference: str) -> dict[str, Any]:
    url = API_BASE + quote(reference, safe="")
    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="GET",
    )
    last_error: str | None = None
    for attempt in range(3):
        try:
            with urlopen(request, timeout=25) as response:
                raw = response.read()
                payload = json.loads(raw.decode("utf-8"))
                if not isinstance(payload, list):
                    return {
                        "request_url": url,
                        "http_status": response.status,
                        "response_sha256": hashlib.sha256(raw).hexdigest(),
                        "response_shape": type(payload).__name__,
                        "error": "Expected a list of version metadata objects.",
                        "versions": [],
                    }
                versions = [
                    _metadata_only(item)
                    for item in payload
                    if isinstance(item, dict)
                ]
                return {
                    "request_url": url,
                    "http_status": response.status,
                    "response_sha256": hashlib.sha256(raw).hexdigest(),
                    "response_shape": "list",
                    "versions_returned": len(versions),
                    "versions": versions,
                }
        except HTTPError as exc:
            body = exc.read()
            last_error = f"HTTP {exc.code}"
            if exc.code not in (429, 500, 502, 503, 504) or attempt == 2:
                return {
                    "request_url": url,
                    "http_status": exc.code,
                    "response_sha256": hashlib.sha256(body).hexdigest(),
                    "error": last_error,
                    "versions": [],
                }
            retry_after = exc.headers.get("Retry-After")
            time.sleep(float(retry_after) if retry_after and retry_after.isdigit() else 1.5 * (attempt + 1))
        except (URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            last_error = f"{type(exc).__name__}: {exc}"
            if attempt < 2:
                time.sleep(1.0 * (attempt + 1))
            else:
                return {
                    "request_url": url,
                    "http_status": None,
                    "response_sha256": None,
                    "error": last_error,
                    "versions": [],
                }
    return {
        "request_url": url,
        "http_status": None,
        "response_sha256": None,
        "error": last_error or "Unknown request failure",
        "versions": [],
    }


def build_report() -> dict[str, Any]:
    results = []
    for index, target in enumerate(TARGETS):
        response = _fetch_versions(target["reference"])
        expected_title = target.get("expected_version_title")
        versions = response.get("versions", [])
        exact_title_matches = [
            version for version in versions
            if expected_title and version.get("versionTitle") == expected_title
        ]
        normalized_expected_license = (target.get("expected_license") or "").strip().lower()
        exact_title_license_matches = [
            version for version in exact_title_matches
            if str(version.get("license") or "").strip().lower() == normalized_expected_license
        ]
        candidate_metadata_matches = [
            version for version in versions
            if expected_title
            and (
                expected_title.lower() in str(version.get("versionTitle") or "").lower()
                or expected_title.lower() in str(version.get("versionSource") or "").lower()
            )
        ]
        results.append({
            **target,
            **response,
            "exact_version_title_match_count": len(exact_title_matches),
            "exact_version_title_license_match_count": len(exact_title_license_matches),
            "expected_title_candidate_matches": candidate_metadata_matches,
            "decision_effect": "evidence_only_no_rights_decision_or_training_permission_changed",
        })
        if index < len(TARGETS) - 1:
            time.sleep(0.15)

    counts = {
        "targets": len(results),
        "http_success": sum(1 for item in results if item.get("http_status") == 200),
        "exact_version_title_found": sum(1 for item in results if item.get("exact_version_title_match_count", 0) > 0),
        "exact_title_and_expected_license_match": sum(1 for item in results if item.get("exact_version_title_license_match_count", 0) > 0),
        "request_errors": sum(1 for item in results if item.get("http_status") != 200),
    }
    return {
        "schema_version": "sefaria-pending-rights-version-metadata-probe-v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "api_endpoint": "https://www.sefaria.org/api/texts/versions/{tref}",
        "api_contract_reference": "https://developers.sefaria.org/reference/get-versions",
        "probe_scope": "exact metadata for the 15 pending rights-register references",
        "read_only": True,
        "passage_text_persisted": False,
        "blind_data_accessed": False,
        "dataset_accessed": False,
        "training_started": False,
        "model_weights_changed": False,
        "rights_decisions_changed": False,
        "summary": counts,
        "results": results,
        "interpretation": (
            "A matching version title/license is metadata evidence only. It does not establish "
            "contributor lineage, scan-to-export fidelity, commentary-layer separation, or "
            "permission for SFT/LoRA/weight distribution. All source decisions remain pending "
            "until those separate requirements are closed."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "status": "metadata_probe_completed",
        "summary": report["summary"],
        "output": str(args.output),
        "passage_text_persisted": report["passage_text_persisted"],
        "blind_data_accessed": report["blind_data_accessed"],
        "training_started": report["training_started"],
        "model_weights_changed": report["model_weights_changed"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
