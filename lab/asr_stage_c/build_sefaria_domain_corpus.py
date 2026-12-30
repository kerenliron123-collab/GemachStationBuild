#!/usr/bin/env python3
"""Build a license-filtered Hebrew primary-text corpus for Torah ASR LM experiments."""
from __future__ import annotations
import argparse, concurrent.futures, hashlib, html, json, re, unicodedata, urllib.request
from collections import Counter, defaultdict
from html.parser import HTMLParser
from pathlib import Path

INDEX_URL = "https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json"
EXPORT_DOC = "https://github.com/Sefaria/Sefaria-Export"
COPYRIGHT_DOC = "https://developers.sefaria.org/docs/usage-of-our-name-and-logo"

class HtmlText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.parts=[]
    def handle_data(self, data): self.parts.append(data)

def html_text(value):
    parser=HtmlText()
    try:
        parser.feed(str(value)); parser.close()
        return html.unescape(" ".join(parser.parts))
    except Exception:
        return html.unescape(re.sub(r"<[^>]*>", " ", str(value)))

def normalize(value):
    value=unicodedata.normalize("NFKC",html_text(value)).lower()
    chars=[]
    for ch in value:
        if unicodedata.category(ch).startswith("M"): continue
        if ch.isalnum() or "\u05d0"<=ch<="\u05ea" or ch.isspace(): chars.append(ch)
        else: chars.append(" ")
    return " ".join("".join(chars).split())

def has_hebrew(value):
    return any("\u05d0"<=ch<="\u05ea" for ch in value)

def classify(entry):
    if str(entry.get("language","")).lower()!="hebrew": return None
    cats=entry.get("categories") or []
    title=str(entry.get("title","")).strip()
    if cats in (["Tanakh","Torah"],["Tanakh","Prophets"],["Tanakh","Writings"]): return "Tanakh"
    if len(cats)==3 and cats[0]=="Talmud" and cats[1] in ("Bavli","Yerushalmi") and str(cats[2]).startswith("Seder "):
        return "Gemara Bavli" if cats[1]=="Bavli" else "Gemara Yerushalmi"
    if cats==["Halakhah","Shulchan Arukh"] and re.match(r"^Shulchan Arukh,\s",title): return "Shulchan Aruch"
    if len(cats)==3 and cats[:2]==["Halakhah","Mishneh Torah"] and (cats[2]=="Introduction" or str(cats[2]).startswith("Sefer ")) and title.startswith("Mishneh Torah, "): return "Rambam"
    return None

def allowed_license(raw, allow_sa=False):
    token=re.sub(r"[^A-Z0-9]","",str(raw or "").upper())
    if token in ("PD","PUBLICDOMAIN","PUBLICDOMAINMARK"): return "Public Domain"
    if token.startswith("CC0"): return "CC0"
    if token.startswith("CCBYSA"): return "CC-BY-SA" if allow_sa else None
    if token.startswith("CCBY") and not token.startswith("CCBYNC"): return "CC-BY"
    return None

def priority(entry, domain):
    title=str(entry.get("versionTitle","")); s=title.casefold()
    preferred={
      "Tanakh":"miqra according to the masorah",
      "Gemara Bavli":"wikisource talmud bavli",
      "Gemara Yerushalmi":"wikisource",
      "Shulchan Aruch":"lemberg",
      "Rambam":"torat emet",
    }[domain]
    return (0 if preferred in s else 10 if s=="merged" else 20, s, str(entry.get("json_url","")))

def fetch_json(url, timeout):
    req=urllib.request.Request(url,headers={"User-Agent":"GemachStation Torah ASR corpus builder/1.0"})
    with urllib.request.urlopen(req,timeout=timeout) as response:
        data=json.loads(response.read().decode("utf-8-sig"))
    if not isinstance(data,dict): raise ValueError("Expected JSON object")
    return data

def walk_strings_with_path(node,path=()):
    """Yield strings with their nested JSON path; this is structural, not a citation."""
    if isinstance(node,str):
        yield node,list(path)
    elif isinstance(node,list):
        for index,item in enumerate(node):
            yield from walk_strings_with_path(item,path+(index,))
    elif isinstance(node,dict):
        for key,item in node.items():
            yield from walk_strings_with_path(item,path+(str(key),))

def extract_segment_records(data):
    output=[]; seen=set()
    for raw,path in walk_strings_with_path(data.get("text")):
        value=html_text(raw).replace("\u00a0"," ").strip()
        if not value or not has_hebrew(value): continue
        key=normalize(value)
        if len(re.findall(r"[\u05d0-\u05ea]",key))<3 or key in seen: continue
        seen.add(key)
        output.append({"text":value,"segment_path":path})
    return output

def extract_segments(data):
    """Backward-compatible text-only view of extract_segment_records()."""
    return [row["text"] for row in extract_segment_records(data)]

def collect_jagged_array_nodes(node,path=()):
    """Summarize reference-addressable leaf nodes in a Sefaria Index schema."""
    output=[]
    if not isinstance(node,dict):
        return output
    node_type=node.get("nodeType")
    if node_type=="JaggedArrayNode" or all(
        key in node for key in ("depth","sectionNames","addressTypes")
    ):
        titles=node.get("titles") or []
        primary_title=next(
            (item.get("text") for item in titles
             if item.get("lang")=="en" and item.get("primary") is True),
            None,
        )
        output.append({
            "node_key":node.get("key"),
            "primary_title":primary_title,
            "schema_path":list(path),
            "depth":node.get("depth"),
            "section_names":node.get("sectionNames") or node.get("section_names") or [],
            "address_types":node.get("addressTypes") or node.get("address_types") or [],
            "lengths":node.get("lengths") or [],
        })
        return output
    children=node.get("nodes") or []
    if isinstance(children,list):
        for index,child in enumerate(children):
            if isinstance(child,dict):
                child_key=child.get("key") or str(index)
                output.extend(collect_jagged_array_nodes(child,path+(child_key,)))
    return output


def summarize_source_schema(schema_doc,schema_url):
    root=schema_doc.get("schema") if isinstance(schema_doc,dict) else None
    if not isinstance(root,dict):
        root=schema_doc
    nodes=collect_jagged_array_nodes(root)
    status=(
        "single_jagged_array_node" if len(nodes)==1
        else "multiple_jagged_array_nodes" if len(nodes)>1
        else "no_jagged_array_node"
    )
    result={
        "schema_url":schema_url,
        "schema_status":status,
        "jagged_array_nodes":nodes,
    }
    if len(nodes)==1:
        result.update({
            "depth":nodes[0].get("depth"),
            "section_names":nodes[0].get("section_names"),
            "address_types":nodes[0].get("address_types"),
            "lengths":nodes[0].get("lengths"),
        })
    return result


def talmud_section_from_export_index(index):
    """Mirror Sefaria-Export section_to_daf(i+1) for a zero-based array index."""
    if isinstance(index,bool) or not isinstance(index,int) or index<0:
        raise ValueError("Talmud section index must be a non-negative integer.")
    section=index+2
    daf=section//2
    amud="b" if section>daf*2 else "a"
    return f"{daf}{amud}"


def canonical_reference_candidate(work,path,source_structure):
    """Convert a complete integer JSON path only when one JaggedArray schema is known.

    This mirrors Sefaria-Export's flatten() rule. The output is a candidate only;
    an independent Sefaria /api/ref validation is still required.
    """
    if source_structure.get("schema_status")!="single_jagged_array_node":
        return None
    nodes=source_structure.get("jagged_array_nodes") or []
    if len(nodes)!=1:
        return None
    node=nodes[0]
    depth=node.get("depth")
    names=node.get("section_names") or []
    address_types=node.get("address_types") or []
    if not isinstance(depth,int) or len(path)!=depth or len(names)!=depth or len(address_types)!=depth:
        return None
    if not all(isinstance(item,int) and not isinstance(item,bool) and item>=0 for item in path):
        return None
    sections=[]
    try:
        for index,address_type in zip(path,address_types):
            if address_type=="Talmud":
                sections.append(talmud_section_from_export_index(index))
            else:
                # Sefaria-Export flatten() uses section_to_daf() for Talmud;
                # all other address types are rendered as one-based integers.
                sections.append(str(index+1))
    except (TypeError,ValueError):
        return None
    return f"{work} {'.'.join(sections)}"


def build(output_dir, index_url=INDEX_URL, allow_sa=False, max_titles=0, workers=4, timeout=60):
    output_dir.mkdir(parents=True,exist_ok=True)
    index=fetch_json(index_url,timeout)
    entries=index.get("books")
    if not isinstance(entries,list): raise ValueError("books.json has no books list")
    groups=defaultdict(list); not_primary=0
    for entry in entries:
        domain=classify(entry)
        if domain is None: not_primary+=1; continue
        if entry.get("json_url"): groups[(domain,str(entry.get("title","")).strip())].append(entry)
    work=sorted(groups.items(),key=lambda x:(x[0][0],x[0][1].casefold()))
    if max_titles: work=work[:max_titles]

    schema_urls={}
    for special in index.get("special_files") or []:
        path=str(special.get("path") or "")
        url=str(special.get("url") or "")
        if path.startswith("schemas/") and path.lower().endswith(".json") and url:
            schema_title=Path(path).stem
            schema_urls[normalize(schema_title)]=url

    def one(item):
        (domain,title),versions=item; attempts=[]
        for v in sorted(versions,key=lambda x:priority(x,domain)):
            url=str(v["json_url"]); version=str(v.get("versionTitle",""))
            try: data=fetch_json(url,timeout)
            except Exception as exc:
                attempts.append({"version":version,"status":"download_error","detail":str(exc)[:240]}); continue
            raw_license=data.get("license")
            lic=allowed_license(raw_license,allow_sa)
            if lic is None:
                attempts.append({"version":version,"status":"license_rejected","license":str(raw_license or "missing/unknown")}); continue
            segment_records=extract_segment_records(data)
            segments=[row["text"] for row in segment_records]
            if not segments:
                attempts.append({"version":version,"status":"no_hebrew_text"}); continue
            schema_url=schema_urls.get(normalize(title))
            if schema_url:
                try:
                    schema_doc=fetch_json(schema_url,timeout)
                    source_structure=summarize_source_schema(schema_doc,schema_url)
                except Exception as exc:
                    source_structure={
                        "schema_url":schema_url,
                        "schema_status":"schema_fetch_error",
                        "schema_error":str(exc)[:240],
                        "jagged_array_nodes":[],
                    }
            else:
                source_structure={
                    "schema_status":"schema_file_not_listed",
                    "jagged_array_nodes":[],
                }
            return {"domain":domain,"title":title,"version_title":version,"url":url,"license":lic,
              "license_raw":raw_license,"source":data.get("versionSource") or data.get("source") or "",
              "source_structure":source_structure,
              "segments":segments,"segment_records":segment_records,
              "sha256":hashlib.sha256("\n".join(segments).encode()).hexdigest(),
              "attempts":attempts}
        return {"domain":domain,"title":title,"attempts":attempts}

    results=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,workers)) as pool:
        futures=[pool.submit(one,item) for item in work]
        for future in concurrent.futures.as_completed(futures): results.append(future.result())
    results.sort(key=lambda x:(x["domain"],x["title"].casefold()))

    lines=[]; seen_by_domain=defaultdict(set); selected=[]; rejection=Counter()
    for result in results:
        if not result.get("segments"):
            for attempt in result["attempts"]:
                rejection[attempt["status"]]+=1
            continue
        count=0
        for segment in result["segments"]:
            key=normalize(segment)
            if key in seen_by_domain[result["domain"]]: continue
            seen_by_domain[result["domain"]].add(key); lines.append(segment); count+=1
        selected.append({
          "domain":result["domain"],"title":result["title"],"version_title":result["version_title"],
          "json_url":result["url"],"license":result["license"],"license_raw":result["license_raw"],
          "version_source":result["source"],"segments":count,"text_sha256":result["sha256"],
          "source_structure":result.get("source_structure",{})
        })
    corpus=output_dir/"extra_text.txt"
    corpus.write_text("\n".join(lines)+("\n" if lines else ""),encoding="utf-8")

    # Keep one provenance-preserving record per source-version segment. The
    # ordinal is not a formal daf/verse/chapter/siman/se'if citation.
    jsonl_corpus=output_dir/"extra_text.jsonl"
    jsonl_record_count=0
    with jsonl_corpus.open("w",encoding="utf-8") as handle:
        for result in results:
            if not result.get("segments"):
                continue
            for segment_index,segment_record in enumerate(result["segment_records"]):
                segment=segment_record["text"]
                segment_path=segment_record["segment_path"]
                identity=json.dumps([
                    result["domain"],result["title"],result["version_title"],
                    result["url"],segment_index,segment_path,segment
                ],ensure_ascii=False,separators=(",",":"))
                record={
                    "segment_id":hashlib.sha256(identity.encode("utf-8")).hexdigest(),
                    "text_sha256":hashlib.sha256(segment.encode("utf-8")).hexdigest(),
                    "text":segment,
                    "domain":result["domain"],
                    "work":result["title"],
                    "version_title":result["version_title"],
                    "license":result["license"],
                    "license_raw":result["license_raw"],
                    "version_source":result["source"],
                    "source_url":result["url"],
                    "source_structure":result.get("source_structure",{}),
                    "segment_index":segment_index,
                    "segment_path":segment_path,
                    "locator_type":"source_json_nested_path",
                    "canonical_ref_candidate":canonical_reference_candidate(
                        result["title"],segment_path,result.get("source_structure",{})
                    ),
                    "canonical_ref_method":"Sefaria-Export flatten() and section_to_daf(); candidate only, not independently verified",
                    "canonical_ref_verified":False,
                    "formal_reference_available":False
                }
                handle.write(json.dumps(record,ensure_ascii=False)+"\n")
                jsonl_record_count+=1
    by_domain={}
    for domain in sorted({x["domain"] for x in selected}):
        rows=[x for x in selected if x["domain"]==domain]
        by_domain[domain]={"works":len(rows),"segments":sum(x["segments"] for x in rows)}
    by_license=dict(sorted(Counter(x["license"] for x in selected).items()))
    report={
      "status":"complete" if lines else "empty","source":"Sefaria-Export","source_index_url":index_url,
      "source_index_generated_at":index.get("generated_at"),"candidate_works":len(work),
      "selected_works":len(selected),"corpus_lines":len(lines),"corpus_characters":sum(map(len,lines)),
      "by_domain":by_domain,"by_license":by_license,
      "rejections":{"non_primary_or_non_hebrew":not_primary,**dict(rejection)},
      "allowed_licenses":["Public Domain","CC0","CC-BY"]+(["CC-BY-SA"] if allow_sa else []),
      "cc_by_sa_enabled":allow_sa,
      "extra_text_sha256":hashlib.sha256(corpus.read_bytes()).hexdigest(),
      "jsonl_corpus_lines":jsonl_record_count,
      "jsonl_corpus_sha256":hashlib.sha256(jsonl_corpus.read_bytes()).hexdigest(),
      "jsonl_locator_note":"segment_path preserves nested JSON array indexes. source_structure is retrieved from the Sefaria schema export. canonical_ref_candidate mirrors Sefaria-Export flatten()/section_to_daf() only for a single known JaggedArrayNode and remains unverified until checked with /api/ref.",
      "selected_sources":selected,
      "note":"Only Hebrew canonical primary-text paths were considered. Each downloaded version was individually license-checked. CC-BY-NC and unknown/missing licenses were rejected. extra_text.jsonl retains work, version, license, attribution, URL, nested JSON path and available source section/address metadata per segment; these are structural clues and are not asserted to be formal canonical references. Text files are generated outside Git and are not committed."
    }
    (output_dir/"import_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    credits=[
      "TORAH ASR — TEXT CORPUS ATTRIBUTION","",
      "Index: Sefaria-Export","Repository: "+EXPORT_DOC,
      "Copyright guidance: "+COPYRIGHT_DOC,
      "Index generated: "+str(index.get("generated_at")),
      "Selected Hebrew canonical primary-text versions:"
    ]
    for src in selected:
        credits.append(f"- {src['domain']}: {src['title']} | {src['version_title']} | {src['license']} | {src['json_url']}")
    credits.extend(["","CC-BY sources require attribution. CC-BY-SA sources, when enabled, carry attribution and share-alike requirements for redistributed adaptations.",
      "CC-BY-NC and missing/unknown-license versions were not used. Corpus is experimental language-model input only.",
      "extra_text.jsonl preserves segment-level work/version/license/source URL and nested JSON paths. These are structural locators, not formal canonical citations."])
    (output_dir/"ATTRIBUTION.txt").write_text("\n".join(credits)+"\n",encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output-dir",type=Path,required=True)
    p.add_argument("--index-url",default=INDEX_URL)
    p.add_argument("--allow-cc-by-sa",action="store_true",help="Include CC-BY-SA texts with attribution/share-alike notice.")
    p.add_argument("--max-titles",type=int,default=0,help="Smoke-test cap; 0 imports every selected canonical work.")
    p.add_argument("--workers",type=int,default=4)
    p.add_argument("--timeout",type=int,default=60)
    a=p.parse_args()
    result=build(a.output_dir,a.index_url,a.allow_cc_by_sa,a.max_titles,a.workers,a.timeout)
    print(json.dumps({k:result[k] for k in ("status","source_index_generated_at","selected_works","corpus_lines","corpus_characters","by_domain","by_license","rejections","extra_text_sha256")},ensure_ascii=False,indent=2))
    if result["status"]!="complete": raise SystemExit("No licensed Hebrew corpus was generated.")

if __name__=="__main__": main()
