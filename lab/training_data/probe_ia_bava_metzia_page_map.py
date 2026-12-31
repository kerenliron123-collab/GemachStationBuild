#!/usr/bin/env python3
"""Fetch and inspect Internet Archive page-number map for Duke Bava Metzia v16."""
from __future__ import annotations
import gzip, hashlib, json, urllib.request
from pathlib import Path

IDENTIFIER = "talmudbavliimkol161unse"
FILENAME = f"{IDENTIFIER}_page_numbers.json"
URL = f"https://archive.org/download/{IDENTIFIER}/{FILENAME}"
UA = "TorahSourceAudit/1.0 (read-only page-map inspection)"

def flatten(obj, path="$"):
    rows=[]
    if isinstance(obj, dict):
        for k,v in obj.items():
            p=f"{path}.{k}"
            if any(x in str(k).lower() for x in ("page","leaf","label","file","index","number","side","section","pageorder")):
                rows.append({"path":p,"value":v if not isinstance(v,(dict,list)) else type(v).__name__})
            rows.extend(flatten(v,p))
    elif isinstance(obj,list):
        for i,v in enumerate(obj[:1000]):
            rows.extend(flatten(v,f"{path}[{i}]"))
    return rows

def main():
    req=urllib.request.Request(URL,headers={"User-Agent":UA,"Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=60) as resp:
        status=int(getattr(resp,"status",200))
        raw=resp.read(2*1024*1024+1)
    if len(raw)>2*1024*1024:
        raise RuntimeError("page number map exceeds 2 MiB safety cap")
    if raw[:2] == b"\\x1f\\x8b":
        body=gzip.decompress(raw)
    else:
        body=raw
    data=json.loads(body.decode("utf-8-sig"))
    text=json.dumps(data,ensure_ascii=False)
    tokens=["27a","27A","27b","27B","דף כז","כ״ז","27"]
    hits=[]
    for token in tokens:
        start=0
        while True:
            i=text.find(token,start)
            if i<0: break
            hits.append({"token":token,"offset":i,"context":text[max(0,i-500):min(len(text),i+900)]})
            start=i+len(token)
            if len(hits)>=100: break
        if len(hits)>=100: break
    report={
        "identifier":IDENTIFIER,"url":URL,"http_status":status,
        "download_bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
        "json_type":type(data).__name__,
        "top_level_keys":list(data.keys()) if isinstance(data,dict) else None,
        "top_level_length":len(data) if hasattr(data,"__len__") else None,
        "field_paths":flatten(data)[:500],
        "daf_label_hits":hits,
        "raw_excerpt":text[:2500],
        "training_authorized":False,"dataset_imported":False,"model_weights_changed":False
    }
    out=Path("build/ia-duke-bava-metzia-page-map")
    out.mkdir(parents=True,exist_ok=True)
    (out/"page_map.json").write_bytes(body)
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
