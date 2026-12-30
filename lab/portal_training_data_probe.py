import json, sys, time
from pathlib import Path
from datasets import load_dataset

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
CANDIDATES = [
    "portal-daf-yomi/portal-daf-yomi-whisper-training",
    "portal-daf-yomi/portal-daf-yomi-whisper-dataset",
]
results = []
for name in CANDIDATES:
    print(f"\n=== PROBE {name} ===", flush=True)
    t0 = time.time()
    item = {"dataset": name, "ok": False}
    try:
        ds = load_dataset(name, split="train", streaming=True)
        item["features"] = str(ds.features)
        item["features_keys"] = list(ds.features.keys()) if ds.features else []
        seen = 0
        examples = []
        for row in ds:
            seen += 1
            audio = row.get("audio")
            text_value = None
            for key in ("transcript", "text", "transcription", "sentence"):
                if isinstance(row.get(key), str):
                    text_value = row[key]
                    item["text_field"] = key
                    break
            metadata = row.get("metadata")
            audio_meta = None
            if isinstance(audio, dict):
                audio_meta = {
                    "keys": list(audio.keys()),
                    "path": audio.get("path"),
                    "bytes_len": len(audio["bytes"]) if isinstance(audio.get("bytes"), (bytes, bytearray)) else None,
                    "sampling_rate": audio.get("sampling_rate")
                }
            examples.append({
                "row_index": seen-1,
                "audio": audio_meta,
                "text_chars": len(text_value) if text_value is not None else None,
                "metadata_keys": list(metadata.keys()) if isinstance(metadata, dict) else None,
                "has_prev": row.get("has_prev"),
                "has_timestamps": row.get("has_timestamps")
            })
            if seen >= 5:
                break
        item.update({
            "ok": seen > 0,
            "sampled_rows": seen,
            "examples": examples,
            "elapsed_seconds": round(time.time()-t0, 2)
        })
        print(json.dumps(item, ensure_ascii=False, indent=2), flush=True)
    except Exception as e:
        item.update({"error_type": type(e).__name__, "error": str(e)[:1200],
                     "elapsed_seconds": round(time.time()-t0, 2)})
        print(json.dumps(item, ensure_ascii=False, indent=2), flush=True)
    results.append(item)

out = Path("portal-training-data-probe.json")
out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
if not any(x.get("ok") for x in results):
    print("No public Portal training dataset was readable without credentials.")
    raise SystemExit(1)
print("PORTAL_TRAINING_DATA_PROBE: PASS")
