#!/usr/bin/env python3
"""Build a self-contained A/B/tie blind form with one choice per source."""
from __future__ import annotations
import argparse,json
from collections import defaultdict
from pathlib import Path
from typing import Any
FIELDS={"blind_id","pair_code","candidate_label","source_reference","source_text","candidate_text"}

def load_jsonl(path:Path):
    rows=[json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
    if not all(isinstance(x,dict) for x in rows): raise ValueError("all packet rows must be objects")
    return rows

def render(rows:list[dict[str,Any]],count:int=20)->str:
    if len(rows)!=count*2: raise ValueError(f"expected {count*2} candidates")
    groups=defaultdict(list);ids=set()
    for n,r in enumerate(rows,1):
        if FIELDS-set(r): raise ValueError(f"row {n} is incomplete")
        if any(not isinstance(r[k],str) or not r[k].strip() for k in FIELDS): raise ValueError(f"row {n} has blank fields")
        if r["blind_id"] in ids: raise ValueError("duplicate blind id")
        ids.add(r["blind_id"])
        if r["candidate_label"] not in {"A","B"}: raise ValueError("label must be A/B")
        groups[r["pair_code"]].append(r)
    if len(groups)!=count: raise ValueError(f"expected {count} pairs")
    data=[]
    for code,g in groups.items():
        if len(g)!=2 or {x["candidate_label"] for x in g}!={"A","B"}: raise ValueError(f"{code}: malformed pair")
        if len({x["source_text"] for x in g})!=1 or len({x["source_reference"] for x in g})!=1: raise ValueError(f"{code}: source mismatch")
        g=sorted(g,key=lambda x:x["candidate_label"])
        data.append({"pair_code":code,"ref":g[0]["source_reference"],"source":g[0]["source_text"],
          "candidates":[{"label":x["candidate_label"],"text":x["candidate_text"]} for x in g]})
    payload=json.dumps(data,ensure_ascii=False,separators=(",",":"))
    payload=payload.replace("&",r"\u0026").replace("<",r"\u003c").replace(">",r"\u003e")
    payload=payload.replace("\u2028",r"\u2028").replace("\u2029",r"\u2029")
    return '''<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>השוואה עיוורת</title>
<style>
:root{font-family:Arial,sans-serif;color:#182230;background:#f4f6fa}*{box-sizing:border-box}
body{margin:0;padding:16px;line-height:1.6}main{max-width:1000px;margin:auto}
header,.pair,.toolbar{background:#fff;border:1px solid #dce2ea;border-radius:12px;padding:16px;margin-bottom:14px}
h1{font-size:1.4rem;margin:0 0 6px}h2{font-size:1rem}.muted{color:#5e6b7c;font-size:.92rem}
.source{white-space:pre-wrap;background:#f7f8fb;padding:12px;border-radius:8px;margin:8px 0 14px}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}.candidate{border:1px solid #e2e7ef;border-radius:9px;padding:12px}
.candidate-text{white-space:pre-wrap}.choice{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px;padding-top:12px;border-top:1px solid #e2e7ef}
.choice label{display:flex;gap:7px;align-items:center;border:1px solid #d8dee8;border-radius:9px;padding:8px 12px;cursor:pointer}
button{font:inherit;border:0;border-radius:9px;padding:10px 18px;background:#234c86;color:white;cursor:pointer}
button:disabled{opacity:.45}.toolbar{display:flex;gap:12px;align-items:center;flex-wrap:wrap;position:sticky;bottom:8px}
.progress{font-weight:700}.number{color:#5e6b7c;font-size:.85rem}@media(max-width:700px){.grid{grid-template-columns:1fr}.toolbar{position:static}}
</style></head><body><main>
<header><h1>השוואה עיוורת</h1><div class="muted">לכל מקור מסמנים פעם אחת: A עדיפה, B עדיפה, או שוות.</div>
<div id="progress" class="progress">0 מתוך '''+str(count)+''' בחירות</div></header>
<form id="form"><div id="items"></div><div class="toolbar"><button id="done" disabled type="submit">סיום והורדת הבחירות</button>
<span class="muted">בחירה אחת לכל מקור; ללא ציוני משנה.</span></div></form></main>
<script type="application/json" id="data">'''+payload+'''</script><script>
"use strict";
const data=JSON.parse(document.getElementById("data").textContent),host=document.getElementById("items");
const form=document.getElementById("form"),progress=document.getElementById("progress"),done=document.getElementById("done");
function node(t,c,s){const x=document.createElement(t);if(c)x.className=c;if(s!==undefined)x.textContent=s;return x;}
data.forEach((p,i)=>{
 const box=node("section","pair");box.append(node("div","number","מקור "+(i+1)+" מתוך "+data.length),node("h2","",p.ref),node("div","muted","נוסח המקור"),node("div","source",p.source));
 const grid=node("div","grid");p.candidates.forEach(c=>{const card=node("article","candidate");card.append(node("b","", "הצעה "+c.label),node("div","candidate-text",c.text));grid.append(card);});box.append(grid);
 const choice=node("div","choice");[["A","A עדיפה"],["tie","שוות"],["B","B עדיפה"]].forEach(([v,label])=>{const wrap=node("label"),r=document.createElement("input");r.type="radio";r.name=p.pair_code;r.value=v;r.required=true;wrap.append(r,document.createTextNode(label));choice.append(wrap);});box.append(choice);host.append(box);
});
function update(){let n=0;data.forEach(p=>{if(form.querySelector('input[name="'+p.pair_code+'"]:checked'))n++;});progress.textContent=n+" מתוך "+data.length+" בחירות";done.disabled=n!==data.length;}
form.addEventListener("change",update);
form.addEventListener("submit",e=>{e.preventDefault();update();if(done.disabled)return;
 const out=data.map(p=>JSON.stringify({pair_code:p.pair_code,choice:form.querySelector('input[name="'+p.pair_code+'"]:checked').value})).join("\\n")+"\\n";
 const u=URL.createObjectURL(new Blob([out],{type:"application/x-ndjson;charset=utf-8"})),a=document.createElement("a");a.href=u;a.download="blind-pair-choices.jsonl";a.click();URL.revokeObjectURL(u);});
update();</script></body></html>'''

def main():
    p=argparse.ArgumentParser();p.add_argument("--input",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--expected-pairs",type=int,default=20);a=p.parse_args()
    page=render(load_jsonl(a.input),a.expected_pairs);a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(page,encoding="utf-8")
    print(json.dumps({"status":"created","pairs":a.expected_pairs,"choices_required":a.expected_pairs},ensure_ascii=False))
if __name__=="__main__":main()
