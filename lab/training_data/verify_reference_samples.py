#!/usr/bin/env python3
"""Live sample-only validation of schema-derived Sefaria reference candidates."""
from __future__ import annotations
import argparse, json, time, urllib.parse, urllib.request, urllib.error
from pathlib import Path
from typing import Any, Callable

SAMPLES = [
    {"domain":"Torah","reference":"Genesis 31.39","expected_depth":2},
    {"domain":"Gemara","reference":"Yoma 38a.6","expected_depth":2},
    {"domain":"Shulchan Aruch","reference":"Shulchan Arukh, Orach Chayim 117.4","expected_depth":2},
    {"domain":"Shulchan Aruch","reference":"Shulchan Arukh, Choshen Mishpat 312.14","expected_depth":2},
    {"domain":"Shulchan Aruch","reference":"Shulchan Arukh, Choshen Mishpat 34.34","expected_depth":2},
    {"domain":"Shulchan Aruch","reference":"Shulchan Arukh, Choshen Mishpat 388.3","expected_depth":2},
    {"domain":"Shulchan Aruch","reference":"Shulchan Arukh, Even HaEzer 1.1","expected_depth":2},
    {"domain":"Shulchan Aruch","reference":"Shulchan Arukh, Even HaEzer, Seder HaGet 1","expected_depth":1},
    {"domain":"Shulchan Aruch","reference":"Shulchan Arukh, Even HaEzer, Seder Halitzah 1","expected_depth":1},
]

def fetch_json(url: str, timeout: int = 25) -> dict[str, Any]:
    request=urllib.request.Request(url,headers={"Accept":"application/json","User-Agent":"TorahCorpusReferenceSampleCheck/1.0"})
    with urllib.request.urlopen(request,timeout=timeout) as response:
        data=json.loads(response.read().decode("utf-8"))
    if not isinstance(data,dict):
        raise ValueError("Sefaria returned non-object JSON")
    return data

def verify_one(sample: dict[str, Any], fetcher: Callable[...,dict[str,Any]]=fetch_json, timeout:int=25) -> dict[str,Any]:
    ref=str(sample["reference"])
    url="https://www.sefaria.org/api/ref/"+urllib.parse.quote(ref,safe="")
    last_error=None
    for attempt in range(3):
        try:
            data=fetcher(url,timeout=timeout)
            depth=data.get("depth")
            ok=(data.get("is_ref") is True and depth==sample["expected_depth"] and bool(data.get("normalized")))
            return {**sample,"ok":ok,"normalized":data.get("normalized"),"returned_depth":depth,
                    "node_type":data.get("node_type"),"api_url":url,
                    "reason":None if ok else "ref_or_depth_mismatch"}
        except (urllib.error.URLError,urllib.error.HTTPError,TimeoutError,ValueError,json.JSONDecodeError) as exc:
            last_error=f"{type(exc).__name__}: {exc}"
            if attempt<2: time.sleep(0.5*(2**attempt))
    return {**sample,"ok":False,"normalized":None,"returned_depth":None,"node_type":None,"api_url":url,"reason":last_error}

def build_report(
    fetcher:Callable[...,dict[str,Any]]=fetch_json,
    sleeper:Callable[[float],None]=time.sleep,
) -> dict[str,Any]:
    rows=[]
    for sample in SAMPLES:
        rows.append(verify_one(sample,fetcher=fetcher))
        sleeper(0.15)
    passed=sum(row["ok"] for row in rows)
    return {"status":"passed" if passed==len(rows) else "partial",
            "sample_count":len(rows),"passed_count":passed,
            "scope":"sample only; failures are reported but do not block corpus preparation; this does not establish per-record API verification",
            "results":rows}

def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    report=build_report()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:report[k] for k in ("status","sample_count","passed_count","scope")},ensure_ascii=False,indent=2))
    # Sample verification is diagnostic only. Preserve any failures in the report
    # but do not block an otherwise valid data-preparation build.
    return 0

if __name__=="__main__":
    raise SystemExit(main())
