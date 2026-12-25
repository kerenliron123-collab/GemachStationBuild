import concurrent.futures
import html
import json
import re
import sys
import threading
import time
from collections import Counter

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BOOKS_URL = "https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json"
ALLOWED = {"public domain", "public-domain", "cc0", "cc0-1.0", "cc-by", "cc-by-4.0", "cc-by-3.0", "cc-by-2.0"}
THREAD_LOCAL = threading.local()

def session():
    if not hasattr(THREAD_LOCAL, "session"):
        THREAD_LOCAL.session = requests.Session()
        THREAD_LOCAL.session.headers.update({"User-Agent": "GemachStation-TorahLab/1.0"})
    return THREAD_LOCAL.session

def classify(item):
    categories = item.get("categories") or []
    title = item.get("title") or ""
    if item.get("language") != "Hebrew":
        return None
    if categories[:2] == ["Tanakh", "Torah"] and len(categories) == 2:
        return "Tanakh"
    if categories[:2] == ["Tanakh", "Prophets"] and len(categories) == 2:
        return "Tanakh"
    if categories[:2] == ["Tanakh", "Writings"] and len(categories) == 2:
        return "Tanakh"
    if categories[:2] == ["Talmud", "Bavli"] and len(categories) == 3 and categories[2].startswith("Seder "):
        return "Bavli"
    if categories[:2] == ["Talmud", "Yerushalmi"] and len(categories) == 3 and categories[2].startswith("Seder "):
        return "Yerushalmi"
    if categories[:2] == ["Halakhah", "Shulchan Arukh"] and len(categories) == 2 and title.startswith("Shulchan Arukh, "):
        return "ShulchanArukh"
    if categories[:2] == ["Halakhah", "Mishneh Torah"] and len(categories) == 3 and categories[2].startswith("Sefer ") and title.startswith("Mishneh Torah, "):
        return "MishnehTorah"
    return None

def license_class(value):
    value = str(value or "").strip().lower().replace("_", "-")
    if value in ALLOWED:
        return "permissive"
    if "noncommercial" in value or "non-commercial" in value or "cc-by-nc" in value:
        return "noncommercial"
    if "sharealike" in value or "share-alike" in value or "cc-by-sa" in value or value.endswith("-sa"):
        return "sharealike"
    return "unknown_or_review"

def flatten_text(obj, out):
    if isinstance(obj, str):
        value = html.unescape(re.sub(r"<[^>]+>", " ", obj))
        value = re.sub(r"\s+", " ", value).strip()
        if value:
            out.append(value)
    elif isinstance(obj, list):
        for value in obj:
            flatten_text(value, out)
    elif isinstance(obj, dict):
        for key in ("text", "he", "contents"):
            if key in obj:
                flatten_text(obj[key], out)

def is_hebrew_text(text):
    if not text:
        return False
    hebrew = sum(1 for char in text if "\u05d0" <= char <= "\u05ea")
    letters = sum(1 for char in text if char.isalpha())
    return letters > 0 and hebrew / letters >= 0.55

def fetch_item(item):
    result = {key: item.get(key) for key in ("kind", "title", "versionTitle", "categories", "json_url")}
    try:
        response = session().get(item["json_url"], timeout=(20, 120))
        response.raise_for_status()
        doc = response.json()
        result["license"] = doc.get("license")
        result["license_class"] = license_class(doc.get("license"))
        result["isSource"] = doc.get("isSource")
        result["isPrimary"] = doc.get("isPrimary")
        result["actualLanguage"] = doc.get("actualLanguage")
        result["versionSource"] = doc.get("versionSource")
        if result["license_class"] != "permissive" or result["isSource"] is not True or result["isPrimary"] is not True:
            result["included"] = False
            result["skip_reason"] = "license_or_source_status"
            return result
        segments = []
        flatten_text(doc.get("text", doc.get("he")), segments)
        clean = [segment for segment in segments if len(segment) >= 12 and is_hebrew_text(segment)]
        if not clean:
            result["included"] = False
            result["skip_reason"] = "no_sufficient_hebrew_text"
            return result
        result["segments"] = clean
        result["included"] = True
        result["segment_count"] = len(clean)
        result["character_count"] = sum(len(segment) for segment in clean)
        result["hebrew_character_count"] = sum(sum(1 for char in segment if "\u05d0" <= char <= "\u05ea") for segment in clean)
    except Exception as exc:
        result["included"] = False
        result["skip_reason"] = "fetch_error"
        result["error"] = f"{type(exc).__name__}: {str(exc)[:400]}"
    return result

def main():
    started = time.time()
    response = requests.get(BOOKS_URL, headers={"User-Agent": "GemachStation-TorahLab/1.0"}, timeout=(20, 120))
    response.raise_for_status()
    index = response.json()
    catalog = []
    for item in index.get("books", []):
        kind = classify(item)
        if kind and item.get("versionTitle") != "merged" and item.get("json_url"):
            catalog.append({
                "kind": kind,
                "title": item.get("title"),
                "versionTitle": item.get("versionTitle"),
                "categories": item.get("categories"),
                "json_url": item.get("json_url")
            })

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as executor:
        futures = [executor.submit(fetch_item, item) for item in catalog]
        for count, future in enumerate(concurrent.futures.as_completed(futures), 1):
            results.append(future.result())
            if count % 50 == 0:
                print(json.dumps({"progress": count, "total": len(catalog)}, ensure_ascii=False), flush=True)

    included = [item for item in results if item.get("included")]
    excluded = Counter(item.get("skip_reason", "unknown") for item in results if not item.get("included"))
    category_summary = {}
    for category in sorted({item["kind"] for item in catalog}):
        rows = [item for item in included if item["kind"] == category]
        category_summary[category] = {
            "source_versions": len(rows),
            "segments": sum(item["segment_count"] for item in rows),
            "characters": sum(item["character_count"] for item in rows),
            "hebrew_characters": sum(item["hebrew_character_count"] for item in rows),
        }

    total_segments = 0
    total_chars = 0
    output_path = "primary-torah-text-corpus.jsonl"
    with open(output_path, "w", encoding="utf-8") as output:
        for item in sorted(included, key=lambda row: (row["kind"], row["title"], row["versionTitle"])):
            for segment_index, text in enumerate(item["segments"]):
                record = {
                    "text": text,
                    "source_type": item["kind"],
                    "work": item["title"],
                    "version": item["versionTitle"],
                    "license": item["license"],
                    "attribution": item["versionSource"],
                    "source_url": item["json_url"],
                    "segment_index": segment_index,
                }
                output.write(json.dumps(record, ensure_ascii=False) + "\n")
                total_segments += 1
                total_chars += len(text)

    # Expose the approved source list without duplicating its text payload.
    approved_sources = [{
        "source_type": item["kind"],
        "work": item["title"],
        "version": item["versionTitle"],
        "license": item["license"],
        "attribution": item["versionSource"],
        "source_url": item["json_url"],
        "segments": item["segment_count"],
        "characters": item["character_count"],
    } for item in included]

    report = {
        "test": "Build attribution-preserving text corpus from explicit permissive primary Hebrew Torah texts",
        "catalog_generated_at": index.get("generated_at"),
        "catalog_version_count": len(catalog),
        "included_source_versions": len(included),
        "excluded_versions": sum(excluded.values()),
        "excluded_reasons": dict(excluded),
        "categories": category_summary,
        "total_segments": total_segments,
        "total_characters": total_chars,
        "policy": "Include only explicit Public Domain, CC0 or CC-BY licenses, isSource=true, isPrimary=true, and predominantly Hebrew-script source text. Exclude NC, SA, unknown and non-primary versions.",
        "limitations": [
            "No Bavli version passed the explicit permissive-license filter.",
            "This is text-only data, not paired Gemara audio and transcript.",
            "No model weights were changed by this corpus build.",
            "Each source's version, license, attribution and URL are retained in every JSONL record."
        ],
        "approved_sources": approved_sources,
        "elapsed_seconds": round(time.time() - started, 2),
    }
    with open("primary-torah-text-corpus-manifest.json", "w", encoding="utf-8") as output:
        json.dump(report, output, ensure_ascii=False, indent=2)
    with open("primary-torah-text-attributions.txt", "w", encoding="utf-8") as output:
        output.write("Primary Hebrew Torah Text Corpus — attribution register\n")
        output.write("Only explicit Public Domain, CC0 or CC-BY versions, with isSource=true and isPrimary=true, are included.\n")
        output.write("Retain this attribution register with any derivative dataset or model.\n\n")
        for source in approved_sources:
            output.write(
                f"{source['source_type']} | {source['work']} | {source['version']} | "
                f"{source['license']} | {source.get('attribution') or 'No separate attribution URL supplied'} | "
                f"{source['source_url']}\n"
            )
    print("\n=== PRIMARY TORAH TEXT CORPUS SUMMARY ===")
    print(json.dumps({key: value for key, value in report.items() if key != "approved_sources"}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
