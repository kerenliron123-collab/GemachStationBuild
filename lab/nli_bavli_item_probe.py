import json, re, sys, time
from html.parser import HTMLParser
import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
URL="https://www.nli.org.il/en/manuscripts/NNL_ALEPH990053513200205171/NLI"

class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.metas=[]
        self.links=[]
        self.text=[]
        self.capture=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="meta":
            self.metas.append(a)
        if tag in ("a","link") and a.get("href"):
            self.links.append({"tag":tag,"href":a.get("href"),"text":a.get("title") or a.get("aria-label")})
    def handle_data(self,data):
        if data.strip():
            self.text.append(data.strip())

start=time.time()
s=requests.Session()
s.headers.update({"User-Agent":"GemachStation-TorahLab/1.0"})
result={"item_id":"NNL_ALEPH990053513200205171","license_from_search_result":"Public Domain Free Use",
        "source":"National Library of Israel","requested_url":URL}
try:
    r=s.get(URL,timeout=(20,90))
    result["http_status"]=r.status_code
    result["final_url"]=r.url
    result["content_type"]=r.headers.get("Content-Type")
    result["content_length_header"]=r.headers.get("Content-Length")
    r.raise_for_status()
    html=r.text
    parser=Tags();parser.feed(html)
    result["page_title"]=next((x.get("content") for x in parser.metas if x.get("property")=="og:title"),None)
    result["description"]=next((x.get("content") for x in parser.metas if x.get("name")=="description"),None)
    result["meta_sample"]=[x for x in parser.metas if any(k in str(x).lower() for k in ("title","description","identifier","dc.","extent","rights","license","iiif","manifest"))][:80]
    result["links_sample"]=[x for x in parser.links if any(w in x["href"].lower() for w in ("download","manifest","iiif","pdf","image","record","item"))][:100]
    # Extract a few nearby page fragments for inventory and extent metadata, without downloading the item.
    for needle in ("Public Domain Free Use","Extent","extent","Download","IIIF","manifest","pdf"):
        i=html.lower().find(needle.lower())
        if i>=0: result.setdefault("html_fragments",[]).append({"needle":needle,"fragment":re.sub(r"\\s+"," ",html[max(0,i-350):i+850])[:1200]})
    result["has_item_download_terms"]="Public Domain Free Use" in html or "Public Domain" in html
except Exception as e:
    result["error_type"]=type(e).__name__
    result["error"]=str(e)[:1200]
result["elapsed_seconds"]=round(time.time()-start,2)
with open("nli-bavli-item-probe.json","w",encoding="utf-8") as f:
    json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps(result,ensure_ascii=False,indent=2))
