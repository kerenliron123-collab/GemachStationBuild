#!/usr/bin/env python3
"""Score one A/B/tie preference choice per source."""
from __future__ import annotations
import argparse,json,random,statistics
from pathlib import Path
VALID={"A","B","tie"}

def read_rows(p):
    rows=[]
    for n,line in enumerate(p.read_text(encoding="utf-8").splitlines(),1):
        if line.strip():
            x=json.loads(line)
            if not isinstance(x,dict):raise ValueError(f"line {n} not an object")
            rows.append(x)
    return rows

def score(decisions,key,count=20,samples=4000,seed=42):
    mapping=key.get("blind_mapping")
    if not isinstance(mapping,list) or not mapping:raise ValueError("private mapping missing")
    arms={};pair_sources={};source_pairs={};blind_ids=set()
    for r in mapping:
        code=str(r.get("pair_code",""));label=str(r.get("candidate_label",""));arm=str(r.get("arm",""));source=str(r.get("source_id",""));bid=str(r.get("blind_id",""))
        if not all((code,source,bid)) or label not in {"A","B"} or arm not in {"baseline","memory"}:raise ValueError("invalid private mapping row")
        if bid in blind_ids:raise ValueError("duplicate blind_id")
        blind_ids.add(bid)
        if code in pair_sources and pair_sources[code]!=source:raise ValueError("pair_code maps to multiple sources")
        if source in source_pairs and source_pairs[source]!=code:raise ValueError("source maps to multiple pair codes")
        pair_sources[code]=source;source_pairs[source]=code
        if label in arms.setdefault(code,{}):raise ValueError("duplicate A/B label")
        arms[code][label]=arm
    if len(arms)!=count or len(source_pairs)!=count or any(set(v)!={"A","B"} or set(v.values())!={"baseline","memory"} for v in arms.values()):
        raise ValueError("private mapping must contain 20 unique complete A/B pairs")
    choices={}
    for n,r in enumerate(decisions,1):
        code=r.get("pair_code");choice=r.get("choice")
        if code not in arms:raise ValueError(f"row {n}: unknown pair code")
        if code in choices:raise ValueError(f"duplicate choice for {code}")
        if choice not in VALID:raise ValueError("choice must be A, B or tie")
        choices[code]=choice
    if set(choices)!=set(arms):raise ValueError(f"expected one choice per source; found {len(choices)}")
    if samples<100:raise ValueError("need at least 100 bootstrap samples")
    diffs=[];mw=bw=t=0;source_results=[]
    for code in sorted(arms):
        choice=choices[code]
        if choice=="tie":d=0;t+=1;winner="tie"
        elif arms[code][choice]=="memory":d=1;mw+=1;winner="memory"
        else:d=-1;bw+=1;winner="baseline"
        diffs.append(d);source_results.append({"pair_code":code,"winner":winner,"net_preference":d})
    rng=random.Random(seed);means=sorted(statistics.fmean(diffs[rng.randrange(len(diffs))] for _ in diffs) for _ in range(samples))
    def pct(p):
        x=(len(means)-1)*p;lo=int(x);hi=min(lo+1,len(means)-1);w=x-lo
        return round(means[lo]*(1-w)+means[hi]*w,4)
    low,high=pct(.025),pct(.975)
    return {"status":"PASS" if low>0 else "BLOCKED","study_id":key.get("study_id"),"source_count":len(diffs),
      "memory_wins":mw,"baseline_wins":bw,"ties":t,"net_preference_mean":round(statistics.fmean(diffs),4),
      "paired_bootstrap_95_ci":{"lower_95":low,"upper_95":high},"bootstrap_samples":samples,"seed":seed,
      "source_results":source_results}

def main():
    p=argparse.ArgumentParser();p.add_argument("--decisions",type=Path,required=True);p.add_argument("--key",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);p.add_argument("--expected-pairs",type=int,default=20)
    p.add_argument("--samples",type=int,default=4000);p.add_argument("--seed",type=int,default=42);a=p.parse_args()
    try:
        result=score(read_rows(a.decisions),json.loads(a.key.read_text(encoding="utf-8")),a.expected_pairs,a.samples,a.seed)
        a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except Exception as e:print(json.dumps({"status":"error","error":f"{type(e).__name__}: {e}"},ensure_ascii=False));raise SystemExit(2)
if __name__=="__main__":main()
