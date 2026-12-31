#!/usr/bin/env python3
"""Download selected NLI IIIF pages at high resolution to identify tractate and printed folios."""
from __future__ import annotations
import hashlib,json,urllib.request
from pathlib import Path

PAGES=[
 ("first_text_spread","FL78114341"),
 ("next_spread","FL78114347"),
 ("later_spread","FL78114353"),
]
UA="TorahSourceAudit/1.0 (NLI IIIF high-resolution visual page identification)"
def main():
 out=Path("build/nli-frankfurt-kellner-highres-pages")
 out.mkdir(parents=True,exist_ok=True)
 report=[]
 for label,pid in PAGES:
  base=f"https://iiif.nli.org.il/IIIFv21/{pid}"
  row={"label":label,"pid":pid,"info_url":base+"/info.json"}
  try:
   req=urllib.request.Request(base+"/info.json",headers={"User-Agent":UA,"Accept":"application/json"})
   with urllib.request.urlopen(req,timeout=60) as r:
    row["info_status"]=int(getattr(r,"status",200))
    info=json.loads(r.read(2*1024*1024+1).decode("utf-8"))
   row["original_width"]=info.get("width"); row["original_height"]=info.get("height")
   url=base+"/full/2400,/0/default.jpg"
   req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"image/jpeg"})
   with urllib.request.urlopen(req,timeout=60) as r:
    row["preview_status"]=int(getattr(r,"status",200)); data=r.read(12*1024*1024+1)
   if len(data)>12*1024*1024: raise RuntimeError("preview exceeded 12MiB")
   if not data.startswith(bytes.fromhex("ffd8ff")): raise RuntimeError("response is not JPEG")
   fn=f"{pid}-2400.jpg"; (out/fn).write_bytes(data)
   row.update({"preview_bytes":len(data),"preview_sha256":hashlib.sha256(data).hexdigest(),"saved_file":fn})
  except Exception as e:
   row["error"]=f"{type(e).__name__}: {e}"
  report.append(row)
 (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(report,ensure_ascii=False,indent=2))
 return 0 if all(x.get("saved_file") for x in report) else 1
if __name__=="__main__":
 raise SystemExit(main())
