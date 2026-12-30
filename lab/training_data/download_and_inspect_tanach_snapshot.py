#!/usr/bin/env python3
"""Download and pin the official Tanach.us XML snapshot by publisher SHA-256.

The companion workflow also compares the pinned XML with all full-book source candidates.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import time
import urllib.error
import urllib.request
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

URLS = [
    "https://hcanat.us/Books/Tanach.xml.zip",
    "https://www.tanach.us/Books/Tanach.xml.zip",
]
EXPECTED_SIZE = 2_395_050
EXPECTED_SHA256 = "423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3"
EXPECTED_VERSION = "UXLC 2.6"
EXPECTED_BUILD = "27.7"

def download(path: Path) -> tuple[str, int, str]:
    errors = []
    for url in URLS:
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Torah-Editor-Research/1.0"})
                with urllib.request.urlopen(req, timeout=60) as response:
                    if response.status != 200:
                        raise RuntimeError(f"HTTP {response.status}")
                    digest = hashlib.sha256()
                    size = 0
                    with path.open("wb") as out:
                        while True:
                            chunk = response.read(1024 * 1024)
                            if not chunk:
                                break
                            size += len(chunk)
                            digest.update(chunk)
                            out.write(chunk)
                return url, size, digest.hexdigest()
            except Exception as exc:
                errors.append(f"{url} attempt {attempt + 1}: {type(exc).__name__}: {exc}")
                time.sleep(2 ** attempt)
    raise RuntimeError("Could not download Tanach.xml.zip:\n" + "\n".join(errors))

def inspect_xml(archive: zipfile.ZipFile, member: str) -> dict:
    try:
        raw = archive.read(member)
        root = ET.fromstring(raw)
    except KeyError:
        return {"found": False}
    except ET.ParseError as exc:
        return {"found": True, "parse_error": str(exc)}
    all_text = " ".join(t.strip() for t in root.itertext() if t and t.strip())
    return {
        "found": True,
        "size_bytes": len(raw),
        "root_tag": root.tag,
        "root_attributes": root.attrib,
        "direct_children": [child.tag for child in list(root)[:25]],
        "text_node_count": sum(1 for t in root.itertext() if t and t.strip()),
        "text_preview": all_text[:800],
    }

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--output-dir", type=Path, required=True)
    args = p.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    archive_path = args.output_dir / "Tanach.xml.zip"
    used_url, size, sha = download(archive_path)
    if size != EXPECTED_SIZE:
        raise SystemExit(f"Archive size mismatch: expected {EXPECTED_SIZE}, got {size}")
    if sha != EXPECTED_SHA256:
        raise SystemExit(f"Archive SHA-256 mismatch: expected {EXPECTED_SHA256}, got {sha}")
    with zipfile.ZipFile(archive_path) as zf:
        names = zf.namelist()
        xml_members = [n for n in names if n.lower().endswith(".xml")]
        candidates = {}
        for leaf in ("Genesis.xml", "Psalms.xml", "Habakkuk.xml", "TanachHeader.xml", "TanachIndex.xml"):
            matches = [n for n in names if n.endswith(leaf)]
            candidates[leaf] = inspect_xml(zf, matches[0]) if matches else {"found": False}
        report = {
            "schema_version": "tanach-us-pinned-snapshot-report-v1",
            "status": "verified_publisher_published_snapshot_downloaded",
            "source_url": used_url,
            "publisher_reference_url": "https://hcanat.us/Pages/Technical.html",
            "text_version": EXPECTED_VERSION,
            "build": EXPECTED_BUILD,
            "build_datetime_utc": "2026-10-18T06:43:00",
            "archive_size_bytes": size,
            "archive_sha256": sha,
            "zip_entry_count": len(names),
            "xml_member_count": len(xml_members),
            "members": names,
            "samples": candidates,
            "candidate_manifest_comparison": "not_yet_performed",
            "training_authorized": False,
            "dataset_created": False,
            "training_started": False,
            "model_weights_changed": False,
        }
    report_path = args.output_dir / "tanach_source_snapshot_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
