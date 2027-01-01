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
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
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
        "expected_source_text_sha256": "158c63c167d742e8d63b2cc7b94439c8e9c3a49e3d83e8853d7cbbc5eba5ec13"
    },
    {
        "source_id": "tanakh-75c8b23f534463c7b0c9",
        "domain": "tanakh",
        "reference": "Ezekiel 27:11",
        "expected_version_title": "Miqra according to the Masorah",
        "expected_license": "CC-BY-SA",
        "expected_source_text_sha256": "f4aef05aa831b516e1a651b4b26d05e32fec9dd881435fd0545167ee456d3dc7"
    },
    {
        "source_id": "tanakh-f0dc58c811cecc5be9c1",
        "domain": "tanakh",
        "reference": "Isaiah 11:14",
        "expected_version_title": "Miqra according to the Masorah",
        "expected_license": "CC-BY-SA",
        "expected_source_text_sha256": "b45519fee705f43140925df329a145a33180332a8090991f124c8fb2c7d7ca5c"
    },
    {
        "source_id": "tanakh-93f55d26fbecc1ba3654",
        "domain": "tanakh",
        "reference": "Jeremiah 38:10",
        "expected_version_title": "Miqra according to the Masorah",
        "expected_license": "CC-BY-SA",
        "expected_source_text_sha256": "0ed576fa8a922cf82f694dfe493862a5b020628a2b1cf1ac62523b3c4e114030"
    },
    {
        "source_id": "tanakh-genesis-1-3-additional-20261224",
        "domain": "tanakh",
        "reference": "Genesis 1:3",
        "expected_version_title": "Miqra according to the Masorah",
        "expected_license": "CC-BY-SA",
        "expected_source_text_sha256": "15da9f05ea03b1fbc8f4414eca91856d9951bd98efb5de14cc731fd2bab4a044"
    },
    {
        "source_id": "gemara_bavli-867f1ff2dafcfcdc9b58",
        "domain": "gemara_bavli",
        "reference": "Yoma 38a:6",
        "expected_version_title": "Wikisource Talmud Bavli",
        "expected_license": "CC-BY-SA",
        "expected_source_text_sha256": "621118b6e7645447fd5288d86e276b45cad0dc4a99bb8bedd7909fc0622786f7"
    },
    {
        "source_id": "gemara_bavli-8c6b91ce92d51402d086",
        "domain": "gemara_bavli",
        "reference": "Berakhot 36b:17",
        "expected_version_title": "Wikisource Talmud Bavli",
        "expected_license": "CC-BY-SA",
        "expected_source_text_sha256": "7adfb43ef9cc1ca63f4b9447643a1fc76b04c26c6ce8b3179400a653da9ab9ba"
    },
    {
        "source_id": "gemara_bavli-65c3bb2dddb2b69356ff",
        "domain": "gemara_bavli",
        "reference": "Sanhedrin 7a:8",
        "expected_version_title": "Wikisource Talmud Bavli",
        "expected_license": "CC-BY-SA",
        "expected_source_text_sha256": "175fed8cf05b0e8488008f930fb4f23bf27afe42301d1ef4c830ba7633c52cab"
    },
    {
        "source_id": "gemara_bavli-c9ed9b3aae6acfa0a814",
        "domain": "gemara_bavli",
        "reference": "Chullin 94a:7",
        "expected_version_title": "Wikisource Talmud Bavli",
        "expected_license": "CC-BY-SA",
        "expected_source_text_sha256": "0786b2ab8d808ab1a224a62f33921804d160a7814ab96aecc5d54d732353999f"
    },
    {
        "source_id": "gemara_yerushalmi-2722de7dd33de4e4859a",
        "domain": "gemara_yerushalmi",
        "reference": "Jerusalem Talmud Terumot 11:4:3",
        "expected_version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
        "expected_license": "CC-BY",
        "expected_source_text_sha256": "98a9f5e65565272974af7c0e207229eb2d510550f96f5729df7816d9316b8dcc"
    },
    {
        "source_id": "gemara_yerushalmi-6999f28370d328260dc0",
        "domain": "gemara_yerushalmi",
        "reference": "Jerusalem Talmud Sukkah 2:7:1",
        "expected_version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
        "expected_license": "CC-BY",
        "expected_source_text_sha256": "2656a731302523c313a7c4c79f27fb990d10b6fd6f2c02954a0b85d3a23e0cb7"
    },
    {
        "source_id": "gemara_yerushalmi-96b8fa495c67294126ae",
        "domain": "gemara_yerushalmi",
        "reference": "Jerusalem Talmud Pesachim 6:1:16",
        "expected_version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
        "expected_license": "CC-BY",
        "expected_source_text_sha256": "220c1000e64eb8642365cd07cd3fc60d4b473a5c6f0a60f8ff2297130a90413f"
    },
    {
        "source_id": "gemara_yerushalmi-0cea43ba30caedb73342",
        "domain": "gemara_yerushalmi",
        "reference": "Jerusalem Talmud Bava Kamma 5:2:2",
        "expected_version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
        "expected_license": "CC-BY",
        "expected_source_text_sha256": "990933a17740326f99c0681f022f70d12fa068da5264153a1577e25a0dbfd0ae"
    },
    {
        "source_id": "shulchan_aruch-8b59fda9120fb9e9f49d",
        "domain": "shulchan_aruch",
        "reference": "Shulchan Arukh, Orach Chayim 117:4",
        "expected_version_title": "Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893",
        "expected_license": "Public Domain",
        "expected_source_text_sha256": "30cb1126119e55ace3d01988c91cff3efa55bfbef7e833c170273330639a2513"
    },
    {
        "source_id": "gemara_bavli-86c745d083600e77c26b",
        "domain": "gemara_bavli",
        "reference": "Bava Metzia 27a:1",
        "expected_version_title": "Wikisource Talmud Bavli",
        "expected_license": "CC-BY-SA",
        "expected_source_text_sha256": "86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766"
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


def _flatten_text(value: Any) -> str:
    """Flatten a v3 segment payload for hashing without retaining the text."""
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "".join(_flatten_text(item) for item in value)
    return ""


def _text_shape(value: Any) -> dict[str, Any]:
    """Describe response structure without storing the source text."""
    if isinstance(value, str):
        return {"type": "string", "character_count": len(value)}
    if isinstance(value, list):
        children = [_text_shape(item) for item in value]
        return {
            "type": "list",
            "item_count": len(value),
            "child_types": [item["type"] for item in children],
            "child_character_counts": [item.get("character_count") for item in children],
        }
    return {"type": type(value).__name__}


def _text_leaf_hashes(value: Any, path: str = "text") -> list[dict[str, Any]]:
    """Return hashes for leaf strings; never return their content."""
    if isinstance(value, str):
        return [{
            "path": path,
            "character_count": len(value),
            "sha256": hashlib.sha256(value.encode("utf-8")).hexdigest(),
        }]
    if isinstance(value, list):
        result = []
        for index, item in enumerate(value):
            result.extend(_text_leaf_hashes(item, f"{path}[{index}]"))
        return result
    return []


def _single_text_leaf(value: Any) -> str | None:
    """Mirror the project's source verifier: only one unambiguous text leaf is valid."""
    leaves: list[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, str):
            leaves.append(node)
        elif isinstance(node, list):
            for child in node:
                walk(child)

    walk(value)
    return leaves[0] if len(leaves) == 1 else None


def _normalise_source_text(value: str) -> str:
    """Match the canonical verifier: NFC + whitespace folding; preserve Hebrew marks."""
    return " ".join(unicodedata.normalize("NFC", str(value)).split())


def _load_queued_source_texts() -> dict[str, dict[str, Any]]:
    """Read the existing source-preservation queue as the expected comparison text."""
    queue_path = (
        Path(__file__).resolve().parents[1]
        / "sentence_learning"
        / "validated_pending_source_approval_queue.jsonl"
    )
    if not queue_path.is_file():
        raise FileNotFoundError("Validated pending source approval queue is missing.")
    result: dict[str, dict[str, Any]] = {}
    for line_number, raw in enumerate(queue_path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        record = json.loads(raw)
        source_id = record.get("source_id")
        source_text = record.get("source_text")
        source_sha = record.get("source_text_sha256")
        if not isinstance(source_id, str) or not isinstance(source_text, str):
            continue
        calculated = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
        if isinstance(source_sha, str) and calculated != source_sha:
            raise ValueError(f"Queue source text SHA-256 mismatch at line {line_number}.")
        result[source_id] = {
            "source_text_sha256": calculated,
            "source_text": source_text,
            "queue_file": "validated_pending_source_approval_queue.jsonl",
        }

    # Genesis 1:3 has a separate preservation-review record rather than a row
    # in the 20-row validated approval queue. Include it only under its explicit
    # source alias; the expected target SHA is checked again before each request.
    supplemental_path = (
        Path(__file__).resolve().parents[1]
        / "sentence_learning"
        / "pending_source_preservation_reviews.jsonl"
    )
    if supplemental_path.is_file():
        for line_number, raw in enumerate(supplemental_path.read_text(encoding="utf-8").splitlines(), 1):
            if not raw.strip():
                continue
            record = json.loads(raw)
            source_id = record.get("source_id")
            source_text = record.get("source_text")
            if isinstance(source_id, str) and isinstance(source_text, str):
                result[source_id] = {
                    "source_text_sha256": hashlib.sha256(source_text.encode("utf-8")).hexdigest(),
                    "source_text": source_text,
                    "queue_file": "pending_source_preservation_reviews.jsonl",
                }

    # The original Wikisource Bava Metzia row has a separately preserved
    # comparison witness in the NLI review file. This is used only as the
    # comparator text for the already-pinned Wikisource source hash; it does
    # not inherit or expand the NLI Slavuta permission.
    nli_approval_path = (
        Path(__file__).resolve().parent
        / "NLI_SLAVUTA_BAVA_METZIA_27A1_TRAINING_AUTHORIZATION_2027-01-01.json"
    )
    if nli_approval_path.is_file():
        approval = json.loads(nli_approval_path.read_text(encoding="utf-8"))
        provenance = approval.get("text_provenance") or {}
        comparison_text = provenance.get("quote_normalized_comparison_text")
        comparison_sha = provenance.get("comparison_text_sha256")
        if isinstance(comparison_text, str) and isinstance(comparison_sha, str):
            calculated = hashlib.sha256(comparison_text.encode("utf-8")).hexdigest()
            if calculated != comparison_sha:
                raise ValueError("NLI comparison witness SHA-256 does not match its own record.")
            result["gemara_bavli-86c745d083600e77c26b"] = {
                "source_text_sha256": calculated,
                "source_text": comparison_text,
                "queue_file": "NLI Slavuta authorization comparison witness (Wikisource version only)",
                "permission_scope_note": "Text comparator only; NLI source permission is not transferred to the original Wikisource row.",
            }
    return result


def _fetch_exact_text_hash(
    reference: str,
    expected_version_title: str,
    expected_source_sha256: str,
    registered_source_text: str,
) -> dict[str, Any]:
    """Use the same exact-segment query and normalizer as the project source verifier."""
    query = {
        "version": "hebrew|" + expected_version_title,
        "return_format": "text_only",
        "fill_in_missing_segments": "0",
    }
    url = (
        "https://www.sefaria.org/api/v3/texts/"
        + quote(reference, safe="")
        + "?"
        + urlencode(query)
    )
    registered_raw_sha = hashlib.sha256(registered_source_text.encode("utf-8")).hexdigest()
    if registered_raw_sha != expected_source_sha256:
        raise ValueError("Validated queue source text does not match the pinned source-text SHA-256.")
    registered_normalised = _normalise_source_text(registered_source_text)
    registered_normalised_sha = hashlib.sha256(registered_normalised.encode("utf-8")).hexdigest()
    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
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
                item for item in versions
                if isinstance(item, dict) and item.get("versionTitle") == expected_version_title
            ]
            if len(matches) != 1:
                return {
                    "request_url": url,
                    "http_status": response.status,
                    "response_sha256": hashlib.sha256(raw).hexdigest(),
                    "exact_version_returned": False,
                    "matching_version_count": len(matches),
                    "text_sha256": None,
                    "expected_text_sha256": expected_source_sha256,
                    "hash_matches_registered_source_text": False,
                    "text_character_count": None,
                }
            raw_text_value = matches[0].get("text")
            text_value = _single_text_leaf(raw_text_value)
            leaf_hashes = _text_leaf_hashes(raw_text_value)
            response_sha = hashlib.sha256(raw).hexdigest()
            if text_value is None:
                return {
                    "request_url": url,
                    "http_status": response.status,
                    "response_sha256": response_sha,
                    "exact_version_returned": True,
                    "matching_version_count": 1,
                    "text_leaf_count": len(leaf_hashes),
                    "text_sha256": None,
                    "expected_text_sha256": expected_source_sha256,
                    "hash_matches_registered_source_text": False,
                    "normalized_text_matches_registered_source": False,
                    "text_character_count": None,
                    "text_structure": _text_shape(raw_text_value),
                    "leaf_text_hashes": leaf_hashes,
                    "error": "Sefaria did not return one unambiguous text leaf.",
                }
            text_hash = hashlib.sha256(text_value.encode("utf-8")).hexdigest()
            normalized_text = _normalise_source_text(text_value)
            normalized_text_sha = hashlib.sha256(normalized_text.encode("utf-8")).hexdigest()
            normalized_text_matches = normalized_text == registered_normalised
            return {
                "request_url": url,
                "http_status": response.status,
                "response_sha256": response_sha,
                "exact_version_returned": True,
                "matching_version_count": 1,
                "version_title": matches[0].get("versionTitle"),
                "version_source": matches[0].get("versionSource"),
                "license": matches[0].get("license"),
                "language": matches[0].get("language"),
                "text_sha256": text_hash,
                "expected_text_sha256": expected_source_sha256,
                "hash_matches_registered_source_text": text_hash == expected_source_sha256,
                "text_character_count": len(text_value),
                "registered_text_character_count": len(registered_source_text),
                "normalized_text_sha256": normalized_text_sha,
                "registered_normalized_text_sha256": registered_normalised_sha,
                "normalized_text_matches_registered_source": normalized_text_matches,
                "text_structure": _text_shape(raw_text_value),
                "leaf_text_hashes": leaf_hashes,
                "any_leaf_matches_registered_source_text": any(
                    item["sha256"] == expected_source_sha256 for item in leaf_hashes
                ),
            }
    except HTTPError as exc:
        body = exc.read()
        return {
            "request_url": url,
            "http_status": exc.code,
            "response_sha256": hashlib.sha256(body).hexdigest(),
            "exact_version_returned": False,
            "matching_version_count": 0,
            "text_sha256": None,
            "expected_text_sha256": expected_source_sha256,
            "hash_matches_registered_source_text": False,
            "text_character_count": None,
            "error": f"HTTP {exc.code}",
        }
    except (URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return {
            "request_url": url,
            "http_status": None,
            "response_sha256": None,
            "exact_version_returned": False,
            "matching_version_count": 0,
            "text_sha256": None,
            "expected_text_sha256": expected_source_sha256,
            "hash_matches_registered_source_text": False,
            "text_character_count": None,
            "error": f"{type(exc).__name__}: {exc}",
        }


def build_report() -> dict[str, Any]:
    queued_sources = _load_queued_source_texts()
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
        exact_text_probe = None
        if len(exact_title_matches) == 1 and target.get("expected_source_text_sha256"):
            queued = queued_sources.get(target["source_id"])
            if queued is None and target["source_id"] == "tanakh-genesis-1-3-additional-20261224":
                queued = queued_sources.get("torah-genesis-1-3")
            if not isinstance(queued, dict):
                raise ValueError(f"Source preservation text is missing for {target['source_id']}.")
            if queued["source_text_sha256"] != target["expected_source_text_sha256"]:
                raise ValueError(
                    f"Source preservation queue SHA differs from pinned SHA for {target['source_id']} "
                    f"(queue={queued.get('queue_file')})."
                )
            exact_text_probe = _fetch_exact_text_hash(
                target["reference"],
                target["expected_version_title"],
                target["expected_source_text_sha256"],
                queued["source_text"],
            )
        results.append({
            **target,
            **response,
            "exact_version_title_match_count": len(exact_title_matches),
            "exact_version_title_license_match_count": len(exact_title_license_matches),
            "expected_title_candidate_matches": candidate_metadata_matches,
            "exact_text_probe": exact_text_probe,
            "decision_effect": "evidence_only_no_rights_decision_or_training_permission_changed",
        })
        if index < len(TARGETS) - 1:
            time.sleep(0.15)

    counts = {
        "targets": len(results),
        "http_success": sum(1 for item in results if item.get("http_status") == 200),
        "exact_version_title_found": sum(1 for item in results if item.get("exact_version_title_match_count", 0) > 0),
        "exact_title_and_expected_license_match": sum(1 for item in results if item.get("exact_version_title_license_match_count", 0) > 0),
        "exact_text_hash_probe_success": sum(1 for item in results if (item.get("exact_text_probe") or {}).get("http_status") == 200),
        "exact_text_hash_match_registered": sum(1 for item in results if (item.get("exact_text_probe") or {}).get("hash_matches_registered_source_text") is True),
        "exact_text_normalized_match_registered": sum(1 for item in results if (item.get("exact_text_probe") or {}).get("normalized_text_matches_registered_source") is True),
        "exact_text_single_leaf_verified": sum(1 for item in results if (item.get("exact_text_probe") or {}).get("text_sha256") is not None),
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
        "exact_text_checks_persist_only_hash_and_character_count": True,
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
