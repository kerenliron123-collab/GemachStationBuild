#!/usr/bin/env python3
"""Use IA OCR sidecar strictly as a page locator; never ingest it into training."""
from __future__ import annotations
import hashlib, json, re, urllib.request
from pathlib import Path

ITEM="talmudbavliimkol161unse"
NAME=f"{ITEM}_djvu.txt"
URL=f"https://archive.org/download/{ITEM}/{NAME}"
UA="TorahSourceAudit/1.0 (OCR locator only, not training source)"
MAX=20*1024*1024
PATTERNS=[
    re.compile(r"(?i)(?:דף\\s*)?כ[״׳\"']?ז\\s*(?:ע[״׳\"']?א|[.]?א)?"),
    re.compile(r"(?i)(?:דף\\s*)?כז\\s*[./-]\\s*א"),
    re.compile(r"(?i)27\\s*[abAB]"),
]
def main():
    req=urllib.request.Request(URL,headers={"User-Agent":UA})
    with urllib.request.urlopen(req,timeout=60) as resp:
        status=int(getattr(resp,"status",200))
        raw=resp.read(MAX+1)
    if len(raw)>MAX: raise RuntimeError("OCR sidecar exceeds 20 MiB cap")
    decoded=raw.decode("utf-8",errors="replace")
    pages=re.split(r"\\f",decoded)
    if len(pages)<=1:
        # IA DjVuTXT variants may encode page boundaries with page markers.
        pages=re.split(r"(?m)^\\s*(?:PAGE|Page)\\s+\\d+\\s*$",decoded)
    hits=[]
    for i,page in enumerate(pages):
        for pi,pat in enumerate(PATTERNS):
            for m in pat.finditer(page):
                hits.append({"page_index_zero_based":i,"pattern_index":pi,
                             "match":m.group(0),"context":page[max(0,m.start()-160):min(len(page),m.end()+240)]})
                if len(hits)>=100: break
            if len(hits)>=100: break
        if len(hits)>=100: break
    report={
        "item":ITEM,"url":URL,"status":status,"download_bytes":len(raw),
        "sha256_of_derivative_ocr_only":hashlib.sha256(raw).hexdigest(),
        "page_split_count":len(pages),"form_feed_count":decoded.count("\\f"),
        "hit_count":len(hits),"hits":hits,
        "caution":"OCR used only to navigate to a printed scan page; not accepted as source text and not used for SFT.",
        "training_authorized":False,"dataset_created":False,"model_weights_changed":False
    }
    out=Path("build/ia-bava-metzia-ocr-locator")
    out.mkdir(parents=True,exist_ok=True)
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
