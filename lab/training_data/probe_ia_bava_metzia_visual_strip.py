#!/usr/bin/env python3
"""Download a narrow strip of original BookReader page images for visual folio verification."""
from __future__ import annotations
import hashlib, json, urllib.parse, urllib.request
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

ITEM="talmudbavliimkol161unse"
SERVER="ia800902.us.archive.org"
ZIP=f"/3/items/{ITEM}/{ITEM}_jp2.zip"
LEAVES=list(range(64,75))
SCALE=2
UA="TorahSourceAudit/1.0 (original scan page visual locator)"
MAX_BYTES=18*1024*1024

def main():
    out=Path("build/ia-bava-metzia-image-strip")
    out.mkdir(parents=True,exist_ok=True)
    report=[]
    thumbs=[]
    for leaf in LEAVES:
        filename=f"{ITEM}_jp2/{ITEM}_{leaf:04d}.jp2"
        params={"zip":ZIP,"file":filename,"id":ITEM,"scale":str(SCALE),"rotate":"0"}
        url=f"https://{SERVER}/BookReader/BookReaderImages.php?"+urllib.parse.urlencode(params)
        req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"image/jpeg,image/*,*/*"})
        row={"leaf":leaf,"filename":filename,"url":url,"status":None,"error":None}
        try:
            with urllib.request.urlopen(req,timeout=60) as resp:
                row["status"]=int(getattr(resp,"status",200))
                row["content_type"]=resp.headers.get("Content-Type","")
                data=resp.read(MAX_BYTES+1)
            if len(data)>MAX_BYTES:
                raise RuntimeError("image response exceeded 18 MiB cap")
            if not data.startswith(bytes.fromhex("ffd8ff")):
                row["response_magic"]=data[:32].hex()
                raise RuntimeError("response is not a JPEG image")
            path=out/f"leaf-{leaf:04d}.jpg"
            path.write_bytes(data)
            im=Image.open(path).convert("RGB")
            row.update({"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
                        "width":im.width,"height":im.height,"saved_file":path.name})
            # label and fit thumbnails only for an internal contact sheet
            thumb=im.copy()
            thumb.thumbnail((360,520))
            canvas=Image.new("RGB",(380,560),"white")
            canvas.paste(thumb,((380-thumb.width)//2,28))
            ImageDraw.Draw(canvas).text((10,7),f"leaf {leaf}",fill="black")
            thumbs.append(canvas)
        except Exception as e:
            row["error"]=f"{type(e).__name__}: {e}"
        report.append(row)
    if thumbs:
        cols=3; rows=(len(thumbs)+cols-1)//cols
        sheet=Image.new("RGB",(cols*380,rows*560),(235,235,235))
        for i,t in enumerate(thumbs): sheet.paste(t,((i%cols)*380,(i//cols)*560))
        sheet.save(out/"contact-sheet.jpg",quality=88)
    final={"item":ITEM,"leaves":LEAVES,"scale":SCALE,"success_count":sum(r.get("status")==200 and not r.get("error") for r in report),
           "images":report,"purpose":"Visual location of the printed folio marker only; image text is not transcribed or ingested.",
           "training_authorized":False,"dataset_created":False,"model_weights_changed":False}
    (out/"report.json").write_text(json.dumps(final,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
    print(json.dumps(final,ensure_ascii=False,indent=2))
    return 0 if final["success_count"]==len(LEAVES) else 1
if __name__=="__main__":
    raise SystemExit(main())
