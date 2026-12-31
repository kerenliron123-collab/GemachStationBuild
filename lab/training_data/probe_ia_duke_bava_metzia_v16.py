#!/usr/bin/env python3
"""Read-only Internet Archive metadata inspection for Duke's 1882 Bava Metzia volume 16."""
from __future__ import annotations
import hashlib, json, urllib.request
from pathlib import Path

IDENTIFIER = "talmudbavliimkol161unse"
URL = f"https://archive.org/metadata/{IDENTIFIER}"
UA = "TorahSourceAudit/1.0 (read-only IA item metadata inspection)"

def main() -> int:
    req = urllib.request.Request(URL, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        status = int(getattr(resp, "status", 200))
        data = json.loads(resp.read(30 * 1024 * 1024 + 1).decode("utf-8"))
    meta = data.get("metadata") or {}
    files = data.get("files") or []
    important = [
        "identifier","title","title_alt","creator","contributor","collection","date","year",
        "volume","description","publisher","language","mediatype","rights","licenseurl",
        "license","access-restricted-item","noindex","source","call_number","barcode",
        "ppi","image_count","pages","publicdate","addeddate","scanner","scanningcenter"
    ]
    summary = {k: meta.get(k) for k in important if k in meta}
    file_rows=[]
    for f in files:
        name=f.get("name","")
        if any(s in name.lower() for s in (
            ".pdf",".jp2",".zip",".xml",".txt",".json",".djvu",".sqlite",".mrc"
        )) or name.endswith(("__ia_thumb.jpg","_page_numbers.json")):
            file_rows.append({
                "name": name, "size": f.get("size"), "format": f.get("format"),
                "source": f.get("source"), "md5": f.get("md5"), "sha1": f.get("sha1"),
                "private": f.get("private"), "summation": f.get("summation")
            })
    report = {
        "identifier": IDENTIFIER, "metadata_url": URL, "http_status": status,
        "metadata": summary, "file_count": len(files), "files": file_rows,
        "item_metadata_sha256": hashlib.sha256(
            json.dumps(summary, ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest(),
        "training_authorized": False, "dataset_imported": False, "model_weights_changed": False
    }
    out=Path("build/ia-duke-bava-metzia-v16")
    out.mkdir(parents=True,exist_ok=True)
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
