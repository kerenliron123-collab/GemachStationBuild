#!/usr/bin/env python3
"""Fetch selected NLI Frankfurt/Kellner scan leaves at high resolution for visual identification."""
from __future__ import annotations
import hashlib,json,urllib.request
from pathlib import Path
from PIL import Image,ImageDraw

PAGES=[
 ("page_04","FL78114347"),
 ("page_05","FL78114353"),
 ("page_06","FL78114362"),
 ("page_07","FL78114371"),
 ("page_08","FL78114379"),
 ("page_09","FL78114385"),
 ("page_10","FL78114391"),
]
UA="TorahSourceAudit/1.0 (NLI IIIF high-resolution visual page identification)"
def main():
 out=Path("build/nli-frankfurt-kellner-highres-pages")
 out.mkdir(parents=True,exist_ok=True)
 report=[]; thumbs=[]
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
   fn=f"{pid}-2400.jpg"; target=out/fn; target.write_bytes(data)
   im=Image.open(target).convert("RGB")
   row.update({"preview_bytes":len(data),"preview_sha256":hashlib.sha256(data).hexdigest(),
               "width":im.width,"height":im.height,"saved_file":fn})
   im.thumbnail((560,780))
   thumb=Image.new("RGB",(580,820),"white")
   thumb.paste(im,((580-im.width)//2,30))
   ImageDraw.Draw(thumb).text((10,8),f"{label} / {pid}",fill="black")
   thumbs.append(thumb)
  except Exception as e:
   row["error"]=f"{type(e).__name__}: {e}"
  report.append(row)
 if thumbs:
  cols=2; rows=(len(thumbs)+cols-1)//cols
  sheet=Image.new("RGB",(cols*580,rows*820),(235,235,235))
  for i,im in enumerate(thumbs): sheet.paste(im,((i%cols)*580,(i//cols)*820))
  sheet.save(out/"contact.jpg",quality=90)
 (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(report,ensure_ascii=False,indent=2))
 return 0 if all(x.get("saved_file") for x in report) else 1
if __name__=="__main__":
 raise SystemExit(main())
