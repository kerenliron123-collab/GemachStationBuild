import json
import time
from urllib.parse import urlparse
import requests

DATASETS = {
    "portal-daf-yomi/portal-daf-yomi-evaluation": [
        "data/train-00000-of-00001.parquet",
    ],
    "portal-daf-yomi/portal-daf-yomi-whisper-training": [
        "data/train-00000-of-00001.parquet",
        "data/eval-00000-of-00001.parquet",
    ],
    "portal-daf-yomi/portal-daf-yomi-whisper-dataset": [
        "data/train-00000-of-00001.parquet",
        "data/eval-00000-of-00001.parquet",
    ],
    "portal-daf-yomi/daf-yomi-talmud-whisper-training": [
        "data/train-00000-of-00001.parquet",
        "data/eval-00000-of-00001.parquet",
    ],
}

session = requests.Session()
session.headers.update({"User-Agent": "GemachStation-TorahLab/1.0", "Range": "bytes=0-1023"})
results = []

def probe(url):
    started = time.time()
    row = {"status": None, "content_length": None, "content_range": None, "final_host": None}
    try:
        with session.get(url, stream=True, allow_redirects=True, timeout=(15, 45)) as response:
            row["status"] = response.status_code
            row["content_length"] = response.headers.get("Content-Length")
            row["content_range"] = response.headers.get("Content-Range")
            row["final_host"] = urlparse(response.url).hostname
            row["elapsed_seconds"] = round(time.time() - started, 2)
            row["readable"] = response.status_code in (200, 206)
            if response.status_code in (401, 403):
                row["reason"] = "authentication_or_permission_required"
            elif response.status_code == 404:
                row["reason"] = "file_or_repository_not_found"
            elif response.status_code >= 400:
                row["reason"] = "http_error"
            return row
    except Exception as exc:
        row.update({
            "readable": False,
            "reason": type(exc).__name__,
            "error": str(exc)[:500],
            "elapsed_seconds": round(time.time() - started, 2)
        })
        return row

for dataset, paths in DATASETS.items():
    item = {"dataset": dataset, "readme": None, "parquet_candidates": []}
    root = "https://huggingface.co/datasets/" + dataset
    item["readme"] = probe(root + "/resolve/main/README.md")
    for path in paths:
        item["parquet_candidates"].append({"path": path, **probe(root + "/resolve/main/" + path)})
    item["has_direct_parquet"] = any(x.get("readable") for x in item["parquet_candidates"])
    print(json.dumps(item, ensure_ascii=False), flush=True)
    results.append(item)

out = {
    "test": "Unauthenticated direct-file access probe for Portal Daf Yomi datasets",
    "credentials_used": False,
    "datasets": results,
    "any_direct_parquet_accessible": any(x["has_direct_parquet"] for x in results)
}
with open("direct-data-access-report.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("\n=== SUMMARY ===")
print(json.dumps({k: v for k, v in out.items() if k != "datasets"}, ensure_ascii=False, indent=2))
