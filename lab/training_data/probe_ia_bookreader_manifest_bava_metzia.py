#!/usr/bin/env python3
"""Fetch IA's canonical BookReader page manifest for exact page-index mapping."""
from __future__ import annotations
import json, re, urllib.parse, urllib.request
from pathlib import Path

ITEM="talmudbavliimkol161unse"
UA="TorahSourceAudit/1.0 (read-only BookReader manifest)"
MAX=8*1024*1024

def fetch(url):
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json, application/javascript, */*"})
    with urllib.request.urlopen(req,timeout=30) as r:
        status=int(getattr(r,"status",200))
        body=r.read(MAX+1)
    if len(body)>MAX: raise RuntimeError("response over 8 MiB cap")
    return status,body,r.geturl()

def main():
    meta_url=f"https://archive.org/metadata/{ITEM}"
    ms,mb,mfinal=fetch(meta_url)
    metadata=json.loads(mb.decode("utf-8-sig"))
    server=metadata.get("server") or metadata.get("metadata",{}).get("server")
    item_dir=metadata.get("dir") or metadata.get("metadata",{}).get("dir")
    if not server or not item_dir:
        raise RuntimeError(f"IA metadata missing server/dir: keys={list(metadata.keys())}")
    params={
        "id":ITEM,"itemPath":item_dir,"server":server,
        "format":"jsonp","subPrefix":ITEM
    }
    base=f"https://{server}/BookReader/"
    query=urllib.parse.urlencode(params)
    urls=[
        ("json",base+"BookReaderJSON.php?"+query),
        ("jsia",base+"BookReaderJSIA.php?"+query),
    ]
    results=[]
    for name,url in urls:
        row={"name":name,"url":url,"status":None,"final_url":None,"error":None}
        try:
            status,body,final=fetch(url)
            text=body.decode("utf-8",errors="replace")
            row.update({"status":status,"final_url":final,"bytes":len(body),"content_excerpt":text[:1000]})
            # Preserve only the manifest page metadata; not the OCR or text content.
            for key in ("br.pageNums","br.leafMap","br.numLeafs","br.data","br.pageW","br.pageH"):
                i=text.find(key)
                if i>=0:
                    row.setdefault("property_offsets",{})[key]=i
            # Extract page leaf identifiers and page numbers from emitted JS.
            leaf_match=re.search(r"br\\.leafMap\\s*=\\s*\\[(.*?)\\];",text,re.S)
            nums_match=re.search(r"br\\.pageNums\\s*=\\s*\\[(.*?)\\];",text,re.S)
            if leaf_match:
                row["leaf_map_first_30"]=re.findall(r"-?\\d+",leaf_match.group(1))[:30]
                row["leaf_map_count"]=len(re.findall(r"-?\\d+",leaf_match.group(1)))
            if nums_match:
                row["page_numbers_first_40"]=re.findall(r"'([^']*)'|\"([^\"]*)\"|(-?\\d+)",nums_match.group(1))[:40]
                row["page_numbers_count"]=len(re.findall(r"'([^']*)'|\"([^\"]*)\"|(-?\\d+)",nums_match.group(1)))
            # Modern BookReader JSON manifest sometimes emits a top-level JSON object.
            try:
                clean=text.strip()
                if clean.startswith("callback(") and clean.endswith(");"):
                    clean=clean[len("callback("):-2]
                data=json.loads(clean)
                row["json_keys"]=list(data) if isinstance(data,dict) else None
                for k in ("data","pageNums","leafMap","numLeafs","metadata"):
                    if isinstance(data,dict) and k in data:
                        val=data[k]
                        row[k+"_preview"]=val[:5] if isinstance(val,list) else val
            except Exception:
                pass
        except Exception as exc:
            row["error"]=f"{type(exc).__name__}: {exc}"
        results.append(row)
    report={
        "item":ITEM,"metadata_http_status":ms,"metadata_url":mfinal,
        "server":server,"item_dir":item_dir,"manifest_results":results,
        "training_authorized":False,"dataset_created":False,"model_weights_changed":False
    }
    out=Path("build/ia-bookreader-manifest-bava-metzia")
    out.mkdir(parents=True,exist_ok=True)
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
