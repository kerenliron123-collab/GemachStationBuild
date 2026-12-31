#!/usr/bin/env python3
"""Probe Internet Archive's documented experimental Book APIs for exact Bava Metzia 27a locator."""
from __future__ import annotations
import json, urllib.parse, urllib.request
from pathlib import Path

ITEM="talmudbavliimkol161unse"
BASE=f"https://api.archivelab.org/books/{ITEM}"
QUERIES=["דף כז","כז עא","כז ע״א","בבא מציעא כז"]
UA="TorahSourceAudit/1.0 (read-only IA Book API probe)"

def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=40) as resp:
        status=int(getattr(resp,"status",200))
        raw=resp.read(4*1024*1024+1)
    if len(raw)>4*1024*1024: raise RuntimeError("response exceeded 4 MiB cap")
    return status,json.loads(raw.decode("utf-8-sig"))

def main():
    out={"item":ITEM,"book_metadata":None,"pages_list":None,"search_results":[]}
    for name,url in [
        ("metadata",BASE),
        ("pages",BASE+"/pages")
    ]:
        try:
            status,data=get_json(url)
            if name=="metadata":
                out["book_metadata"]={"status":status,"keys":list(data) if isinstance(data,dict) else None,
                                     "data":data}
            else:
                out["pages_list"]={"status":status,"type":type(data).__name__,
                                   "count":len(data) if hasattr(data,"__len__") else None,
                                   "first_8":data[:8] if isinstance(data,list) else data}
        except Exception as exc:
            out[name+"_error"]=f"{type(exc).__name__}: {exc}"
    for q in QUERIES:
        url=BASE+"/searchinside?"+urllib.parse.urlencode({"q":q})
        row={"query":q,"url":url}
        try:
            status,data=get_json(url)
            row.update({"status":status,"type":type(data).__name__})
            # Keep results small and structural. No extracted OCR text used for training.
            if isinstance(data,dict):
                row["keys"]=list(data)
                for key in ("matches","results","items","matchesCount","numFound","pages"):
                    if key in data:
                        val=data[key]
                        row[key]=val[:5] if isinstance(val,list) else val
                if not any(k in row for k in ("matches","results","items","matchesCount","numFound","pages")):
                    row["response_excerpt"]=json.dumps(data,ensure_ascii=False)[:3500]
            else:
                row["response_excerpt"]=str(data)[:3500]
        except Exception as exc:
            row["error"]=f"{type(exc).__name__}: {exc}"
        out["search_results"].append(row)
    outdir=Path("build/ia-book-api-bava-metzia")
    outdir.mkdir(parents=True,exist_ok=True)
    (outdir/"report.json").write_text(json.dumps(out,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(out,ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
