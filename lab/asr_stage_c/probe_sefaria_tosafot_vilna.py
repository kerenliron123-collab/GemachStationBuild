#!/usr/bin/env python3
"""Metadata-only Sefaria probe for the Vilna Edition Tosafot on Pesachim.

Fetches version metadata and candidate text refs only. It does not download
Meirushuli audio, persist the queried Hebrew text, or approve any training row.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

BASE = "https://www.sefaria.org/api"
INDEX = "Tosafot_on_Pesachim"
TARGET_REF = "ושורפו לפני הבירה"
CANDIDATE_FILE = "File:תוס_פסחים_3_מט_א_ושורפו_לפני_הבירה.ogg"
CANDIDATE_PAGE = "https://commons.wikimedia.org/wiki/File:%D7%AA%D7%95%D7%A1_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_3_%D7%9E%D7%98_%D7%90_%D7%95%D7%A9%D7%95%D7%A8%D7%A4%D7%95_%D7%9C%D7%A4%D7%A0%D7%99_%D7%94%D7%91%D7%99%D7%A8%D7%94.ogg"
WIKISOURCE_PAGE = "https://he.wikisource.org/wiki/משתמש:מאירושולי/ביאור:הל%22מ_פסחים_מט_א"
REFS = ["4", "5", "6", "10", "17"]
USER_AGENT = (
    "TorahEditorSefariaMetadataProbe/1.0 "
    "(https://github.com/kerenliron123-collab/GemachStationBuild; metadata-only)"
)


def get_json(url: str, timeout: int = 45) -> tuple[int, object]:
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urlopen(req, timeout=timeout) as response:
            return response.status, json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        try:
            body = exc.read().decode("utf-8", errors="replace")[:1000]
        except Exception:
            body = ""
        return exc.code, {"error": "http_error", "body_excerpt": body}
    except (URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return 0, {"error": type(exc).__name__, "message": str(exc)[:500]}


def walk_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from walk_strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from walk_strings(item)


def metadata_fields(payload: object) -> dict:
    if not isinstance(payload, dict):
        return {}
    fields = {}
    for key in (
        "ref", "title", "versionTitle", "versionSource", "license",
        "language", "lang", "status", "versionUrl", "priority", "heVersionTitle",
        "heVersionSource", "heLicense",
    ):
        if key in payload and isinstance(payload[key], (str, int, float, bool, type(None))):
            fields[key] = payload[key]
    return fields


def extract_vilna_pd_versions(index: str, payload: object) -> list[dict]:
    if not isinstance(payload, list):
        return []
    matches = []
    for item in payload:
        if not isinstance(item, dict):
            continue
        if item.get("language") != "he":
            continue
        if item.get("versionTitle") != "Vilna Edition":
            continue
        matches.append({
            "index": index,
            "versionTitle": item.get("versionTitle"),
            "language": item.get("language"),
            "versionSource": item.get("versionSource"),
            "license": item.get("license"),
            "status": item.get("status"),
            "rights_verified_as_public_domain": item.get("license") == "Public Domain",
        })
    return matches


def summarize_matches(probes: list[dict]) -> dict:
    """Collapse alternate URL notation when Sefaria returns the same canonical ref."""
    matches = [
        item for item in probes
        if item.get("http_status") == 200
        and item.get("candidate_anchor_found_in_returned_hebrew")
    ]
    by_canonical: dict[str, set[str]] = {}
    for item in matches:
        canonical = str(item.get("metadata", {}).get("ref") or item.get("requested_ref"))
        by_canonical.setdefault(canonical, set()).add(
            str(item.get("returned_hebrew_sha256") or "")
        )
    stable = [
        ref for ref, hashes in by_canonical.items()
        if len(hashes) == 1 and "" not in hashes
    ]
    return {
        "successful_ref_probes": sum(
            1 for item in probes if item.get("http_status") == 200
        ),
        "candidate_anchor_probe_rows": len(matches),
        "unique_canonical_candidate_refs": len(by_canonical),
        "matching_refs": stable,
        "notation_aliases_collapsed": len(matches) - len(by_canonical),
        "canonical_text_hash_consistent": len(by_canonical) == 1 and len(stable) == 1,
        "status": (
            "exact_candidate_ref_located"
            if len(stable) == 1 and len(by_canonical) == 1 else
            "multiple_candidate_refs_need_review"
            if len(by_canonical) > 1 else
            "no_exact_candidate_ref_located"
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sleep-seconds", type=float, default=0.5)
    args = parser.parse_args()
    if args.sleep_seconds < 0:
        raise SystemExit("sleep-seconds must be >=0")

    results = {
        "candidate": {
            "commons_file": CANDIDATE_FILE,
            "commons_file_page": CANDIDATE_PAGE,
            "commons_sha1_from_existing_inventory": "4946fb458b52ca7f3bc011f5fb11ff20fa54e1bc",
            "duration_seconds_from_existing_inventory": 111.12,
            "wikisource_page": WIKISOURCE_PAGE,
            "exact_wikisource_transcript_marker_seen": True,
        },
        "sefaria_index": INDEX,
        "version_endpoint": {},
        "ref_probes": [],
        "text_payload_persisted": False,
        "audio_payload_downloaded": False,
        "audio_rights_approved": False,
        "text_rights_approved": False,
        "training_approval": "not_approved",
    }

    results["tractate_version_licenses"] = {}
    tractate_indexes = [
        "Tosafot_on_Shabbat",
        "Tosafot_on_Eruvin",
        "Tosafot_on_Pesachim",
        "Tosafot_on_Berakhot",
    ]
    for index in tractate_indexes:
        versions_url = f"{BASE}/texts/versions/{quote(index, safe='_')}"
        status, payload = get_json(versions_url)
        entry = {
            "url": versions_url,
            "http_status": status,
            "payload_type": type(payload).__name__,
            "vilna_hebrew_versions": extract_vilna_pd_versions(index, payload),
        }
        if isinstance(payload, dict):
            entry["error"] = payload.get("error")
            entry["body_excerpt"] = payload.get("body_excerpt")
        results["tractate_version_licenses"][index] = entry
        if index == INDEX:
            results["version_endpoint"] = {
                **entry,
                "versions": [
                    {
                        key: item.get(key)
                        for key in (
                            "title", "versionTitle", "versionSource", "language",
                            "status", "license", "versionUrl", "priority",
                        )
                        if isinstance(item, dict) and key in item
                    }
                    for item in payload
                ] if isinstance(payload, list) else [],
            }
        if args.sleep_seconds:
            time.sleep(args.sleep_seconds)

    for section in REFS:
        for notation in ("dot", "colon"):
            if notation == "dot":
                ref = f"{INDEX}.49a.{section}"
            else:
                ref = f"{INDEX}.49a:{section}"
            path = quote(ref, safe="._:-")
            query = urlencode({"context": "0", "pad": "0", "commentary": "0"})
            url = f"{BASE}/texts/{path}?{query}"
            http_status, data = get_json(url)
            strings = list(walk_strings(data))
            hebrew_text = "\n".join(s for s in strings if re.search(r"[\u0590-\u05FF]", s))
            has_anchor = TARGET_REF in hebrew_text
            result = {
                "requested_ref": ref,
                "notation": notation,
                "url": url,
                "http_status": http_status,
                "payload_type": type(data).__name__,
                "metadata": metadata_fields(data),
                "candidate_anchor_found_in_returned_hebrew": has_anchor,
                "returned_hebrew_sha256": (
                    hashlib.sha256(hebrew_text.encode("utf-8")).hexdigest()
                    if hebrew_text else None
                ),
                "returned_hebrew_chars": len(hebrew_text),
                "payload_excerpt": (
                    str(data)[:250] if http_status != 200 else None
                ),
            }
            results["ref_probes"].append(result)
            if args.sleep_seconds:
                time.sleep(args.sleep_seconds)

    results["summary"] = summarize_matches(results["ref_probes"])

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(results["summary"], ensure_ascii=False, indent=2))
    print(json.dumps(results["version_endpoint"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
