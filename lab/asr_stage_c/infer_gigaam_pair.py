#!/usr/bin/env python3
"""Paired base-vs-fine-tuned GigaAM-He inference on the sealed Stage-C test set."""
from __future__ import annotations
import argparse, json, time
from collections import defaultdict
from pathlib import Path

def text_from_result(result):
    for key in ("text", "transcription"):
        value = getattr(result, key, None)
        if isinstance(value, str):
            return value
    if isinstance(result, dict):
        for key in ("text", "transcription"):
            if isinstance(result.get(key), str):
                return result[key]
    raise RuntimeError(f"Unknown GigaAM transcription result type: {type(result).__name__}")

def resolve_audio_paths(rows, audio_root=None):
    """Resolve artifact audio by stable hashed basename when original runner paths expired."""
    resolved = []
    root = Path(audio_root).resolve() if audio_root else None
    for row in rows:
        audio_path = Path(row["path"])
        if not audio_path.is_file() and root is not None:
            audio_path = root / audio_path.name
        if not audio_path.is_file():
            raise SystemExit(f"Missing held-out audio: {row['path']} (audio_root={root})")
        copy = dict(row)
        copy["_local_audio_path"] = str(audio_path.resolve())
        resolved.append(copy)
    return resolved


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--test",type=Path,required=True)
    p.add_argument("--audio-root",type=Path,default=None,help="Resolve old runner paths by hashed audio filename.")
    p.add_argument("--base-checkpoint",required=True)
    p.add_argument("--adapted-checkpoint",required=True)
    p.add_argument("--output-predictions",type=Path,required=True)
    p.add_argument("--output-report",type=Path,required=True)
    p.add_argument("--device",default="cuda")
    p.add_argument("--max-samples",type=int,default=0,help="0 means all test rows; use only for smoke testing")
    args=p.parse_args()

    import torch
    import gigaam
    from stage_c import metrics, normalize

    if args.device.startswith("cuda") and not torch.cuda.is_available():
        raise SystemExit("CUDA requested but torch.cuda.is_available() is false.")
    for ckpt in (Path(args.base_checkpoint),Path(args.adapted_checkpoint)):
        if not ckpt.is_file():
            raise SystemExit(f"Checkpoint not found: {ckpt}")

    rows=[json.loads(x) for x in args.test.read_text(encoding="utf-8").splitlines() if x.strip()]
    if args.max_samples:
        rows=rows[:args.max_samples]
    if not rows:
        raise SystemExit("The held-out test manifest is empty.")
    ids=[str(r["id"]) for r in rows]
    if len(ids)!=len(set(ids)):
        raise SystemExit("Duplicate test IDs found.")
    rows = resolve_audio_paths(rows, args.audio_root)

    print("Loading original selected GigaAM-He weights…",flush=True)
    base=gigaam.load_model(str(Path(args.base_checkpoint).resolve()),device=args.device,fp16_encoder=False)
    print("Loading fine-tuned GigaAM-He checkpoint…",flush=True)
    adapted=gigaam.load_model(str(Path(args.adapted_checkpoint).resolve()),device=args.device,fp16_encoder=False)

    predictions=[]
    base_times=[]; adapted_times=[]
    for index,row in enumerate(rows,1):
        audio=row["_local_audio_path"]
        start=time.perf_counter()
        with torch.inference_mode():
            b=text_from_result(base.transcribe(audio))
        base_times.append(time.perf_counter()-start)
        start=time.perf_counter()
        with torch.inference_mode():
            a=text_from_result(adapted.transcribe(audio))
        adapted_times.append(time.perf_counter()-start)
        predictions.append({
            "id":str(row["id"]),
            "reference":row["transcript"],
            "domain":row.get("domain","unknown"),
            "predictions":{"base_raw":b,"adapted_raw":a}
        })
        if index%25==0 or index==len(rows):
            print(f"completed {index}/{len(rows)} paired clips",flush=True)

    args.output_predictions.parent.mkdir(parents=True,exist_ok=True)
    with args.output_predictions.open("w",encoding="utf-8") as f:
        for r in predictions:
            f.write(json.dumps(r,ensure_ascii=False)+"\n")

    refs=[r["reference"] for r in predictions]
    base_h=[r["predictions"]["base_raw"] for r in predictions]
    adapted_h=[r["predictions"]["adapted_raw"] for r in predictions]
    global_metrics={"base_raw":metrics(refs,base_h),"adapted_raw":metrics(refs,adapted_h)}
    global_metrics["adapted_raw"]["delta_wer_vs_base_raw"]=global_metrics["adapted_raw"]["wer"]-global_metrics["base_raw"]["wer"]
    global_metrics["adapted_raw"]["delta_cer_vs_base_raw"]=global_metrics["adapted_raw"]["cer_no_spaces"]-global_metrics["base_raw"]["cer_no_spaces"]
    by_domain={}
    for domain in sorted({r.get("domain","unknown") for r in predictions}):
        ix=[i for i,r in enumerate(predictions) if r.get("domain","unknown")==domain]
        by_domain[domain]={
            "base_raw":metrics([refs[i] for i in ix],[base_h[i] for i in ix]),
            "adapted_raw":metrics([refs[i] for i in ix],[adapted_h[i] for i in ix])
        }
        by_domain[domain]["adapted_raw"]["delta_wer_vs_base_raw"]=by_domain[domain]["adapted_raw"]["wer"]-by_domain[domain]["base_raw"]["wer"]
        by_domain[domain]["adapted_raw"]["delta_cer_vs_base_raw"]=by_domain[domain]["adapted_raw"]["cer_no_spaces"]-by_domain[domain]["base_raw"]["cer_no_spaces"]

    report={
        "status":"paired_acoustic_evaluation_complete",
        "samples":len(rows),
        "base_checkpoint":str(Path(args.base_checkpoint).resolve()),
        "adapted_checkpoint":str(Path(args.adapted_checkpoint).resolve()),
        "device":args.device,
        "metrics":global_metrics,
        "by_domain":by_domain,
        "mean_inference_seconds":{"base_raw":sum(base_times)/len(base_times),"adapted_raw":sum(adapted_times)/len(adapted_times)},
        "note":"This isolates acoustic-weight adaptation only. No Gimmel or TorahLex post-processing is applied here. Test references were used only for scoring."
    }
    args.output_report.parent.mkdir(parents=True,exist_ok=True)
    args.output_report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
