#!/usr/bin/env python3
"""Read-only comparison of the recorded Sefaria 27a:1 segment with the scan's page OCR.

OCR is a locator/comparison aid only. This script never creates a transcript, corpus,
training record, or weights. It emits hashes and similarity diagnostics only.
"""
from __future__ import annotations
import difflib
import hashlib
import json
import re
import unicodedata
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

REF="Bava_Metzia.27a.1"
VERSION_TITLE="Wikisource Talmud Bavli"
EXPECTED_SHA256="86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766"
SERVER="ia800902.us.archive.org"
BOOK_PATH="/3/items/talmudbavliimkol161unse/talmudbavliimkol161unse"
# BookReader leaf 61, zero-based page index 60; verified by neighboring folio headers.\nPAGE_INDEX=60
UA="TorahSourceAudit/1.0 (read-only source-scan collation probe)"

def fetch(url: str, max_bytes: int = 4_000_000) -> tuple[int, bytes]:
    req=urllib.request.Request(url,headers={"User-Agent":UA,"Accept":"application/json,application/xml,text/xml,*/*"})
    with urllib.request.urlopen(req,timeout=60) as response:
        status=int(getattr(response,"status",200))
        body=response.read(max_bytes+1)
    if len(body)>max_bytes:
        raise RuntimeError(f"response exceeded {max_bytes} byte safety cap")
    return status,body

def leaves(value):
    result=[]
    if isinstance(value,str):
        if value.strip(): result.append(value)
    elif isinstance(value,list):
        for item in value: result.extend(leaves(item))
    return result

def norm(s: str) -> str:
    s=unicodedata.normalize("NFKC",s)
    s=s.replace("ך","כ").replace("ם","מ").replace("ן","נ").replace("ף","פ").replace("ץ","צ")
    return "".join(ch for ch in s if ("\u0590" <= ch <= "\u05ff"))

def edit_ratio(a: str,b: str) -> float:
    return difflib.SequenceMatcher(None,a,b,autojunk=False).ratio() if a and b else 0.0

def best_window(source: str, ocr: str) -> dict:
    if not source or not ocr:
        return {"ratio":0.0,"window_start":None,"window_end":None,"source_chars":len(source),"ocr_chars":len(ocr)}
    width=min(len(ocr),max(len(source)*2,250))
    step=max(1,width//12)
    best=(0.0,0,0)
    for start in range(0,max(1,len(ocr)-width+1),step):
        end=min(len(ocr),start+width)
        ratio=edit_ratio(source,ocr[start:end])
        if ratio>best[0]: best=(ratio,start,end)
    # Include final window.
    start=max(0,len(ocr)-width); end=len(ocr)
    ratio=edit_ratio(source,ocr[start:end])
    if ratio>best[0]: best=(ratio,start,end)
    return {"ratio":round(best[0],4),"window_start":best[1],"window_end":best[2],
            "source_chars":len(source),"ocr_chars":len(ocr),
            "matched_ocr_excerpt":ocr[best[1]:min(best[2],best[1]+450)]}

def main() -> int:
    ref_url=f"https://www.sefaria.org/api/ref/{urllib.parse.quote(REF,safe='')}"
    version_query=urllib.parse.urlencode({
        "version":f"hebrew|{VERSION_TITLE}",
        "return_format":"text_only",
        "fill_in_missing_segments":"0"
    })
    text_url=f"https://www.sefaria.org/api/v3/texts/{urllib.parse.quote(REF,safe='')}?{version_query}"
    ref_status,ref_bytes=fetch(ref_url)
    ref=json.loads(ref_bytes.decode("utf-8"))
    text_status,text_bytes=fetch(text_url,8_000_000)
    payload=json.loads(text_bytes.decode("utf-8"))
    versions=payload.get("versions") if isinstance(payload,dict) else None
    if not isinstance(versions,list):
        raise RuntimeError(f"Texts API did not return versions; keys={list(payload) if isinstance(payload,dict) else type(payload).__name__}")
    matches=[v for v in versions if isinstance(v,dict) and v.get("versionTitle")==VERSION_TITLE]
    if len(matches)!=1:
        raise RuntimeError(f"Expected exactly one version titled {VERSION_TITLE!r}; got {len(matches)}")
    version=matches[0]
    parts=leaves(version.get("text"))
    joined="\n".join(parts)
    raw_hash=hashlib.sha256(joined.encode("utf-8")).hexdigest()
    variants={
        "raw_joined_lines":raw_hash,
        "strip_each_line":hashlib.sha256("\n".join(x.strip() for x in parts).encode("utf-8")).hexdigest(),
        "single_line_no_separators":hashlib.sha256("".join(parts).encode("utf-8")).hexdigest()
    }
    xml_params=urllib.parse.urlencode({
        "path":BOOK_PATH+"_djvu.xml",
        "mode":"djvu_xml",
        "page":str(PAGE_INDEX)
    })
    xml_url=f"https://{SERVER}/BookReader/BookReaderGetTextWrapper.php?{xml_params}"
    xml_status,xml_bytes=fetch(xml_url,1_500_000)
    root=ET.fromstring(xml_bytes)
    nodes=[]
    for el in root.iter():
        tag=el.tag.split("}")[-1].lower()
        if tag in {"word","span","ocrx_word"}:
            t="".join(el.itertext()).strip()
            if t:
                nodes.append(t)
    if not nodes:
        nodes=[x.strip() for x in root.itertext() if x.strip()]
    ocr_joined=" ".join(nodes)
    source_norm=norm(joined)
    ocr_norm=norm(ocr_joined)
    # Compare the target segment independently to the whole OCR page and each OCR
    # line-like text fragment, keeping only aggregate and best small excerpt.
    overall=edit_ratio(source_norm,ocr_norm)
    window=best_window(source_norm,ocr_norm)
    line_scores=[]
    for i,node in enumerate(nodes):
        nn=norm(node)
        if len(nn)>=12:
            line_scores.append((edit_ratio(source_norm,nn),i,node[:220]))
    line_scores.sort(reverse=True)
    report={
        "reference":REF,
        "sefaria_ref_status":ref_status,
        "normalized_reference":ref.get("normalized"),
        "ref_verified":ref.get("is_ref") is True,
        "sefaria_text_status":text_status,
        "version_title_requested":VERSION_TITLE,
        "version_title_returned":version.get("versionTitle"),
        "license_returned":version.get("license"),
        "language_returned":version.get("language"),
        "version_source":version.get("versionSource") or version.get("heversionSource"),
        "segment_count":len(parts),
        "source_chars":len(joined),
        "source_text_sha256_variants":variants,
        "stored_sha256_match":EXPECTED_SHA256 in variants.values(),
        "djvu_page_index_zero_based":PAGE_INDEX,
        "bookreader_leaf":PAGE_INDEX+1,
        "djvu_xml_status":xml_status,
        "djvu_xml_bytes":len(xml_bytes),
        "ocr_word_nodes":len(nodes),
        "ocr_chars":len(ocr_joined),
        "normalized_char_similarity_to_full_page":round(overall,4),
        "best_window":window,
        "best_ocr_nodes":[{"ratio":round(r,4),"node_index":i,"excerpt":ex} for r,i,ex in line_scores[:5]],
        "caution":"DjVu OCR is error-prone and is not the original text. A similarity score cannot establish textual identity. Visual line-by-line collation remains required.",
        "training_authorized":False,
        "dataset_created":False,
        "model_weights_changed":False
    }
    out=Path("build/bava-metzia-27a1-collation-diagnostic")
    out.mkdir(parents=True,exist_ok=True)
    (out/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if report["stored_sha256_match"] else 2

if __name__=="__main__":
    raise SystemExit(main())
