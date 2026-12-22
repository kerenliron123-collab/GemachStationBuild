import json, time
from urllib.parse import quote
import requests

S = requests.Session()
S.headers.update({"User-Agent": "GemachStation-TorahLab/1.0"})
results = []

def request_probe(url, read_limit=1024):
    start = time.time()
    out = {"url": url, "status": None, "ok": False}
    try:
        with S.get(url, headers={"Range": f"bytes=0-{read_limit-1}"}, stream=True, allow_redirects=True, timeout=(20, 60)) as r:
            out.update({
                "status": r.status_code,
                "final_host": r.url.split("/")[2],
                "content_type": r.headers.get("Content-Type"),
                "content_length": r.headers.get("Content-Length"),
                "content_range": r.headers.get("Content-Range"),
                "ok": r.status_code in (200, 206)
            })
            if out["ok"]:
                out["first_bytes_read"] = len(next(r.iter_content(chunk_size=read_limit), b""))
            elif r.status_code in (401, 403):
                out["reason"] = "authentication_or_permission_required"
            elif r.status_code == 404:
                out["reason"] = "path_not_found"
            else:
                out["reason"] = "http_error"
    except Exception as e:
        out["reason"] = type(e).__name__
        out["error"] = str(e)[:500]
    out["elapsed_seconds"] = round(time.time()-start, 2)
    return out

# Dataset 1: Knesset-VOX-IPA — public CC BY 4.0, 49,433 short Hebrew WAV clips.
kbase = "https://huggingface.co/datasets/notmax123/Knesset-VOX-IPA/resolve/main/"
k = {"dataset": "notmax123/Knesset-VOX-IPA", "license_from_card": "cc-by-4.0", "expected_samples": 49433}
for name in ["metadata_ipa.csv", "ipa_voxknesset.7z", "checkpoint_ipa.json"]:
    k[name] = request_probe(kbase + name)
k["audio_archive_and_transcript_accessible"] = k["ipa_voxknesset.7z"]["ok"] and k["metadata_ipa.csv"]["ok"]
print(json.dumps(k, ensure_ascii=False), flush=True)
results.append(k)

# Dataset 2: HebDB — broad weakly supervised Hebrew corpus; probe only metadata/config.
hb = {"dataset": "SLPRL-HUJI/HebDB", "license_from_card": "cc-by-4.0"}
api_urls = [
    "https://datasets-server.huggingface.co/parquet?dataset=" + quote("SLPRL-HUJI/HebDB", safe=""),
    "https://huggingface.co/api/datasets/SLPRL-HUJI/HebDB/tree/main?recursive=true&expand=false",
]
for url in api_urls:
    hb.setdefault("metadata_endpoints", []).append(request_probe(url, 8192))
# The Hugging Face dataset viewer exposes many source/config rows; streaming test verifies actual examples.
try:
    from datasets import load_dataset
    for config in ["YV_pre", "DK_pre"]:
        started = time.time()
        item = {"config": config, "ok": False}
        try:
            ds = load_dataset("SLPRL-HUJI/HebDB", config, split="train", streaming=True)
            row = next(iter(ds))
            audio = row.get("audio")
            audio_info = {}
            if isinstance(audio, dict):
                audio_info = {
                    "keys": list(audio.keys()),
                    "sample_rate": audio.get("sampling_rate"),
                    "bytes_length": len(audio["bytes"]) if isinstance(audio.get("bytes"), (bytes, bytearray)) else None,
                    "path": audio.get("path")
                }
            item.update({
                "ok": True,
                "fields": list(row.keys()),
                "source": row.get("source"),
                "text_chars": len(str(row.get("normalized_text") or row.get("text") or "")),
                "score": row.get("score"),
                "audio": audio_info,
                "elapsed_seconds": round(time.time()-started, 2)
            })
        except Exception as e:
            item.update({"error_type": type(e).__name__, "error": str(e)[:700],
                         "elapsed_seconds": round(time.time()-started, 2)})
        hb.setdefault("streaming_examples", []).append(item)
        print(json.dumps({"hebdb": item}, ensure_ascii=False), flush=True)
except Exception as e:
    hb["datasets_library_error"] = {"type": type(e).__name__, "message": str(e)[:700]}
hb["any_streaming_config_accessible"] = any(x.get("ok") for x in hb.get("streaming_examples", []))
print(json.dumps(hb, ensure_ascii=False), flush=True)
results.append(hb)

out = {
    "test": "Probe alternative Hebrew audio-text datasets for licensing and actual accessibility",
    "credentials_used": False,
    "results": results,
    "knesset_full_pair_accessible": results[0]["audio_archive_and_transcript_accessible"],
    "hebdb_stream_accessible": results[1]["any_streaming_config_accessible"]
}
with open("alternative-speech-data-report.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("\n=== SUMMARY ===")
print(json.dumps({k:v for k,v in out.items() if k!="results"}, ensure_ascii=False, indent=2))
