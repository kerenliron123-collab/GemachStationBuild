#!/usr/bin/env python3
"""Read-only MediaWiki revision metadata probe for exact Torah source pages.

No page wikitext, HTML, OCR, or page images are fetched or persisted.
IP-address editors are redacted in the report; public account names remain
for license attribution review.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import ipaddress
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

API = "https://he.wikisource.org/w/api.php"
UA = "TorahSourceRightsAudit/1.0 (revision metadata only)"
MAX_REVISIONS_PER_PAGE = 500
PAGE_TARGETS = [
    {"source_group": "tanakh", "reference": "Genesis 31:39", "title": "בראשית לא/טעמים"},
    {"source_group": "tanakh", "reference": "Genesis 1:3", "title": "בראשית א/טעמים"},
    {"source_group": "tanakh", "reference": "Isaiah 11:14", "title": "ישעיהו יא/טעמים"},
    {"source_group": "tanakh", "reference": "Jeremiah 38:10", "title": "ירמיהו לח/טעמים"},
    {"source_group": "tanakh", "reference": "Ezekiel 27:11", "title": "יחזקאל כז/טעמים"},
    {"source_group": "bavli", "reference": "Yoma 38a:6", "title": "יומא לח א"},
    {"source_group": "bavli", "reference": "Berakhot 36b:17", "title": "ברכות לו ב"},
    {"source_group": "bavli", "reference": "Sanhedrin 7a:8", "title": "סנהדרין ז א"},
    {"source_group": "bavli", "reference": "Chullin 94a:7", "title": "חולין צד א"},
    {"source_group": "bavli", "reference": "Bava Metzia 27a:1", "title": "בבא מציעא כז א"},
]


def _is_ip(value: str) -> bool:
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def _clean_comment(value: str) -> str:
    value = re.sub(r"\s+", " ", value or "").strip()
    return value[:240]


def _default_fetcher(url: str) -> dict[str, Any]:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": UA, "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=45) as response:
        if getattr(response, "status", 200) != 200:
            raise RuntimeError(f"MediaWiki API HTTP {response.status}")
        return json.loads(response.read().decode("utf-8"))


def fetch_page_lineage(
    target: dict[str, str],
    fetcher: Callable[[str], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    fetch = fetcher or _default_fetcher
    title = target["title"]
    revisions: list[dict[str, Any]] = []
    continuation: dict[str, Any] = {}
    page_id = None
    normalized_title = title
    missing = False
    truncated = False
    request_count = 0

    while True:
        params: dict[str, str] = {
            "action": "query",
            "format": "json",
            "formatversion": "2",
            "prop": "revisions",
            "titles": title,
            "rvprop": "ids|timestamp|user|comment|size|sha1|flags",
            "rvdir": "newer",
            "rvlimit": "50",
        }
        params.update({key: str(value) for key, value in continuation.items()})
        url = API + "?" + urllib.parse.urlencode(params)
        payload = fetch(url)
        request_count += 1
        pages = (payload.get("query") or {}).get("pages") or []
        if not pages:
            raise ValueError(f"MediaWiki returned no page object for {title}")
        page = pages[0]
        page_id = page.get("pageid")
        normalized_title = page.get("title") or title
        missing = bool(page.get("missing"))
        if missing:
            break
        for rev in page.get("revisions") or []:
            raw_user = rev.get("user") or ""
            if rev.get("userhidden"):
                editor = "[hidden contributor]"
            elif _is_ip(raw_user):
                editor = "[IP editor redacted]"
            else:
                editor = raw_user or "[unknown editor]"
            if rev.get("commenthidden"):
                comment = "[hidden edit summary]"
            else:
                comment = _clean_comment(rev.get("comment") or "")
            revisions.append({
                "revid": rev.get("revid"),
                "parentid": rev.get("parentid"),
                "timestamp": rev.get("timestamp"),
                "editor": editor,
                "editor_is_bot_account": bool(rev.get("bot")) or "bot" in editor.lower(),
                "size_bytes": rev.get("size"),
                "sha1": rev.get("sha1"),
                "comment": comment,
            })
            if len(revisions) >= MAX_REVISIONS_PER_PAGE:
                truncated = True
                break
        if truncated:
            break
        continuation = payload.get("continue") or {}
        if not continuation:
            break

    editors: dict[str, int] = {}
    for rev in revisions:
        editors[rev["editor"]] = editors.get(rev["editor"], 0) + 1
    ordered = revisions
    return {
        **target,
        "page_title": normalized_title,
        "page_id": page_id,
        "page_url": "https://he.wikisource.org/wiki/" + urllib.parse.quote(normalized_title.replace(" ", "_")),
        "status": "page_missing" if missing else ("history_truncated_at_cap" if truncated else "history_retrieved"),
        "revision_count": len(ordered),
        "request_count": request_count,
        "oldest_revision": ordered[0] if ordered else None,
        "current_revision": ordered[-1] if ordered else None,
        "distinct_editor_count": len(editors),
        "editor_revision_counts": [
            {"editor": name, "revision_count": count}
            for name, count in sorted(editors.items(), key=lambda item: (-item[1], item[0]))
        ],
        "revision_metadata": ordered,
        "page_text_downloaded": False,
        "page_images_downloaded": False,
        "training_authorized": False,
        "dataset_created": False,
        "model_weights_changed": False,
    }


def build_report(
    targets: list[dict[str, str]] = PAGE_TARGETS,
    fetcher: Callable[[str], dict[str, Any]] | None = None,
    max_workers: int = 5,
) -> dict[str, Any]:
    results: list[dict[str, Any] | None] = [None] * len(targets)
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        futures = {
            pool.submit(fetch_page_lineage, target, fetcher): index
            for index, target in enumerate(targets)
        }
        for future in concurrent.futures.as_completed(futures):
            index = futures[future]
            try:
                results[index] = future.result()
            except Exception as exc:
                results[index] = {
                    **targets[index],
                    "page_title": targets[index]["title"],
                    "status": "probe_error",
                    "error": f"{type(exc).__name__}: {exc}",
                    "page_text_downloaded": False,
                    "page_images_downloaded": False,
                    "training_authorized": False,
                    "dataset_created": False,
                    "model_weights_changed": False,
                }
    records = [result for result in results if result is not None]
    return {
        "schema_version": "wikisource-revision-lineage-v1",
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "source": "Wikisource Hebrew MediaWiki API",
        "api_endpoint": API,
        "scope": "metadata-only revision history for exact Sefaria-linked pages",
        "revision_fields": ["revid", "parentid", "timestamp", "editor", "size_bytes", "sha1", "comment"],
        "privacy": "IP-address editors are redacted; no page content is downloaded.",
        "summary": {
            "targets": len(records),
            "history_retrieved": sum(r.get("status") == "history_retrieved" for r in records),
            "missing": sum(r.get("status") == "page_missing" for r in records),
            "truncated": sum(r.get("status") == "history_truncated_at_cap" for r in records),
            "errors": sum(r.get("status") == "probe_error" for r in records),
            "total_revisions": sum(r.get("revision_count", 0) for r in records),
        },
        "results": records,
        "interpretation_limits": [
            "Revision metadata and SHA-1 identify page revisions but do not prove that every contribution is independently licensed for model training.",
            "A page-level history cannot by itself identify the exact source passage layer extracted into the dataset.",
            "Bot edits and template changes may alter page markup without changing the underlying base text; each candidate still requires exact revision and layer comparison.",
            "CC-BY-SA attribution and ShareAlike obligations require a separate project-level review; this report grants no permission."
        ],
        "training_authorized": False,
        "dataset_created": False,
        "model_weights_changed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = build_report()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    for result in report["results"]:
        print(json.dumps({
            "reference": result.get("reference"),
            "title": result.get("page_title"),
            "status": result.get("status"),
            "revision_count": result.get("revision_count"),
            "oldest_revision": (result.get("oldest_revision") or {}).get("timestamp"),
            "current_revision": (result.get("current_revision") or {}).get("timestamp"),
        }, ensure_ascii=False))
    return 0 if report["summary"]["errors"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
