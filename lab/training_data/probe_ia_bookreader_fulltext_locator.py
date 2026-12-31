#!/usr/bin/env python3
"""Query the exact full-text endpoint embedded in IA's BookReader manifest."""
from __future__ import annotations
import json, urllib.parse, urllib.request
from pathlib import Path

ITEM="talmudbavliimkol161unse"
SERVER="ia800902.us.archive.org"
ITEM_PATH="/3/items/talmudbavliimkol161unse"
QUERIES=["דף כז","כז ע״א","כ״ז ע״א"]
UA="TorahSourceAudit/1.0 (BookReader search navigation only)"
def main():
    rows=[]
    for q in QUERIES:
        params={
            "item_id":ITEM,"doc":ITEM,"q":q,"path":ITEM_PATH,
            "pre_tag":"<IA_FTS_MATCH>","post_tag":"</IA_FTS_MATCH>"
        }
        url=f"https://{SERVER}/fulltext/inside.php?"+urllib.parse.urlencode(params)
        req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json,text/plain,*/*"})
        row={"query":q,"url":url,"status":None,"error":None}
        try:
            with urllib.request.urlopen(req,timeout=30) as resp:
                row["status"]=int(getattr(resp,"status",200))
                row["content_type"]=resp.headers.get("Content-Type","")
                body=resp.read(2*1024*1024+1)
            if len(body)>2*1024*1024:
                row["error"]="response over 2 MiB safety cap"
            else:
                txt=body.decode("utf-8",errors="replace")
                try:
                    data=json.loads(txt)
                    row["json_type"]=type(data).__name__
                    if isinstance(data,dict):
                        row["keys"]=list(data)
                        row["response"]=data
                    else: row["response"]=data
                except Exception:
                    row["response_excerpt"]=txt[:8000]
        except Exception as exc:
            row["error"]=f"{type(exc).__name__}: {exc}"
        rows.append(row)
    report={
        "item":ITEM,"server":SERVER,"item_path":ITEM_PATH,
        "queries":rows,
        "usage_note":"These search results are only page-navigation hints. Any target page must be confirmed visually against the original scan.",
        "training_authorized":False,"source_text_transcribed":False,
        "dataset_created":False,"model_weights_changed":False
    }
    out=Path("build/ia-bookreader-fulltext-locator")
    out.mkdir(parents=True,exist_ok=True)
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
