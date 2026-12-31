#!/usr/bin/env python3
"""Enumerate the parent Vilna Shas scan collection and identify its Bava Metzia item."""
from __future__ import annotations
import json, urllib.parse, urllib.request
from pathlib import Path

QUERIES=[
 'collection:Talmud_Bavli_Vilna_images AND mediatype:texts',
 'collection:Talmud_Bavli_Vilna_images AND (title:"Bava Metzia" OR title:"Bava metsi")',
 'identifier:talmudbavliimkol131unse',
]
FIELDS=["identifier","title","volume","date","year","publisher","contributor","collection",
        "rights","licenseurl","license","description","creator","source","mediatype","identifier-ark"]
UA="TorahSourceAudit/1.0 (read-only Internet Archive collection item search)"
def fetch(q):
 params=[("q",q),("rows","100"),("page","1"),("output","json")]
 params.extend(("fl[]",f) for f in FIELDS)
 url="https://archive.org/advancedsearch.php?"+urllib.parse.urlencode(params)
 req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json"})
 with urllib.request.urlopen(req,timeout=60) as r:
  status=int(getattr(r,"status",200)); raw=r.read(12*1024*1024+1)
 if len(raw)>12*1024*1024: raise RuntimeError("IA advanced-search response exceeded 12 MiB")
 data=json.loads(raw.decode("utf-8"))
 response=data.get("response") or {}
 return {"query":q,"url":url,"http_status":status,"numFound":response.get("numFound"),
         "docs":response.get("docs") or []}
def main():
 out=[]
 for q in QUERIES:
  try: out.append(fetch(q))
  except Exception as e: out.append({"query":q,"error":f"{type(e).__name__}: {e}"})
 # Also resolve the most likely 13th-volume id directly; 404 means no direct record.
 direct={"identifier":"talmudbavliimkol131unse"}
 try:
  url="https://archive.org/metadata/talmudbavliimkol131unse"
  req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json"})
  with urllib.request.urlopen(req,timeout=60) as r:
   direct["http_status"]=int(getattr(r,"status",200))
   meta=json.loads(r.read(20*1024*1024+1).decode("utf-8"))
  m=meta.get("metadata") or {}
  keys=["identifier","title","volume","date","year","publisher","contributor","collection","rights","licenseurl","license","description","source","mediatype","identifier-ark","imagecount","image_count"]
  direct["metadata"]={k:m.get(k) for k in keys if k in m}
  direct["files"]=[{"name":f.get("name"),"size":f.get("size"),"format":f.get("format"),"private":f.get("private")}
                  for f in meta.get("files",[]) if any(f.get("name","").lower().endswith(x) for x in (".pdf",".jp2.zip",".scandata.xml",".xml"))]
 except Exception as e: direct["error"]=f"{type(e).__name__}: {e}"
 report={"collection":"Talmud_Bavli_Vilna_images","queries":out,"direct_volume13_record":direct,
         "training_authorized":False,"dataset_created":False,"model_weights_changed":False,
         "note":"A collection membership or parent PDM label is not automatically treated as a per-item training license; exact item rights must be inspected."}
 p=Path("build/ia-vilna-parent-bava-metzia")
 p.mkdir(parents=True,exist_ok=True)
 (p/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(report,ensure_ascii=False,indent=2))
 return 0
if __name__=="__main__":
 raise SystemExit(main())
