import json, sys, time, concurrent.futures, threading
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import requests

BOOKS_URL="https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json"
ALLOWED={"public domain","public-domain","cc0","cc0-1.0","cc-by","cc-by-4.0","cc-by-3.0","cc-by-2.0"}
_thread=threading.local()

def session():
    if not hasattr(_thread,"s"):
        _thread.s=requests.Session()
        _thread.s.headers.update({"User-Agent":"GemachStation-TorahLab/1.2"})
    return _thread.s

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

def classify_license(v):
    s=str(v or "").strip().lower().replace("_","-")
    if not s or s in {"unknown","none","null"}: return "unknown"
    if s in ALLOWED: return "permissive"
    if "noncommercial" in s or "non-commercial" in s or "cc-by-nc" in s: return "noncommercial"
    if "sharealike" in s or "share-alike" in s or "cc-by-sa" in s or s.endswith("-sa"): return "sharealike"
    return "other_or_review"

def fetch_one(item):
    start=time.time()
    row={k:item.get(k) for k in ("kind","title","versionTitle","categories","json_url")}
    try:
        r=session().get(item["json_url"],timeout=(20,120))
        row["http_status"]=r.status_code
        r.raise_for_status()
        doc=r.json()
        lic=doc.get("license")
        row["license"]=lic
        row["license_class"]=classify_license(lic)
        row["isSource"]=doc.get("isSource")
        row["isPrimary"]=doc.get("isPrimary")
        row["actualLanguage"]=doc.get("actualLanguage")
        row["versionSource"]=doc.get("versionSource")
        # count text only for candidate licenses
        if row["license_class"]=="permissive":
            chunks=[]
            def visit(o):
                if isinstance(o,str):
                    if o.strip(): chunks.append(o.strip())
                elif isinstance(o,list):
                    for z in o: visit(z)
                elif isinstance(o,dict):
                    for key in ("text","he","contents"):
                        if key in o: visit(o[key])
            visit(doc.get("text",doc.get("he")))
            row["text_segments"]=len(chunks)
            row["text_characters"]=sum(len(z) for z in chunks)
            row["hebrew_script_characters"]=sum(sum(1 for ch in z if "\u05d0"<=ch<="\u05ea") for z in chunks)
            row["text_available"]=row["text_characters"]>0 and row["hebrew_script_characters"]>0
        row["elapsed_seconds"]=round(time.time()-start,2)
    except Exception as e:
        row.update({"license_class":"fetch_error","error_type":type(e).__name__,"error":str(e)[:400]})
    return row

start=time.time()
r=requests.get(BOOKS_URL,headers={"User-Agent":"GemachStation-TorahLab/1.2"},timeout=(20,120))
r.raise_for_status()
index=r.json()
items=[]
for x in index.get("books",[]):
    k=classify(x)
    vt=x.get("versionTitle")
    if k and vt and vt!="merged" and x.get("json_url"):
        items.append({"kind":k,"title":x.get("title"),"versionTitle":vt,
                      "categories":x.get("categories"),"json_url":x.get("json_url")})

results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
    futures=[ex.submit(fetch_one,x) for x in items]
    for i,f in enumerate(concurrent.futures.as_completed(futures),1):
        row=f.result()
        results.append(row)
        if i%50==0:
            print(json.dumps({"progress":i,"total":len(items)},ensure_ascii=False),flush=True)

counts={}
for k in sorted(set(x["kind"] for x in items)):
    subset=[x for x in results if x["kind"]==k]
    counts[k]={
        "versions_scanned":len(subset),
        "permissive":sum(1 for x in subset if x.get("license_class")=="permissive"),
        "sharealike":sum(1 for x in subset if x.get("license_class")=="sharealike"),
        "noncommercial":sum(1 for x in subset if x.get("license_class")=="noncommercial"),
        "unknown":sum(1 for x in subset if x.get("license_class")=="unknown"),
        "fetch_errors":sum(1 for x in subset if x.get("license_class")=="fetch_error")
    }
approved=[x for x in results if x.get("license_class")=="permissive" and x.get("text_available")]
bycat={}
for k in counts:
    a=[x for x in approved if x["kind"]==k]
    bycat[k]={
        "permissive_text_versions":len(a),
        "total_characters":sum(x.get("text_characters",0) for x in a),
        "hebrew_characters":sum(x.get("hebrew_script_characters",0) for x in a),
        "sample":[{"title":x["title"],"versionTitle":x["versionTitle"],"license":x.get("license"),
                   "text_characters":x.get("text_characters"),"url":x["json_url"]} for x in a[:30]]
    }
approved_entries=[{
    "kind":x["kind"],"title":x["title"],"versionTitle":x["versionTitle"],
    "categories":x.get("categories"),"license":x.get("license"),
    "versionSource":x.get("versionSource"),"isSource":x.get("isSource"),
    "isPrimary":x.get("isPrimary"),"text_characters":x.get("text_characters"),
    "hebrew_script_characters":x.get("hebrew_script_characters"),"json_url":x["json_url"]
} for x in approved]
summary={
 "test":"Complete per-version license audit of primary Hebrew Tanakh, Bavli, Yerushalmi, Shulchan Arukh and Mishneh Torah text versions",
 "books_index_generated_at":index.get("generated_at"),
 "books_index_total_texts":index.get("total_texts"),
 "records_scanned":len(results),
 "counts":counts,
 "permissive_text_by_category":bycat,
 "approved_text_versions":approved_entries,
 "all_required_categories_have_permissive_text":all(bycat[k]["permissive_text_versions"]>0 for k in bycat),
 "elapsed_seconds":round(time.time()-start,2),
 "policy":"Only explicitly Public Domain, CC0 or CC-BY text versions counted as permissive. CC-BY-SA, NC, unknown and ambiguous licenses excluded.",
 "warning":"This is a text-corpus license audit only, not paired audio data and not model training."
}
out=summary
with open("sefaria-full-license-audit.json","w",encoding="utf-8") as f: json.dump(out,f,ensure_ascii=False,indent=2)
print("\n=== FULL LICENSE AUDIT SUMMARY ===")
print(json.dumps({k:v for k,v in out.items() if k!="permissive_text_by_category"},ensure_ascii=False,indent=2))
