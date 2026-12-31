#!/usr/bin/env python3
"""Read-only NLI Search API lookup for the Ktiv/IIIF record linked to Rieti."""
from __future__ import annotations
import json, os, urllib.parse, urllib.request
from pathlib import Path

BASE = "https://api.nli.org.il/openlibrary/search"
QUERIES = [
    ("nli_docid_tail", "system_number,exact,990001072730205171"),
    ("source_marc_docid_tail", "system_number,exact,21250815790005171"),
    ("hebrew_title", "title,contains,בבא מציעא"),
    ("english_title", "title,contains,Bava Metzia"),
]
UA = "TorahSourceAudit/1.0 (NLI Search API public guest lookup)"

def main() -> int:
    key = os.environ.get("NLI_API_KEY", "").strip()
    if not key:
        raise SystemExit("NLI_API_KEY environment variable is required")
    reports = []
    for label, query in QUERIES:
        params = {
            "api_key": key, "query": query, "material_type": "manuscripts",
            "output_format": "json", "items_per_page": "10", "result_page": "1",
        }
        url = BASE + "?" + urllib.parse.urlencode(params)
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        row = {"query_label": label, "query": query, "status": None, "error": None, "result_count": 0, "records": []}
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                row["status"] = int(getattr(resp, "status", 200))
                data = json.loads(resp.read(8 * 1024 * 1024 + 1).decode("utf-8"))
            row["top_level_keys"] = list(data.keys()) if isinstance(data, dict) else []
            results = data.get("Results") or data.get("results") or data.get("docs") or data.get("items") or []
            if isinstance(results, dict):
                results = results.get("docs") or results.get("records") or []
            row["result_count"] = len(results) if isinstance(results, list) else None
            if isinstance(results, list):
                for item in results[:10]:
                    if not isinstance(item, dict):
                        continue
                    selected = {}
                    for k, v in item.items():
                        if any(t in k.lower() for t in ("recordid", "identifier", "system", "title", "docid", "link", "pid", "fulltext", "material")):
                            selected[k] = v
                    row["records"].append(selected or item)
            if not row["records"]:
                row["response_excerpt"] = json.dumps(data, ensure_ascii=False)[:5000]
        except Exception as exc:
            row["error"] = f"{type(exc).__name__}: {exc}"
        reports.append(row)
    out = Path("build/nli-search-api-lookup")
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(reports, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(reports, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
