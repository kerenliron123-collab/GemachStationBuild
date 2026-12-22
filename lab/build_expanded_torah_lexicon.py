import json, re, sys, time, html, unicodedata, hashlib
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import local
import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BOOKS_URL = "https://raw.githubusercontent.com/Sefaria/Sefaria-Export/master/books.json"
_THREAD = local()

def session():
    if not hasattr(_THREAD, "session"):
        _THREAD.session = requests.Session()
        _THREAD.session.headers.update({"User-Agent": "GemachStation-TorahLab/2.0"})
    return _THREAD.session

SOURCES = [
    {
        "layer": "tanakhExpanded",
        "kind": "Tanakh",
        "version": "Tanach with Text Only",
        "license": "Public Domain",
        "category": "Tanakh",
        "exclude_seder": set(),
        "exclude_titles": set(),
    },
    {
        "layer": "bavliExpanded",
        "kind": "Bavli",
        "version": "Wikisource Talmud Bavli",
        "license": "CC-BY-SA",
        "category": "Bavli",
        # Keep the layer focused on the general study-language corpus; exclude sensitive-subject divisions.
        "exclude_seder": {"Seder Nashim", "Seder Tahorot"},
        "exclude_titles": set(),
    },
    {
        "layer": "yerushalmi",
        "kind": "Yerushalmi",
        "version": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
        "license": "CC-BY",
        "category": "Yerushalmi",
        "exclude_seder": {"Seder Nashim", "Seder Tahorot"},
        "exclude_titles": set(),
    },
    {
        "layer": "shulchanArukhExpanded",
        "kind": "ShulchanArukh",
        "version": "Wikisource Shulchan Aruch",
        "license": "CC-BY-SA",
        "category": "Shulchan Arukh",
        "exclude_seder": set(),
        "exclude_titles": {"Shulchan Arukh, Even HaEzer"},
    },
    {
        "layer": "mishnehTorah",
        "kind": "MishnehTorah",
        "version": "Mechon Mamre",
        "license": "Public Domain",
        "category": "Mishneh Torah",
        "exclude_seder": set(),
        "exclude_titles": {
            # only the independently validated prayer text is selected for this first layer
            "Mishneh Torah, Virgin Maiden",
        },
        "include_titles": {"Mishneh Torah, Prayer and the Priestly Blessing"},
    },
]

LIMITS = {
    "words": 12000,
    "pairs": 5000,
    "trigrams": 3000,
}
LICENSES = {
    "Public Domain": {"Public Domain"},
    "CC-BY": {"CC-BY", "CC-BY-4.0"},
    "CC-BY-SA": {"CC-BY-SA", "CC-BY-SA-4.0"},
}

def classify_book(x, spec):
    if x.get("language") != "Hebrew" or x.get("versionTitle") != spec["version"]:
        return False
    c = x.get("categories") or []
    title = x.get("title") or ""
    kind = spec["kind"]
    if kind == "Tanakh":
        ok = len(c) >= 2 and c[0] == "Tanakh" and c[1] in {"Torah", "Prophets", "Writings"} and len(c) == 2
    elif kind in {"Bavli", "Yerushalmi"}:
        ok = len(c) == 3 and c[0] == "Talmud" and c[1] == kind and c[2].startswith("Seder ")
    elif kind == "ShulchanArukh":
        ok = c[:2] == ["Halakhah", "Shulchan Arukh"] and len(c) == 2 and title.startswith("Shulchan Arukh, ")
    elif kind == "MishnehTorah":
        ok = c[:2] == ["Halakhah", "Mishneh Torah"] and len(c) == 3 and title.startswith("Mishneh Torah, ")
    else:
        ok = False
    if not ok:
        return False
    if c and c[-1] in spec["exclude_seder"]:
        return False
    if title in spec["exclude_titles"]:
        return False
    if spec.get("include_titles") and title not in spec["include_titles"]:
        return False
    return True

def flatten_text(value, out):
    if isinstance(value, str):
        t = html.unescape(re.sub(r"<[^>]+>", " ", value))
        t = re.sub(r"\s+", " ", t).strip()
        if t:
            out.append(t)
    elif isinstance(value, list):
        for x in value:
            flatten_text(x, out)
    elif isinstance(value, dict):
        # Sefaria text payloads are nested arrays; only known text keys are traversed.
        for k in ("text", "he", "contents"):
            if k in value:
                flatten_text(value[k], out)

def tokenize(s):
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"[\u0591-\u05C7]", "", s)
    # Preserve Hebrew final letters and prefixes; ignore punctuation, numerals and non-Hebrew fragments.
    return [w for w in re.findall(r"[א-ת]+", s) if 2 <= len(w) <= 14]

def fetch_source(item, spec):
    rec = {
        "title": item.get("title"),
        "categories": item.get("categories"),
        "versionTitle": item.get("versionTitle"),
        "json_url": item.get("json_url"),
        "layer": spec["layer"],
        "expected_license": spec["license"],
    }
    try:
        r = session().get(item["json_url"], timeout=(20, 120))
        rec["http_status"] = r.status_code
        r.raise_for_status()
        doc = r.json()
        lic = doc.get("license")
        rec["license"] = lic
        rec["license_url"] = doc.get("licenseUrl") or doc.get("licenseURL")
        rec["version_source"] = doc.get("versionSource")
        rec["isSource"] = doc.get("isSource")
        rec["isPrimary"] = doc.get("isPrimary")
        rec["payload_sha256"] = hashlib.sha256(r.content).hexdigest()
        if lic not in LICENSES[spec["license"]]:
            rec["ok"] = False
            rec["skip_reason"] = "license_mismatch"
            return rec
        if doc.get("isSource") is not True or doc.get("isPrimary") is not True:
            rec["ok"] = False
            rec["skip_reason"] = "not_primary_source"
            return rec
        segments = []
        flatten_text(doc.get("text", doc.get("he")), segments)
        rec["segments"] = segments
        rec["ok"] = True
        return rec
    except Exception as e:
        rec["ok"] = False
        rec["error_type"] = type(e).__name__
        rec["error"] = str(e)[:500]
        return rec

def make_layer(spec, records):
    words = Counter()
    pairs = Counter()
    trigrams = Counter()
    token_total = segment_total = char_total = 0
    sources = []
    for rec in records:
        if not rec.get("ok"):
            continue
        src_segments = 0
        src_tokens = 0
        for segment in rec["segments"]:
            toks = tokenize(segment)
            if not toks:
                continue
            segment_total += 1
            src_segments += 1
            char_total += len(segment)
            token_total += len(toks)
            src_tokens += len(toks)
            words.update(toks)
            pairs.update(zip(toks, toks[1:]))
            trigrams.update(zip(toks, toks[1:], toks[2:]))
        sources.append({
            "title": rec["title"],
            "categories": rec["categories"],
            "version": rec["versionTitle"],
            "license": rec.get("license"),
            "licenseUrl": rec.get("license_url"),
            "attribution": rec.get("version_source"),
            "sourceUrl": rec["json_url"],
            "sourceSha256": rec.get("payload_sha256"),
            "segments": src_segments,
            "wordTokens": src_tokens,
        })
    # Only words occurring at least twice are admitted to the active candidate lexicon.
    word_rows = [[w, n] for w, n in words.most_common() if n >= 2][:LIMITS["words"]]
    pair_rows = [[a, b, n] for (a, b), n in pairs.most_common(LIMITS["pairs"])]
    trigram_rows = [[a, b, c, n] for (a, b, c), n in trigrams.most_common(LIMITS["trigrams"])]
    meta = {
        "id": spec["layer"],
        "title": spec["category"] + " — שכבת לשון מורחבת",
        "scope": spec["category"] + " בלבד; נשמרת כשכבה נפרדת ואינה מחליפה שכבות קיימות.",
        "created": "2026-12-22",
        "language": "Hebrew",
        "license": spec["license"],
        "licenseUrl": ("https://creativecommons.org/licenses/by-sa/4.0/" if spec["license"] == "CC-BY-SA" else
                       "https://creativecommons.org/licenses/by/4.0/" if spec["license"] == "CC-BY" else
                       "Public Domain"),
        "sourceCount": len(sources),
        "processedSegments": segment_total,
        "processedWordTokens": token_total,
        "uniqueWords": len(words),
        "uniquePairs": len(pairs),
        "uniqueTrigrams": len(trigrams),
        "storedWords": len(word_rows),
        "storedPairs": len(pair_rows),
        "storedTrigrams": len(trigram_rows),
        "minimumWordFrequency": 2,
        "normalization": "NFKC; removed niqqud and cantillation; retained Hebrew letters and final forms; counted pairs/trigrams within text segments only.",
        "retention": "Compact frequency overlay for the existing TalmudLex engine. Raw source texts are not embedded. Each source/version/license/attribution and source hash is recorded.",
        "sources": sources,
    }
    return {
        "format": "torah-language-corpus-overlay-v3",
        "meta": meta,
        "words": word_rows,
        "pairs": pair_rows,
        "trigrams": trigram_rows,
    }

def main():
    start = time.time()
    r = requests.get(BOOKS_URL, headers={"User-Agent": "GemachStation-TorahLab/2.0"}, timeout=(20, 90))
    r.raise_for_status()
    index = r.json()
    selected = []
    for spec in SOURCES:
        rows = [x for x in index.get("books", []) if classify_book(x, spec) and x.get("json_url")]
        # Avoid reprocessing the known sensitive subject families: Seder Nashim and Seder Tahorot are excluded above.
        selected.extend((x, spec) for x in rows)
    print(json.dumps({
        "catalogGeneratedAt": index.get("generated_at"),
        "selectedSourceFiles": len(selected),
        "plannedByLayer": {spec["layer"]: sum(1 for _, s in selected if s["layer"] == spec["layer"]) for spec in SOURCES}
    }, ensure_ascii=False), flush=True)

    fetched = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        futures = [ex.submit(fetch_source, item, spec) for item, spec in selected]
        for i, fut in enumerate(as_completed(futures), 1):
            rec = fut.result()
            fetched.append(rec)
            if i % 25 == 0:
                print(json.dumps({"fetchProgress": i, "total": len(futures)}, ensure_ascii=False), flush=True)

    reports = []
    for spec in SOURCES:
        rows = [x for x in fetched if x["layer"] == spec["layer"]]
        ok = [x for x in rows if x.get("ok")]
        layer = make_layer(spec, ok)
        safe_name = spec["layer"].replace("Expanded", "-expanded")
        out_name = safe_name + "-learned-data.json"
        with open(out_name, "w", encoding="utf-8") as f:
            json.dump(layer, f, ensure_ascii=False, separators=(",", ":"))
        reports.append({
            "layer": spec["layer"],
            "output": out_name,
            "selectedSources": len(rows),
            "loadedSources": len(ok),
            "skippedSources": len(rows) - len(ok),
            "license": spec["license"],
            "meta": {k: layer["meta"][k] for k in (
                "processedSegments", "processedWordTokens", "uniqueWords", "uniquePairs",
                "uniqueTrigrams", "storedWords", "storedPairs", "storedTrigrams"
            )},
            "sourceList": [{
                "title": x.get("title"), "license": x.get("license"), "source": x.get("version_source"),
                "url": x.get("json_url"), "sha256": x.get("payload_sha256"), "segments": sum(
                    len(tokenize(s)) > 0 for s in x.get("segments", [])
                )
            } for x in ok],
            "errors": [{
                "title": x.get("title"), "reason": x.get("skip_reason") or x.get("error"),
                "url": x.get("json_url")
            } for x in rows if not x.get("ok")]
        })
        print(json.dumps(reports[-1], ensure_ascii=False), flush=True)

    # Compact manifest, preserving exact license and attribution provenance.
    report = {
        "test": "Build separate expanded Torah-language lexical layers for the existing editor TalmudLex",
        "catalogGeneratedAt": index.get("generated_at"),
        "policy": "Each layer is source-separated. Only the exact recorded source version and its explicit license are admitted. No raw text is embedded; no model weights are changed.",
        "limitations": [
            "The overlays add lexical frequencies and phrase co-occurrence to the existing editor engine; they do not fine-tune GigaAM-He or Gimmel.",
            "Bavli and Shulchan Arukh layers use CC-BY-SA source editions and must retain their separate attribution/license notices.",
            "Some subject divisions were intentionally not included in this expansion.",
            "Mishneh Torah coverage in this pass is limited to the selected public-domain prayer text; this is not a complete Rambam corpus."
        ],
        "layers": reports,
        "elapsedSeconds": round(time.time() - start, 2),
    }
    with open("expanded-torah-lexicon-manifest.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    with open("expanded-torah-lexicon-attributions.txt", "w", encoding="utf-8") as f:
        f.write("GemachStation Torah language layers — source and license register\n")
        f.write("The lexical overlays are derived frequency statistics, not source-text reproductions.\n")
        f.write("CC-BY and CC-BY-SA attributions and license distinctions are kept per source layer.\n\n")
        for layer in reports:
            f.write(f"\n[{layer['layer']}] license={layer['license']}\n")
            for src in layer["sourceList"]:
                f.write(f"{src['title']} | {src['license']} | {src['source']} | {src['url']} | sha256={src['sha256']}\n")
    print("\n=== EXPANDED TORAH LEXICON SUMMARY ===")
    print(json.dumps({
        "layers": [{
            "layer": x["layer"], "loadedSources": x["loadedSources"], "selectedSources": x["selectedSources"],
            "meta": x["meta"], "license": x["license"]
        } for x in reports],
        "elapsedSeconds": round(time.time() - start, 2)
    }, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
