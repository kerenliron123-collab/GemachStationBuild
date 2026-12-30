#!/usr/bin/env python3
"""Metadata-only inventory for Wikisource Vayavinu Bamikra and Commons audio files.

This script fetches only public HTML/API metadata. It never downloads audio bytes.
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
from urllib.parse import urlencode, unquote, urljoin, urlparse
from urllib.request import Request, urlopen

WIKISOURCE_API = "https://he.wikisource.org/w/api.php"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"
PARENT_PAGE = "מקרא על פי המסורה/ויבינו במקרא"
PARASHA_PREFIX = PARENT_PAGE + "/פרשת"
CATEGORY = "Category:Torah and Haftarah cantillation by Asael"
# This workflow inventories metadata only; it must never fetch media bytes.
USER_AGENT = (
    "TorahEditorResearchMetadataInventory/1.0 "
    "(https://github.com/kerenliron123-collab/GemachStationBuild; metadata only)"
)


def _clean(value: str) -> str:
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


def fetch_wikisource_parse(page_title: str) -> dict[str, Any]:
    payload = _request_json(
        WIKISOURCE_API,
        {
            "action": "parse",
            "page": page_title,
            "prop": "text",
            "format": "json",
            "formatversion": "2",
        },
    )
    parsed = payload.get("parse")
    if not isinstance(parsed, dict) or not isinstance(parsed.get("text"), str):
        raise RuntimeError(f"wikisource_parse_missing:{page_title}")
    return parsed


class ParashaLinkParser(HTMLParser):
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
        if title.startswith(PARASHA_PREFIX):
            self.links.append(title)


class IndexRowsParser(HTMLParser):
    """Extract source-index rows without treating the audio link as a download."""

    def __init__(self, page_title: str) -> None:
        super().__init__(convert_charrefs=True)
        self.page_title = page_title
        self.parasha = page_title.rsplit("/פרשת", 1)[-1].strip(" /")
        self.section_h2 = ""
        self.section_h3 = ""
        self.header_tag: str | None = None
        self.header_text: list[str] = []
        self.in_table = False
        self.row: list[dict[str, Any]] | None = None
        self.cell: dict[str, Any] | None = None
        self.rows: list[dict[str, Any]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"h2", "h3"}:
            self.header_tag = tag
            self.header_text = []
        elif tag == "table":
            self.in_table = True
        elif tag == "tr" and self.in_table:
            self.row = []
        elif tag in {"td", "th"} and self.row is not None:
            self.cell = {"text": [], "links": []}
        elif tag == "a" and self.cell is not None:
            href = dict(attrs).get("href")
            if href:
                self.cell["links"].append(urljoin("https://he.wikisource.org", href))

    def handle_data(self, data: str) -> None:
        if self.header_tag:
            self.header_text.append(data)
        if self.cell is not None:
            self.cell["text"].append(data)

    def handle_endtag(self, tag: str) -> None:
        if self.header_tag == tag and tag in {"h2", "h3"}:
            heading = _clean(" ".join(self.header_text))
            if tag == "h2":
                self.section_h2, self.section_h3 = heading, ""
            else:
                self.section_h3 = heading
            self.header_tag, self.header_text = None, []
        elif tag in {"td", "th"} and self.cell is not None and self.row is not None:
            self.cell["text_value"] = _clean(" ".join(self.cell["text"]))
            self.row.append(self.cell)
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self._finish_row(self.row)
            self.row = None
        elif tag == "table":
            self.in_table = False

    def _finish_row(self, cells: list[dict[str, Any]]) -> None:
        if len(cells) < 5:
            return
        links = cells[0].get("links", [])
        audio_url = next(
            (
                link for link in links
                if "upload.wikimedia.org/" in link
                and urlparse(link).path.lower().endswith((".oga", ".ogg", ".mp3", ".wav"))
            ),
            None,
        )
        file_page_url = next(
            (
                link for link in links
                if "commons.wikimedia.org/" in link and "/wiki/File:" in unquote(link)
            ),
            None,
        )
        if not audio_url or not file_page_url:
            return

        file_path = unquote(urlparse(file_page_url).path)
        file_title = file_path.split("/wiki/File:", 1)[-1].replace("_", " ")
        section = " > ".join(x for x in (self.section_h2, self.section_h3) if x)
        self.rows.append(
            {
                "index_page_title": self.page_title,
                "index_page_url": "https://he.wikisource.org/wiki/" + self.page_title.replace(" ", "_"),
                "parasha": self.parasha,
                "section": section,
                "file_title": "File:" + file_title,
                "index_audio_url": audio_url,
                "commons_file_page_url": file_page_url,
                "reader_as_indexed": cells[1].get("text_value", ""),
                "melody_as_indexed": cells[2].get("text_value", ""),
                "pronunciation_as_indexed": cells[3].get("text_value", ""),
                "verse_range_as_indexed": cells[4].get("text_value", ""),
                "index_reference_status": (
                    "range_declared_by_index"
                    if cells[4].get("text_value", "")
                    else "pending_exact_range"
                ),
                "index_text_license_notice": "CC BY-SA 4.0 (page footer; verify per page)",
                "audio_payload_downloaded": False,
                "training_approval": "not_approved",
            }
        )


def discover_parasha_pages() -> list[str]:
    parsed = fetch_wikisource_parse(PARENT_PAGE)
    parser = ParashaLinkParser()
    parser.feed(parsed["text"])
    pages = sorted(set(parser.links))
    if len(pages) < 40:
        raise RuntimeError(f"unexpectedly_few_parasha_pages:{len(pages)}")
    return pages


def parse_parasha_page(page_title: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    parsed = fetch_wikisource_parse(page_title)
    parser = IndexRowsParser(page_title)
    parser.feed(parsed["text"])
    for row in parser.rows:
        row["index_revision_id"] = parsed.get("revid")
    return parsed, parser.rows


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
    pages = discover_parasha_pages()
    mappings: list[dict[str, Any]] = []
    parsed_pages = []
    for index, page in enumerate(pages, 1):
        parsed, rows = parse_parasha_page(page)
        parsed_pages.append(
            {
                "page_title": parsed.get("title", page),
                "revision_id": parsed.get("revid"),
                "mapped_rows": len(rows),
            }
        )
        mappings.extend(rows)
        if index % 10 == 0:
            print(f"parsed {index}/{len(pages)} parasha index pages", flush=True)
        time.sleep(0.15)

    category_titles = fetch_category_files()
    mapped_titles = sorted({row["file_title"] for row in mappings})
    all_titles = sorted(set(category_titles) | set(mapped_titles))
    commons = fetch_commons_file_metadata(all_titles)

    mapping_rows: list[dict[str, Any]] = []
    for row in mappings:
        file_meta = commons.get(row["file_title"], {})
        joined = {**row, **file_meta}
        joined["passage_group_key"] = (
            row["parasha"] + "|" + row["verse_range_as_indexed"]
            if row["verse_range_as_indexed"]
            else ""
        )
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
                "mapped_parasha_sections": sorted(
                    {
                        row["parasha"] + " | " + row["section"]
                        for row in index_rows
                    }
                ),
                "mapped_passage_groups": sorted(
                    {
                        row["parasha"] + "|" + row["verse_range_as_indexed"]
                        for row in index_rows
                        if row["verse_range_as_indexed"]
                    }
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

    license_counts = Counter(
        row.get("license_short_name_raw") or "missing"
        for row in asset_rows
    )
    report = {
        "status": "metadata_inventory_created_no_audio_downloaded",
        "category": CATEGORY,
        "category_file_count": len(category_titles),
        "parasha_index_page_count": len(pages),
        "index_mapping_row_count": len(mapping_rows),
        "unique_mapped_file_count": len(mapped_titles),
        "unique_asset_file_count": len(asset_rows),
        "category_assets_without_vayavinu_mapping": len(
            category_set - set(mapped_titles)
        ),
        "mapped_files_missing_commons_metadata": sum(
            1 for title in mapped_titles
            if commons.get(title, {}).get("commons_metadata_status") != "metadata_found"
        ),
        "mapping_rows_missing_exact_verse_range": sum(
            1 for row in mappings if not row["verse_range_as_indexed"]
        ),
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
