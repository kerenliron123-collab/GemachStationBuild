#!/usr/bin/env python3
"""Fetch and verify the official Tanach.us UXLC XML snapshot without training it."""
from __future__ import annotations

import argparse
import collections
import hashlib
import io
import json
import time
import urllib.request
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

SOURCE_URL = "https://www.tanach.us/Books/Tanach.xml.zip"
LICENSE_URL = "https://www.tanach.us/License.html"
TECHNICAL_URL = "https://www.tanach.us/Pages/Technical.html"
EXPECTED_VERSION = "UXLC 2.6"
EXPECTED_BUILD = "27.7"
EXPECTED_BUILD_DATE = "18 Oct 2026 06:43"
EXPECTED_BYTES = 2_395_050
EXPECTED_SHA256 = "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3"
EXPECTED_XML_COUNT = 46
EXPECTED_UNMARKED_BOOK_COUNT = 39
EXPECTED_DH_BOOK_COUNT = 5
TEXT_TAGS = {"w", "k", "q"}
METADATA_XML = {"TanachHeader.xml", "TanachIndex.xml"}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def is_dh_file(name: str) -> bool:
    return name.casefold().endswith(".dh.xml")


def classify_xml_files(names: list[str]) -> dict[str, list[str]]:
    xml_files = sorted(name for name in names if name.casefold().endswith(".xml"))
    dh = [name for name in xml_files if is_dh_file(name)]
    metadata = [name for name in xml_files if Path(name).name in METADATA_XML]
    unmarked_books = [name for name in xml_files if name not in dh and name not in metadata]
    if len(xml_files) != EXPECTED_XML_COUNT:
        raise ValueError(f"expected_{EXPECTED_XML_COUNT}_xml_files_found_{len(xml_files)}")
    if len(dh) != EXPECTED_DH_BOOK_COUNT:
        raise ValueError(f"expected_{EXPECTED_DH_BOOK_COUNT}_dh_files_found_{len(dh)}")
    if len(metadata) != len(METADATA_XML):
        raise ValueError(f"expected_metadata_xml_{sorted(METADATA_XML)}_found_{metadata}")
    if len(unmarked_books) != EXPECTED_UNMARKED_BOOK_COUNT:
        raise ValueError(f"expected_{EXPECTED_UNMARKED_BOOK_COUNT}_unmarked_books_found_{len(unmarked_books)}")
    return {
        "xml_files": xml_files,
        "unmarked_books": sorted(unmarked_books),
        "dh_files_excluded_from_text_corpus": sorted(dh),
        "metadata_files": sorted(metadata),
    }


def inspect_xml_book(name: str, payload: bytes) -> dict[str, Any]:
    root = ET.fromstring(payload)
    counts: collections.Counter[str] = collections.Counter()
    parent_map: dict[ET.Element, ET.Element] = {}
    first_text: ET.Element | None = None
    element_count = 0
    for parent in root.iter():
        for child in list(parent):
            parent_map[child] = parent
    for element in root.iter():
        element_count += 1
        tag = local_name(element.tag)
        counts[tag] += 1
        if tag in TEXT_TAGS and first_text is None:
            first_text = element

    path_sample: list[dict[str, Any]] = []
    if first_text is not None:
        chain: list[ET.Element] = []
        node: ET.Element | None = first_text
        while node is not None and len(chain) < 8:
            chain.append(node)
            node = parent_map.get(node)
        for item in reversed(chain):
            path_sample.append({
                "tag": local_name(item.tag),
                "attributes": {local_name(k): v for k, v in item.attrib.items()},
            })

    structural_tags = []
    for element in root.iter():
        tag = local_name(element.tag)
        attrs = {local_name(k): v for k, v in element.attrib.items()}
        if attrs and (tag in {"div", "ab", "l", "p", "milestone", "c", "v"} or
                      any(k in attrs for k in ("type", "n", "id"))):
            if len(structural_tags) < 18:
                structural_tags.append({"tag": tag, "attributes": attrs})

    text_tag_total = sum(counts[tag] for tag in TEXT_TAGS)
    if text_tag_total == 0:
        raise ValueError(f"{name}: no w/k/q Hebrew text tags found")

    return {
        "name": name,
        "sha256": sha256(payload),
        "bytes": len(payload),
        "root_tag": local_name(root.tag),
        "element_count": element_count,
        "w_count": counts["w"],
        "k_count": counts["k"],
        "q_count": counts["q"],
        "text_tag_count": text_tag_total,
        "first_text_ancestor_path": path_sample,
        "structural_attribute_samples": structural_tags,
    }


def fetch_archive(url: str = SOURCE_URL, opener=urllib.request.urlopen) -> bytes:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "TorahTextResearch/1.0 (exact-source snapshot verification)",
            "Accept": "application/zip, application/octet-stream;q=0.9, */*;q=0.8",
        },
    )
    last_error: Exception | None = None
    for attempt in range(3):
        try:
            with opener(request, timeout=45) as response:
                if getattr(response, "status", 200) != 200:
                    raise OSError(f"unexpected_http_status_{response.status}")
                data = response.read()
            if len(data) != EXPECTED_BYTES:
                raise ValueError(f"archive_length_mismatch:{len(data)}")
            if sha256(data) != EXPECTED_SHA256:
                raise ValueError(f"archive_sha256_mismatch:{sha256(data)}")
            return data
        except Exception as exc:  # fail closed after bounded retries
            last_error = exc
            if attempt < 2:
                time.sleep(attempt + 1)
    raise RuntimeError(f"official_tanach_archive_fetch_failed:{last_error}") from last_error


def inspect_archive(data: bytes) -> dict[str, Any]:
    if len(data) != EXPECTED_BYTES or sha256(data) != EXPECTED_SHA256:
        raise ValueError("official_archive_integrity_check_failed")

    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"zip_crc_failure:{bad}")
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError("duplicate_zip_member_names")
        categories = classify_xml_files(names)
        license_members = [n for n in names if "license" in Path(n).name.casefold()]
        publisher_members = [n for n in names if "publisher" in Path(n).name.casefold()]
        if not license_members or not publisher_members:
            raise ValueError("license_or_publisher_metadata_missing_from_archive")

        book_reports = [
            inspect_xml_book(name, archive.read(name))
            for name in categories["unmarked_books"]
        ]
        if any(item["text_tag_count"] == 0 for item in book_reports):
            raise ValueError("empty_unmarked_book_file")

        metadata = {}
        for name in categories["metadata_files"]:
            raw = archive.read(name)
            metadata[name] = {
                "sha256": sha256(raw),
                "bytes": len(raw),
                "contains_version": EXPECTED_VERSION in raw.decode("utf-8", errors="replace"),
                "contains_build": EXPECTED_BUILD in raw.decode("utf-8", errors="replace"),
            }

        all_names = sorted(names)
        return {
            "schema_version": "tanach-us-uxlc-official-snapshot-inspection-v1",
            "status": "official_archive_hash_and_structure_verified",
            "source_url": SOURCE_URL,
            "license_url": LICENSE_URL,
            "technical_metadata_url": TECHNICAL_URL,
            "publisher_attribution": (
                "Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), "
                "Tanach.us Inc., West Redding, CT, USA, Oct 2026"
            ),
            "text_version": EXPECTED_VERSION,
            "build": EXPECTED_BUILD,
            "build_date_time": EXPECTED_BUILD_DATE,
            "archive_bytes": len(data),
            "archive_sha256": sha256(data),
            "archive_zip_crc_test": "passed",
            "zip_member_count": len(all_names),
            "xml_member_count": len(categories["xml_files"]),
            "unmarked_book_count": len(categories["unmarked_books"]),
            "dh_book_count_excluded_from_text_corpus": len(categories["dh_files_excluded_from_text_corpus"]),
            "metadata_xml_files": categories["metadata_files"],
            "license_metadata_files": license_members,
            "publisher_metadata_files": publisher_members,
            "unmarked_book_files": book_reports,
            "dh_files_excluded_from_text_corpus": categories["dh_files_excluded_from_text_corpus"],
            "metadata_xml_integrity": metadata,
            "all_archive_members": all_names,
            "training_started": False,
            "dataset_created": False,
            "model_weights_changed": False,
            "note": (
                "This workflow verifies and snapshots only the official current Tanach.us text archive. "
                "The five DH-marked book files are listed but excluded from the unmarked text corpus. "
                "No Sefaria version is assumed to match this snapshot. No dataset is created and no training runs."
            ),
        }


def run(output_dir: Path, archive_url: str = SOURCE_URL) -> dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = fetch_archive(archive_url)
    report = inspect_archive(payload)
    archive_path = output_dir / "Tanach.xml.zip"
    archive_path.write_bytes(payload)
    report_path = output_dir / "tanach_us_uxlc_snapshot_manifest.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output_dir / "SOURCE_AND_LICENSE.txt").write_text(
        "Source: " + SOURCE_URL + "\n"
        "License: " + LICENSE_URL + "\n"
        "Technical manifest: " + TECHNICAL_URL + "\n"
        "Text: UXLC 2.6, build 27.7, 18 Oct 2026 06:43\n"
        "Official archive SHA-256: " + EXPECTED_SHA256 + "\n"
        "Attribution: Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), "
        "Tanach.us Inc., West Redding, CT, USA, Oct 2026.\n"
        "Only biblical Hebrew text is covered by the unrestricted copying statement. "
        "Site files, look-and-feel, and third-party fonts are excluded.\n",
        encoding="utf-8",
    )
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    report = run(args.output_dir)
    print(json.dumps({
        "status": report["status"],
        "text_version": report["text_version"],
        "build": report["build"],
        "archive_bytes": report["archive_bytes"],
        "archive_sha256": report["archive_sha256"],
        "unmarked_book_count": report["unmarked_book_count"],
        "dh_book_count_excluded_from_text_corpus": report["dh_book_count_excluded_from_text_corpus"],
        "xml_member_count": report["xml_member_count"],
        "training_started": report["training_started"],
        "dataset_created": report["dataset_created"],
        "model_weights_changed": report["model_weights_changed"],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
