#!/usr/bin/env python3
"""Download selected Leiden Yerushalmi scan pages after exact Public Domain checks."""
from __future__ import annotations
import argparse, hashlib, json, re, time, urllib.parse, urllib.request
from io import BytesIO
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from PIL import Image
from audit_commons_leiden_pd_scans import classify_extmetadata

API = "https://commons.wikimedia.org/w/api.php"
UA = "GemachStation-Leiden-Page-Scan/1.0 (research source audit)"
PARENT_ID = "yerushalmi-leiden-ms-or4720-commons-ia-20261227"

def fetch_json(params: dict[str, Any], retries: int = 7) -> dict[str, Any]:
    url = API + "?" + urllib.parse.urlencode(params, doseq=True)
    last = None
    for attempt in range(retries):
        request = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json", "Api-User-Agent": UA})
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                data = json.loads(response.read().decode("utf-8"))
            if not isinstance(data, dict) or data.get("error"):
                raise RuntimeError("Commons API returned an error.")
            return data
        except HTTPError as exc:
            last = exc
            if exc.code not in {429, 500, 502, 503, 504} or attempt + 1 >= retries:
                raise
            retry = exc.headers.get("Retry-After") if exc.headers else None
            try: delay = max(float(retry), 3.0) if retry else min(60.0, 3.0 * (2 ** attempt))
            except (TypeError, ValueError): delay = min(60.0, 3.0 * (2 ** attempt))
            time.sleep(delay)
        except (URLError, TimeoutError, json.JSONDecodeError, RuntimeError) as exc:
            last = exc
            if attempt + 1 >= retries: raise
            time.sleep(min(60.0, 3.0 * (2 ** attempt)))
    raise RuntimeError(f"Commons API failed: {type(last).__name__}: {last}")

def load_sample(manifest: Path, title: str) -> dict[str, Any]:
    found = []
    for line in manifest.read_text(encoding="utf-8").splitlines():
        if not line.strip(): continue
        parent = json.loads(line)
        if parent.get("candidate_id") != PARENT_ID: continue
        for sample in parent.get("sample_file_checks", []):
            if sample.get("file_title") == title:
                row = dict(sample)
                row.update({"parent_candidate_id": parent["candidate_id"], "domain": parent["domain"],
                            "manuscript_shelfmark": parent.get("manuscript_shelfmark"),
                            "manuscript_copy_date": parent.get("manuscript_copy_date")})
                found.append(row)
    if len(found) != 1: raise ValueError(f"Expected one exact sample entry, got {len(found)}")
    row = found[0]
    rights = str(row.get("rights", "")).casefold()
    if row.get("rights_verified") is not True: raise ValueError("Exact file-page rights are not verified.")
    for token in ("public domain", "pd-scan", "public domain mark 1.0"):
        if token not in rights: raise ValueError(f"File-page evidence lacks {token!r}.")
    if "non-commercial" in rights or "by-nc" in rights: raise ValueError("Noncommercial scan is excluded.")
    return row

def get_image_info(
    row: dict[str, Any],
    fetcher: Callable[..., dict[str, Any]] = fetch_json,
) -> dict[str, Any]:
    title = row["file_title"]
    data = fetcher({"action":"query","format":"json","formatversion":2,"prop":"imageinfo",
                       "titles":title,"iiprop":"url|size|mime|extmetadata","iiurlwidth":3840})
    pages = (data.get("query") or {}).get("pages") or []
    if len(pages) != 1 or pages[0].get("title") != title: raise ValueError("Commons did not return exact file page.")
    infos = (pages[0].get("imageinfo") or [])[:1]
    if len(infos) != 1: raise ValueError("No unique imageinfo.")
    info = infos[0]
    rights = classify_extmetadata(info.get("extmetadata") or {})
    if rights.get("status") != "verified_public_domain_scan": raise ValueError(f"API rights not verified: {rights}")
    if rights.get("license_short_name", "").casefold() != "public domain": raise ValueError("API license is not Public domain.")
    if rights.get("usage_terms", "").casefold() != "public domain": raise ValueError("API usage terms are not Public domain.")
    if rights.get("copyrighted", "").casefold() not in {"false","no","0"}: raise ValueError("API Copyrighted flag is not false.")
    mime = str(info.get("mime","")).casefold()
    if mime not in {"image/jpeg","image/png"}: raise ValueError(f"Unexpected image MIME: {mime}")
    if not info.get("url") or not isinstance(info.get("size"), int): raise ValueError("Missing original URL or size.")
    return {"imageinfo": info, "rights": rights}

def fetch_image(
    url: str,
    expected_size: int,
    retries: int = 7,
    opener: Callable[..., Any] | None = None,
    sleeper: Callable[[float], None] = time.sleep,
) -> bytes:
    last = None
    open_url = opener or urllib.request.urlopen
    for attempt in range(retries):
        request = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/jpeg,image/png", "Accept-Encoding": "identity"})
        try:
            with open_url(request, timeout=120) as response:
                if getattr(response, "status", 200) != 200: raise RuntimeError("Image download did not return HTTP 200.")
                mime = response.headers.get("Content-Type", "").split(";")[0].strip().casefold()
                if mime not in {"image/jpeg","image/png"}: raise ValueError(f"Unexpected Content-Type {mime!r}")
                data = response.read()
            if expected_size is not None and len(data) != expected_size:
                raise ValueError(f"Downloaded {len(data)} bytes; Commons reports {expected_size}")
            return data
        except HTTPError as exc:
            last = exc
            if exc.code not in {429,500,502,503,504} or attempt + 1 >= retries: raise
            retry = exc.headers.get("Retry-After") if exc.headers else None
            try: delay = max(float(retry), 3.0) if retry else min(60.0, 3.0 * (2 ** attempt))
            except (TypeError, ValueError): delay = min(60.0, 3.0 * (2 ** attempt))
            sleeper(delay)
        except (URLError, TimeoutError) as exc:
            last = exc
            if attempt + 1 >= retries: raise
            sleeper(min(60.0, 3.0 * (2 ** attempt)))
    raise RuntimeError(f"Image download failed: {type(last).__name__}: {last}")

def fetch_image_with_thumbnail(info: dict[str, Any]) -> tuple[bytes, str, str, tuple[int,int] | None]:
    """Prefer full-resolution original; on persistent 429 use the exact page's 3840px Commons thumbnail."""
    try:
        data = fetch_image(info["url"], int(info["size"]))
        return data, info["url"], "Commons original image", (int(info["width"]), int(info["height"]))
    except HTTPError as exc:
        if exc.code != 429:
            raise
        thumb_url = info.get("thumburl")
        thumb_width = info.get("thumbwidth")
        thumb_height = info.get("thumbheight")
        if not thumb_url or not isinstance(thumb_width, int) or not isinstance(thumb_height, int):
            raise ValueError("Original image returned 429 and no verified 3840px thumbnail is available.") from exc
        thumb_mime = str(info.get("thumbmime") or info.get("mime") or "").casefold()
        if thumb_mime not in {"image/jpeg", "image/png"}:
            raise ValueError(f"Unexpected thumbnail MIME: {thumb_mime!r}") from exc
        data = fetch_image(thumb_url, None)
        return data, thumb_url, "Commons 3840px page thumbnail after original HTTP 429", (thumb_width, thumb_height)


def verify_image(data: bytes, mime: str, expected_dimensions: tuple[int,int] | None = None) -> dict[str, Any]:
    if mime == "image/jpeg" and not data.startswith(b"\xff\xd8\xff"): raise ValueError("Invalid JPEG signature")
    if mime == "image/png" and not data.startswith(b"\x89PNG\r\n\x1a\n"): raise ValueError("Invalid PNG signature")
    with Image.open(BytesIO(data)) as image: image.verify()
    with Image.open(BytesIO(data)) as image:
        width,height=image.size; fmt=str(image.format or "").upper()
    if width < 300 or height < 300: raise ValueError(f"Unexpectedly small scan: {width}x{height}")
    if expected_dimensions and (width, height) != expected_dimensions:
        raise ValueError(f"Image dimensions {(width,height)} differ from Commons metadata {expected_dimensions}")
    return {"mime_type":mime,"format":fmt,"bytes":len(data),"width":width,"height":height,
            "sha256":hashlib.sha256(data).hexdigest()}

def download_one(row: dict[str, Any], output_dir: Path) -> dict[str, Any]:
    checked = get_image_info(row)
    info = checked["imageinfo"]
    data, downloaded_from_url, download_method, expected_dimensions = fetch_image_with_thumbnail(info)
    fallback = download_method != "Commons original image"
    mime = str(info.get("thumbmime") if fallback else info["mime"]).casefold()
    integrity = verify_image(data, mime, expected_dimensions)
    output_dir.mkdir(parents=True, exist_ok=True)
    slug = re.sub(r"[^A-Za-z0-9._-]+", "-", row["file_title"].removeprefix("File:")).strip("-")[:100]
    target = output_dir / (slug + (".jpg" if integrity["format"] == "JPEG" else ".png"))
    target.write_bytes(data)
    return {
        "status":"public_domain_scan_page_downloaded_and_integrity_verified",
        "candidate_id":row["parent_candidate_id"],"domain":row["domain"],
        "file_title":row["file_title"],"page_url":row.get("page_url"),
        "original_file_url":info["url"],"downloaded_from_url":downloaded_from_url,
        "download_method":download_method,"is_thumbnail_fallback":fallback,
        "manuscript_shelfmark":row.get("manuscript_shelfmark"),
        "manuscript_copy_date":row.get("manuscript_copy_date"),"scan_description":row.get("scan_description",""),
        "rights":checked["rights"],"integrity":integrity,"saved_path":str(target),
        "transcription_created":False,"training_authorized":False,"dataset_imported":False,
        "model_weights_changed":False,
        "note":"Single scan page only; folio-to-text locator mapping and transcription remain pending."
    }

def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest", type=Path, required=True)
    p.add_argument("--file-title", required=True)
    p.add_argument("--output-dir", type=Path, required=True)
    p.add_argument("--summary", type=Path, required=True)
    a = p.parse_args()
    result = download_one(load_sample(a.manifest, a.file_title), a.output_dir)
    a.summary.parent.mkdir(parents=True, exist_ok=True)
    a.summary.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k:result[k] for k in ("status","file_title","integrity","training_authorized")}, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
