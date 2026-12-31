#!/usr/bin/env python3
"""Retrieve the NLI Romm multi-volume IIIF manifest and export page locators only."""
from __future__ import annotations
import json
import urllib.request
from pathlib import Path

DOCID="NNL_ALEPH21244157330005171"
URL=f"https://iiif.nli.org.il/IIIFv21/DOCID/{DOCID}/manifest"
UA="TorahSourceAudit/1.0 (NLI manifest page-map probe)"

def label(value):
    if isinstance(value,str): return value
    if isinstance(value,dict):
        for k in ("none","he","en"):
            v=value.get(k)
            if isinstance(v,list) and v: return str(v[0])
            if isinstance(v,str): return v
        for v in value.values():
            if isinstance(v,list) and v: return str(v[0])
            if isinstance(v,str): return v
    return ""

def image_id(canvas):
    anns=canvas.get("images") or []
    if anns:
        res=anns[0].get("resource") or {}
        sv=res.get("service") or []
        if isinstance(sv,dict): sv=[sv]
        return ((sv[0].get("@id") or sv[0].get("id")) if sv else None) or res.get("@id") or res.get("id")
    items=canvas.get("items") or []
    if items:
        anns2=items[0].get("items") or []
        if anns2:
            body=anns2[0].get("body") or {}
            sv=body.get("service") or []
            if isinstance(sv,dict): sv=[sv]
            return ((sv[0].get("id") or sv[0].get("@id")) if sv else None) or body.get("id")
    return None

def main():
    req=urllib.request.Request(URL,headers={"User-Agent":UA,"Accept":"application/ld+json, application/json"})
    with urllib.request.urlopen(req,timeout=60) as resp:
        status=int(getattr(resp,"status",200))
        ctype=resp.headers.get("Content-Type","")
        raw=resp.read(15*1024*1024+1)
    if len(raw)>15*1024*1024: raise RuntimeError("manifest exceeded 15 MiB safety cap")
    data=json.loads(raw.decode("utf-8"))
    seq=data.get("sequences") or []
    canvases=(seq[0].get("canvases") or []) if seq else []
    if not canvases: canvases=data.get("items") or []
    if not canvases: raise RuntimeError("manifest contained no canvases")
    rows=[]
    for i,c in enumerate(canvases):
        rows.append({
            "index_zero_based":i,
            "page_number_one_based":i+1,
            "canvas_label":label(c.get("label")),
            "canvas_id":c.get("@id") or c.get("id"),
            "image_id":image_id(c),
            "height":(c.get("height") or (c.get("images") or [{}])[0].get("resource",{}).get("height")),
            "width":(c.get("width") or (c.get("images") or [{}])[0].get("resource",{}).get("width"))
        })
    metadata=[]
    for m in data.get("metadata") or []:
        metadata.append({"label":label(m.get("label")),"value":label(m.get("value"))})
    rights=data.get("license") or data.get("rights") or None
    report={
      "status":"nli_iiif_manifest_page_map_retrieved",
      "docid":DOCID,"manifest_url":URL,"http_status":status,
      "content_type":ctype,"manifest_bytes":len(raw),
      "manifest_label":label(data.get("label")),
      "canvas_count":len(canvases),
      "rights_metadata":rights,
      "metadata":metadata,
      "page_map":rows,
      "page_images_downloaded":False,
      "training_authorized":False,
      "dataset_created":False,
      "model_weights_changed":False,
      "note":"This is a page locator only. The record is a multi-volume set; the manifest does not establish which tractate/volume appears on any canvas. Each candidate image must be inspected before reuse."
    }
    out=Path("build/nli-romm-manifest-page-map")
    out.mkdir(parents=True,exist_ok=True)
    (out/"page-map.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (out/"manifest.json").write_bytes(raw)
    print(json.dumps({k:v for k,v in report.items() if k!="page_map"},ensure_ascii=False,indent=2))
    print(json.dumps({"page_map_preview":rows[:8],"page_map_tail":rows[-8:]},ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
