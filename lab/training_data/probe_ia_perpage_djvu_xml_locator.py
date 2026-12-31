#!/usr/bin/env python3
"""Locate the printed daf using per-page OCR chunks; OCR is navigation-only."""
from __future__ import annotations
import concurrent.futures, json, re, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path

ITEM="talmudbavliimkol161unse"
SERVER="ia800902.us.archive.org"
BOOK_PATH="/3/items/talmudbavliimkol161unse/talmudbavliimkol161unse"
START_INDEX=35
END_INDEX=130
UA="TorahSourceAudit/1.0 (single-page OCR locator only)"
MAX_PAGE_BYTES=900_000

def fetch(url,limit):
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/xml,application/json,*/*"})
    with urllib.request.urlopen(req,timeout=25) as r:
        status=int(getattr(r,"status",200))
        body=r.read(limit+1)
    if len(body)>limit: raise RuntimeError("page OCR response exceeded safety limit")
    return status,body

def get_page(i):
    params={"path":BOOK_PATH+"_djvu.xml","mode":"djvu_xml","page":str(i)}
    url=f"https://{SERVER}/BookReader/BookReaderGetTextWrapper.php?"+urllib.parse.urlencode(params)
    out={"page_index":i,"url":url,"status":None,"error":None,"top_words":[],"hits":[]}
    try:
        status,body=fetch(url,MAX_PAGE_BYTES)
        out["status"]=status
        text=body.decode("utf-8",errors="replace")
        root=ET.fromstring(text)
        words=[]
        for el in root.iter():
            tag=el.tag.split("}")[-1].lower()
            if tag in ("word","span"):
                t="".join(el.itertext()).strip()
                if not t: continue
                attrs={k.lower():v for k,v in el.attrib.items()}
                y=attrs.get("vpos") or attrs.get("top") or attrs.get("y")
                x=attrs.get("hpos") or attrs.get("left") or attrs.get("x")
                try: yi=int(y) if y is not None else None
                except: yi=None
                try: xi=int(x) if x is not None else None
                except: xi=None
                words.append({"t":t,"y":yi,"x":xi})
        if not words:
            # Fallback: collect short text nodes from XML.
            words=[{"t":x.strip(),"y":None,"x":None} for x in root.itertext() if x.strip()]
        out["word_count"]=len(words)
        top=[w for w in words if w["y"] is None or w["y"]<1800]
        out["top_words"]=[w["t"] for w in top[:55]]
        joined=" ".join(w["t"] for w in words)
        for pat in (r"כז",r"כ[״׳']?ז",r"27",r"ע[״׳']?א",r"דף"):
            for m in re.finditer(pat,joined):
                out["hits"].append({"pattern":pat,"match":m.group(0),"context":joined[max(0,m.start()-100):m.end()+160]})
                if len(out["hits"])>=12: break
            if len(out["hits"])>=12: break
        out["response_bytes"]=len(body)
    except Exception as e:
        out["error"]=f"{type(e).__name__}: {e}"
    return out

def main():
    indices=list(range(START_INDEX,END_INDEX+1))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        rows=list(pool.map(get_page,indices))
    report={
        "item":ITEM,"server":SERVER,"book_path":BOOK_PATH,
        "page_index_range":[START_INDEX,END_INDEX],
        "page_count_checked":len(rows),
        "successful_pages":sum(r["status"]==200 for r in rows),
        "rows":rows,
        "caution":"OCR is used only to navigate. No OCR text is accepted as a training record or as exact textual evidence.",
        "training_authorized":False,"source_text_transcribed":False,
        "dataset_created":False,"model_weights_changed":False
    }
    out=Path("build/ia-bava-metzia-perpage-ocr-locator")
    out.mkdir(parents=True,exist_ok=True)
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({
        "item":ITEM,"range":report["page_index_range"],"checked":len(rows),
        "success":report["successful_pages"],
        "candidates":[{"index":r["page_index"],"leaf_guess":r["page_index"]+1,
                       "top_words":r["top_words"][:30],"hits":r["hits"],"error":r["error"]}
                      for r in rows if r["hits"] or r["error"]]
    },ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__":
    raise SystemExit(main())
