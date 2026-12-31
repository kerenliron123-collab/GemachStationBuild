#!/usr/bin/env python3
"""Read-only NLI IIIF manifest inspection for the catalogued Bava Metzia PD scan."""
from __future__ import annotations
import json, urllib.request
from pathlib import Path

DOCID="NNL_ALEPH21249631470005171"
URL=f"https://iiif.nli.org.il/IIIFv21/DOCID/{DOCID}/manifest"
UA="TorahSourceAudit/1.0 (NLI Bava Metzia catalog scan map)"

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

def image_id(c):
    anns=c.get("images") or []
    if anns:
        r=anns[0].get("resource") or {}
        sv=r.get("service") or []
        if isinstance(sv,dict): sv=[sv]
        return ((sv[0].get("@id") or sv[0].get("id")) if sv else None) or r.get("@id") or r.get("id")
    for item in c.get("items") or []:
        for ann in item.get("items") or []:
            b=ann.get("body") or {}
            sv=b.get("service") or []
            if isinstance(sv,dict): sv=[sv]
            return ((sv[0].get("id") or sv[0].get("@id")) if sv else None) or b.get("id")
    return None

def main():
    req=urllib.request.Request(URL,headers={"User-Agent":UA,"Accept":"application/ld+json, application/json"})
    with urllib.request.urlopen(req,timeout=60) as resp:
        status=int(getattr(resp,"status",200))
        raw=resp.read(15*1024*1024+1)
        ctype=resp.headers.get("Content-Type","")
    if len(raw)>15*1024*1024: raise RuntimeError("manifest exceeded 15MiB cap")
    data=json.loads(raw.decode("utf-8"))
    seq=data.get("sequences") or []
    canvases=(seq[0].get("canvases") or []) if seq else []
    if not canvases: canvases=data.get("items") or []
    if not canvases: raise RuntimeError("manifest has no canvases")
    rows=[]
    for i,c in enumerate(canvases):
        rows.append({"page":i+1,"index_zero_based":i,"label":label(c.get("label")),
                     "canvas_id":c.get("@id") or c.get("id"),"image_id":image_id(c),
                     "width":c.get("width"),"height":c.get("height")})
    metadata=[{"label":label(m.get("label")),"value":label(m.get("value"))} for m in data.get("metadata") or []]
    report={
      "status":"nli_bava_metzia_pd_manifest_retrieved","docid":DOCID,"manifest_url":URL,
      "http_status":status,"content_type":ctype,"manifest_bytes":len(raw),
      "manifest_label":label(data.get("label")),"canvas_count":len(canvases),
      "rights_metadata":data.get("license") or data.get("rights") or None,
      "metadata":metadata,"page_map":rows,
      "page_images_downloaded":False,"training_authorized":False,
      "dataset_created":False,"model_weights_changed":False,
      "note":"A successful manifest and Public Domain tag do not yet establish the requested Bava Metzia 27a folio/edition; inspect the pages and match to the exact passage before source approval."
    }
    out=Path("build/nli-bava-metzia-pd-manifest")
    out.mkdir(parents=True,exist_ok=True)
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (out/"manifest.json").write_bytes(raw)
    print(json.dumps({k:v for k,v in report.items() if k!="page_map"},ensure_ascii=False,indent=2))
    print(json.dumps({"first_pages":rows[:10],"last_pages":rows[-10:]},ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
