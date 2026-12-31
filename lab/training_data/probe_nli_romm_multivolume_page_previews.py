#!/usr/bin/env python3
"""Fetch NLI IIIF page previews and make human-readable contact sheets (no OCR)."""
from __future__ import annotations
import concurrent.futures, hashlib, json, time, urllib.error, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

DOCID="NNL_ALEPH21244157330005171"
MANIFEST_URL=f"https://iiif.nli.org.il/IIIFv21/DOCID/{DOCID}/manifest"
UA="TorahSourceAudit/1.0 (read-only NLI catalog scan contact sheet)"
PREVIEW_WIDTH=526
MAX_BYTES=1_500_000
WORKERS=8
PAGES_PER_SHEET=20

def fetch(url,limit=12*1024*1024):
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json,image/jpeg,*/*"})
    with urllib.request.urlopen(req,timeout=45) as r:
        status=int(getattr(r,"status",200)); body=r.read(limit+1)
    if len(body)>limit: raise RuntimeError(f"response too large: {len(body)}")
    return status,body

def label(v):
    if isinstance(v,str): return v
    if isinstance(v,dict):
        for k in ("none","he","en"):
            x=v.get(k)
            if isinstance(x,list) and x: return str(x[0])
            if isinstance(x,str): return x
        for x in v.values():
            if isinstance(x,list) and x: return str(x[0])
            if isinstance(x,str): return x
    return ""

def get_image_id(canvas):
    anns=canvas.get("images") or []
    if anns:
        resource=anns[0].get("resource") or {}
        service=resource.get("service") or []
        if isinstance(service,dict): service=[service]
        if service: return service[0].get("@id") or service[0].get("id")
        return resource.get("@id") or resource.get("id")
    for item in canvas.get("items") or []:
        for ann in item.get("items") or []:
            body=ann.get("body") or {}
            service=body.get("service") or []
            if isinstance(service,dict): service=[service]
            if service: return service[0].get("id") or service[0].get("@id")
            return body.get("id")
    return None

def one_page(row,outdir):
    iid=row["image_id"].rstrip("/")
    url=f"{iid}/full/{PREVIEW_WIDTH},/0/default.jpg"
    path=outdir/f"page-{row['page']:03d}.jpg"
    result={**row,"preview_url":url,"status":None,"error":None}
    for attempt in range(3):
        try:
            status,data=fetch(url,MAX_BYTES)
            result["status"]=status
            if status!=200 or not data.startswith(bytes.fromhex("ffd8ff")):
                raise RuntimeError(f"not a JPEG response (HTTP {status}; magic {data[:12].hex()})")
            path.write_bytes(data)
            im=Image.open(path).convert("RGB")
            result.update({"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),
                           "width":im.width,"height":im.height,"saved_file":path.name})
            # Make a larger header crop that preserves folio/title markings.
            header=im.crop((0,0,im.width,min(140,im.height)))
            result["header_crop_file"]=f"header-{row['page']:03d}.jpg"
            header.save(outdir/result["header_crop_file"],quality=92)
            return result
        except urllib.error.HTTPError as e:
            result["error"]=f"{type(e).__name__}: {e}"
            if e.code not in (429,500,502,503,504) or attempt==2:
                return result
            time.sleep(0.5*(attempt+1))
        except Exception as e:
            result["error"]=f"{type(e).__name__}: {e}"
            if attempt==2:
                return result
            time.sleep(0.5*(attempt+1))
    return result
    return result

def main():
    status,raw=fetch(MANIFEST_URL)
    data=json.loads(raw.decode("utf-8"))
    seq=data.get("sequences") or []
    canvases=(seq[0].get("canvases") or []) if seq else []
    if not canvases: canvases=data.get("items") or []
    if not canvases: raise RuntimeError("manifest has no canvases")
    out=Path("build/nli-romm-multivolume-previews")
    out.mkdir(parents=True,exist_ok=True)
    rows=[]
    for idx,c in enumerate(canvases):
        image=get_image_id(c)
        if not image: raise RuntimeError(f"missing image id at canvas {idx}")
        rows.append({"page":idx+1,"canvas_label":label(c.get("label")),
                     "canvas_id":c.get("@id") or c.get("id"),"image_id":image})
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results=list(pool.map(lambda r:one_page(r,out),rows))
    ok=[r for r in results if r.get("status")==200 and not r.get("error")]
    # Full-size thumbnail contact sheets: 20 pages per sheet, each 280x215.
    for offset in range(0,len(results),PAGES_PER_SHEET):
        batch=results[offset:offset+PAGES_PER_SHEET]
        cols=4; cell_w=300; cell_h=255
        rows_n=(len(batch)+cols-1)//cols
        sheet=Image.new("RGB",(cols*cell_w,rows_n*cell_h),(238,238,238))
        draw=ImageDraw.Draw(sheet)
        for j,row in enumerate(batch):
            if not row.get("saved_file"): continue
            im=Image.open(out/row["saved_file"]).convert("RGB")
            im.thumbnail((280,215))
            x=(j%cols)*cell_w+(cell_w-im.width)//2
            y=(j//cols)*cell_h+24
            sheet.paste(im,(x,y))
            draw.text(((j%cols)*cell_w+8,(j//cols)*cell_h+5),
                      f"Page {row['page']} {row['canvas_label']}",fill="black")
        sheet.save(out/f"contact-{offset//PAGES_PER_SHEET+1:02d}.jpg",quality=90)
    # Header-only sheets: 4 columns x 8 rows, image text crops scaled for rapid comparison.
    for offset in range(0,len(results),32):
        batch=results[offset:offset+32]
        cols=4; cell_w=300; cell_h=105
        sheet=Image.new("RGB",(cols*cell_w,8*cell_h),(245,245,245))
        draw=ImageDraw.Draw(sheet)
        for j,row in enumerate(batch):
            if not row.get("header_crop_file"): continue
            im=Image.open(out/row["header_crop_file"]).convert("RGB")
            im.thumbnail((290,75))
            x=(j%cols)*cell_w+5; y=(j//cols)*cell_h+25
            sheet.paste(im,(x,y))
            draw.text(((j%cols)*cell_w+5,(j//cols)*cell_h+5),f"Page {row['page']}",fill="black")
        sheet.save(out/f"headers-{offset//32+1:02d}.jpg",quality=90)
    meta=[]
    for m in data.get("metadata") or []:
        meta.append({"label":label(m.get("label")),"value":label(m.get("value"))})
    report={
      "docid":DOCID,"manifest_url":MANIFEST_URL,"http_status":status,
      "manifest_label":label(data.get("label")),"canvas_count":len(canvases),
      "rights_metadata":data.get("license") or data.get("rights") or None,
      "metadata":meta,"preview_width_requested":PREVIEW_WIDTH,
      "page_previews_successful":len(ok),"page_previews_failed":len(results)-len(ok),
      "pages":results,
      "visual_review_required":True,
      "ocr_used":False,
      "training_authorized":False,"dataset_created":False,"model_weights_changed":False
    }
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="pages"},ensure_ascii=False,indent=2))
    print(json.dumps({"failed_pages":[r for r in results if r.get("error")]},ensure_ascii=False,indent=2))
    return 0 if len(ok)>=len(results)-2 else 1
if __name__=="__main__":
    raise SystemExit(main())
