#!/usr/bin/env python3
"""Classify three Sefaria raw-hash mismatches without retaining source text."""
from __future__ import annotations

import argparse
import hashlib
import json
import unicodedata
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

USER_AGENT = "TorahSourceRightsDiffAudit/1.0 (hashes-and-whitespace-only)"
QUEUE_PATH = (
    Path(__file__).resolve().parents[1]
    / "sentence_learning"
    / "validated_pending_source_approval_queue.jsonl"
)
TARGETS = [
    {
        "source_id": "gemara_yerushalmi-6999f28370d328260dc0",
        "reference": "Jerusalem Talmud Sukkah 2:7:1",
        "expected_version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
        "expected_license": "CC-BY",
        "expected_source_text_sha256": "2656a731302523c313a7c4c79f27fb990d10b6fd6f2c02954a0b85d3a23e0cb7",
    },
    {
        "source_id": "gemara_yerushalmi-0cea43ba30caedb73342",
        "reference": "Jerusalem Talmud Bava Kamma 5:2:2",
        "expected_version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
        "expected_license": "CC-BY",
        "expected_source_text_sha256": "990933a17740326f99c0681f022f70d12fa068da5264153a1577e25a0dbfd0ae",
    },
    {
        "source_id": "shulchan_aruch-8b59fda9120fb9e9f49d",
        "reference": "Shulchan Arukh, Orach Chayim 117:4",
        "expected_version_title": "Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893",
        "expected_license": "Public Domain",
        "expected_source_text_sha256": "30cb1126119e55ace3d01988c91cff3efa55bfbef7e833c170273330639a2513",
    },
]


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


def _normalise(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).split())


def _sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _whitespace_profile(value: str) -> list[dict[str, Any]]:
    counts = Counter(ch for ch in value if ch.isspace())
    return [
        {
            "codepoint": f"U+{ord(ch):04X}",
            "unicode_name": unicodedata.name(ch, "UNKNOWN"),
            "count": count,
        }
        for ch, count in sorted(counts.items(), key=lambda pair: ord(pair[0]))
    ]


def classify_strings(expected: str, live: str) -> dict[str, Any]:
    expected_nfc = unicodedata.normalize("NFC", expected)
    live_nfc = unicodedata.normalize("NFC", live)
    expected_normalised = _normalise(expected)
    live_normalised = _normalise(live)

    raw_equal = expected == live
    nfc_equal = expected_nfc == live_nfc
    normalised_equal = expected_normalised == live_normalised

    if raw_equal:
        classification = "raw_exact_match"
    elif nfc_equal:
        classification = "unicode_nfc_only"
    elif normalised_equal:
        classification = "whitespace_only_after_nfc"
    else:
        classification = "content_or_unsupported_difference"

    return {
        "classification": classification,
        "raw_equal": raw_equal,
        "nfc_equal": nfc_equal,
        "nfc_and_whitespace_normalised_equal": normalised_equal,
        "expected_characters": len(expected),
        "live_characters": len(live),
        "expected_raw_sha256": _sha(expected),
        "live_raw_sha256": _sha(live),
        "expected_nfc_sha256": _sha(expected_nfc),
        "live_nfc_sha256": _sha(live_nfc),
        "expected_normalised_sha256": _sha(expected_normalised),
        "live_normalised_sha256": _sha(live_normalised),
        "expected_whitespace_profile": _whitespace_profile(expected),
        "live_whitespace_profile": _whitespace_profile(live),
    }


def _load_expected_sources() -> dict[str, str]:
    if not QUEUE_PATH.is_file():
        raise FileNotFoundError("The validated pending source queue is missing.")
    found = {}
    for line_number, raw in enumerate(QUEUE_PATH.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        row = json.loads(raw)
        source_id = row.get("source_id")
        source_text = row.get("source_text")
        source_sha = row.get("source_text_sha256")
        if not isinstance(source_id, str) or not isinstance(source_text, str):
            continue
        if _sha(source_text) != source_sha:
            raise ValueError(f"Queue integrity check failed at line {line_number}.")
        if source_id in {item["source_id"] for item in TARGETS}:
            found[source_id] = source_text
    return found


def _fetch_live_text(reference: str, version_title: str) -> dict[str, Any]:
    query = {
        "version": "hebrew|" + version_title,
        "return_format": "text_only",
        "fill_in_missing_segments": "0",
    }
    url = (
        "https://www.sefaria.org/api/v3/texts/"
        + quote(reference, safe="")
        + "?"
        + urlencode(query)
    )
    request = Request(
        url,
        headers={"Accept": "application/json", "User-Agent": USER_AGENT},
        method="GET",
    )
    try:
        with urlopen(request, timeout=25) as response:
            raw = response.read()
            payload = json.loads(raw.decode("utf-8"))
            versions = payload.get("versions", []) if isinstance(payload, dict) else []
            if not isinstance(versions, list):
                versions = []
            matches = [
                row for row in versions
                if isinstance(row, dict) and row.get("versionTitle") == version_title
            ]
            if len(matches) != 1:
                return {
                    "http_status": int(response.status),
                    "response_sha256": _sha(raw.decode("utf-8", "replace")),
                    "matching_version_count": len(matches),
                    "error": "Expected exactly one matching version title.",
                }
            version = matches[0]
            text = _single_leaf(version.get("text"))
            return {
                "http_status": int(response.status),
                "response_sha256": _sha(raw.decode("utf-8", "replace")),
                "matching_version_count": 1,
                "version_title": version.get("versionTitle"),
                "license": version.get("license"),
                "text": text,
            }
    except HTTPError as exc:
        body = exc.read()
        return {
            "http_status": int(exc.code),
            "response_sha256": hashlib.sha256(body).hexdigest(),
            "matching_version_count": 0,
            "error": f"HTTP {exc.code}",
        }
    except (URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return {
            "http_status": None,
            "response_sha256": None,
            "matching_version_count": 0,
            "error": f"{type(exc).__name__}: {exc}",
        }


def build_report() -> dict[str, Any]:
    expected_sources = _load_expected_sources()
    results = []
    for target in TARGETS:
        expected = expected_sources.get(target["source_id"])
        if expected is None:
            results.append({
                "source_id": target["source_id"],
                "reference": target["reference"],
                "status": "missing_expected_source_text",
            })
            continue
        if _sha(expected) != target["expected_source_text_sha256"]:
            raise ValueError(f"Pinned expected hash mismatch for {target['source_id']}.")

        live_response = _fetch_live_text(target["reference"], target["expected_version_title"])
        live_text = live_response.pop("text", None)
        result = {
            "source_id": target["source_id"],
            "reference": target["reference"],
            "expected_version_title": target["expected_version_title"],
            "expected_license": target["expected_license"],
            "live_http_status": live_response.get("http_status"),
            "live_license": live_response.get("license"),
            "live_version_title": live_response.get("version_title"),
            "live_response_sha256": live_response.get("response_sha256"),
            "matching_version_count": live_response.get("matching_version_count"),
        }
        if not isinstance(live_text, str):
            result.update({
                "status": "live_text_not_unambiguously_available",
                "error": live_response.get("error"),
            })
        else:
            result.update({
                "status": "compared",
                "fingerprint_comparison": classify_strings(expected, live_text),
            })
        results.append(result)

    return {
        "schema_version": "sefaria-three-source-raw-fingerprint-classification-v1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "read_only": True,
        "source_text_persisted": False,
        "source_text_printed": False,
        "blind_accessed": False,
        "dataset_created": False,
        "rights_decisions_changed": False,
        "training_started": False,
        "model_weights_changed": False,
        "normalizer": "Unicode NFC plus Python whitespace folding only; Hebrew marks retained.",
        "results": results,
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
        "status": "classification_complete",
        "results": [
            {
                "source_id": row["source_id"],
                "reference": row["reference"],
                "status": row["status"],
                "classification": (row.get("fingerprint_comparison") or {}).get("classification"),
                "raw_equal": (row.get("fingerprint_comparison") or {}).get("raw_equal"),
                "nfc_equal": (row.get("fingerprint_comparison") or {}).get("nfc_equal"),
                "normalised_equal": (row.get("fingerprint_comparison") or {}).get("nfc_and_whitespace_normalised_equal"),
                "expected_characters": (row.get("fingerprint_comparison") or {}).get("expected_characters"),
                "live_characters": (row.get("fingerprint_comparison") or {}).get("live_characters"),
            }
            for row in report["results"]
        ],
        "source_text_persisted": report["source_text_persisted"],
        "training_started": report["training_started"],
    }, ensure_ascii=False, indent=2))
    return 0 if all(row["status"] == "compared" for row in report["results"]) else 2


if __name__ == "__main__":
    raise SystemExit(main())
