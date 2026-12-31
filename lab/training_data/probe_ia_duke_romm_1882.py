#!/usr/bin/env python3
"""Search Internet Archive metadata for the exact Duke/Romm 1882 Bava Metzia volume."""
from __future__ import annotations
import json, urllib.parse, urllib.request
from pathlib import Path

BASE = "https://archive.org/advancedsearch.php"
QUERIES = [
    'collection:duke_libraries AND title:talmud',
    'collection:hebrewlit AND title:talmud',
    'collection:duke_libraries AND (title:"Bava metsi" OR title:"Bava Metzia")',
]
FIELDS = ["identifier","title","year","date","volume","creator","contributor","collection","mediatype","description","licenseurl","rights","scanner","source"]
UA = "TorahSourceAudit/1.0 (public Internet Archive metadata lookup)"

def main() -> int:
    reports=[]
    for query in QUERIES:
        params=[("q",query),("rows","100"),("page","1"),("output","json")]
        params += [("fl[]",f) for f in FIELDS]
        url=BASE+"?"+urllib.parse.urlencode(params)
        req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json"})
        row={"query":query,"url":url,"status":None,"error":None,"numFound":None,"docs":[]}
        try:
            with urllib.request.urlopen(req,timeout=50) as resp:
                row["status"]=int(getattr(resp,"status",200))
                data=json.loads(resp.read(12*1024*1024+1).decode("utf-8"))
            response=data.get("response") or {}
            row["numFound"]=response.get("numFound")
            for doc in response.get("docs",[]):
                # retain complete metadata fields to validate exact volume and rights
                row["docs"].append(doc)
        except Exception as exc:
            row["error"]=f"{type(exc).__name__}: {exc}"
        reports.append(row)
    out=Path("build/ia-duke-romm-search")
    out.mkdir(parents=True,exist_ok=True)
    (out/"report.json").write_text(json.dumps(reports,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(reports,ensure_ascii=False,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
