#!/usr/bin/env python3
"""Create a self-contained, arm-blind Hebrew reviewer page from blind JSONL."""
from __future__ import annotations

import argparse
import html
import json
from collections import defaultdict
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = {
    "blind_id", "pair_code", "candidate_label",
    "source_reference", "source_text", "candidate_text",
    "source_edition", "source_license", "source_url", "attribution_url",
    "license_version_note", "license_reference_urls", "license_evidence_urls",
}
PACKET_FIELDS = (
    "blind_id", "pair_code", "candidate_label",
    "source_reference", "source_text", "candidate_text",
    "source_edition", "source_license", "source_url", "attribution_url",
    "license_version_note", "license_reference_urls", "license_evidence_urls",
)
PAIR_SHARED_FIELDS = (
    "source_reference", "source_text", "source_edition", "source_license",
    "source_url", "attribution_url", "license_version_note",
    "license_reference_urls", "license_evidence_urls",
)
FORBIDDEN_FIELDS = {
    "arm", "generator_model", "prompt_version", "source_id",
    "approval_id", "evaluation_permission_id", "blind_evaluation_approval_id",
    "source_approval_id", "source_experiment_id", "rights_basis",
    "approved_memory_examples_in_prompt",
}


def load_packet(path: Path | str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for line_number, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Line {line_number}: invalid JSON: {exc}") from exc
        if not isinstance(row, dict):
            raise ValueError(f"Line {line_number}: each row must be an object.")
        missing = REQUIRED_FIELDS - set(row)
        forbidden = FORBIDDEN_FIELDS & set(row)
        if missing:
            raise ValueError(f"Line {line_number}: missing fields: {', '.join(sorted(missing))}")
        if forbidden:
            raise ValueError(
                f"Line {line_number}: reviewer packet contains private fields: "
                + ", ".join(sorted(forbidden))
            )
        blind_id = str(row["blind_id"]).strip()
        pair_code = str(row["pair_code"]).strip()
        label = str(row["candidate_label"]).strip()
        if not blind_id or blind_id in seen_ids:
            raise ValueError(f"Line {line_number}: blind_id is empty or duplicated.")
        if not pair_code or label not in {"A", "B"}:
            raise ValueError(f"Line {line_number}: invalid pair_code or candidate_label.")
        if not str(row["candidate_text"]).strip() or not str(row["source_text"]).strip():
            raise ValueError(f"Line {line_number}: source and candidate text are required.")
        for field in ("source_edition", "source_license", "license_version_note"):
            if not str(row[field]).strip():
                raise ValueError(f"Line {line_number}: {field} is required.")
        for field in ("source_url", "attribution_url"):
            if not isinstance(row[field], str) or not row[field].startswith("https://"):
                raise ValueError(f"Line {line_number}: {field} must be an HTTPS URL.")
        reference_links = row["license_reference_urls"]
        evidence_links = row["license_evidence_urls"]
        if not isinstance(reference_links, list) or not reference_links:
            raise ValueError(f"Line {line_number}: license_reference_urls must be a non-empty list.")
        if any(
            not isinstance(link, dict)
            or not str(link.get("label", "")).strip()
            or not isinstance(link.get("url"), str)
            or not link["url"].startswith("https://")
            for link in reference_links
        ):
            raise ValueError(f"Line {line_number}: every license reference needs a label and HTTPS URL.")
        if not isinstance(evidence_links, list) or not evidence_links:
            raise ValueError(f"Line {line_number}: license_evidence_urls must be a non-empty list.")
        if any(not isinstance(url, str) or not url.startswith("https://") for url in evidence_links):
            raise ValueError(f"Line {line_number}: license evidence URLs must all use HTTPS.")
        if row["source_url"] not in evidence_links or row["attribution_url"] not in evidence_links:
            raise ValueError(f"Line {line_number}: exact source and attribution URLs must be retained as evidence.")
        seen_ids.add(blind_id)
        rows.append({key: row[key] for key in PACKET_FIELDS})

    if not rows:
        raise ValueError("The reviewer packet is empty.")

    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[row["pair_code"]].append(row)
    for pair_code, pair in groups.items():
        if len(pair) != 2 or {row["candidate_label"] for row in pair} != {"A", "B"}:
            raise ValueError(f"{pair_code}: expected exactly one A and one B candidate.")
        if len({row["source_text"] for row in pair}) != 1:
            raise ValueError(f"{pair_code}: the two candidates do not share the same source text.")
        for field in PAIR_SHARED_FIELDS:
            signatures = {
                json.dumps(row[field], ensure_ascii=False, sort_keys=True)
                for row in pair
            }
            if len(signatures) != 1:
                raise ValueError(f"{pair_code}: paired candidates have inconsistent {field} metadata.")
    return rows


def render_html(rows: list[dict[str, Any]], study_id: str = "Torah blind review") -> str:
    clean_rows = [
        {key: row[key] for key in PACKET_FIELDS}
        for row in rows
    ]
    payload = json.dumps(clean_rows, ensure_ascii=False, separators=(",", ":"))
    # Prevent source text from terminating the JSON script element or injecting markup.
    payload = (
        payload.replace("&", r"\u0026")
        .replace("<", r"\u003c")
        .replace(">", r"\u003e")
        .replace("\u2028", r"\u2028")
        .replace("\u2029", r"\u2029")
    )
    safe_title = html.escape(str(study_id), quote=True)
    return r"""<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>בדיקה עיוורת — """ + safe_title + r"""</title>
<style>
:root{font-family:Arial,sans-serif;color:#182230;background:#f4f6fa}
*{box-sizing:border-box}
body{margin:0;padding:24px;line-height:1.65}
main{max-width:1100px;margin:auto}
header,.pair,.candidate,.toolbar{background:#fff;border:1px solid #dce2ea;border-radius:14px;padding:20px;margin-bottom:16px}
h1{font-size:1.55rem;margin:0 0 6px}
h2{font-size:1.12rem;margin:0 0 10px}
h3{font-size:1rem;margin:0 0 8px}
.muted{color:#5e6b7c;font-size:.92rem}
.source{white-space:pre-wrap;background:#f7f8fb;border-radius:9px;padding:14px}
.provenance{background:#f8fafc;border:1px solid #e5e9ef;border-radius:9px;padding:12px;margin:10px 0 16px}
.provenance-links{display:flex;gap:8px 14px;flex-wrap:wrap;margin-top:6px}
.provenance a{color:#174f91;text-decoration:underline;overflow-wrap:anywhere}
.candidates{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px}
.candidate{margin:0;min-width:0}
.candidate-text{white-space:pre-wrap;min-height:70px;padding:12px;background:#fbfcfe;border:1px solid #e5e9ef;border-radius:9px;margin-bottom:12px}
.ratings{display:grid;gap:12px}
fieldset{border:0;padding:0;margin:0}
legend{font-weight:700;margin-bottom:6px}
.scale{display:flex;gap:12px;flex-wrap:wrap}
.scale label{display:flex;align-items:center;gap:4px;background:#f1f4f8;padding:5px 9px;border-radius:8px}
select,input[type=number],input[type=text]{font:inherit;border:1px solid #c8d0db;border-radius:8px;padding:8px;background:#fff}
input[type=text]{width:min(100%,360px)}
.toolbar{display:flex;align-items:center;gap:12px;flex-wrap:wrap;position:sticky;bottom:10px;box-shadow:0 4px 18px #17203318}
button{font:inherit;border:0;border-radius:9px;padding:10px 18px;background:#234c86;color:#fff;cursor:pointer}
button:disabled{opacity:.45;cursor:not-allowed}
.progress{font-weight:700}
@media(max-width:760px){body{padding:12px}.candidates{grid-template-columns:1fr}.toolbar{position:static}}
</style>
</head>
<body>
<main>
<header>
<h1>בדיקה עיוורת של הצעות ניסוח</h1>
<div class="muted">לכל מקור מוצגות שתי הצעות אקראיות בסימון A ו־B. דרגי כל הצעה בנפרד לפי המקור בלבד. אין כאן מידע על שיטת ההפקה.</div>
<p><label for="reviewer">מזהה מעריך/ה: </label><input id="reviewer" type="text" autocomplete="off" placeholder="לדוגמה: reviewer-1"></p>
<div id="progress" class="progress"></div>
</header>
<form id="review-form">
<div id="items"></div>
<div class="toolbar">
<button id="download" type="submit">סיום והורדת הדירוגים</button>
<span class="muted">הקובץ שיירד מכיל דירוגים בלבד, ללא שיוך A/B למקור ההפקה.</span>
</div>
</form>
</main>
<script type="application/json" id="blind-data">""" + payload + r"""</script>
<script>
"use strict";
const rows=JSON.parse(document.getElementById("blind-data").textContent);
const groups=new Map();
for(const row of rows){if(!groups.has(row.pair_code))groups.set(row.pair_code,[]);groups.get(row.pair_code).push(row);}
const host=document.getElementById("items");
const progress=document.getElementById("progress");
const form=document.getElementById("review-form");
const ratingNames=[
 ["faithfulness","נאמנות למקור"],
 ["clarity","בהירות"],
 ["terminology","שמירת מונחים"]
];
function node(tag,cls,text){const el=document.createElement(tag);if(cls)el.className=cls;if(text!==undefined)el.textContent=text;return el;}
function addScale(parent,row,field,label){
 const fs=node("fieldset");const legend=node("legend","",label);fs.append(legend);
 const choices=node("div","scale");
 for(let value=1;value<=5;value++){
  const wrap=node("label");const radio=document.createElement("input");
  radio.type="radio";radio.name=row.blind_id+"-"+field;radio.value=String(value);radio.required=true;
  wrap.append(radio,document.createTextNode(String(value)));choices.append(wrap);
 }
 fs.append(choices);parent.append(fs);
}
for(const [pairCode,pairRows] of groups){
 const pair=node("section","pair");
 pair.append(node("h2","",pairCode));
 if(pairRows[0].source_reference)pair.append(node("div","muted",pairRows[0].source_reference));
 pair.append(node("h3","","טקסט המקור"));
 pair.append(node("div","source",pairRows[0].source_text));
 const meta=pairRows[0];
 const provenance=node("section","provenance");
 provenance.append(node("div","", "מהדורה: "+meta.source_edition));
 provenance.append(node("div","", "רישיון כפי שנרשם במקור: "+meta.source_license));
 provenance.append(node("div","muted",meta.license_version_note));
 const links=node("div","provenance-links");
 function addProvenanceLink(label,url){
  const anchor=node("a","",label);
  anchor.href=url;anchor.target="_blank";anchor.rel="noopener noreferrer";
  links.append(anchor);
 }
 addProvenanceLink("רשומת המקור המדויקת",meta.source_url);
 addProvenanceLink("דף הייחוס",meta.attribution_url);
 for(const link of meta.license_reference_urls)addProvenanceLink(link.label,link.url);
 meta.license_evidence_urls.forEach((url,index)=>{
  if(url!==meta.source_url&&url!==meta.attribution_url){
   addProvenanceLink("אסמכתת זכויות "+(index+1),url);
  }
 });
 provenance.append(links);pair.append(provenance);
 const grid=node("div","candidates");
 for(const row of pairRows.sort((a,b)=>a.candidate_label.localeCompare(b.candidate_label))){
  const card=node("article","candidate");
  card.append(node("h3","","הצעה "+row.candidate_label));
  card.append(node("div","candidate-text",row.candidate_text));
  const ratingBox=node("div","ratings");
  for(const [field,label] of ratingNames)addScale(ratingBox,row,field,label);
  const approval=node("label","","האם היית מאשר/ת את ההצעה? ");
  const select=document.createElement("select");select.name=row.blind_id+"-approved";select.required=true;
  select.append(new Option("יש לבחור",""),new Option("כן","true"),new Option("לא","false"));
  approval.append(select);ratingBox.append(approval);
  const edits=node("label","","מספר תיקונים נדרשים: ");
  const number=document.createElement("input");number.type="number";number.min="0";number.step="1";number.required=true;number.value="0";number.name=row.blind_id+"-edits_required";
  edits.append(number);ratingBox.append(edits);
  card.append(ratingBox);grid.append(card);
 }
 pair.append(grid);host.append(pair);
}
function updateProgress(){
 let done=0;
 for(const row of rows){
  const complete=ratingNames.every(([field])=>form.querySelector('input[name="'+row.blind_id+'-'+field+'"]:checked'))
   &&form.querySelector('select[name="'+row.blind_id+'-approved"]').value!==""
   &&form.querySelector('input[name="'+row.blind_id+'-edits_required"]').value!=="";
  if(complete)done++;
 }
 progress.textContent="הושלמו "+done+" מתוך "+rows.length+" דירוגים";
 document.getElementById("download").disabled=done!==rows.length||!document.getElementById("reviewer").value.trim();
}
form.addEventListener("change",updateProgress);
document.getElementById("reviewer").addEventListener("input",updateProgress);
form.addEventListener("submit",event=>{
 event.preventDefault();updateProgress();
 if(!form.reportValidity()||document.getElementById("download").disabled)return;
 const reviewer=document.getElementById("reviewer").value.trim();
 const output=rows.map(row=>{
  const result={blind_id:row.blind_id,reviewer_id:reviewer};
  for(const [field] of ratingNames)result[field]=Number(form.querySelector('input[name="'+row.blind_id+'-'+field+'"]:checked').value);
  result.approved=form.querySelector('select[name="'+row.blind_id+'-approved"]').value==="true";
  result.edits_required=Number(form.querySelector('input[name="'+row.blind_id+'-edits_required"]').value);
  return JSON.stringify(result);
 }).join("\n")+"\n";
 const blob=new Blob([output],{type:"application/x-ndjson;charset=utf-8"});
 const url=URL.createObjectURL(blob);const link=document.createElement("a");
 link.href=url;link.download="blind-ratings.jsonl";document.body.append(link);link.click();link.remove();
 URL.revokeObjectURL(url);
});
updateProgress();
</script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Reviewer-facing blind packet JSONL.")
    parser.add_argument("--output", type=Path, required=True, help="Self-contained HTML reviewer page.")
    parser.add_argument("--study-id", default="Torah blind review")
    args = parser.parse_args()
    try:
        rows = load_packet(args.input)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(render_html(rows, args.study_id), encoding="utf-8")
        print(json.dumps({
            "status": "blind_review_html_created",
            "pair_count": len({row["pair_code"] for row in rows}),
            "rating_count": len(rows),
            "output": str(args.output),
            "private_mapping_included": False,
        }, ensure_ascii=False, indent=2))
        return 0
    except Exception as exc:
        print(json.dumps({"status": "failed", "error": f"{type(exc).__name__}: {exc}"},
                         ensure_ascii=False, indent=2))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
