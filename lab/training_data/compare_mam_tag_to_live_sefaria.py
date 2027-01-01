#!/usr/bin/env python3
"""Compare five MAM source segments in a pinned Sefaria CSV tag with live Sefaria.

The report contains metadata, hashes, lengths and match flags only. It never
writes or prints Torah passage text. No training data, split or model is read.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import subprocess
import time
import unicodedata
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser

USER_AGENT = "TorahSourceRightsAudit/1.0 (metadata and text-hash comparison)"
ROBOTS_URL = "https://www.sefaria.org/robots.txt"
SEFARIA_API = "https://www.sefaria.org/api/v3/texts/"
TAG = "mam-for-sefaria-2026-12-14"
TAG_OBJECT_SHA = "21df13d1ad423f5342a15f0d652b88e4a189b0e6"
TAG_COMMIT_SHA = "f883a439325ababfbb2b5d7d5eaba317b8f0cecb"
EXPECTED_VERSION_TITLE = "Miqra according to the Masorah"
EXPECTED_LICENSE = "CC-BY-SA"
MIN_REQUEST_INTERVAL_SECONDS = 1.05

TARGETS = [
    {"source_id":"tanakh-d898ea63697883bb01a8","reference":"Genesis 31:39","csv":"Genesis.csv","index_title":"Genesis","domain":"tanakh"},
    {"source_id":"tanakh-genesis-1-3-additional-20261224","reference":"Genesis 1:3","csv":"Genesis.csv","index_title":"Genesis","domain":"tanakh"},
    {"source_id":"tanakh-f0dc58c811cecc5be9c1","reference":"Isaiah 11:14","csv":"Isaiah.csv","index_title":"Isaiah","domain":"tanakh"},
    {"source_id":"tanakh-93f55d26fbecc1ba3654","reference":"Jeremiah 38:10","csv":"Jeremiah.csv","index_title":"Jeremiah","domain":"tanakh"},
    {"source_id":"tanakh-75c8b23f534463c7b0c9","reference":"Ezekiel 27:11","csv":"Ezekiel.csv","index_title":"Ezekiel","domain":"tanakh"},
]
EXPECTED_SOURCE_HASHES = {
    "tanakh-d898ea63697883bb01a8":"158c63c167d742e8d63b2cc7b94439c8e9c3a49e3d83e8853d7cbbc5eba5ec13",
    "tanakh-genesis-1-3-additional-20261224":"15da9f05ea03b1fbc8f4414eca91856d9951bd98efb5de14cc731fd2bab4a044",
    "tanakh-f0dc58c811cecc5be9c1":"b45519fee705f43140925df329a145a33180332a8090991f124c8fb2c7d7ca5c",
    "tanakh-93f55d26fbecc1ba3654":"0ed576fa8a922cf82f694dfe493862a5b020628a2b1cf1ac62523b3c4e114030",
    "tanakh-75c8b23f534463c7b0c9":"f4aef05aa831b516e1a651b4b26d05e32fec9dd881435fd0545167ee456d3dc7",
}


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in {"br", "p", "div"}:
            self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"p", "div"}:
            self.parts.append(" ")


def normalize(value: str) -> str:
    """Project normalizer: NFC and whitespace collapse; keep all Hebrew marks."""
    return " ".join(unicodedata.normalize("NFC", value).split())


def html_to_text(value: str) -> str:
    parser = _TextExtractor()
    parser.feed(value)
    parser.close()
    return html.unescape("".join(parser.parts))


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def single_text_leaf(value: Any) -> str | None:
    leaves: list[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, str):
            leaves.append(node)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(value)
    return leaves[0] if len(leaves) == 1 else None


def verify_snapshot_identity(head_sha: str, tag_object_sha: str, peeled_sha: str) -> None:
    if head_sha != TAG_COMMIT_SHA:
        raise ValueError(f"MAM checkout commit mismatch: {head_sha}")
    if tag_object_sha != TAG_OBJECT_SHA:
        raise ValueError(f"MAM tag object mismatch: {tag_object_sha}")
    if peeled_sha != TAG_COMMIT_SHA:
        raise ValueError(f"MAM tag does not peel to the pinned commit: {peeled_sha}")


def load_csv_segment(mam_root: Path, target: dict[str, str]) -> dict[str, Any]:
    path = mam_root / "MAM-for-Sefaria" / "csv" / target["csv"]
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.reader(stream))
    headers = {}
    for row in rows[:5]:
        if len(row) >= 2:
            headers[row[0]] = row[1]
    matches = [row for row in rows[5:] if len(row) >= 2 and row[0] == target["reference"]]
    if len(matches) != 1:
        raise ValueError(f"CSV row count for {target['reference']}: {len(matches)}")
    raw_text = matches[0][1]
    plain_text = html_to_text(raw_text)
    return {
        "csv_path": f"MAM-for-Sefaria/csv/{target['csv']}",
        "csv_raw_sha256": sha256(raw_text),
        "csv_raw_characters": len(raw_text),
        "csv_html_text_sha256": sha256(plain_text),
        "csv_html_text_characters": len(plain_text),
        "csv_version_title": headers.get("Version Title"),
        "csv_language": headers.get("Language"),
        "csv_version_source": headers.get("Version Source"),
        "csv_version_notes_sha256": sha256(headers.get("Version Notes", "")),
        "_raw_text": raw_text,
        "_plain_text": plain_text,
    }


def _load_registered_texts(repo_root: Path) -> dict[str, str]:
    paths = [
        repo_root / "lab" / "sentence_learning" / "validated_pending_source_approval_queue.jsonl",
        repo_root / "lab" / "sentence_learning" / "pending_source_preservation_reviews.jsonl",
    ]
    result: dict[str, str] = {}
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(f"Required preserved-source file is missing: {path.name}")
        for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            item = json.loads(line)
            source_id = item.get("source_id")
            text_value = item.get("source_text")
            if (
                source_id in EXPECTED_SOURCE_HASHES
                or source_id == "torah-genesis-1-3"
            ) and isinstance(text_value, str):
                actual = sha256(text_value)
                expected_id = (
                    "tanakh-genesis-1-3-additional-20261224"
                    if source_id == "torah-genesis-1-3"
                    else source_id
                )
                expected = EXPECTED_SOURCE_HASHES[expected_id]
                if actual != expected:
                    raise ValueError(f"Preserved source text SHA mismatch for {source_id} at {path.name}:{line_number}")
                result[source_id] = text_value
    # Genesis 1:3 is stored under its original preservation-review ID.
    # The candidate queue uses a separate dated alias; map it only after the
    # exact source-text SHA-256 matches the pinned expected hash.
    genesis_review_id = "torah-genesis-1-3"
    genesis_candidate_id = "tanakh-genesis-1-3-additional-20261224"
    if genesis_review_id in result and genesis_candidate_id not in result:
        preserved = result[genesis_review_id]
        if preserved["source_text_sha256"] != EXPECTED_SOURCE_HASHES[genesis_candidate_id]:
            raise ValueError("Genesis 1:3 preservation-review text does not match the pinned candidate SHA-256.")
        result[genesis_candidate_id] = {
            **preserved,
            "queue_file": "pending_source_preservation_reviews.jsonl",
            "source_id_alias": genesis_review_id,
        }

    missing = sorted(set(EXPECTED_SOURCE_HASHES) - set(result))
    if missing:
        raise ValueError("Missing preserved source text for: " + ", ".join(missing))
    return result


class PoliteSefariaClient:
    def __init__(self) -> None:
        self.robots = RobotFileParser()
        self.last_request_at = 0.0
        self.robots_sha256: str | None = None

    def initialize(self) -> None:
        request = Request(ROBOTS_URL, headers={"User-Agent": USER_AGENT}, method="GET")
        with urlopen(request, timeout=25) as response:
            raw = response.read()
        self.robots_sha256 = hashlib.sha256(raw).hexdigest()
        self.robots.set_url(ROBOTS_URL)
        self.robots.parse(raw.decode("utf-8", errors="replace").splitlines())
        self.last_request_at = time.monotonic()

    def get_json(self, url: str) -> tuple[dict[str, Any], int, str]:
        if self.robots_sha256 is None:
            raise RuntimeError("robots.txt must be read before Sefaria API access")
        if not self.robots.can_fetch(USER_AGENT, url):
            raise PermissionError("robots.txt does not permit this API request")
        delay = MIN_REQUEST_INTERVAL_SECONDS - (time.monotonic() - self.last_request_at)
        if delay > 0:
            time.sleep(delay)
        request = Request(
            url,
            headers={"Accept":"application/json","User-Agent":USER_AGENT},
            method="GET",
        )
        with urlopen(request, timeout=30) as response:
            raw = response.read()
            status = response.status
        self.last_request_at = time.monotonic()
        return json.loads(raw.decode("utf-8")), status, hashlib.sha256(raw).hexdigest()


def compare_one(
    client: PoliteSefariaClient,
    mam_root: Path,
    target: dict[str, str],
    registered_text: str,
) -> dict[str, Any]:
    csv_info = load_csv_segment(mam_root, target)
    expected_title = csv_info["csv_version_title"]
    if expected_title != EXPECTED_VERSION_TITLE:
        raise ValueError(f"Unexpected CSV version title for {target['reference']}: {expected_title}")
    if csv_info["csv_language"] != "he":
        raise ValueError(f"Unexpected CSV language for {target['reference']}")
    api_url = (
        SEFARIA_API + quote(target["reference"], safe="") + "?"
        + urlencode({
            "version":"hebrew|" + expected_title,
            "return_format":"text_only",
            "fill_in_missing_segments":"0",
        })
    )
    payload, status, response_sha = client.get_json(api_url)
    versions = payload.get("versions", []) if isinstance(payload, dict) else []
    matching = [
        v for v in versions
        if isinstance(v, dict) and v.get("versionTitle") == expected_title
    ]
    result: dict[str, Any] = {
        "source_id": target["source_id"],
        "reference": target["reference"],
        "csv_path": csv_info["csv_path"],
        "csv_raw_sha256": csv_info["csv_raw_sha256"],
        "csv_raw_characters": csv_info["csv_raw_characters"],
        "csv_html_text_sha256": csv_info["csv_html_text_sha256"],
        "csv_html_text_characters": csv_info["csv_html_text_characters"],
        "csv_version_title": csv_info["csv_version_title"],
        "csv_language": csv_info["csv_language"],
        "csv_version_source": csv_info["csv_version_source"],
        "csv_version_notes_sha256": csv_info["csv_version_notes_sha256"],
        "api_http_status": status,
        "api_response_sha256": response_sha,
        "exact_version_match_count": len(matching),
        "expected_source_text_sha256": EXPECTED_SOURCE_HASHES[target["source_id"]],
        "registered_source_text_sha256": sha256(registered_text),
        "registered_source_text_characters": len(registered_text),
    }
    if len(matching) != 1:
        result.update({
            "status":"exact_version_not_unique",
            "live_text_sha256":None,
            "live_text_characters":None,
            "csv_matches_live_after_html_extraction":False,
            "csv_matches_registered_after_html_extraction":
                normalize(csv_info["_plain_text"]) == normalize(registered_text),
            "live_matches_registered":False,
        })
        return result
    version = matching[0]
    text_value = single_text_leaf(version.get("text"))
    result.update({
        "live_version_title":version.get("versionTitle"),
        "live_version_source":version.get("versionSource"),
        "live_license":version.get("license"),
        "live_language":version.get("language"),
        "live_version_source_matches_csv":version.get("versionSource") == csv_info["csv_version_source"],
        "live_license_matches_expected":str(version.get("license") or "").strip().lower() == EXPECTED_LICENSE.lower(),
    })
    if text_value is None:
        result.update({
            "status":"live_text_not_single_leaf",
            "live_text_sha256":None,
            "live_text_characters":None,
            "csv_matches_live_after_html_extraction":False,
            "csv_matches_registered_after_html_extraction":
                normalize(csv_info["_plain_text"]) == normalize(registered_text),
            "live_matches_registered":False,
        })
        return result
    live_norm = normalize(text_value)
    csv_raw_norm = normalize(csv_info["_raw_text"])
    csv_plain_norm = normalize(csv_info["_plain_text"])
    registered_norm = normalize(registered_text)
    result.update({
        "live_text_sha256":sha256(text_value),
        "live_text_characters":len(text_value),
        "live_normalized_text_sha256":sha256(live_norm),
        "csv_raw_vs_live_normalized_match":csv_raw_norm == live_norm,
        "csv_matches_live_after_html_extraction":csv_plain_norm == live_norm,
        "csv_matches_registered_after_html_extraction":csv_plain_norm == registered_norm,
        "live_matches_registered":live_norm == registered_norm,
        "status":"compared",
    })
    return result


def build_report(repo_root: Path, mam_root: Path, client: PoliteSefariaClient | None = None) -> dict[str, Any]:
    registered = _load_registered_texts(repo_root)
    api = client or PoliteSefariaClient()
    if api.robots_sha256 is None:
        api.initialize()
    rows=[]
    for target in TARGETS:
        try:
            rows.append(compare_one(api,mam_root,target,registered[target["source_id"]]))
        except HTTPError as exc:
            rows.append({"source_id":target["source_id"],"reference":target["reference"],"status":"http_error","http_status":exc.code})
        except (URLError, TimeoutError, UnicodeDecodeError, json.JSONDecodeError, OSError, ValueError, PermissionError) as exc:
            rows.append({"source_id":target["source_id"],"reference":target["reference"],"status":"probe_error","error":f"{type(exc).__name__}: {exc}"})
    return {
        "schema_version":"mam-tag-live-sefaria-comparison-v1",
        "recorded_at_utc":datetime.now(timezone.utc).isoformat(),
        "scope":"Five MAM Tanakh candidate verses; tagged CSV rows compared with the exact live Sefaria version and preserved pending source text.",
        "mam_snapshot":{
            "tag":TAG,
            "tag_object_sha":TAG_OBJECT_SHA,
            "peeled_commit_sha":TAG_COMMIT_SHA,
            "source_download_date":"2026-12-07",
            "release_notes":"https://github.com/bdenckla/MAM-basics/blob/mam-for-sefaria-2026-12-14/doc/mam-for-sefaria-release-notes-2026-12-14.md",
        },
        "sefaria_request":{
            "robots_url":ROBOTS_URL,
            "robots_sha256":api.robots_sha256,
            "endpoint":SEFARIA_API,
            "version_parameter":"hebrew|Miqra according to the Masorah",
            "return_format":"text_only",
            "fill_in_missing_segments":"0",
            "minimum_interval_seconds":MIN_REQUEST_INTERVAL_SECONDS,
        },
        "normalization":"NFC plus whitespace collapse only; all Hebrew niqqud, taamim, punctuation and other characters preserved. CSV HTML tags/entities are extracted before normalization; no text simplification.",
        "summary":{
            "targets":len(rows),
            "compared":sum(r.get("status")=="compared" for r in rows),
            "csv_live_matches":sum(r.get("csv_matches_live_after_html_extraction") is True for r in rows),
            "csv_registered_matches":sum(r.get("csv_matches_registered_after_html_extraction") is True for r in rows),
            "live_registered_matches":sum(r.get("live_matches_registered") is True for r in rows),
            "errors":sum(r.get("status") not in {"compared","exact_version_not_unique","live_text_not_single_leaf"} for r in rows),
        },
        "results":rows,
        "privacy_and_safety":{
            "passage_text_persisted":False,
            "passage_text_printed":False,
            "blind_accessed":False,
            "dataset_created":False,
            "training_authorized":False,
            "model_weights_changed":False,
        },
        "interpretation_limits":[
            "A match for these five verses establishes text equality for those segments only; it does not establish that all 39 CSV files were loaded.",
            "Even a five-for-five match does not replace Sefaria's import confirmation or prove the import event was sourced from the tag rather than a separately identical copy.",
            "This text comparison does not decide the legal treatment of CC-BY-SA 4.0 in model training or weight distribution.",
            "The exact Wikisource page revision IDs downloaded on 2026-12-07 still need to be pinned independently."
        ],
    }


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root",type=Path,required=True)
    parser.add_argument("--mam-root",type=Path,required=True)
    parser.add_argument("--expected-head",default=TAG_COMMIT_SHA)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    actual_head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=args.mam_root,text=True).strip()
    tag_object=subprocess.check_output(["git","rev-parse",f"refs/tags/{TAG}"],cwd=args.mam_root,text=True).strip()
    peeled=subprocess.check_output(["git","rev-parse",f"refs/tags/{TAG}^{{}}"],cwd=args.mam_root,text=True).strip()
    verify_snapshot_identity(actual_head,tag_object,peeled)
    if args.expected_head != TAG_COMMIT_SHA:
        raise ValueError("Caller expected-head pin does not match the reviewed tag commit.")
    report=build_report(args.repo_root,args.mam_root)
    report["mam_snapshot"]["actual_checkout_head"]=actual_head
    report["mam_snapshot"]["actual_tag_object_sha"]=tag_object
    report["mam_snapshot"]["tag_peeled_commit_sha"]=peeled
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report["summary"],ensure_ascii=False))
    for row in report["results"]:
        print(json.dumps({
            "reference":row.get("reference"),
            "status":row.get("status"),
            "csv_live_match":row.get("csv_matches_live_after_html_extraction"),
            "csv_registered_match":row.get("csv_matches_registered_after_html_extraction"),
            "live_registered_match":row.get("live_matches_registered"),
        },ensure_ascii=False))
    return 0 if report["summary"]["errors"]==0 else 1


if __name__=="__main__":
    raise SystemExit(main())
