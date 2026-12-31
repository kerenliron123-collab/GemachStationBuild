#!/usr/bin/env python3
"""Research-only OCR/page mapping probe for Archive.org item sefermishnehtora048800.

Downloads only small metadata/OCR indexes and queries Archive's documented BookReader
search endpoint. It never changes source permissions or candidate status.
"""
from __future__ import annotations
import argparse
import hashlib
import gzip
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

IDENTIFIER = "sefermishnehtora048800"
ROOT = Path(__file__).resolve().parent
REQUESTS = ROOT / "blind_evaluation_split_clean_candidate_requests.jsonl"
APPROVALS = ROOT / "human_approvals.jsonl"
TARGETS = {
    "Mishneh Torah, Slaves 1:1",
    "Mishneh Torah, Slaves 1:2",
    "Mishneh Torah, Slaves 1:4",
    "Mishneh Torah, Slaves 1:5",
    "Mishneh Torah, Slaves 1:6",
}
USER_AGENT = "TorahEditorResearch/1.0 (source-page mapping; contact through repository issues)"


def fetch(url: str, timeout: int = 90, retries: int = 3) -> bytes:
    last: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return response.read()
        except Exception as exc:  # network/HTTP errors are recorded in the report
            last = exc
            time.sleep(2 ** attempt)
    raise RuntimeError(f"GET failed after {retries} attempts: {url}: {last}")


def request_json(url: str) -> dict[str, Any]:
    raw = fetch(url)
    return json.loads(raw.decode("utf-8-sig"))


def parse_jsonp(raw: bytes) -> dict[str, Any]:
    value = raw.decode("utf-8-sig", errors="replace").strip()
    left, right = value.find("{"), value.rfind("}")
    if left < 0 or right < left:
        raise ValueError(f"BookReader JSIA response did not contain JSON object: {value[:600]}")
    return json.loads(value[left:right + 1])


def clean_query(text: str, max_words: int = 8) -> str:
    text = re.sub(r"""["״׳'.,;:!?()\[\]{}־–—]""", " ", text)
    words = [word for word in text.split() if len(word) > 1]
    return " ".join(words[:max_words])


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def recursive_page_records(value: Any, output: dict[int, dict[str, Any]]) -> None:
    if isinstance(value, dict):
        if isinstance(value.get("leafNum"), int):
            leaf = value["leafNum"]
            output[leaf] = {
                "leafNum": leaf,
                "uri": value.get("uri"),
                "width": value.get("width"),
                "height": value.get("height"),
                "pageType": value.get("pageType"),
                "pageSide": value.get("pageSide"),
                "pageNum": value.get("pageNum"),
                "displayPageNum": value.get("displayPageNum"),
                "pageNumber": value.get("pageNumber"),
            }
        for child in value.values():
            recursive_page_records(child, output)
    elif isinstance(value, list):
        for child in value:
            recursive_page_records(child, output)


def archive_url(server: str, path: str) -> str:
    if path.startswith("http://") or path.startswith("https://"):
        return path
    return "https://" + server.rstrip("/") + "/" + path.lstrip("/")


def parse_scandata(path: Path) -> dict[int, dict[str, Any]]:
    result: dict[int, dict[str, Any]] = {}
    if not path.exists():
        return result
    try:
        root = ET.parse(path).getroot()
        for node in root.iter():
            if node.tag.endswith("page"):
                leaf = node.attrib.get("leafNum") or node.attrib.get("leafnum") or node.attrib.get("leaf")
                if leaf is None:
                    continue
                try:
                    leaf_i = int(leaf)
                except ValueError:
                    continue
                fields: dict[str, Any] = dict(node.attrib)
                for child in node:
                    tag = child.tag.split("}")[-1]
                    if tag in {"pageNumber", "pageType", "pageSide", "addToAccessFormats"}:
                        fields[tag] = child.text
                result[leaf_i] = fields
    except Exception:
        pass
    return result


def parse_page_numbers(path: Path) -> dict[int, dict[str, Any]]:
    if not path.exists():
        return {}
    try:
        obj = json.loads(path.read_text(encoding="utf-8-sig"))
        pages = obj.get("pages", []) if isinstance(obj, dict) else obj
        return {
            int(row["leafNum"]): {
                "leafNum": int(row["leafNum"]),
                "pageNumber": row.get("pageNumber"),
                "confidence": row.get("confidence"),
                "pageProb": row.get("pageProb"),
                "wordConf": row.get("wordConf"),
            }
            for row in pages
            if isinstance(row, dict) and str(row.get("leafNum", "")).isdigit()
        }
    except Exception:
        return {}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", default="artifacts/rambam-volume-iv-ocr-probe")
    args = parser.parse_args()
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    report: dict[str, Any] = {
        "identifier": IDENTIFIER,
        "created_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "status": "probe_started",
        "targets": [],
        "errors": [],
        "permissions_changed": False,
        "candidate_statuses_changed": False,
        "inference_executed": False,
        "blind_packet_created": False,
        "training_started": False,
        "model_weights_changed": False,
    }

    try:
        metadata = request_json(f"https://archive.org/metadata/{IDENTIFIER}")
        (out / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
        server = metadata.get("d1") or metadata.get("d2") or metadata.get("server")
        directory = metadata.get("dir")
        if not server or not directory:
            raise RuntimeError(f"Metadata API did not provide d1/d2 and dir: d1={metadata.get('d1')!r}, d2={metadata.get('d2')!r}, dir={directory!r}")
        if "." not in server:
            server = server + ".us.archive.org"
        report["archive_route"] = {"server": server, "dir": directory, "item_id": IDENTIFIER}
        report["metadata_files"] = [
            {"name": x.get("name"), "size": x.get("size"), "sha1": x.get("sha1")}
            for x in metadata.get("files", [])
            if x.get("name") in {
                IDENTIFIER + "_djvu.txt",
                IDENTIFIER + "_page_numbers.json",
                IDENTIFIER + "_scandata.xml",
                IDENTIFIER + "_jp2.zip",
            }
        ]
    except Exception as exc:
        report["errors"].append({"stage": "metadata", "error": str(exc)})
        (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return 0

    # Fetch the page-number map and scandata. The OCR text is fetched only as a fallback.
    files_base = f"https://archive.org/download/{IDENTIFIER}/"
    for filename in (
        IDENTIFIER + "_page_numbers.json",
        IDENTIFIER + "_scandata.xml",
        IDENTIFIER + "_hocr_pageindex.json.gz",
        IDENTIFIER + "_hocr_searchtext.txt.gz",
    ):
        try:
            raw = fetch(files_base + urllib.parse.quote(filename))
            (out / filename).write_bytes(raw)
            report.setdefault("downloaded_assets", []).append({"name": filename, "bytes": len(raw)})
            if filename.endswith(".json.gz"):
                decoded = gzip.decompress(raw)
                decoded_path = out / filename.removesuffix(".gz")
                decoded_path.write_bytes(decoded)
                obj = json.loads(decoded.decode("utf-8-sig"))
                report["hocr_page_index"] = {
                    "decoded_bytes": len(decoded),
                    "type": type(obj).__name__,
                    "keys": list(obj.keys())[:20] if isinstance(obj, dict) else None,
                    "sample": obj[:5] if isinstance(obj, list) else {
                        key: value[:5] if isinstance(value, list) else value
                        for key, value in obj.items()
                    } if isinstance(obj, dict) else str(obj)[:1000],
                }
            elif filename.endswith("_hocr_searchtext.txt.gz"):
                decoded = gzip.decompress(raw)
                decoded_path = out / filename.removesuffix(".gz")
                decoded_path.write_bytes(decoded)
                text_preview = decoded.decode("utf-8-sig", errors="replace")
                report["hocr_search_text"] = {
                    "decoded_bytes": len(decoded),
                    "characters": len(text_preview),
                    "form_feed_count": text_preview.count("\\f"),
                    "line_count": text_preview.count("\\n") + 1,
                    "head": text_preview[:2500],
                    "tail": text_preview[-1200:],
                }
        except Exception as exc:
            report["errors"].append({"stage": "download_index", "file": filename, "error": str(exc)})

    page_number_map = parse_page_numbers(out / (IDENTIFIER + "_page_numbers.json"))

    # Load candidates from the pinned, approved-by-user request manifest.
    requests = [row for row in read_jsonl(REQUESTS) if row.get("domain") == "rambam" and row.get("reference") in TARGETS]
    if len(requests) != 5:
        raise RuntimeError(f"Expected five Rambam Slaves candidate requests; found {len(requests)}")
    approvals = read_jsonl(APPROVALS)
    approval_by_source = {
        row.get("source_id"): row for row in approvals
        if row.get("domain") == "rambam" and row.get("reference") in TARGETS
    }
    for candidate in requests:
        approval = approval_by_source.get(candidate.get("source_id"))
        if not approval or not isinstance(approval.get("source_text"), str):
            raise RuntimeError(f"Missing exact approved source text for {candidate.get('reference')}")
        source_sha = hashlib.sha256(approval["source_text"].encode("utf-8")).hexdigest()
        if source_sha != candidate.get("source_text_sha256") or source_sha != approval.get("source_text_sha256"):
            raise RuntimeError(f"Source SHA-256 mismatch for {candidate.get('reference')}")
        candidate["source_text"] = approval["source_text"]

    # Fetch BookReader's page model to resolve leaf numbers to page image URLs.
    page_records: dict[int, dict[str, Any]] = {}
    jsia_url = archive_url(server, "/BookReader/BookReaderJSIA.php") + "?" + urllib.parse.urlencode({
        "id": IDENTIFIER, "itemPath": directory, "server": server,
        "format": "jsonp", "subPrefix": IDENTIFIER
    }).replace("%2F", "/")
    report["bookreader_jsia_url"] = jsia_url
    try:
        jsia = parse_jsonp(fetch(jsia_url))
        (out / "bookreader_jsia.json").write_text(json.dumps(jsia, ensure_ascii=False, indent=2), encoding="utf-8")
        recursive_page_records(jsia, page_records)
        report["bookreader_page_model"] = {
            "page_record_count": len(page_records),
            "sample": [page_records[x] for x in sorted(page_records)[:3]],
        }
    except Exception as exc:
        report["errors"].append({"stage": "bookreader_jsia", "error": str(exc)})

    downloaded_page_images: set[int] = set()

    # Query Archive's documented fulltext/inside.php endpoint. Query using leading
    # source fragments and then a second, mid-passage fragment to reduce OCR variance.
    for candidate in requests:
        source = candidate["source_text"]
        words = re.sub(r"""["״׳'.,;:!?()\[\]{}־–—]""", " ", source).split()
        phrases = []
        if words:
            phrases.append(" ".join(words[:8]))
        if len(words) > 16:
            phrases.append(" ".join(words[len(words)//2:len(words)//2 + 7]))
        entry = {
            "reference": candidate["reference"],
            "source_id": candidate["source_id"],
            "source_text_sha256": candidate["source_text_sha256"],
            "queries": [],
        }
        for phrase in phrases:
            query = '"' + phrase + '"'
            params = urllib.parse.urlencode({
                "item_id": IDENTIFIER,
                "doc": IDENTIFIER,
                "path": directory,
                "q": query,
            }).replace("%2F", "/")
            url = archive_url(server, "/fulltext/inside.php") + "?" + params
            try:
                result = request_json(url)
                matches = result.get("matches") or []
                leaf_numbers = sorted({
                    int(par.get("page"))
                    for match in matches
                    for par in (match.get("par") or [])
                    if str(par.get("page", "")).isdigit()
                })
                match_info = []
                for match in matches[:20]:
                    par_leafs = []
                    for par in match.get("par") or []:
                        try:
                            leaf = int(par.get("page"))
                        except Exception:
                            continue
                        par_leafs.append(leaf)
                        if leaf not in page_records:
                            continue
                        image_uri = page_records[leaf].get("uri")
                        if image_uri and leaf not in downloaded_page_images and len(downloaded_page_images) < 15:
                            image_url = archive_url(server, image_uri)
                            image_name = f"{candidate['source_id']}-leaf-{leaf}.jpg"
                            try:
                                image_bytes = fetch(image_url, timeout=90, retries=2)
                                (out / image_name).write_bytes(image_bytes)
                                page_records[leaf]["downloaded_image"] = image_name
                                downloaded_page_images.add(leaf)
                            except Exception as image_exc:
                                report["errors"].append({"stage": "page_image", "leaf": leaf, "error": str(image_exc)})
                    match_info.append({
                        "text": match.get("text"),
                        "leaf_numbers": par_leafs,
                        "display_page_numbers": [page_records[x].get("displayPageNum") or page_records[x].get("pageNum") for x in par_leafs if x in page_records],
                    })
                entry["queries"].append({
                    "phrase": phrase,
                    "url": url,
                    "error": result.get("error"),
                    "indexed": result.get("indexed"),
                    "match_count": len(matches),
                    "leaf_numbers": leaf_numbers,
                    "matches": match_info,
                })
            except Exception as exc:
                entry["queries"].append({"phrase": phrase, "url": url, "error": str(exc), "match_count": 0})
        report["targets"].append(entry)

    # OCR already points to physical leaf 341 (printed page 61) for the start of Hilkhot Avadim.
    # Download adjacent pages 61-63 for direct visual source review; this is evidence collection only.
    candidate_page_image_review = []
    for leaf in (341, 342, 343):
        page_record = page_records.get(leaf)
        page_number = page_number_map.get(leaf)
        if not page_record or not page_record.get("uri"):
            candidate_page_image_review.append({
                "leaf": leaf,
                "page_number": page_number,
                "status": "page_image_uri_missing",
            })
            continue
        image_name = f"rambam-volume-iv-candidate-leaf-{leaf}.jp2"
        try:
            image_bytes = fetch(page_record["uri"], timeout=120, retries=3)
            (out / image_name).write_bytes(image_bytes)
            candidate_page_image_review.append({
                "leaf": leaf,
                "page_number": page_number,
                "status": "downloaded_for_visual_review",
                "file": image_name,
                "bytes": len(image_bytes),
                "width": page_record.get("width"),
                "height": page_record.get("height"),
                "ppi": page_record.get("ppi"),
            })
        except Exception as image_exc:
            candidate_page_image_review.append({
                "leaf": leaf,
                "page_number": page_number,
                "status": "download_failed",
                "error": str(image_exc),
            })
    report["candidate_page_image_review"] = candidate_page_image_review

    # Also try exact/normalized token snippets against the page-indexed hOCR search text.
    hocr_search_path = out / (IDENTIFIER + "_hocr_searchtext.txt")
    if hocr_search_path.exists():
        hocr_text = hocr_search_path.read_text(encoding="utf-8-sig", errors="replace")
        report["hocr_candidate_snippets"] = []
        for candidate in requests:
            phrase = clean_query(candidate["source_text"], 10)
            tokens = phrase.split()
            # Keep uncommon multi-word sequences; do not claim this fuzzy search is proof.
            searches = [phrase]
            if len(tokens) >= 6:
                searches.extend([" ".join(tokens[:6]), " ".join(tokens[len(tokens)//2:len(tokens)//2 + 6])])
            rows = []
            for query_text in searches:
                found = hocr_text.find(query_text)
                rows.append({
                    "query": query_text,
                    "found": found >= 0,
                    "offset": found if found >= 0 else None,
                    "context": hocr_text[max(0, found - 200):found + 500] if found >= 0 else None,
                })
            report["hocr_candidate_snippets"].append({
                "reference": candidate["reference"],
                "source_text_sha256": candidate["source_text_sha256"],
                "searches": rows,
            })

    # Attempt to obtain OCR text as a secondary diagnostic, if search returned nothing.
    if not any(q.get("match_count", 0) for item in report["targets"] for q in item["queries"]):
        filename = IDENTIFIER + "_djvu.txt"
        try:
            raw = fetch(files_base + urllib.parse.quote(filename), timeout=180, retries=2)
            (out / filename).write_bytes(raw)
            text = raw.decode("utf-8-sig", errors="replace")
            report["ocr_text_fallback"] = {"downloaded_bytes": len(raw), "characters": len(text)}
            for item in report["targets"]:
                candidate = next(x for x in requests if x["source_id"] == item["source_id"])
                phrase = clean_query(candidate["source_text"], 7)
                needle = phrase[:50]
                index = text.find(needle)
                item["ocr_text_fallback"] = {
                    "needle": needle,
                    "exact_prefix_found": index >= 0,
                    "context": text[max(0, index - 250):index + 500] if index >= 0 else None,
                }
        except Exception as exc:
            report["errors"].append({"stage": "djvu_text_fallback", "file": filename, "error": str(exc)})

    scandata = parse_scandata(out / (IDENTIFIER + "_scandata.xml"))
    for item in report["targets"]:
        for query_result in item["queries"]:
            for leaf in query_result.get("leaf_numbers", []):
                query_result.setdefault("scandata", {})[str(leaf)] = scandata.get(leaf)
                query_result.setdefault("page_numbers", {})[str(leaf)] = page_number_map.get(leaf)
                query_result.setdefault("bookreader_pages", {})[str(leaf)] = page_records.get(leaf)

    report["status"] = "completed_with_matches" if any(
        q.get("match_count", 0) for item in report["targets"] for q in item["queries"]
    ) else "completed_no_search_matches"
    report["page_mappings_verified"] = False
    report["note"] = (
        "A search hit identifies candidate OCR leaves only. The print page must still be visually inspected "
        "before source_authority_review_status can be changed."
    )
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "archive_route": report.get("archive_route"),
        "page_model_count": len(page_records),
        "targets": [
            {"reference": item["reference"], "queries": [
                {"phrase": q["phrase"], "match_count": q.get("match_count"), "leaf_numbers": q.get("leaf_numbers"), "error": q.get("error")}
                for q in item["queries"]
            ]}
            for item in report["targets"]
        ],
        "errors": report["errors"],
        "report": str(out / "report.json"),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
