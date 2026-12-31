#!/usr/bin/env python3
"""Leakage-safe Torah ASR data preparation and paired eight-system WER/CER scoring."""
from __future__ import annotations
import argparse, csv, hashlib, json, math, re, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

PRETRAIN = {"slprl-huji/hebdb", "hebdb", "ivrit-ai/crowd-transcribe-v5", "crowd-transcribe-v5", "ivrit-ai"}
DOMAINS = {"gemara_shiur", "gemara_reading", "tosafot_reading", "tanakh_reading", "torah_reading"}
SYSTEMS = ("base_raw", "base_lexicon", "base_gimmel", "base_combined", "adapted_raw", "adapted_lexicon", "adapted_gimmel", "adapted_combined")
TS = re.compile(r"<\|\s*\d+(?:\.\d+)?\s*\|>")

def digest(value): return hashlib.sha256(str(value).encode()).hexdigest()[:20]
def first(*values): return next((x for x in values if x is not None and str(x).strip()), None)
def truthy(x):
    if isinstance(x, bool): return x
    if isinstance(x, (int, float)): return math.isfinite(float(x)) and x > 0
    if isinstance(x, str): return x.strip().lower() in {"true", "yes", "1", "golden", "good"}
    return bool(x) if isinstance(x, (list, tuple, set, dict)) else False

def clean_label(s): return " ".join(TS.sub(" ", unicodedata.normalize("NFKC", str(s))).split())
def normalize(s):
    s = TS.sub(" ", unicodedata.normalize("NFKC", str(s)).lower())
    # Drop only Hebrew combining marks; the Hebrew code block also contains letters.
    s = "".join(c for c in s if not (0x0591 <= ord(c) <= 0x05C7 and unicodedata.category(c).startswith("M")))
    return " ".join("".join(c if c.isspace() or c.isalnum() or "\u05d0" <= c <= "\u05ea" else " " for c in s).split())

def edit_ops(ref, hyp):
    d = [[0] * (len(hyp)+1) for _ in range(len(ref)+1)]
    b = [[""] * (len(hyp)+1) for _ in range(len(ref)+1)]
    for i in range(1, len(ref)+1): d[i][0], b[i][0] = i, "D"
    for j in range(1, len(hyp)+1): d[0][j], b[0][j] = j, "I"
    for i, a in enumerate(ref, 1):
        for j, z in enumerate(hyp, 1):
            if a == z: d[i][j], b[i][j] = d[i-1][j-1], "M"
            else:
                vals = (d[i-1][j-1]+1, d[i-1][j]+1, d[i][j-1]+1)
                d[i][j] = min(vals); b[i][j] = "S" if d[i][j] == vals[0] else ("D" if d[i][j] == vals[1] else "I")
    i, j, counts = len(ref), len(hyp), Counter()
    while i or j:
        op = b[i][j]; counts[op] += op != "M"
        if op in ("M", "S"): i -= 1; j -= 1
        elif op == "D": i -= 1
        else: j -= 1
    return counts

def metrics(refs, hyps):
    if len(refs) != len(hyps): raise ValueError("reference/hypothesis count mismatch")
    c = Counter(); words = chars = 0
    for r, h in zip(refs, hyps):
        rw, hw = normalize(r).split(), normalize(h).split()
        a, z = edit_ops(rw, hw), edit_ops(list("".join(rw)), list("".join(hw)))
        for op in ("S", "D", "I"):
            c["word_"+op.lower()] += a[op]; c["char_"+op.lower()] += z[op]
        words += len(rw); chars += len("".join(rw))
    we = sum(c["word_"+x] for x in ("s", "d", "i")); ce = sum(c["char_"+x] for x in ("s", "d", "i"))
    return {**c, "reference_words": words, "reference_chars_no_spaces": chars, "word_errors": we, "char_errors": ce, "wer": we/max(1, words), "cer_no_spaces": ce/max(1, chars)}

class DSU:
    def __init__(self, n): self.p=list(range(n)); self.r=[0]*n
    def find(self,x):
        if self.p[x] != x: self.p[x]=self.find(self.p[x])
        return self.p[x]
    def union(self,a,b):
        a,b=self.find(a),self.find(b)
        if a==b:return
        if self.r[a]<self.r[b]:a,b=b,a
        self.p[b]=a
        if self.r[a]==self.r[b]:self.r[a]+=1

def prepare(args):
    records=[]; rejected=[]
    for line_no,line in enumerate(args.input.read_text(encoding="utf-8").splitlines(),1):
        if not line.strip(): continue
        try:
            row=json.loads(line); meta=row.get("metadata") if isinstance(row.get("metadata"),dict) else {}
            aud=row.get("audio") if isinstance(row.get("audio"),dict) else {}
            path=first(row.get("audio_path"),row.get("path"),aud.get("path")); text=first(row.get("transcript"),row.get("transcription"),row.get("text"))
            dur=first(row.get("duration_seconds"),row.get("duration"),aud.get("duration"),meta.get("duration")); domain=first(row.get("domain"),meta.get("domain"))
            dataset=first(row.get("dataset"),meta.get("dataset"),row.get("source_dataset")); source=first(row.get("source"),meta.get("source")); lic=first(row.get("license"),row.get("license_id"),meta.get("license"))
            if not path or not text or dur is None or not math.isfinite(float(dur)): raise ValueError("missing audio path, transcript, or valid duration")
            dur=float(dur)
            if not 0.5 <= dur <= args.max_duration: raise ValueError("duration outside accepted segment range")
            if domain not in DOMAINS: raise ValueError("invalid domain")
            if not dataset or not lic: raise ValueError("dataset name and explicit license are required")
            if not truthy(row.get("rights_confirmed")): raise ValueError("rights_confirmed must be true after checking access and license terms")
            source_fingerprint=(str(dataset)+" "+str(source or "")).strip().lower()
            if any(marker in source_fingerprint for marker in PRETRAIN): raise ValueError("source overlaps known GigaAM-He pretraining data")
            q=first(row.get("quality_score"),meta.get("quality_score"))
            if q is not None and float(q)<args.min_quality: raise ValueError("quality score below threshold")
            gold=first(row.get("golden_segment"),row.get("golden_segments"),meta.get("golden_segment"),meta.get("golden_segments"))
            labels_verified=truthy(row.get("labels_verified"))
            if not labels_verified and not truthy(gold): raise ValueError("training requires golden_segment=true or labels_verified=true")
            bad=first(row.get("bad_segments"),meta.get("bad_segments"))
            if bad is not None and int(bad)>0: raise ValueError("source flags bad segments")
            p=Path(str(path)).expanduser(); p=(args.audio_root/p) if not p.is_absolute() and args.audio_root else p; p=p.resolve()
            if not p.is_file(): raise ValueError("audio file not found: "+str(p))
            sp=first(row.get("speaker_id"),row.get("speaker_hash"),meta.get("speaker_id"),meta.get("speaker_hash"),row.get("teacher_id"),meta.get("creator"))
            rec=first(row.get("recording_id"),row.get("entry_id"),meta.get("recording_id"),meta.get("entry_id"))
            sh=digest("speaker:"+str(sp)) if sp is not None else ""; rh=digest("recording:"+str(rec)) if rec is not None else ""
            if not rh: raise ValueError("original recording_id is required; segment file paths alone cannot prevent recording leakage")
            if args.split_mode=="speaker_recording" and not sh: raise ValueError("speaker_id is required for speaker_recording split mode; use recording mode only when speaker labels are unavailable")
            records.append({"id":digest(f"{dataset}|{p}|{line_no}"),"path":str(p),"duration":dur,"transcript":clean_label(text),"domain":domain,"dataset":str(dataset),"source":str(source or ""),"license":str(lic),"golden_segment":bool(gold) if gold is not None else None,"quality_score":float(q) if q is not None else None,"labels_verified":labels_verified,"speaker_hash":sh,"recording_hash":rh})
        except Exception as e: rejected.append({"line":line_no,"reason":str(e)[:300]})
    if len(records)<3: raise SystemExit(f"Only {len(records)} accepted rows; at least 3 required. Rejected={len(rejected)}")
    d=DSU(len(records)); seen={}
    for i,r in enumerate(records):
        keys=[("recording",r["recording_hash"])]
        if args.split_mode=="speaker_recording": keys.append(("speaker",r["speaker_hash"]))
        for kind,val in keys:
            if val:
                if (kind,val) in seen:d.union(i,seen[(kind,val)])
                else:seen[(kind,val)]=i
    groups=defaultdict(list)
    for i in range(len(records)):groups[d.find(i)].append(i)
    groups=list(groups.values())
    if len(groups)<3: raise SystemExit(f"Only {len(groups)} independent groups for split_mode={args.split_mode}; need at least 3")
    groups.sort(key=lambda g:hashlib.sha256((str(args.seed)+"|"+"|".join(records[i]["id"] for i in g)).encode()).hexdigest())
    nt=max(1,round(len(groups)*.1)); nv=max(1,round(len(groups)*.1))
    if nt+nv>=len(groups):nt=nv=1
    selected={"test":groups[:nt],"val":groups[nt:nt+nv],"train":groups[nt+nv:]}
    splits={k:[records[i] for g in gs for i in g] for k,gs in selected.items()}
    if any(not splits[k] for k in splits):raise SystemExit("empty split; add independent recordings")
    args.output.mkdir(parents=True,exist_ok=True)
    for part in ("train","val"):
        with (args.output/(part+".tsv")).open("w",encoding="utf-8",newline="") as f:
            w=csv.DictWriter(f,fieldnames=["path","duration","transcription_raw","recording_hash","speaker_hash","dataset","source","license","domain"],delimiter="\t");w.writeheader()
            for r in splits[part]:w.writerow({"path":r["path"],"duration":f"{r['duration']:.3f}","transcription_raw":r["transcript"],"recording_hash":r["recording_hash"],"speaker_hash":r["speaker_hash"],"dataset":r["dataset"],"source":r["source"],"license":r["license"],"domain":r["domain"]})
    with (args.output/"test.jsonl").open("w",encoding="utf-8") as f:
        for r in splits["test"]:f.write(json.dumps({k:r[k] for k in ("id","path","duration","transcript","domain","dataset","source","license","speaker_hash","recording_hash")},ensure_ascii=False)+"\n")
    speakers=defaultdict(set)
    for split,rows in splits.items():
        for r in rows:
            if r["speaker_hash"]:speakers[r["speaker_hash"]].add(split)
    speaker_coverage=all(r["speaker_hash"] for r in records)
    recording_sets={k:{x["recording_hash"] for x in rows} for k,rows in splits.items()}
    recording_disjoint=all(not (recording_sets[a]&recording_sets[b]) for a,b in (("train","val"),("train","test"),("val","test")))
    speaker_disjoint=(all(len(v)==1 for v in speakers.values()) if speaker_coverage else None)
    report={"status":"manifest_ready_not_trained","split_mode":args.split_mode,"seed":args.seed,"accepted":len(records),"rejected":len(rejected),"counts":{k:len(v) for k,v in splits.items()},"hours":{k:round(sum(x["duration"] for x in v)/3600,4) for k,v in splits.items()},"domains":dict(Counter(r["domain"] for r in records)),"datasets":dict(Counter(r["dataset"] for r in records)),"sources":dict(Counter(r["source"] for r in records)),"unique_recordings":len({r["recording_hash"] for r in records if r["recording_hash"]}),"speaker_id_coverage":speaker_coverage,"speaker_disjoint":speaker_disjoint,"recording_disjoint":recording_disjoint,"recording_ids_by_split":{k:len(v) for k,v in recording_sets.items()},"rejections":rejected[:40],"note":"Manifest preparation only; no model weights were trained."}
    (args.output/"summary.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2));return 0

def score(args):
    truth=[json.loads(x) for x in args.test.read_text(encoding="utf-8").splitlines() if x.strip()]
    pred=[json.loads(x) for x in args.predictions.read_text(encoding="utf-8").splitlines() if x.strip()]
    t={str(x["id"]):x for x in truth}; p={str(x["id"]):x for x in pred}
    if len(t)!=len(truth) or len(p)!=len(pred) or set(t)!=set(p):raise SystemExit("prediction IDs must exactly equal unique held-out test IDs")
    ordered=sorted(t); refs=[t[i]["transcript"] for i in ordered]; domains=[t[i].get("domain","unknown") for i in ordered]
    out={}
    for system in SYSTEMS:
        hyps=[]
        for i in ordered:
            row=p[i]
            if normalize(row.get("reference",""))!=normalize(t[i]["transcript"]):raise SystemExit("reference mismatch for "+i)
            value=(row.get("predictions") or {}).get(system)
            if not isinstance(value,str):raise SystemExit(f"missing predictions.{system} for {i}")
            hyps.append(value)
        out[system]=metrics(refs,hyps); out[system]["samples"]=len(hyps)
    bw,bc=out["base_raw"]["wer"],out["base_raw"]["cer_no_spaces"]
    for name,m in out.items():
        m["delta_wer_vs_base_raw"]=m["wer"]-bw; m["delta_cer_vs_base_raw"]=m["cer_no_spaces"]-bc
        if name!="base_raw":m["samples_changed_vs_base_raw"]=sum(normalize(p[i]["predictions"][name])!=normalize(p[i]["predictions"]["base_raw"]) for i in ordered)
    by_domain={}
    for domain in sorted(set(domains)):
        ix=[i for i,x in enumerate(domains) if x==domain]; by_domain[domain]={s:metrics([refs[j] for j in ix],[p[ordered[j]]["predictions"][s] for j in ix]) for s in SYSTEMS}
    report={"status":"scored","test_samples":len(truth),"domains":dict(Counter(domains)),"systems":out,"by_domain":by_domain,"note":"The adapted_* results measure changed acoustic weights; lexicon/Gimmel variants are post-processing only."}
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8");print(json.dumps(report,ensure_ascii=False,indent=2));return 0

def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("prepare");a.add_argument("--input",type=Path,required=True);a.add_argument("--audio-root",type=Path);a.add_argument("--output",type=Path,required=True);a.add_argument("--max-duration",type=float,default=20);a.add_argument("--min-quality",type=float,default=0);a.add_argument("--seed",type=int,default=42);a.add_argument("--split-mode",choices=("speaker_recording","recording"),default="speaker_recording");a.set_defaults(fn=prepare)
    b=sub.add_parser("score");b.add_argument("--test",type=Path,required=True);b.add_argument("--predictions",type=Path,required=True);b.add_argument("--output",type=Path,required=True);b.set_defaults(fn=score)
    args=p.parse_args();return args.fn(args)
if __name__=="__main__":raise SystemExit(main())
