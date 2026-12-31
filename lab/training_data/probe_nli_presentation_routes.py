#!/usr/bin/env python3
"""Probe documented NLI IIIF Presentation route variants for catalogued Romm volumes."""
from __future__ import annotations
import json
import urllib.error
import urllib.request
from pathlib import Path

UA="Mozilla/5.0 (compatible; TorahSourceAudit/1.0; +https://github.com/kerenliron123-collab/GemachStationBuild)"
RECORDS=[
    ("rieti_bava_metzia","NNL_ALEPH990001072730205171"),
    ("nli_romm_multivolume_bavli","NNL_ALEPH990013659320205171"),
    ("nli_romm_marc_record","NNL_ALEPH21244157330005171"),
]
def extract_image_id(canvas):
    anns=canvas.get("images") or []
    if anns:
        res=anns[0].get("resource") or {}
        services=res.get("service") or []
        if isinstance(services,dict): services=[services]
        if services:
            raw=services[0].get("@id") or services[0].get("id") or ""
        else:
            raw=res.get("@id") or res.get("id") or ""
        return raw
    items=canvas.get("items") or []
    if items:
        ann=(items[0].get("items") or [])
        if ann:
            body=ann[0].get("body") or {}
            services=body.get("service") or []
            if isinstance(services,dict): services=[services]
            if services:
                return services[0].get("id") or services[0].get("@id")
            return body.get("id")
    return None

def probe(label,identifier,scheme,route_kind):
    if route_kind=="record_path":
        url=f"{scheme}://iiif.nli.org.il/IIIFv21/{identifier}/manifest"
    else:
        url=f"{scheme}://iiif.nli.org.il/IIIFv21/DOCID/{identifier}/manifest"
    out={"candidate":label,"identifier":identifier,"scheme":scheme,"route_kind":route_kind,
         "url":url,"status":None,"manifest_downloaded":False,"error":None}
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/ld+json, application/json, */*"})
    try:
        with urllib.request.urlopen(req,timeout=45) as resp:
            out["status"]=int(getattr(resp,"status",200))
            out["content_type"]=resp.headers.get("Content-Type","")
            raw=resp.read(12*1024*1024+1)
        if len(raw)>12*1024*1024: raise RuntimeError("manifest exceeded 12 MiB cap")
        data=json.loads(raw.decode("utf-8"))
        sequences=data.get("sequences") or []
        canvases=(sequences[0].get("canvases") or []) if sequences else []
        if not canvases: canvases=data.get("items") or []
        out.update({
          "manifest_downloaded":True,"manifest_bytes":len(raw),
          "manifest_label":data.get("label"),
          "canvas_count":len(canvases),
          "first_canvas_label":canvases[0].get("label") if canvases else None,
          "last_canvas_label":canvases[-1].get("label") if canvases else None,
          "first_image_id":extract_image_id(canvases[0]) if canvases else None,
          "last_image_id":extract_image_id(canvases[-1]) if canvases else None,
          "rights_metadata":data.get("license") or data.get("rights") or None
        })
    except urllib.error.HTTPError as exc:
        out.update({"status":exc.code,"content_type":exc.headers.get("Content-Type",""),
                    "error_excerpt":exc.read(900).decode("utf-8",errors="replace")})
    except Exception as exc:
        out["error"]=f"{type(exc).__name__}: {exc}"
    out.update({"page_images_downloaded":False,"training_authorized":False,
                "dataset_created":False,"model_weights_changed":False})
    return out

def main():
    rows=[]
    for label,identifier in RECORDS:
        for scheme in ("https","http"):
            for route in ("record_path","docid_path"):
                rows.append(probe(label,identifier,scheme,route))
    report={
      "purpose":"Resolve exact NLI IIIF manifest/image linkage for the NLI Romm multi-volume record; this is catalog/scan discovery only.",
      "records":RECORDS,
      "results":rows,
      "note":"A successful manifest only establishes scan linkage. Compare its specific volume/page against catalog evidence before adopting the NLI rights label for any exact scan."
    }
    out=Path("build/nli-romm-presentation-routes")
    out.mkdir(parents=True,exist_ok=True)
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
