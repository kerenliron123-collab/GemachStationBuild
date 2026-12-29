#!/usr/bin/env python3
"""Download exact Sefaria Hebrew Orach Chayim 1893-version text files.

Source-retrieval utility only: it does not approve training, rights, page mapping,
or OCR. Downloaded texts stay outside Git. Python 3.9+, standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

EXPORT_COMMIT = "b271cadec2cb978599a7742a7626eefc37a41cfa"
EXPORT_INDEX_BLOB = "d838e3a90536a79afbef70d73a686fbf2c54b1ce"
INDEX_VERSION_TITLE = "Maginei Eretz Shulchan Aruch Orach Chaim, Lemberg, 1893"
PAYLOAD_VERSION_TITLE = "Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893"
EXPECTED_MAIN_TITLE = "Shulchan Arukh, Orach Chayim"
EXPECTED_LANGUAGE = "he"
EXPECTED_LICENSE = "Public Domain"
EXPECTED_MAIN_JSON_SHA256 = "43674e34511a5634e5fdbdf6d4ed13d53c1873e4ad3cab7ebc7f1feb89fc62d7"
EXPECTED_MAIN_SHA256_SOURCE_REPO = "matanpaul/lean-shulchan-aruch"
EXPECTED_MAIN_SHA256_SOURCE_COMMIT = "7850b1b2c4e2b8a931f136272da532404e4410bc"
EXPECTED_MAIN_SHA256_SOURCE_PATH = "tools/corpus.py"
INDEX_URL = (
    "https://raw.githubusercontent.com/Sefaria/Sefaria-Export/"
    + EXPORT_COMMIT + "/books.json"
)
EXPECTED_COUNT = 14


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    """Return Git's SHA-1 for a blob, including its NUL-terminated header."""
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return hashlib.sha1(header + data).hexdigest()


def get_bytes(url: str, timeout: int) -> bytes:
    request = urllib.request.Request(
        url, headers={"User-Agent": "Torah-Lab-source-audit/1.3"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status} for {url}")
        return response.read()


def safe_name(title: str) -> str:
    value = title.lower()
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value or "text"


def select_records(index: dict) -> list[dict]:
    rows = [
        row for row in index.get("books", [])
        if row.get("language") == "Hebrew"
        and row.get("versionTitle") == INDEX_VERSION_TITLE
        and "Shulchan Arukh" in row.get("categories", [])
    ]
    rows.sort(key=lambda row: (
        row.get("title") != EXPECTED_MAIN_TITLE,
        row.get("title", "").casefold()
    ))
    if len(rows) != EXPECTED_COUNT:
        raise RuntimeError(
            f"Expected {EXPECTED_COUNT} exact-version records; found {len(rows)}. "
            "Do not continue with a changed index without review."
        )
    if rows[0].get("title") != EXPECTED_MAIN_TITLE:
        raise RuntimeError("Exact base Shulchan Arukh record was not first.")
    if any(not row.get("json_url") for row in rows):
        raise RuntimeError("One or more exact-version records have no JSON URL.")
    return rows


def validate_payload(payload: dict, expected_title: str) -> None:
    """Reject payloads that do not identify the requested Hebrew PD edition."""
    if not isinstance(payload, dict):
        raise RuntimeError(f"{expected_title}: JSON root is not an object")
    expected = {
        "title": expected_title,
        "versionTitle": PAYLOAD_VERSION_TITLE,
        "language": EXPECTED_LANGUAGE,
        "license": EXPECTED_LICENSE,
    }
    mismatches = []
    for field, wanted in expected.items():
        actual = payload.get(field)
        if actual != wanted:
            mismatches.append(f"{field}: expected {wanted!r}, got {actual!r}")
    if mismatches:
        raise RuntimeError(
            f"{expected_title}: payload metadata mismatch: " + "; ".join(mismatches)
        )


def validate_pinned_payload_sha256(expected_title: str, actual_sha256: str) -> None:
    """Pin the base text to an independent, source-code-documented raw JSON digest."""
    if expected_title == EXPECTED_MAIN_TITLE and actual_sha256 != EXPECTED_MAIN_JSON_SHA256:
        raise RuntimeError(
            "Base Orach Chayim JSON SHA-256 mismatch: "
            f"expected {EXPECTED_MAIN_JSON_SHA256}, got {actual_sha256}"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--download", action="store_true",
        help="Download all 14 JSON records. Without this flag, only print the source list."
    )
    parser.add_argument(
        "--out", type=Path, default=Path("orach_chaim_1893_reference"),
        help="New output directory; existing non-empty directories are refused."
    )
    parser.add_argument("--timeout", type=int, default=60)
    args = parser.parse_args()

    try:
        index_bytes = get_bytes(INDEX_URL, args.timeout)
        actual_index_blob = git_blob_sha1(index_bytes)
        if actual_index_blob != EXPORT_INDEX_BLOB:
            raise RuntimeError(
                "Pinned books.json Git blob mismatch: "
                f"expected {EXPORT_INDEX_BLOB}, got {actual_index_blob}"
            )
        index = json.loads(index_bytes.decode("utf-8"))
        rows = select_records(index)
        print(f"Verified exact index: {EXPORT_COMMIT}")
        print(f"Index Git blob SHA-1: {actual_index_blob}")
        print(f"Index SHA-256: {sha256(index_bytes)}")
        print(f"Index versionTitle: {INDEX_VERSION_TITLE}")
        print(f"Payload versionTitle expected: {PAYLOAD_VERSION_TITLE}")
        print(f"Base JSON SHA-256 pin: {EXPECTED_MAIN_JSON_SHA256}")
        print(f"Records: {len(rows)} (base text + 13 commentaries)")
        for number, row in enumerate(rows, 1):
            print(f"{number:02d}. {row['title']}")
            print(f"    {row['json_url']}")
        if not args.download:
            print("\nDry run only. Add --download to fetch the JSON records.")
            return 0

        target = args.out.expanduser().resolve()
        if target.exists():
            if not target.is_dir() or any(target.iterdir()):
                raise RuntimeError(
                    f"Output directory already exists and is not empty: {target}"
                )
        else:
            target.parent.mkdir(parents=True, exist_ok=True)

        stage = Path(tempfile.mkdtemp(
            prefix=target.name + ".partial-", dir=target.parent
        ))
        downloaded = []
        try:
            for number, row in enumerate(rows, 1):
                filename = f"{number:02d}-{safe_name(row['title'])}.json"
                content = get_bytes(row["json_url"], args.timeout)
                parsed = json.loads(content.decode("utf-8"))
                validate_payload(parsed, row["title"])
                payload_sha256 = sha256(content)
                validate_pinned_payload_sha256(row["title"], payload_sha256)
                (stage / filename).write_bytes(content)
                downloaded.append({
                    "title": row["title"],
                    "index_version_title": row["versionTitle"],
                    "payload_version_title": parsed["versionTitle"],
                    "language": parsed["language"],
                    "license": parsed["license"],
                    "version_source": parsed.get("versionSource"),
                    "url": row["json_url"],
                    "filename": filename,
                    "bytes": len(content),
                    "sha256": payload_sha256,
                    "sha256_pin": EXPECTED_MAIN_JSON_SHA256 if row["title"] == EXPECTED_MAIN_TITLE else None,
                    "json_root_type": type(parsed).__name__,
                    "download_status": "downloaded_json_and_edition_metadata_verified"
                })
                print(
                    f"Downloaded and verified {number}/{len(rows)}: "
                    f"{filename} ({len(content)} bytes)"
                )

            result_manifest = {
                "schema": "sefaria_orach_chaim_download_manifest.v2",
                "retrieved_utc": datetime.now(timezone.utc).isoformat(),
                "export_commit": EXPORT_COMMIT,
                "export_index_blob_sha": EXPORT_INDEX_BLOB,
                "export_index_sha256": sha256(index_bytes),
                "index_version_title_exact": INDEX_VERSION_TITLE,
                "payload_version_title_exact": PAYLOAD_VERSION_TITLE,
                "expected_language": EXPECTED_LANGUAGE,
                "expected_license": EXPECTED_LICENSE,
                "main_json_sha256_pin": EXPECTED_MAIN_JSON_SHA256,
                "main_json_sha256_pin_source": {
                    "repository": EXPECTED_MAIN_SHA256_SOURCE_REPO,
                    "commit": EXPECTED_MAIN_SHA256_SOURCE_COMMIT,
                    "path": EXPECTED_MAIN_SHA256_SOURCE_PATH,
                    "note": "External source-code pin; this run must still verify it against the downloaded raw JSON bytes."
                },
                "records_downloaded": len(downloaded),
                "records": downloaded,
                "use_boundary": {
                    "evaluation_candidate_only": True,
                    "training_approved": False,
                    "page_alignment_approved": False,
                    "source_text_approved": False,
                    "note": (
                        "Do not upload source text files to Git or use for training. "
                        "Complete rights, scan alignment and model-overlap audits first."
                    )
                }
            }
            (stage / "download_manifest.json").write_text(
                json.dumps(result_manifest, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8"
            )
            if target.exists():
                target.rmdir()
            stage.rename(target)
            print(f"\nCompleted: {target}")
            print("Downloaded source files are local-only; not copied to Git.")
            return 0
        except Exception:
            shutil.rmtree(stage, ignore_errors=True)
            raise

    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
