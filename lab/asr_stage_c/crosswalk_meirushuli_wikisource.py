#!/usr/bin/env python3
"""Metadata-only exact filename -> Wikisource transcript-label crosswalk.

Reads the existing Meirushuli candidate metadata JSONL and fetches only
Wikisource page wikitext/revision metadata. It never requests Commons file URLs,
audio bytes, or stores transcript text. All rights/training decisions stay pending.
"""
from __future__ import annotations

import argparse
import json
import re
import time
import unicodedata
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://he.wikisource.org/w/api.php"
USER_AGENT = (
    "TorahEditorWikisourceMetadataCrosswalk/1.0 "
    "(https://github.com/kerenliron123-collab/GemachStationBuild; metadata only)"
)
AUDIO_EXT = re.compile(r"\.(?:ogg|oga|wav|mp3|flac|opus|m4a|aac|wma)$", re.I)


def norm(value: str) -> str:
    value = unicodedata.normalize("NFKC", value or "")
    value = AUDIO_EXT.sub("", value)
    value = re.sub(r"^(?:file|קובץ):\s*", "", value, flags=re.I)
    value = value.replace("_", " ")
    return re.sub(r"\s+", " ", value).strip().casefold()


def page_text(page: dict) -> tuple[str, int | None, str | None, str | None]:
    revisions = page.get("revisions") or []
    if not revisions:
        return "", None, None, None
    revision = revisions[0]
    main = (revision.get("slots") or {}).get("main") or {}
    content = main.get("content")
    if content is None:
        content = revision.get("content") or ""
    return str(content), revision.get("revid"), revision.get("timestamp"), page.get("title")


def match_candidate(row: dict, wikitext: str) -> dict:
    filename = norm(row.get("name") or row.get("title") or "")
    source = norm(row.get("source_as_listed") or "")
    body = norm(wikitext)
    filename_pos = body.find(filename) if filename else -1
    source_pos = body.find(source) if source else -1
    found = filename_pos >= 0
    # The inspected Wikisource format places "תמלול" immediately after the
    # filename/incipit. A page-wide marker is deliberately not sufficient.
    marker = found and "תמלול" in body[
        filename_pos + len(filename):filename_pos + len(filename) + 100
    ]
    return {
        "filename_stem_match": found,
        "transcript_marker_near_filename": bool(marker),
        "source_label_match": source_pos >= 0,
        "match_status": (
            "exact_filename_plus_transcript_marker" if marker else
            "exact_filename_without_nearby_marker" if found else
            "source_label_only" if source_pos >= 0 else "no_match"
        ),
        "page_unreviewed_marker_present": "לא בדוק" in wikitext,
    }


def request_json(params: dict, retries: int = 5) -> dict:
    request_params = {
        **params, "format": "json", "formatversion": "2", "maxlag": "5"
    }
    data = urlencode(request_params).encode("utf-8")
    request = Request(
        API,
        data=data,
        headers={
            "User-Agent": USER_AGENT,
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )
    for attempt in range(retries + 1):
        try:
            with urlopen(request, timeout=60) as response:
                result = json.loads(response.read().decode("utf-8"))
            if result.get("error"):
                raise RuntimeError("wikisource_api_error:" + str(result["error"]))
            return result
        except HTTPError as exc:
            if exc.code in (429, 503) and attempt < retries:
                delay = float(
                    exc.headers.get("Retry-After", 0) or (5 * (2 ** attempt))
                )
                print(f"Wikisource HTTP {exc.code}; backoff {delay:.1f}s", flush=True)
                time.sleep(delay)
                continue
            raise RuntimeError(f"wikisource_http_{exc.code}") from exc
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            if attempt < retries:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"wikisource_request_failed:{exc}") from exc
    raise RuntimeError("wikisource_retries_exhausted")


def fetch_site_rights() -> dict:
    payload = request_json({
        "action": "query", "meta": "siteinfo", "siprop": "general"
    })
    general = payload.get("query", {}).get("general", {})
    return {
        "site_rights": general.get("rights"),
        "site_rights_url": general.get("rightsurl"),
    }


def fetch_pages(
    titles: list[str], batch_size: int, sleep_seconds: float
) -> tuple[dict[str, dict], dict[str, str]]:
    pages_by_title: dict[str, dict] = {}
    redirects: dict[str, str] = {}
    for start in range(0, len(titles), batch_size):
        batch = titles[start:start + batch_size]
        payload = request_json({
            "action": "query",
            "titles": "|".join(batch),
            "redirects": "1",
            "prop": "info|revisions",
            "rvprop": "ids|timestamp|content",
            "rvslots": "main",
        })
        query = payload.get("query", {})
        for redirect in query.get("redirects", []) or []:
            redirects[redirect.get("from", "")] = redirect.get("to", "")
        for page in query.get("pages", []) or []:
            pages_by_title[page.get("title", "")] = page
        if sleep_seconds and start + batch_size < len(titles):
            time.sleep(sleep_seconds)
        print(
            f"Fetched page metadata {min(start + batch_size, len(titles))}/{len(titles)}",
            flush=True,
        )
    return pages_by_title, redirects


def run(
    input_path: Path,
    output_dir: Path,
    batch_size: int = 10,
    sleep_seconds: float = 1.0,
) -> dict:
    rows = [
        json.loads(line)
        for line in input_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    candidates = []
    page_titles = set()
    for row in rows:
        usages = row.get("wikisource_candidate_usages") or []
        subpage = next(
            (
                use for use in usages
                if str(use.get("title", "")).startswith("משתמש:מאירושולי/")
            ),
            None,
        )
        if subpage:
            candidates.append({
                "row": row,
                "page_title": subpage.get("title", ""),
                "page_url": subpage.get("url", ""),
            })
            page_titles.add(subpage.get("title", ""))

    rights = fetch_site_rights()
    pages, redirects = fetch_pages(
        sorted(page_titles), batch_size=batch_size, sleep_seconds=sleep_seconds
    )
    aliases = {title: title for title in pages}
    aliases.update(redirects)

    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "meirushuli_wikisource_text_crosswalk.jsonl"
    counts: dict[str, int] = {}

    with output_path.open("w", encoding="utf-8") as handle:
        for item in candidates:
            row = item["row"]
            original_title = item["page_title"]
            canonical_title = aliases.get(original_title, original_title)
            page = pages.get(canonical_title) or pages.get(original_title) or {}
            wikitext, revision_id, timestamp, returned_title = page_text(page)
            match = match_candidate(row, wikitext)
            status = (
                match["match_status"] if wikitext else
                "page_missing_or_no_revision" if page.get("missing") else
                "page_content_unavailable"
            )
            counts[status] = counts.get(status, 0) + 1
            result = {
                "candidate_file_title": row.get("commons_file_title"),
                "commons_sha1": row.get("sha1"),
                "commons_file_page_url": row.get("commons_file_page_url"),
                "wikisource_page_title": returned_title or canonical_title,
                "wikisource_page_url": item["page_url"],
                "wikisource_pageid": page.get("pageid"),
                "wikisource_revision_id": revision_id,
                "wikisource_revision_timestamp": timestamp,
                **rights,
                **match,
                "match_status": status,
                "audio_payload_downloaded": False,
                "local_audio_sha256": None,
                "audio_rights_review_status": (
                    "cc0_metadata_observed_pending_project_review"
                ),
                "text_rights_review_status": "pending_separate_text_rights_review",
                "training_approval": "not_approved",
            }
            handle.write(json.dumps(result, ensure_ascii=False) + "\n")

    report = {
        "input_candidate_rows": len(rows),
        "candidate_rows_with_author_subpage": len(candidates),
        "unique_author_subpages_requested": len(page_titles),
        "pages_returned": len(pages),
        "redirect_count": len(redirects),
        "status_counts": counts,
        "site_rights": rights.get("site_rights"),
        "site_rights_url": rights.get("site_rights_url"),
        "audio_payloads_downloaded": 0,
        "transcript_text_persisted": False,
        "rights_approved": 0,
        "training_approved": 0,
        "output": output_path.name,
    }
    (output_dir / "meirushuli_wikisource_crosswalk_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--batch-size", type=int, default=10)
    parser.add_argument("--sleep-seconds", type=float, default=1.0)
    args = parser.parse_args()
    if not 1 <= args.batch_size <= 20 or args.sleep_seconds < 0:
        raise SystemExit("batch-size must be 1..20 and sleep-seconds >=0")
    report = run(
        args.input, args.output_dir, args.batch_size, args.sleep_seconds
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
