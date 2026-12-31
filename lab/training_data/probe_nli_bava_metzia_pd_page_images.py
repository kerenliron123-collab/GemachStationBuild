#!/usr/bin/env python3
"""Fetch NLI Public Domain Bava Metzia record images for visual edition/page verification."""
from __future__ import annotations
import concurrent.futures, hashlib, json, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

DOCID="NNL_ALEPH21249631470005171"
MANIFEST_URL=f"https://iiif.nli.org.il/IIIFv21/DOCID/{DOCID}/manifest"
UA="TorahSourceAudit/1.0 (read-only NLI Bava Metzia page preview)"
PREVIEW_WIDTH=1800
MAX_BYTES=12*1024*1024
WORKERS=4

def get(url,limit):
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json,image/jpeg,*/*"})
    with urllib.request.urlopen(req,timeout=60) as r:
        status=int(getattr(r,"status",200)); body=r.read(limit+1)
    if len(body)>limit: raise RuntimeError(f"response exceeded {limit} byte limit")
    return status,body

def label(v):
    if isinstance(v,str): return v
    if isinstance(v,dict):
        for k in ("none","he","en"):
            x=v.get(k)
            if isinstance(x,list) and x:return str(x[0])
            if isinstance(x,str):return x
        for x in v.values():
            if isinstance(x,list) and x:return str(x[0])
            if isinstance(x,str):return x
    return ""

def get_image_id(c):
    anns=c.get("images") or []
    if anns:
        r=anns[0].get("resource") or {}
        sv=r.get("service") or []
        if isinstance(sv,dict):sv=[sv]
        return ((sv[0].get("@id") or sv[0].get("id")) if sv else None) or r.get("@id") or r.get("id")
    return None

def fetch_page(row,outdir):
    base=row["image_id"].rstrip("/")
    url=f"{base}/full/{PREVIEW_WIDTH},/0/default.jpg"
    path=outdir/f"page-{row['page']:02d}.jpg"
    result={**row,"url":url,"status":None,"error":None}
    try:
        status,data=get(url,MAX_BYTES); result["status"]=status
        if status!=200 or not data.startswith(bytes.fromhex("ffd8ff")):
            raise RuntimeError(f"non-JPEG response HTTP {status} magic={data[:12].hex()}")
        path.write_bytes(data)
        im=Image.open(path).convert("RGB")
        result.update({"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
                       "width":im.width,"height":im.height,"saved_file":path.name})
    except Exception as e:
        result["error"]=f"{type(e).__name__}: {e}"
    return result

def main():
    status,raw=get(MANIFEST_URL,12*1024*1024)
    manifest=json.loads(raw.decode("utf-8"))
    seq=manifest.get("sequences") or []
    canvases=(seq[0].get("canvases") or []) if seq else []
    if not canvases:canvases=manifest.get("items") or []
    if not canvases:raise RuntimeError("NLI Bava Metzia manifest has no canvases")
    rows=[]
    for i,c in enumerate(canvases):
        iid=get_image_id(c)
        if not iid:raise RuntimeError(f"missing image service id at page {i+1}")
        rows.append({"page":i+1,"canvas_label":label(c.get("label")),
                     "canvas_id":c.get("@id") or c.get("id"),"image_id":iid})
    out=Path("build/nli-bava-metzia-pd-pages")
    out.mkdir(parents=True,exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results=list(pool.map(lambda r:fetch_page(r,out),rows))
    successes=[r for r in results if r.get("saved_file")]
    # Whole page contact sheets, 4 pages per sheet for legible print identification.
    for offset in range(0,len(successes),4):
        batch=successes[offset:offset+4]
        sheet=Image.new("RGB",(2*650,2*900),(240,240,240))
        draw=ImageDraw.Draw(sheet)
        for j,row in enumerate(batch):
            im=Image.open(out/row["saved_file"]).convert("RGB")
            im.thumbnail((620,850))
            x=(j%2)*650+(650-im.width)//2
            y=(j//2)*900+35
            sheet.paste(im,(x,y))
            draw.text(((j%2)*650+10,(j//2)*900+8),f"Page {row['page']} — {row['canvas_label']}",fill="black")
        sheet.save(out/f"pages-{offset//4+1:02d}.jpg",quality=90)
    metadata=[{"label":label(m.get("label")),"value":label(m.get("value"))} for m in manifest.get("metadata") or []]
    report={
      "docid":DOCID,"manifest_url":MANIFEST_URL,"manifest_http_status":status,
      "manifest_label":label(manifest.get("label")),"canvas_count":len(canvases),
      "rights_metadata":manifest.get("license") or manifest.get("rights") or None,
      "metadata":metadata,"requested_preview_width":PREVIEW_WIDTH,
      "previews_successful":len(successes),"previews_failed":len(results)-len(successes),
      "pages":results,"ocr_used":False,"training_authorized":False,
      "dataset_created":False,"model_weights_changed":False,
      "note":"A visual scan witness only. Exact 27a page mapping and comparison to the stored 27a:1 source still require manual review."
    }
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="pages"},ensure_ascii=False,indent=2))
    print(json.dumps({"page_previews":[{"page":r["page"],"label":r["canvas_label"],"sha256":r.get("sha256"),"error":r.get("error")} for r in results]},ensure_ascii=False,indent=2))
    return 0 if len(successes)>=len(rows)-1 else 1
if __name__=="__main__":
    raise SystemExit(main())
