import json, time, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from urllib.parse import quote
import requests

S = requests.Session()
S.headers.update({"User-Agent": "GemachStation-TorahLab/1.1"})
results = []

def probe(url, limit=1024):
    start=time.time()
    out={"url":url,"ok":False}
    try:
        with S.get(url,headers={"Range":f"bytes=0-{limit-1}"},stream=True,allow_redirects=True,timeout=(20,60)) as r:
            out.update({"status":r.status_code,"final_host":r.url.split("/")[2],
                        "content_type":r.headers.get("Content-Type"),
                        "content_length":r.headers.get("Content-Length"),
                        "content_range":r.headers.get("Content-Range"),
                        "ok":r.status_code in (200,206)})
            if out["ok"]:
                out["first_bytes_read"]=len(next(r.iter_content(chunk_size=limit),b""))
            elif r.status_code in (401,403): out["reason"]="authentication_or_permission_required"
            elif r.status_code==404: out["reason"]="path_not_found"
            else: out["reason"]="http_error"
    except Exception as e:
        out.update({"reason":type(e).__name__,"error":str(e)[:500]})
    out["elapsed_seconds"]=round(time.time()-start,2)
    return out

# Knesset VOX IPA: inspect actual repository tree rather than trusting filenames in README.
k={"dataset":"notmax123/Knesset-VOX-IPA","license_from_card":"cc-by-4.0"}
tree_url="https://huggingface.co/api/datasets/notmax123/Knesset-VOX-IPA/tree/main?recursive=true&expand=false"
try:
    rr=S.get(tree_url,timeout=(20,60))
    rr.raise_for_status()
    entries=rr.json()
    files=[{"path":e.get("path"),"size":e.get("size")} for e in entries if e.get("type")=="file"]
    k["tree_status"]=rr.status_code
    k["files"]=files
    k["metadata_candidates"]=[x for x in files if any(t in x["path"].lower() for t in ("metadata","transcript","text","csv","parquet"))]
    k["audio_candidates"]=[x for x in files if any(t in x["path"].lower() for t in (".7z",".zip",".tar",".wav"))]
    for entry in files:
        p=entry["path"]
        if p.lower().endswith((".csv",".parquet",".json",".7z",".zip")):
            k.setdefault("file_access",[]).append({"path":p,**probe("https://huggingface.co/datasets/notmax123/Knesset-VOX-IPA/resolve/main/"+quote(p,safe="/"))})
except Exception as e:
    k["tree_error"]={"type":type(e).__name__,"message":str(e)[:800]}
k["has_accessible_audio_and_transcripts"]=any(x.get("ok") and x["path"].lower().endswith((".csv",".parquet")) for x in k.get("file_access",[])) and any(x.get("ok") and x["path"].lower().endswith((".7z",".zip")) for x in k.get("file_access",[]))
print(json.dumps(k,ensure_ascii=False),flush=True)
results.append(k)

# HebDB: inspect the viewer's real parquet inventory and stream source-specific examples without audio decoding.
h={"dataset":"SLPRL-HUJI/HebDB","license_from_card":"cc-by-4.0"}
api="https://datasets-server.huggingface.co/parquet?dataset="+quote("SLPRL-HUJI/HebDB",safe="")
try:
    rr=S.get(api,timeout=(20,90))
    rr.raise_for_status()
    data=rr.json()
    files=data.get("parquet_files",[])
    h["parquet_api_status"]=rr.status_code
    h["parquet_count"]=len(files)
    h["parquet_preview"]=[{"config":x.get("config"),"split":x.get("split"),"filename":x.get("filename"),"size":x.get("size")} for x in files[:25]]
    h["accessible_parquet_shards"]=[]
    for item in files[:8]:
        url=item.get("url")
        if url:
            h["accessible_parquet_shards"].append({"config":item.get("config"),"split":item.get("split"),"filename":item.get("filename"),**probe(url)})
except Exception as e:
    h["parquet_api_error"]={"type":type(e).__name__,"message":str(e)[:800]}

try:
    from datasets import load_dataset, Audio
    for config in ["YV_pre","DK_pre"]:
        start=time.time()
        item={"config":config,"ok":False}
        try:
            ds=load_dataset("SLPRL-HUJI/HebDB",config,split="train",streaming=True)
            ds=ds.cast_column("audio",Audio(decode=False))
            it=iter(ds)
            row=next(it)
            audio=row.get("audio")
            item.update({"ok":True,"fields":list(row.keys()),"source":row.get("source"),
                         "text_chars":len(str(row.get("normalized_text") or row.get("text") or "")),
                         "score":row.get("score"),
                         "audio_keys":list(audio.keys()) if isinstance(audio,dict) else None,
                         "audio_path":audio.get("path") if isinstance(audio,dict) else None,
                         "audio_bytes_length":len(audio["bytes"]) if isinstance(audio,dict) and isinstance(audio.get("bytes"),(bytes,bytearray)) else None})
        except Exception as e:
            item.update({"error_type":type(e).__name__,"error":str(e)[:800]})
        item["elapsed_seconds"]=round(time.time()-start,2)
        h.setdefault("streaming_examples",[]).append(item)
        print(json.dumps({"hebdb_example":item},ensure_ascii=False),flush=True)
except Exception as e:
    h["datasets_library_error"]={"type":type(e).__name__,"message":str(e)[:800]}
h["stream_sample_accessible"]=any(x.get("ok") for x in h.get("streaming_examples",[]))
print(json.dumps(h,ensure_ascii=False),flush=True)
results.append(h)

out={"test":"Alternative Hebrew speech dataset direct access and streaming validation",
     "credentials_used":False,"results":results,
     "knesset_audio_text_pair_accessible":k["has_accessible_audio_and_transcripts"],
     "hebdb_parquet_reachable":bool(h.get("accessible_parquet_shards")),
     "hebdb_stream_sample_accessible":h["stream_sample_accessible"]}
with open("alternative-speech-data-report.json","w",encoding="utf-8") as f:
    json.dump(out,f,ensure_ascii=False,indent=2)
print("\n=== SUMMARY ===")
print(json.dumps({a:b for a,b in out.items() if a!="results"},ensure_ascii=False,indent=2))
