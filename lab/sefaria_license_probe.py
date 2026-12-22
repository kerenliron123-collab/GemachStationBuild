import json, re, time
from urllib.parse import quote
import requests

BOOKS_URL = "https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json"
S = requests.Session()
S.headers.update({"User-Agent":"GemachStation-TorahLab/1.0"})
ALLOWED = {"public domain","public-domain","cc0","cc0-1.0","cc-by","cc-by-4.0","cc-by-3.0","cc-by-2.0"}
DISALLOWED_MARKERS = ("nc", "noncommercial", "non-commercial", "sa", "sharealike", "share-alike")

def allowed_license(value):
    v = str(value or "").strip().lower().replace("_","-")
    if any(m in v for m in DISALLOWED_MARKERS):
        return False
    return v in ALLOWED

def gather_text(obj, out):
    if isinstance(obj,str):
        if obj.strip(): out.append(obj.strip())
    elif isinstance(obj,list):
        for x in obj: gather_text(x,out)
    elif isinstance(obj,dict):
        # Only text payload keys, not metadata keys.
        for k in ("text","he","contents"):
            if k in obj: gather_text(obj[k],out)

def flatten_doc(doc):
    chunks=[]
    gather_text(doc.get("text"),chunks)
    if not chunks:
        gather_text(doc.get("he"),chunks)
    return chunks

def class_record(x):
    c=x.get("categories") or []
    title=x.get("title") or ""
    if x.get("language")!="Hebrew" or x.get("versionTitle")!="merged": return None
    if c[:2]==["Tanakh","Torah"] and len(c)==2: return "Tanakh"
    if c[:2]==["Tanakh","Prophets"] and len(c)==2: return "Tanakh"
    if c[:2]==["Tanakh","Writings"] and len(c)==2: return "Tanakh"
    if c[:2]==["Talmud","Bavli"] and len(c)==3 and c[2].startswith("Seder "): return "Bavli"
    if c[:2]==["Talmud","Yerushalmi"] and len(c)==3 and c[2].startswith("Seder "): return "Yerushalmi"
    if c[:2]==["Halakhah","Shulchan Arukh"] and len(c)==2 and title.startswith("Shulchan Arukh, "): return "ShulchanArukh"
    if c[:2]==["Halakhah","Mishneh Torah"] and len(c)==3 and title.startswith("Mishneh Torah, "): return "MishnehTorah"
    return None

start=time.time()
response=S.get(BOOKS_URL,timeout=(20,120))
response.raise_for_status()
books=response.json()
records=[]
for item in books.get("books",[]):
    kind=class_record(item)
    if kind:
        records.append({"kind":kind,"title":item.get("title"),"categories":item.get("categories"),
                        "versionTitle":item.get("versionTitle"),"json_url":item.get("json_url")})
# Five canonical probes, no user data, no HF token.
probe_titles = {
    ("Tanakh","Genesis"),
    ("Bavli","Berakhot"),
    ("Yerushalmi","Jerusalem Talmud Berakhot"),
    ("ShulchanArukh","Shulchan Arukh, Orach Chayim"),
    ("MishnehTorah","Mishneh Torah, Torah Study"),
}
selected=[x for x in records if (x["kind"],x["title"]) in probe_titles]
probes=[]
for item in selected:
    row={"kind":item["kind"],"title":item["title"],"categories":item["categories"],"url":item["json_url"]}
    try:
        rr=S.get(item["json_url"],timeout=(20,120))
        row["http_status"]=rr.status_code
        rr.raise_for_status()
        doc=rr.json()
        row["payload_keys"]=list(doc.keys())[:30]
        row["license"]=doc.get("license")
        row["license_allowed"]=allowed_license(row["license"])
        row["versionTitle_in_payload"]=doc.get("versionTitle")
        chunks=flatten_doc(doc)
        row["text_segments"]=len(chunks)
        row["text_characters"]=sum(len(s) for s in chunks)
        row["hebrew_characters"]=sum(1 for s in chunks for ch in s if "\u0590"<=ch<="\u05ff")
        row["text_available"]=row["text_characters"]>0
    except Exception as e:
        row.update({"error_type":type(e).__name__,"error":str(e)[:1000]})
    probes.append(row)
    print(json.dumps(row,ensure_ascii=False),flush=True)

summary={
    "test":"Sefaria primary Torah text per-version license and payload probe",
    "books_index_generated_at":books.get("generated_at"),
    "books_index_total_texts":books.get("total_texts"),
    "selected_primary_records_in_index":len(records),
    "record_counts":{k:sum(1 for x in records if x["kind"]==k) for k in sorted(set(x["kind"] for x in records))},
    "probes":probes,
    "all_five_sources_accessible":len(probes)==5 and all(x.get("text_available") for x in probes),
    "all_five_sources_license_approved":len(probes)==5 and all(x.get("license_allowed") for x in probes),
    "elapsed_seconds":round(time.time()-start,2),
    "note":"This tests text data only; it does not create speech labels or train model weights."
}
with open("sefaria-license-probe.json","w",encoding="utf-8") as f:
    json.dump(summary,f,ensure_ascii=False,indent=2)
print("\n=== SUMMARY ===")
print(json.dumps({k:v for k,v in summary.items() if k!="probes"},ensure_ascii=False,indent=2))
