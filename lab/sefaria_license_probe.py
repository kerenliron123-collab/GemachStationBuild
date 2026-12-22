import json, re, time, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import requests

BOOKS_URL="https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json"
S=requests.Session()
S.headers.update({"User-Agent":"GemachStation-TorahLab/1.1"})

ALLOWED={"public domain","public-domain","cc0","cc0-1.0","cc-by","cc-by-4.0","cc-by-3.0","cc-by-2.0"}
def allowed_license(value):
    v=str(value or "").strip().lower().replace("_","-")
    if "noncommercial" in v or "non-commercial" in v or "nc" in v or "sharealike" in v or "share-alike" in v or v.endswith("-sa"):
        return False
    return v in ALLOWED

def classify(x):
    c=x.get("categories") or []
    t=x.get("title") or ""
    if x.get("language")!="Hebrew": return None
    if c[:2]==["Tanakh","Torah"] and len(c)==2: return "Tanakh"
    if c[:2]==["Tanakh","Prophets"] and len(c)==2: return "Tanakh"
    if c[:2]==["Tanakh","Writings"] and len(c)==2: return "Tanakh"
    if c[:2]==["Talmud","Bavli"] and len(c)==3 and c[2].startswith("Seder "): return "Bavli"
    if c[:2]==["Talmud","Yerushalmi"] and len(c)==3 and c[2].startswith("Seder "): return "Yerushalmi"
    if c[:2]==["Halakhah","Shulchan Arukh"] and len(c)==2 and t.startswith("Shulchan Arukh, "): return "ShulchanArukh"
    if c[:2]==["Halakhah","Mishneh Torah"] and len(c)==3 and c[2].startswith("Sefer ") and t.startswith("Mishneh Torah, "): return "MishnehTorah"
    return None

# Probe representative authentic Hebrew versions, not the merged aggregate.
TARGETS={
 ("Tanakh","Genesis"): ["Tanach with Text Only","Tanach with Nikkud"],
 ("Bavli","Berakhot"): ["Wikisource Talmud Bavli","William Davidson Edition - Aramaic","httpskorenpub.co.ilcollectionsthe-noe-edition-koren-talmud-bavli-1"],
 ("Yerushalmi","Jerusalem Talmud Berakhot"): ["Mechon-Mamre","Venice Edition","William Davidson Edition - Hebrew"],
 ("ShulchanArukh","Shulchan Arukh, Orach Chayim"): ["Torat Emet 363","Maginei Eretz Shulchan Aruch Orach Chaim, Lemberg, 1893","Venice, 1565","Torat Emet Freeware Shulchan Aruch"],
 ("MishnehTorah","Mishneh Torah, Torah Study"): ["Torat Emet 363","Wikisource Mishneh Torah","Mechon Mamre","Wikisource Mishneh Torah - Hebrew"]
}

def gather(obj,out):
    if isinstance(obj,str):
        if obj.strip(): out.append(obj.strip())
    elif isinstance(obj,list):
        for v in obj: gather(v,out)
    elif isinstance(obj,dict):
        for key in ("text","he","contents"):
            if key in obj: gather(obj[key],out)

started=time.time()
r=S.get(BOOKS_URL,timeout=(20,120)); r.raise_for_status()
index=r.json()
rows=[]
for x in index.get("books",[]):
    k=classify(x)
    if k:
        rows.append({"kind":k,"title":x["title"],"versionTitle":x.get("versionTitle"),
                     "categories":x.get("categories"),"json_url":x.get("json_url")})
counts={}
for x in rows: counts[x["kind"]]=counts.get(x["kind"],0)+1

probes=[]
for (kind,title),version_titles in TARGETS.items():
    for wanted in version_titles:
        options=[x for x in rows if x["kind"]==kind and x["title"]==title and x["versionTitle"]==wanted]
        if not options:
            probes.append({"kind":kind,"title":title,"versionTitle":wanted,"found_in_index":False})
            continue
        item=options[0]
        entry={"kind":kind,"title":title,"versionTitle":wanted,"categories":item["categories"],"url":item["json_url"],"found_in_index":True}
        try:
            rr=S.get(item["json_url"],timeout=(20,120))
            entry["http_status"]=rr.status_code
            rr.raise_for_status()
            data=rr.json()
            entry["license"]=data.get("license")
            entry["license_allowed"]=allowed_license(entry["license"])
            entry["payload_keys"]=list(data.keys())[:20]
            text=[]
            gather(data.get("text",data.get("he")),text)
            entry["text_segments"]=len(text)
            entry["text_characters"]=sum(len(v) for v in text)
            entry["hebrew_script_characters"]=sum(1 for v in text for ch in v if "\u05d0"<=ch<="\u05ea")
            entry["text_available"]=entry["text_characters"]>0 and entry["hebrew_script_characters"]>0
        except Exception as exc:
            entry.update({"error_type":type(exc).__name__,"error":str(exc)[:800]})
        probes.append(entry)
        print(json.dumps(entry,ensure_ascii=False),flush=True)

summary={
 "test":"Per-version license probe for primary Hebrew Torah sources",
 "books_index_generated_at":index.get("generated_at"),
 "books_index_total_texts":index.get("total_texts"),
 "primary_version_records_in_index":len(rows),
 "record_counts":counts,
 "probes":probes,
 "accessible_text_versions":sum(1 for x in probes if x.get("text_available")),
 "license_approved_versions":sum(1 for x in probes if x.get("text_available") and x.get("license_allowed")),
 "has_license_approved_version_in_each_category":all(any(x.get("kind")==k and x.get("text_available") and x.get("license_allowed") for x in probes) for k in TARGETS),
 "elapsed_seconds":round(time.time()-started,2),
 "note":"Text-only corpus preparation; no audio data and no model weight updates."
}
with open("sefaria-license-probe.json","w",encoding="utf-8") as f: json.dump(summary,f,ensure_ascii=False,indent=2)
print("\n=== SUMMARY ===")
print(json.dumps({k:v for k,v in summary.items() if k!="probes"},ensure_ascii=False,indent=2))
