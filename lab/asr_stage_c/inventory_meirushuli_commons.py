#!/usr/bin/env python3
"""Metadata-only inventory of Commons files whose latest uploader is מאירושולי.

Only MediaWiki API metadata is requested. This script never fetches original file
URLs, thumbnails, audio bytes, or transcodes. Rights and training decisions remain
fail-closed and pending individual review.
"""
from __future__ import annotations

import argparse
import json
import re
import time
from collections import Counter, defaultdict
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urlparse
from urllib.request import Request, urlopen

COMMONS_API = "https://commons.wikimedia.org/w/api.php"
USER_NAME = "מאירושולי"
USER_AGENT = (
    "TorahEditorMeirushuliMetadataInventory/1.0 "
    "(https://github.com/kerenliron123-collab/GemachStationBuild; metadata only)"
)
AUDIO_EXTENSIONS = {".oga", ".ogg", ".mp3", ".wav", ".flac", ".opus", ".m4a", ".aac", ".wma"}
TOSAFOT_RE = re.compile(r"תוס(?:פות)?", re.IGNORECASE)
TRACTATES = (
    "פסחים", "שבת", "ברכות", "עירובין", "סוכה", "ביצה", "ראש השנה",
    "תענית", "מגילה", "מועד קטן", "חגיגה", "יבמות", "כתובות", "נדרים",
    "נזיר", "סוטה", "גיטין", "קידושין", "בבא קמא", "בבא מציעא",
    "בבא בתרא", "סנהדרין", "מכות", "שבועות", "עבודה זרה", "הוריות",
    "זבחים", "מנחות", "חולין", "בכורות", "ערכין", "תמורה", "כריתות",
    "מעילה", "תמיד", "מידות", "קינים", "נדה",
)


class TextOnlyHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def html_to_text(value: Any) -> str:
    if value is None:
        return ""
    parser = TextOnlyHTMLParser()
    parser.feed(str(value))
    return re.sub(r"\s+", " ", " ".join(parser.parts)).strip()


def normalize_title_key(title: str) -> str:
    """Normalize MediaWiki file titles so underscore/space variants join."""
    value = title.replace("_", " ")
    return " ".join(value.split())


def retry_delay_seconds(retry_after: str | None, attempt: int) -> float:
    """Honor Retry-After; absent/invalid headers use Wikimedia's >=5s backoff guidance."""
    if retry_after:
        try:
            return max(0.0, float(retry_after))
        except ValueError:
            try:
                return max(0.0, parsedate_to_datetime(retry_after).timestamp() - time.time())
            except (TypeError, ValueError, OverflowError):
                pass
    return 5.0 * (2 ** attempt)


def request_json(url: str, params: dict[str, str]) -> dict[str, Any]:
    # maxlag makes this non-interactive metadata crawler yield when replicas lag.
    request_params = dict(params)
    request_params.setdefault("maxlag", "5")
    encoded_params = urlencode(request_params)
    full_url = url + "?" + encoded_params
    headers = {"User-Agent": USER_AGENT}
    # Commons returns HTTP 414 for large lists of Hebrew titles in a GET URL.
    # Keep ordinary requests on GET; send oversized read-only queries as form POST.
    if len(full_url) > 1800:
        request = Request(
            url,
            data=encoded_params.encode("ascii"),
            headers={**headers, "Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
    else:
        request = Request(full_url, headers=headers)
    for attempt in range(6):
        try:
            with urlopen(request, timeout=45) as response:
                payload = json.loads(response.read().decode("utf-8"))
            if not isinstance(payload, dict):
                raise RuntimeError("commons_api_unexpected_payload")
            if payload.get("error"):
                raise RuntimeError(f"commons_api_error:{payload['error']}")
            return payload
        except HTTPError as exc:
            if exc.code in {429, 503} and attempt < 5:
                delay = retry_delay_seconds(exc.headers.get("Retry-After"), attempt)
                print(
                    f"Commons returned HTTP {exc.code}; backing off for {delay:.1f}s "
                    f"(attempt {attempt + 1}/6)",
                    flush=True,
                )
                time.sleep(delay)
                continue
            raise RuntimeError(f"commons_metadata_request_failed:{exc}") from exc
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"commons_metadata_request_failed:{exc}") from exc
    raise RuntimeError("commons_metadata_request_retries_exhausted")


def fetch_user_file_rows(
    api_request: Callable[[str, dict[str, str]], dict[str, Any]] = request_json,
    username: str = USER_NAME,
    page_limit: int = 500,
    sleep_seconds: float = 1.0,
) -> list[dict[str, Any]]:
    """List files whose latest upload version is attributed to this user.

    MediaWiki documents aiuser as filtering on the last version uploader.
    This does not include files whose latest version was uploaded by someone else.
    """
    if not 1 <= page_limit <= 500:
        raise ValueError("page_limit_must_be_1_to_500")
    continuation: dict[str, str] = {}
    rows: list[dict[str, Any]] = []
    seen_titles: set[str] = set()

    while True:
        params = {
            "action": "query",
            "list": "allimages",
            "aiuser": username,
            "aisort": "timestamp",
            "aidir": "older",
            "aiprop": "timestamp|user|sha1|mime|size|mediatype",
            "ailimit": str(page_limit),
            "format": "json",
            "formatversion": "2",
        }
        params.update(continuation)
        payload = api_request(COMMONS_API, params)
        batch = payload.get("query", {}).get("allimages")
        if not isinstance(batch, list):
            raise RuntimeError("commons_allimages_missing")
        for row in batch:
            title = row.get("name")
            if not isinstance(title, str) or not title:
                continue
            title = title if title.startswith("File:") else "File:" + title
            if title in seen_titles:
                continue
            seen_titles.add(title)
            rows.append({**row, "title": title})
        more = payload.get("continue")
        if not more:
            break
        if not isinstance(more, dict) or "aicontinue" not in more:
            raise RuntimeError("commons_allimages_invalid_continuation")
        continuation = {str(k): str(v) for k, v in more.items()}
        if sleep_seconds:
            time.sleep(sleep_seconds)
    if not rows:
        raise RuntimeError(f"no_commons_files_found_for_uploader:{username}")
    return rows


def fetch_imageinfo(
    titles: list[str],
    api_request: Callable[[str, dict[str, str]], dict[str, Any]] = request_json,
    batch_size: int = 20,
    sleep_seconds: float = 1.0,
) -> dict[str, dict[str, Any]]:
    """Fetch file-page metadata only; deliberately do not request the file URL."""
    if not 1 <= batch_size <= 50:
        raise ValueError("batch_size_must_be_1_to_50")
    output: dict[str, dict[str, Any]] = {}
    for start in range(0, len(titles), batch_size):
        batch = titles[start:start + batch_size]
        payload = api_request(
            COMMONS_API,
            {
                "action": "query",
                "titles": "|".join(batch),
                "prop": "imageinfo",
                "iiprop": "timestamp|user|size|mime|sha1|mediatype|extmetadata",
                "iiextmetadatafilter": (
                    "Artist|Credit|ImageDescription|DateTimeOriginal|LicenseShortName|"
                    "LicenseUrl|UsageTerms|Attribution|AttributionRequired|ObjectName|Length"
                ),
                "format": "json",
                "formatversion": "2",
            },
        )
        pages = payload.get("query", {}).get("pages")
        if not isinstance(pages, list):
            raise RuntimeError("commons_imageinfo_pages_missing")
        for page in pages:
            title = page.get("title")
            infos = page.get("imageinfo") or []
            if not isinstance(title, str):
                continue
            if not infos:
                output[normalize_title_key(title)] = {"commons_metadata_status": "imageinfo_missing_or_hidden"}
                continue
            info = infos[0]
            ext = info.get("extmetadata") or {}

            def field(name: str) -> str:
                item = ext.get(name)
                if isinstance(item, dict):
                    return html_to_text(item.get("value", ""))
                return ""

            output[normalize_title_key(title)] = {
                "commons_metadata_status": "metadata_found",
                "commons_pageid": page.get("pageid"),
                "commons_revision_timestamp": info.get("timestamp"),
                "commons_revision_uploader": info.get("user"),
                "mime_type": info.get("mime"),
                "media_type": info.get("mediatype"),
                "size_bytes": info.get("size"),
                "sha1": info.get("sha1"),
                "author_as_listed": field("Artist"),
                "credit_as_listed": field("Credit"),
                "source_as_listed": field("ImageDescription"),
                "date_original_as_listed": field("DateTimeOriginal"),
                "duration_as_listed_raw": field("Length"),
                "license_short_name_raw": field("LicenseShortName"),
                "license_url_raw": field("LicenseUrl"),
                "usage_terms_raw": field("UsageTerms"),
                "attribution_raw": field("Attribution"),
                "attribution_required_raw": field("AttributionRequired"),
                "object_name_raw": field("ObjectName"),
            }
        if sleep_seconds:
            time.sleep(sleep_seconds)
    return output



def fetch_globalusage(
    titles: list[str],
    api_request: Callable[[str, dict[str, str]], dict[str, Any]] = request_json,
    batch_size: int = 50,
    sleep_seconds: float = 1.0,
) -> dict[str, list[dict[str, Any]]]:
    """Fetch page-usage metadata for candidate files without fetching file payloads."""
    if not 1 <= batch_size <= 50:
        raise ValueError("globalusage_batch_size_must_be_1_to_50")
    output: dict[str, list[dict[str, Any]]] = {}
    for start in range(0, len(titles), batch_size):
        batch = titles[start:start + batch_size]
        continuation: dict[str, str] = {}
        while True:
            params = {
                "action": "query",
                "titles": "|".join(batch),
                "prop": "globalusage",
                "guprop": "url|pageid|namespace",
                "gulimit": "max",
                "format": "json",
                "formatversion": "2",
            }
            params.update(continuation)
            payload = api_request(COMMONS_API, params)
            pages = payload.get("query", {}).get("pages")
            if not isinstance(pages, list):
                raise RuntimeError("commons_globalusage_pages_missing")
            for page in pages:
                title = page.get("title")
                if not isinstance(title, str) or not title:
                    continue
                key = normalize_title_key(title)
                uses = page.get("globalusage") or []
                if not isinstance(uses, list):
                    raise RuntimeError("commons_globalusage_rows_invalid")
                output.setdefault(key, [])
                for use in uses:
                    if not isinstance(use, dict):
                        continue
                    output[key].append({
                        "wiki": use.get("wiki"),
                        "title": use.get("title"),
                        "pageid": use.get("pageid"),
                        "namespace": use.get("namespace"),
                        "url": use.get("url"),
                    })
            more = payload.get("continue")
            if not more:
                break
            if not isinstance(more, dict) or not more:
                raise RuntimeError("commons_globalusage_invalid_continuation")
            continuation = {str(k): str(v) for k, v in more.items()}
        if sleep_seconds:
            time.sleep(sleep_seconds)

    for key, uses in output.items():
        deduplicated: dict[tuple[str, str, str], dict[str, Any]] = {}
        for use in uses:
            dedupe_key = (
                str(use.get("wiki") or ""),
                str(use.get("title") or ""),
                str(use.get("url") or ""),
            )
            deduplicated[dedupe_key] = use
        output[key] = [deduplicated[k] for k in sorted(deduplicated)]
    return output


def enrich_globalusage(
    candidate_rows: list[dict[str, Any]],
    usage_by_title: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    """Keep audio metadata and linked text-page review status explicitly separate."""
    for row in candidate_rows:
        uses = usage_by_title.get(
            normalize_title_key(row["commons_file_title"]), []
        )
        wikisource_uses = [
            use for use in uses
            if (urlparse(str(use.get("url") or "")).hostname or "").lower()
            in {"he.wikisource.org", "wikisource.org"}
        ]
        row["commons_globalusage"] = uses
        row["wikisource_candidate_usages"] = wikisource_uses
        row["audio_rights_review_status"] = "cc0_metadata_observed_pending_project_review" if (
            (row.get("license_short_name_raw") or "").strip().lower()
            in {"cc0", "cc0 1.0", "cc-zero"}
        ) else "pending_audio_rights_review"
        row["text_rights_review_status"] = "pending_separate_text_rights_review"
    return candidate_rows


def classify_file(title: str, mime_type: str | None) -> dict[str, Any]:
    filename = title.removeprefix("File:")
    suffix = Path(filename).suffix.lower()
    mime = (mime_type or "").lower()
    is_audio = mime.startswith("audio/") or suffix in AUDIO_EXTENSIONS
    is_tosafot = bool(TOSAFOT_RE.search(filename))
    tractate = next((name for name in TRACTATES if name in filename), None)
    return {
        "file_extension": suffix,
        "is_audio": is_audio,
        "is_tosafot_filename_candidate": bool(is_audio and is_tosafot),
        "tractate_hint_from_filename": tractate,
        "classification_status": (
            "tosafot_audio_candidate_by_filename"
            if is_audio and is_tosafot
            else "other_uploader_media"
        ),
    }


def assemble_rows(
    uploader_rows: list[dict[str, Any]],
    image_metadata: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    for item in uploader_rows:
        title = item["title"]
        meta = image_metadata.get(
            normalize_title_key(title),
            {"commons_metadata_status": "imageinfo_not_returned"},
        )
        combined = {**item, **meta}
        combined["mime_type"] = combined.get("mime_type") or item.get("mime")
        combined["size_bytes"] = combined.get("size_bytes") or item.get("size")
        combined["sha1"] = combined.get("sha1") or item.get("sha1")
        combined["commons_revision_timestamp"] = (
            combined.get("commons_revision_timestamp") or item.get("timestamp")
        )
        combined["commons_revision_uploader"] = (
            combined.get("commons_revision_uploader") or item.get("user")
        )
        combined.update(classify_file(title, combined.get("mime_type")))
        combined["commons_file_title"] = title
        combined["commons_file_page_url"] = (
            "https://commons.wikimedia.org/wiki/" + quote(title.replace(" ", "_"), safe=":")
        )
        combined["latest_uploader_filter"] = USER_NAME
        combined["rights_review_status"] = "pending_manual_per_file_review"
        combined["training_approval"] = "not_approved"
        combined["audio_payload_downloaded"] = False
        combined["local_sha256"] = None
        result.append(combined)
    return result


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    sha_groups: dict[str, list[str]] = defaultdict(list)
    license_counts: Counter[str] = Counter()
    mime_counts: Counter[str] = Counter()
    tractate_counts: Counter[str] = Counter()
    status_counts: Counter[str] = Counter()
    for row in rows:
        sha1 = row.get("sha1")
        if sha1:
            sha_groups[str(sha1)].append(row["commons_file_title"])
        mime_counts[row.get("mime_type") or row.get("mime") or "missing"] += 1
        tractate_counts[row.get("tractate_hint_from_filename") or "not_parsed"] += 1
        status_counts[row.get("classification_status", "unknown")] += 1

    duplicates = [
        {"sha1": sha, "file_titles": sorted(titles)}
        for sha, titles in sorted(sha_groups.items())
        if len(titles) > 1
    ]
    audio_rows = [row for row in rows if row.get("is_audio")]
    candidate_rows = [row for row in rows if row.get("is_tosafot_filename_candidate")]
    cc0_candidates = [
        row for row in candidate_rows
        if (row.get("license_short_name_raw") or "").strip().lower() in {"cc0", "cc0 1.0", "cc-zero"}
    ]
    wikisource_uses = [
        use for row in candidate_rows for use in row.get("wikisource_candidate_usages", [])
    ]
    wikisource_urls = {str(use.get("url")) for use in wikisource_uses if use.get("url")}
    for row in candidate_rows:
        license_counts[row.get("license_short_name_raw") or "missing"] += 1
    return {
        "status": "metadata_only_candidate_inventory",
        "uploader_filter": USER_NAME,
        "uploader_filter_semantics": (
            "MediaWiki allimages aiuser returns files whose latest version was uploaded by this user; "
            "this is not a complete historical contribution log if another user later uploaded a new version."
        ),
        "listed_file_count": len(rows),
        "audio_file_count": len(audio_rows),
        "tosafot_filename_audio_candidate_count": len(candidate_rows),
        "candidate_count_with_cc0_metadata_label": len(cc0_candidates),
        "unique_sha1_count": len(sha_groups),
        "duplicate_sha1_group_count": len(duplicates),
        "duplicate_sha1_groups": duplicates,
        "candidate_license_metadata_distribution_raw": dict(sorted(license_counts.items())),
        "mime_type_distribution": dict(sorted(mime_counts.items())),
        "tractate_hints_from_filenames": dict(sorted(tractate_counts.items())),
        "classification_distribution": dict(sorted(status_counts.items())),
        "candidate_imageinfo_missing_count": sum(
            1 for row in candidate_rows if row.get("commons_metadata_status") != "metadata_found"
        ),
        "globalusage_candidate_query_count": sum(
            1 for row in candidate_rows if "commons_globalusage" in row
        ),
        "candidate_with_any_globalusage_count": sum(
            1 for row in candidate_rows if row.get("commons_globalusage")
        ),
        "candidate_with_he_wikisource_usage_count": sum(
            1 for row in candidate_rows if row.get("wikisource_candidate_usages")
        ),
        "unique_he_wikisource_candidate_page_count": len(wikisource_urls),
        "wikisource_candidate_usage_rows": len(wikisource_uses),
        "separate_text_rights_status": "pending_for_all_candidate_pages",
        "rights_approved_count": 0,
        "training_approved_count": 0,
        "audio_payloads_downloaded": 0,
        "local_sha256_computed_count": 0,
        "scope_note": (
            "Metadata labels are not legal clearance. A CC0 label on a file page does not automatically "
            "license linked source text or annotations. Every file remains pending per-file review."
        ),
    }


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def select_candidate_titles(uploader_rows: list[dict[str, Any]]) -> list[str]:
    """Select only audio files with a Tosafot filename signal for expensive file-page metadata."""
    return [
        item["title"]
        for item in uploader_rows
        if classify_file(item["title"], item.get("mime")).get("is_tosafot_filename_candidate")
    ]


def build_inventory(output_dir: Path) -> dict[str, Any]:
    uploader_rows = fetch_user_file_rows()
    # All uploader rows are retained with cheap allimages metadata. The expensive
    # extmetadata request is restricted to plausible Tosafot audio candidates.
    candidate_titles = select_candidate_titles(uploader_rows)
    metadata = fetch_imageinfo(candidate_titles, batch_size=20)
    rows = assemble_rows(uploader_rows, metadata)
    candidates = [row for row in rows if row["is_tosafot_filename_candidate"]]
    globalusage = fetch_globalusage(candidate_titles, batch_size=50)
    enrich_globalusage(candidates, globalusage)
    write_jsonl(output_dir / "uploader_media_metadata.jsonl", rows)
    write_jsonl(output_dir / "tosafot_audio_candidates.jsonl", candidates)
    write_jsonl(output_dir / "commons_globalusage.jsonl", [
        {
            "commons_file_title": row["commons_file_title"],
            "commons_file_page_url": row["commons_file_page_url"],
            "commons_sha1": row.get("sha1"),
            "globalusage": row.get("commons_globalusage", []),
            "wikisource_candidate_usages": row.get("wikisource_candidate_usages", []),
            "audio_rights_review_status": row.get("audio_rights_review_status"),
            "text_rights_review_status": row.get("text_rights_review_status"),
        }
        for row in candidates
    ])
    report = summarize(rows)
    report["file_page_metadata_requested_count"] = len(candidate_titles)
    report["candidate_sample_titles"] = [
        row["commons_file_title"] for row in candidates[:25]
    ]
    (output_dir / "inventory_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    report = build_inventory(args.output_dir)
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
