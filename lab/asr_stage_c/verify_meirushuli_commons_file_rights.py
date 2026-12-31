#!/usr/bin/env python3
"""Re-open Commons file pages and verify metadata only; never download media."""
from __future__ import annotations
import argparse, html, json, re, time
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

API="https://commons.wikimedia.org/w/api.php"
AGENT="TorahEditorCommonsRightsRecheck/1.0 (GemachStationBuild; metadata-only)"

class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__();self.parts=[]
    def handle_data(self,data): self.parts.append(data)
    def text(self): return " ".join(" ".join(self.parts).split())

def plain(value):
    if isinstance(value,dict): value=value.get("value","")
    value=html.unescape(str(value or ""))
    parser=TextExtractor()
    try: parser.feed(value); result=parser.text()
    except Exception: result=re.sub(r"<[^>]+>"," ",value)
    return " ".join(result.split())

def ext_value(ext,key):
    return plain((ext or {}).get(key,{}))

def verify_record(expected,page_payload,http_status):
    page=None
    if isinstance(page_payload,dict):
        pages=(page_payload.get("query") or {}).get("pages") or []
        if pages: page=pages[0]
    if not page or page.get("missing") is not None:
        return {"http_status":http_status,"page_found":False,"rights_recheck_status":"commons_file_page_missing"}
    imageinfo=(page.get("imageinfo") or [])
    if not imageinfo:
        return {"http_status":http_status,"page_found":True,"rights_recheck_status":"no_imageinfo"}
    info=imageinfo[0]
    ext=info.get("extmetadata") or {}
    sha=str(info.get("sha1") or "").lower()
    size=info.get("size")
    license_name=ext_value(ext,"LicenseShortName")
    license_url=plain((ext or {}).get("LicenseUrl",{}))
    artist=ext_value(ext,"Artist")
    credit=ext_value(ext,"Credit")
    usage=ext_value(ext,"UsageTerms")
    expected_sha=str(expected.get("commons_sha1") or "").lower()
    expected_size=int(expected.get("expected_size_bytes") or 0)
    sha_ok=bool(expected_sha and sha==expected_sha)
    size_ok=bool(expected_size and isinstance(size,int) and size==expected_size)
    license_ok=("cc0" in license_name.lower() and ("1.0" in license_name.lower() or "zero" in license_url.lower()))
    license_url_ok="creativecommons.org/publicdomain/zero/1.0" in license_url.lower()
    author_ok=str(expected.get("expected_author") or "מאירושולי") in artist
    credit_ok=str(expected.get("expected_credit") or "Own work").lower() in credit.lower()
    all_ok=http_status==200 and sha_ok and size_ok and license_ok and license_url_ok and author_ok and credit_ok
    return {
        "http_status":http_status,
        "page_found":True,
        "commons_page_title":page.get("title"),
        "commons_pageid":page.get("pageid"),
        "current_sha1":sha,
        "expected_sha1":expected_sha,
        "sha1_matches":sha_ok,
        "current_size_bytes":size,
        "expected_size_bytes":expected_size,
        "size_matches":size_ok,
        "license_short_name":license_name,
        "license_url":license_url,
        "license_matches_cc0_1_0":license_ok and license_url_ok,
        "artist_text":artist,
        "author_matches":author_ok,
        "credit_text":credit,
        "credit_matches":credit_ok,
        "usage_terms":usage,
        "rights_recheck_status":"individual_commons_page_metadata_match" if all_ok else "pending_metadata_mismatch_or_missing_field"
    }

def fetch_one(title,retries=4):
    params={"action":"query","format":"json","formatversion":"2","titles":title,
            "prop":"imageinfo","iiprop":"url|size|sha1|extmetadata"}
    url=f"{API}?{urlencode(params)}"
    req=Request(url,headers={"User-Agent":AGENT,"Accept":"application/json"})
    for attempt in range(retries+1):
        try:
            with urlopen(req,timeout=45) as response:
                return response.status,json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            if exc.code in (429,500,502,503,504) and attempt<retries:
                time.sleep(float(exc.headers.get("Retry-After",0) or 2**(attempt+1)));continue
            return exc.code,{"error":f"http_{exc.code}"}
        except (URLError,TimeoutError,json.JSONDecodeError) as exc:
            if attempt<retries: time.sleep(2**attempt);continue
            return 0,{"error":type(exc).__name__}
    return 0,{"error":"retries_exhausted"}

def run(source,output,pause):
    rows=[json.loads(x) for x in source.read_text(encoding="utf-8").splitlines() if x.strip()]
    output_rows=[]
    for i,row in enumerate(rows):
        status,payload=fetch_one(row["candidate_file_title"])
        result=verify_record(row,payload,status)
        output_rows.append({
            "candidate_file_title":row["candidate_file_title"],
            "commons_file_page_url":row["commons_file_page_url"],
            "commons_sha1":row["commons_sha1"],
            "tractate":row["tractate"],"daf_ref":row["daf_ref"],
            "canonical_ref":row["canonical_ref"],
            **result,
            "audio_payload_downloaded":False,
            "audio_listened_to":False,
            "human_alignment_reviewed":False,
            "training_approval":"not_approved"
        })
        print(f"Checked {i+1}/{len(rows)}: {row['tractate']} {row['daf_ref']} -> {result['rights_recheck_status']}",flush=True)
        if pause and i+1<len(rows): time.sleep(pause)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in output_rows),encoding="utf-8")
    counts={}
    for row in output_rows:
        key=row["rights_recheck_status"];counts[key]=counts.get(key,0)+1
    summary={
        "input_rows":len(rows),
        "checked_rows":len(output_rows),
        "individual_commons_metadata_matches":counts.get("individual_commons_page_metadata_match",0),
        "pending":len(output_rows)-counts.get("individual_commons_page_metadata_match",0),
        "status_counts":counts,
        "audio_payloads_downloaded":0,
        "audio_listened_to":0,
        "human_alignment_reviews":0,
        "training_approvals":0
    }
    output.with_name("commons_rights_recheck_summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    return summary

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--sleep-seconds",type=float,default=.4)
    a=p.parse_args()
    if a.sleep_seconds<0:p.error("sleep-seconds must be >=0")
    run(a.input,a.output,a.sleep_seconds)

if __name__=="__main__":main()
