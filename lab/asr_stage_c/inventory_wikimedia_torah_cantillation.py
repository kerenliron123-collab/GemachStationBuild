#!/usr/bin/env python3
"""Metadata-only inventory for Wikisource Vayavinu Bamikra and Commons audio files.

This script fetches public page/API metadata only. It never downloads audio bytes.
All audio and text-training permissions remain pending until reviewed individually.
"""
from __future__ import annotations

import argparse
import json
import re
import time
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, unquote, urljoin, urlparse, quote
from urllib.request import Request, urlopen

WIKISOURCE_API = "https://he.wikisource.org/w/api.php"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
PARENT_PAGE = "מקרא על פי המסורה/ויבינו במקרא"
INDEX_PREFIX = PARENT_PAGE + "/"
CATEGORY = "Category:Torah and Haftarah cantillation by Asael"
NEVIIM_BOOKS = {"יהושע", "שופטים", "שמואל", "מלכים", "ישעיהו", "ירמיהו", "יחזקאל", "תרי עשר"}
KETUVIM_BOOKS = {"תהלים", "משלי", "איוב", "שיר השירים", "רות", "איכה", "קהלת", "אסתר", "דניאל", "עזרא", "דברי הימים"}
TORAH_BOOKS = {"בראשית", "שמות", "ויקרא", "במדבר", "דברים"}
USER_AGENT = (
    "TorahEditorResearchMetadataInventory/1.1 "
    "(https://github.com/kerenliron123-collab/GemachStationBuild; metadata only)"
)
TEMPLATE_RE = re.compile(r"\{\{\s*קובץ טעמים\s*\|([^{}]+?)\}\}")

VERSE_SPAN_RE = re.compile(
    r"(?P<start_chapter>[א-תךםןףץ׳״\"'0-9]+)\s*,\s*"
    r"(?P<start_verse>[א-תךםןףץ׳״\"'0-9]+)\s*[-–]\s*"
    r"(?:(?P<end_chapter>[א-תךםןףץ׳״\"'0-9]+)\s*,\s*)?"
    r"(?P<end_verse>[א-תךםןףץ׳״\"'0-9]+)"
)


def classify_index_details(raw: str) -> tuple[str, list[dict[str, str]]]:
    """Separate explicit verse references from chapter labels and free-text notes."""
    value = _clean(raw)
    if not value:
        return "missing_index_details", []

    spans: list[dict[str, str]] = []
    for match in VERSE_SPAN_RE.finditer(value):
        start_chapter = match.group("start_chapter")
        end_chapter = match.group("end_chapter") or start_chapter
        spans.append(
            {
                "start_chapter": start_chapter,
                "start_verse": match.group("start_verse"),
                "end_chapter": end_chapter,
                "end_verse": match.group("end_verse"),
                "source_text": match.group(0),
            }
        )

    if len(spans) > 1:
        return "multiple_explicit_verse_spans", spans
    if len(spans) == 1:
        if value == spans[0]["source_text"]:
            return "single_explicit_verse_span", spans
        return "embedded_verse_span_in_notes", spans

    if re.fullmatch(
        r"(?:(?:ספר\s+)?[א-תךםןףץ׳״\"'0-9]+\s+)?"
        r"פרק(?:ים)?\s+[א-תךםןףץ׳״\"'0-9]+"
        r"(?:\s*[-–]\s*[א-תךםןףץ׳״\"'0-9]+)?"
        r"(?:\s+ביחד)?",
        value,
    ):
        return "chapter_unit_or_chapter_range", []
    if re.search(r"\bעד\s+", value):
        return "descriptive_boundary_only", []
    return "free_text_note_or_other", []
HEADING_RE = re.compile(r"(?P<level>={2,3})(?P<title>[^=\n]+?)(?P=level)")


def _clean(value: str) -> str:
    for marker in ("\u200e", "\u200f", "\u202a", "\u202b", "\u202c", "\u202d", "\u202e", "\u2066", "\u2067", "\u2068", "\u2069"):
        value = value.replace(marker, "")
    return re.sub(r"\s+", " ", value).strip()


def _request_json(url: str, params: dict[str, str]) -> dict[str, Any]:
    full_url = url + "?" + urlencode(params)
    request = Request(full_url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=45) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"metadata_request_failed:{url}:{exc}") from exc
    if isinstance(payload, dict) and payload.get("error"):
        raise RuntimeError(f"mediawiki_api_error:{payload['error']}")
    return payload


def fetch_wikisource_parse(page_title: str, prop: str = "text") -> dict[str, Any]:
    payload = _request_json(
        WIKISOURCE_API,
        {
            "action": "parse",
            "page": page_title,
            "prop": prop,
            "format": "json",
            "formatversion": "2",
        },
    )
    parsed = payload.get("parse")
    if not isinstance(parsed, dict):
        raise RuntimeError(f"wikisource_parse_missing:{page_title}")
    return parsed


def fetch_wikisource_wikitext(page_title: str) -> tuple[dict[str, Any], str]:
    parsed = fetch_wikisource_parse(page_title, prop="wikitext")
    value = parsed.get("wikitext")
    if isinstance(value, dict):
        value = value.get("*")
    if not isinstance(value, str):
        raise RuntimeError(f"wikisource_wikitext_missing:{page_title}")
    return parsed, value


class IndexPageLinkParser(HTMLParser):
    """Find every linked child page in the Vayavinu index, not only parashot."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        href = dict(attrs).get("href")
        if not href:
            return
        absolute = urljoin("https://he.wikisource.org", href)
        parsed = urlparse(absolute)
        if parsed.netloc not in {"he.wikisource.org", "www.he.wikisource.org"}:
            return
        if not parsed.path.startswith("/wiki/"):
            return
        title = unquote(parsed.path[len("/wiki/"):]).replace("_", " ")
        if title.startswith(INDEX_PREFIX) and title != PARENT_PAGE:
            self.links.append(title)

class WikitextMappingParser:
    """Read the source templates that declare each file, reader, style and verse span."""

    def __init__(self, page_title: str) -> None:
        self.page_title = page_title
        self.page_name = page_title.rsplit("/", 1)[-1].strip(" /")
        if "/פרשת" in page_title:
            self.collection_type = "weekly_parasha"
            self.parasha = page_title.rsplit("/פרשת", 1)[-1].strip(" /")
        elif self.page_name in {"ראש חודש", "שבתות מיוחדות", "פסח", "שבועות", "ראש השנה", "יום הכיפורים", "סוכות", "תעניות ציבור", "תשעה באב", "חנוכה", "פורים"}:
            self.collection_type = "calendar_reading"
            self.parasha = ""
        elif self.page_name == "פרשות מחוברות":
            self.collection_type = "weekly_parasha_combined"
            self.parasha = ""
        elif self.page_name.startswith("מגילת "):
            self.collection_type = "ketuvim"
            self.parasha = ""
        elif self.page_name.startswith("ספר "):
            book_name = self.page_name.removeprefix("ספר ").strip()
            if book_name in NEVIIM_BOOKS:
                self.collection_type = "neviim"
            elif book_name in KETUVIM_BOOKS:
                self.collection_type = "ketuvim"
            elif book_name in TORAH_BOOKS:
                self.collection_type = "torah_book_index"
            else:
                self.collection_type = "other_vayavinu_index"
            self.parasha = ""
        elif self.page_name in {"עשרת הדברות", "קריאת שמע"}:
            self.collection_type = "torah_text_selection"
            self.parasha = ""
        else:
            self.collection_type = "other_vayavinu_index"
            self.parasha = ""

    def parse(self, wikitext: str) -> list[dict[str, Any]]:
        headings = list(HEADING_RE.finditer(wikitext))
        heading_index = 0
        section_h2 = ""
        section_h3 = ""
        rows: list[dict[str, Any]] = []

        for match in TEMPLATE_RE.finditer(wikitext):
            while heading_index < len(headings) and headings[heading_index].start() < match.start():
                heading = headings[heading_index]
                level = len(heading.group("level"))
                title = _clean(heading.group("title"))
                if level == 2:
                    section_h2, section_h3 = title, ""
                else:
                    section_h3 = title
                heading_index += 1

            fields = [_clean(value) for value in match.group(1).split("|")]
            if len(fields) < 5:
                continue
            filename, reader, melody, pronunciation, verse_range = fields[:5]
            if not filename:
                continue
            file_title = "File:" + filename
            section = " > ".join(x for x in (section_h2, section_h3) if x)
            rows.append(
                {
                    "index_page_title": self.page_title,
                    "index_page_url": (
                        "https://he.wikisource.org/wiki/"
                        + quote(self.page_title.replace(" ", "_"), safe="/")
                    ),
                    "parasha": self.parasha or None,
                    "index_page_name": self.page_name,
                    "index_collection_type": self.collection_type,
                    "section": section,
                    "file_title": file_title,
                    "commons_file_page_url": (
                        "https://commons.wikimedia.org/wiki/"
                        + quote(file_title.replace(" ", "_"), safe=":")
                    ),
                    "reader_as_indexed": reader,
                    "melody_as_indexed": melody,
                    "pronunciation_as_indexed": pronunciation,
                    # The source template's fifth field is general detail text;
                    # it is not always an exact verse range.
                    "index_details_raw": verse_range,
                    "verse_range_as_indexed": verse_range,  # legacy/raw field name
                    "index_reference_status": classify_index_details(verse_range)[0],
                    "extracted_verse_spans": classify_index_details(verse_range)[1],
                    "source_template": "קובץ טעמים",
                    "index_text_license_notice": "CC BY-SA 4.0 (page footer; verify per page)",
                    "audio_payload_downloaded": False,
                    "training_approval": "not_approved",
                }
            )
        return rows


def discover_index_pages() -> list[str]:
    parsed = fetch_wikisource_parse(PARENT_PAGE, prop="text")
    html = parsed.get("text")
    if not isinstance(html, str):
        raise RuntimeError("wikisource_parent_html_missing")
    parser = IndexPageLinkParser()
    parser.feed(html)
    pages = sorted(set(parser.links))
    if len(pages) <= 54:
        raise RuntimeError(f"index_page_discovery_incomplete:{len(pages)}")
    return pages


def fetch_index_revisions(page_titles: list[str]) -> dict[str, dict[str, Any]]:
    output: dict[str, dict[str, Any]] = {}
    # Hebrew titles expand substantially when URL encoded; keep GET query batches short.
    for start in range(0, len(page_titles), 10):
        batch = page_titles[start:start + 10]
        payload = _request_json(
            WIKISOURCE_API,
            {
                "action": "query",
                "prop": "revisions",
                "titles": "|".join(batch),
                "rvprop": "ids|timestamp",
                "format": "json",
                "formatversion": "2",
            },
        )
        for page in payload.get("query", {}).get("pages", []):
            title = page.get("title")
            revisions = page.get("revisions") or []
            if title and revisions:
                revision = revisions[0]
                output[title] = {
                    "index_revision_id": revision.get("revid"),
                    "index_revision_timestamp": revision.get("timestamp"),
                }
        time.sleep(0.1)
    return output


def parse_index_page(page_title: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    parsed, wikitext = fetch_wikisource_wikitext(page_title)
    rows = WikitextMappingParser(page_title).parse(wikitext)
    return parsed, rows

def fetch_category_files() -> list[str]:
    titles: list[str] = []
    continuation: dict[str, str] = {}
    while True:
        params = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": CATEGORY,
            "cmtype": "file",
            "cmlimit": "500",
            "format": "json",
            "formatversion": "2",
        }
        params.update(continuation)
        payload = _request_json(COMMONS_API, params)
        query = payload.get("query", {})
        for item in query.get("categorymembers", []):
            title = item.get("title")
            if isinstance(title, str) and title.startswith("File:"):
                titles.append(title)
        continuation = payload.get("continue", {})
        if not continuation:
            break
        continuation = {str(k): str(v) for k, v in continuation.items()}
        time.sleep(0.15)
    return sorted(set(titles))


def fetch_commons_file_metadata(titles: list[str]) -> dict[str, dict[str, Any]]:
    output: dict[str, dict[str, Any]] = {}
    for start in range(0, len(titles), 50):
        batch = titles[start:start + 50]
        payload = _request_json(
            COMMONS_API,
            {
                "action": "query",
                "titles": "|".join(batch),
                "prop": "imageinfo",
                "iiprop": "url|size|mime|sha1|timestamp|user|extmetadata",
                "format": "json",
                "formatversion": "2",
            },
        )
        for page in payload.get("query", {}).get("pages", []):
            title = page.get("title")
            imageinfo = page.get("imageinfo") or []
            if not title or not imageinfo:
                output[title or ""] = {
                    "commons_file_title": title,
                    "commons_metadata_status": "file_or_imageinfo_missing",
                }
                continue
            info = imageinfo[0]
            ext = info.get("extmetadata") or {}

            def ext_value(key: str) -> str:
                value = ext.get(key)
                if isinstance(value, dict):
                    return _clean(str(value.get("value", "")))
                return ""

            license_short = ext_value("LicenseShortName")
            license_url = ext_value("LicenseUrl")
            usage_terms = ext_value("UsageTerms")
            output[title] = {
                "commons_file_title": title,
                "original_audio_url": info.get("url"),
                "mime_type": info.get("mime"),
                "size_bytes": info.get("size"),
                "sha1": info.get("sha1"),
                "commons_timestamp": info.get("timestamp"),
                "commons_uploader": info.get("user"),
                "commons_author": ext_value("Artist"),
                "commons_credit": ext_value("Credit"),
                "commons_source": ext_value("ImageDescription"),
                "duration_metadata_raw": ext_value("Length"),
                "license_short_name_raw": license_short,
                "license_url_raw": license_url,
                "usage_terms_raw": usage_terms,
                "attribution_required_raw": ext_value("AttributionRequired"),
                "license_metadata_status": (
                    "license_metadata_present_manual_terms_review_required"
                    if license_short or license_url or usage_terms
                    else "license_metadata_missing_pending"
                ),
                "commons_metadata_status": "metadata_found",
            }
        time.sleep(0.15)
    return output


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def build_inventory(output_dir: Path) -> dict[str, Any]:
    pages = discover_index_pages()
    revisions = fetch_index_revisions(pages)
    mappings: list[dict[str, Any]] = []
    parsed_pages = []
    collection_counts: Counter[str] = Counter()

    for index, page in enumerate(pages, 1):
        parsed, rows = parse_index_page(page)
        page_title = parsed.get("title", page)
        revision = revisions.get(page_title, {})
        for row in rows:
            row.update(revision)
        collection_type = WikitextMappingParser(page).collection_type
        collection_counts[collection_type] += 1
        parsed_pages.append(
            {
                "page_title": page_title,
                **revision,
                "collection_type": collection_type,
                "mapped_rows": len(rows),
            }
        )
        mappings.extend(rows)
        if index % 10 == 0:
            print(f"parsed {index}/{len(pages)} Vayavinu index pages", flush=True)
        time.sleep(0.15)

    category_titles = fetch_category_files()
    mapped_titles = sorted({row["file_title"] for row in mappings})
    all_titles = sorted(set(category_titles) | set(mapped_titles))
    commons = fetch_commons_file_metadata(all_titles)

    mapping_rows: list[dict[str, Any]] = []
    for row in mappings:
        file_meta = commons.get(row["file_title"], {})
        joined = {**row, **file_meta}
        ref_kind = row.get("index_reference_status")
        spans = row.get("extracted_verse_spans", [])
        if ref_kind == "single_explicit_verse_span" and spans:
            span = spans[0]
            group_detail = (
                span["start_chapter"] + "," + span["start_verse"] + "-"
                + span["end_chapter"] + "," + span["end_verse"]
            )
        else:
            group_detail = row.get("section", "") + "|" + row.get("index_details_raw", "")
        joined["passage_group_key"] = row["index_page_title"] + "|" + group_detail
        joined["license_review_status"] = "pending_manual_file_page_review"
        joined["model_derivative_review_status"] = "pending"
        mapping_rows.append(joined)

    category_set = set(category_titles)
    asset_rows = []
    for title in all_titles:
        meta = commons.get(title, {"commons_file_title": title, "commons_metadata_status": "missing"})
        index_rows = [row for row in mappings if row["file_title"] == title]
        asset_rows.append(
            {
                **meta,
                "commons_category_member": title in category_set,
                "vayavinu_index_mapping_count": len(index_rows),
                "mapped_index_pages": sorted({row["index_page_title"] for row in index_rows}),
                "mapped_index_sections": sorted(
                    {
                        row["index_page_name"] + " | " + row["section"]
                        for row in index_rows
                    }
                ),
                "mapped_passage_groups": sorted(
                    {row.get("passage_group_key", "") for row in index_rows if row.get("passage_group_key")}
                ),
                "license_review_status": "pending_manual_file_page_review",
                "training_approval": "not_approved",
                "audio_payload_downloaded": False,
            }
        )

    sha_groups: dict[str, list[str]] = defaultdict(list)
    for row in asset_rows:
        if row.get("sha1"):
            sha_groups[row["sha1"]].append(row["commons_file_title"])
    duplicate_content_groups = [
        {"sha1": sha, "file_titles": sorted(names)}
        for sha, names in sorted(sha_groups.items())
        if len(names) > 1
    ]

    license_counts = Counter(row.get("license_short_name_raw") or "missing" for row in asset_rows)
    reader_counts = Counter(row["reader_as_indexed"] or "missing" for row in mapping_rows)
    report = {
        "status": "metadata_inventory_created_no_audio_downloaded",
        "category": CATEGORY,
        "index_page_count": len(pages),
        "index_pages_by_collection": dict(sorted(collection_counts.items())),
        "index_mapping_row_count": len(mapping_rows),
        "unique_mapped_file_count": len(mapped_titles),
        "category_file_count": len(category_titles),
        "unique_asset_file_count": len(asset_rows),
        "unique_indexed_readers": dict(sorted(reader_counts.items())),
        "unique_passage_group_count": len(
            {row["passage_group_key"] for row in mapping_rows if row["passage_group_key"]}
        ),
        "category_assets_without_vayavinu_mapping": len(category_set - set(mapped_titles)),
        "mapped_files_missing_commons_metadata": sum(
            1 for title in mapped_titles
            if commons.get(title, {}).get("commons_metadata_status") != "metadata_found"
        ),
        "mapping_rows_missing_index_details": sum(
            1 for row in mappings if not row["verse_range_as_indexed"]
        ),
        "mapping_rows_with_explicit_verse_spans": sum(
            1 for row in mappings if row["index_reference_status"] in {
                "single_explicit_verse_span", "embedded_verse_span_in_notes",
                "multiple_explicit_verse_spans"
            }
        ),
        "total_extracted_verse_spans": sum(
            len(row.get("extracted_verse_spans", [])) for row in mappings
        ),
        "mapping_rows_with_multiple_verse_spans": sum(
            1 for row in mappings if row["index_reference_status"] == "multiple_explicit_verse_spans"
        ),
        "mapping_rows_with_single_verse_span": sum(
            1 for row in mappings if row["index_reference_status"] in {
                "single_explicit_verse_span", "embedded_verse_span_in_notes"
            }
        ),
        "index_detail_status_distribution": dict(sorted(Counter(
            row["index_reference_status"] for row in mappings
        ).items())),
        "unique_index_passage_groups": len({
            row.get("passage_group_key", "") for row in mapping_rows if row.get("passage_group_key")
        }),
        "unique_sha1_values": len(sha_groups),
        "duplicate_content_groups": duplicate_content_groups,
        "license_metadata_distribution": dict(sorted(license_counts.items())),
        "license_approved_file_count": 0,
        "model_training_approved_file_count": 0,
        "audio_payloads_downloaded": 0,
        "source_page_revisions": parsed_pages,
        "important_limit": (
            "This is a public-metadata inventory only. License metadata is not legal approval; "
            "per-file license terms, index references, text edition, speaker identity and model "
            "derivative obligations remain subject to manual review."
        ),
    }
    _write_jsonl(output_dir / "vayavinu_audio_mappings.jsonl", mapping_rows)
    _write_jsonl(output_dir / "commons_audio_assets.jsonl", asset_rows)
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
