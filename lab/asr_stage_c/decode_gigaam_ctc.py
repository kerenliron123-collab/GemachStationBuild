#!/usr/bin/env python3
"""Validation-tuned / locked-test CTC beam decoding for the selected GigaAM model."""
from __future__ import annotations
import argparse, csv, hashlib, json
from pathlib import Path

from ctc_beam import CharacterNGramLM, ctc_prefix_beam_search


def read_manifest(path: Path) -> list[dict]:
    rows=[]
    if path.suffix.lower()==".tsv":
        with path.open(encoding="utf-8",newline="") as handle:
            for i,row in enumerate(csv.DictReader(handle,delimiter="\t")):
                rows.append({"id":str(i),"path":row["path"],"transcript":row.get("transcription_raw") or row.get("transcription") or "",
                             "domain":row.get("domain","unknown"),"recording_hash":row.get("recording_hash","")})
    else:
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                row=json.loads(line)
                rows.append({"id":str(row.get("id",len(rows))),"path":row["path"],"transcript":row.get("transcript",row.get("transcription","")),
                             "domain":row.get("domain","unknown"),"recording_hash":row.get("recording_hash","")})
    if not rows:
        raise SystemExit(f"Manifest is empty: {path}")
    if any(not row["transcript"].strip() for row in rows):
        raise SystemExit("Manifest has an empty transcript; refusing to score a partial set.")
    return rows


def read_lm_text(train_manifest: Path, extra_text: Path | None) -> list[str]:
    rows=read_manifest(train_manifest)
    texts=[row["transcript"] for row in rows]
    if extra_text:
        texts.extend(line.strip() for line in extra_text.read_text(encoding="utf-8").splitlines() if line.strip())
    return texts


def resolve_audio(rows: list[dict], audio_root: Path | None) -> None:
    root=audio_root.resolve() if audio_root else None
    for row in rows:
        path=Path(row["path"])
        if not path.is_file() and root:
            path=root/path.name
        if not path.is_file():
            raise SystemExit(f"Missing audio for {row['id']}: {row['path']}")
        row["local_audio"]=str(path.resolve())


def score_metrics(refs, hyps):
    from stage_c import metrics
    return metrics(refs,hyps)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--purpose",choices=("validation","locked-test"),default="validation")
    p.add_argument("--checkpoint",required=True)
    p.add_argument("--train-manifest",type=Path,required=True)
    p.add_argument("--manifest",type=Path,required=True,help="Validation manifest in validation mode; locked test manifest otherwise.")
    p.add_argument("--audio-root",type=Path)
    p.add_argument("--extra-text",type=Path,help="Optional rights-cleared Torah/Gemara/Shulchan-Aruch text, one line per example.")
    p.add_argument("--output-predictions",type=Path,required=True)
    p.add_argument("--output-report",type=Path,required=True)
    p.add_argument("--selected-config",type=Path,help="Validation mode writes the selected, locked decoder settings here.")
    p.add_argument("--locked-config",type=Path,help="Required in locked-test mode; produced by validation mode.")
    p.add_argument("--device",default="cpu")
    p.add_argument("--beam-width",type=int,default=16)
    p.add_argument("--token-topk",type=int,default=24)
    p.add_argument("--lm-order",type=int,default=4)
    p.add_argument("--lm-alpha",type=float,default=0.1)
    p.add_argument("--word-boundary-bonus",type=float,default=0.0)
    p.add_argument("--lm-weights",default="0,0.05,0.1,0.2,0.3,0.4")
    args=p.parse_args()

    if args.purpose=="validation":
        if args.locked_config:
            raise SystemExit("Do not pass --locked-config in validation mode.")
        if not args.selected_config:
            raise SystemExit("Validation mode requires --selected-config.")
        lm_weights=[float(x.strip()) for x in args.lm_weights.split(",") if x.strip()]
        if not lm_weights or 0.0 not in lm_weights:
            raise SystemExit("--lm-weights must include 0.0 for the no-LM beam control.")
        cfg={"beam_width":args.beam_width,"token_topk":args.token_topk,"lm_order":args.lm_order,
             "lm_alpha":args.lm_alpha,"word_boundary_bonus":args.word_boundary_bonus,"lm_weights":lm_weights}
        locked=None
    else:
        if not args.locked_config or not args.locked_config.is_file():
            raise SystemExit("locked-test mode requires a config selected on validation.")
        locked=json.loads(args.locked_config.read_text(encoding="utf-8"))
        if locked.get("selection_source")!="validation_manifest":
            raise SystemExit("The locked config is not marked as validation-selected.")
        cfg={k:locked[k] for k in ("beam_width","token_topk","lm_order","lm_alpha","word_boundary_bonus")}
        cfg["lm_weights"]=[float(locked["selected_lm_weight"])]

    rows=read_manifest(args.manifest)
    resolve_audio(rows,args.audio_root)
    train_sha256=hashlib.sha256(args.train_manifest.read_bytes()).hexdigest()
    extra_sha256=hashlib.sha256(args.extra_text.read_bytes()).hexdigest() if args.extra_text else None
    if args.purpose=="locked-test":
        if locked.get("train_manifest_sha256")!=train_sha256:
            raise SystemExit("The train manifest differs from the validation-selected language-model source.")
        if locked.get("extra_text_sha256")!=extra_sha256:
            raise SystemExit("The optional Torah text corpus differs from the validation-selected corpus.")
    lm=CharacterNGramLM(read_lm_text(args.train_manifest,args.extra_text),order=int(cfg["lm_order"]),alpha=float(cfg["lm_alpha"]))

    import torch, gigaam
    model=gigaam.load_model(str(Path(args.checkpoint).resolve()),device=args.device,fp16_encoder=False)
    tokenizer=model.decoding.tokenizer
    symbols=[tokenizer.id_to_str(i) for i in range(len(tokenizer))]+[None]
    blank_id=int(model.decoding.blank_id)
    if blank_id>=len(symbols) or symbols[blank_id] is not None:
        raise SystemExit("Unexpected GigaAM CTC tokenizer/blank layout.")

    output=[]
    for idx,row in enumerate(rows,1):
        with torch.inference_mode():
            wav,wav_len=model.prepare_wav(row["local_audio"])
            encoded,encoded_len=model(wav,wav_len)
            log_probs=model.head(encoded)[0,:int(encoded_len[0].item()),:].float().cpu()
            greedy=model.decoding.decode(model.head,encoded,encoded_len)[0][0]
        pred={"greedy":greedy}
        for weight in cfg["lm_weights"]:
            result=ctc_prefix_beam_search(log_probs,symbols,blank_id,beam_width=int(cfg["beam_width"]),
                    token_topk=int(cfg["token_topk"]),lm=lm if weight else None,lm_weight=float(weight),
                    word_boundary_bonus=float(cfg["word_boundary_bonus"]))
            key=f"beam_lm_{weight:g}"
            pred[key]=result["text"]
        output.append({"id":row["id"],"reference":row["transcript"],"domain":row["domain"],
                       "recording_hash":row["recording_hash"],"predictions":pred})
        if idx%25==0 or idx==len(rows):
            print(f"decoded {idx}/{len(rows)} clips",flush=True)

    keys=list(output[0]["predictions"])
    refs=[r["reference"] for r in output]
    metrics={key:score_metrics(refs,[r["predictions"][key] for r in output]) for key in keys}
    if args.purpose=="validation":
        selected=min(cfg["lm_weights"],key=lambda w:(metrics[f"beam_lm_{w:g}"]["wer"],
                         metrics[f"beam_lm_{w:g}"]["cer_no_spaces"],w))
        selected_config={"format":"torah-ctc-decoder-config-v1","selection_source":"validation_manifest",
            "selected_lm_weight":selected,**{k:cfg[k] for k in ("beam_width","token_topk","lm_order","lm_alpha","word_boundary_bonus")},
            "train_manifest_sha256":train_sha256,"extra_text_sha256":extra_sha256}
        args.selected_config.parent.mkdir(parents=True,exist_ok=True)
        args.selected_config.write_text(json.dumps(selected_config,ensure_ascii=False,indent=2),encoding="utf-8")
    else:
        selected=cfg["lm_weights"][0]
        selected_config=locked

    args.output_predictions.parent.mkdir(parents=True,exist_ok=True)
    args.output_predictions.write_text("\n".join(json.dumps(r,ensure_ascii=False) for r in output)+"\n",encoding="utf-8")
    report={"status":"ctc_beam_evaluation_complete","purpose":args.purpose,"samples":len(rows),
            "recording_groups":len({r["recording_hash"] for r in rows}),"lm_training_sentences":lm.sentences,
            "metrics":metrics,"selected_lm_weight":selected,"selected_config":selected_config,
            "note":"Decoder-only experiment. Acoustic weights remain unchanged. Tune settings on validation only; locked-test mode accepts only a config created by validation mode."}
    args.output_report.parent.mkdir(parents=True,exist_ok=True)
    args.output_report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
