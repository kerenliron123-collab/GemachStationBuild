#!/usr/bin/env python3
"""Read-only locator; extracted OCR/text is for candidate location only, not transcription.
Runs on the rights-review branch only; never creates training data or touches blind-test files."""
import difflib, hashlib, json, re, subprocess, sys, urllib.parse, urllib.request
import unicodedata
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

IDENTIFIER = "talmudbavliimkol161unse"
TARGET_TEXT = 'בלוקח מן התגר אבל בלוקח מבעל הבית חייב להחזיר וכן תני תנא קמיה דרב נחמן ל"ש אלא בלוקח מן התגר אבל בלוקח מבעל הבית חייב להחזיר'
WORK = Path("/tmp/ia-bm27a")
OUT = Path("scan-probe-output")
WORK.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

def http_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "TorahTrainingRightsScanProbe/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))

def download(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": "TorahTrainingRightsScanProbe/1.0"})
    h, n = hashlib.sha256(), 0
    with urllib.request.urlopen(req, timeout=120) as r, path.open("wb") as f:
        while True:
            b = r.read(1024 * 1024)
            if not b: break
            f.write(b); h.update(b); n += len(b)
    return n, h.hexdigest()

def tokens(s):
    s = unicodedata.normalize("NFKC", s)
    out = []
    for c in s:
        if unicodedata.category(c).startswith("M"): continue
        if c in "׳״\"'": continue
        out.append(c if c.isalpha() or c.isspace() else " ")
    return " ".join("".join(out).split()).split()

def score(page, target):
    w = tokens(page)
    if not w: return 0.0, 0.0, []
    a, b = Counter(target), Counter(w)
    coverage = sum(min(v, b[k]) for k, v in a.items()) / max(1, len(target))
    width = min(len(w), len(target) + 12)
    step = max(1, len(target) // 3)
    starts = list(range(0, max(1, len(w) - width + 1), step)) + [max(0, len(w) - width)]
    ordered = max(difflib.SequenceMatcher(None, target, w[i:i+width], autojunk=False).ratio() for i in starts)
    return coverage, ordered, [x for x in dict.fromkeys(target) if x in b]

def scan_labels(path):
    if not path or not path.exists(): return []
    try: root = ET.parse(path).getroot()
    except Exception: return []
    result = []
    for p in root.iter():
        if p.tag.split("}")[-1] != "page": continue
        label = None
        for c in p.iter():
            if c.tag.split("}")[-1] == "pageNumber" and c.text:
                label = c.text.strip(); break
        result.append({"leaf": p.attrib.get("leafNum"), "label": label})
    return result

def main():
    data = http_json("https://archive.org/metadata/" + IDENTIFIER)
    meta = data.get("metadata", {})
    if meta.get("identifier") != IDENTIFIER: raise RuntimeError("IA item identifier mismatch")
    files = data.get("files", [])
    pdfs = [x for x in files if x.get("name", "").lower() == IDENTIFIER + ".pdf"]
    if len(pdfs) != 1: raise RuntimeError("Expected exactly one item PDF; got " + str(len(pdfs)))
    entry = pdfs[0]; pdf = WORK / entry["name"]
    url = "https://archive.org/download/" + IDENTIFIER + "/" + urllib.parse.quote(entry["name"])
    n, sha = download(url, pdf)
    expected = int(entry.get("size", 0) or 0)
    if expected and n != expected: raise RuntimeError("Downloaded PDF size differs from IA metadata")

    sd_files = [x for x in files if x.get("name", "").lower().endswith("_scandata.xml")]
    sd = None
    if len(sd_files) == 1:
        sd = WORK / "scandata.xml"
        download("https://archive.org/download/" + IDENTIFIER + "/" + urllib.parse.quote(sd_files[0]["name"]), sd)
    labels = scan_labels(sd)

    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    m = re.search(r"^Pages:\s+(\d+)", info, re.M)
    page_count = int(m.group(1)) if m else None
    text_file = WORK / "scan.txt"
    subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(pdf), str(text_file)], check=True)
    extracted = text_file.read_text(encoding="utf-8", errors="replace")
    pages = extracted.split("\f")
    target = tokens(TARGET_TEXT)
    rows = []
    for i, p in enumerate(pages, 1):
        if not p.strip(): continue
        cov, seq, matched = score(p, target)
        row = {
            "pdf_page_1_based": i,
            "scan_leaf_num": labels[i-1]["leaf"] if i <= len(labels) else None,
            "scandata_page_label": labels[i-1]["label"] if i <= len(labels) else None,
            "anchor_coverage": round(cov, 4),
            "ordered_similarity": round(seq, 4),
            "matched_words": matched,
            "ocr_excerpt": " ".join(p.split())[:800]
        }
        rows.append(row)
    rows.sort(key=lambda x: (x["anchor_coverage"], x["ordered_similarity"]), reverse=True)
    top = rows[:12]
    images = []
    for row in top[:8]:
        page_no = row["pdf_page_1_based"]
        dest = OUT / ("candidate-page-%04d.png" % page_no)
        prefix = dest.with_suffix("")
        r = subprocess.run(["pdftoppm", "-f", str(page_no), "-l", str(page_no), "-singlefile", "-png", "-r", "125", str(pdf), str(prefix)], capture_output=True, text=True)
        if r.returncode == 0 and dest.exists(): images.append({"page": page_no, "file": dest.name})

    summary = {
        "identifier": IDENTIFIER,
        "item_metadata": {k: meta.get(k) for k in ["title","volume","date","year","publisher","creator","contributor","scanningcenter","source","rights","licenseurl","identifier-ark"] if k in meta},
        "pdf": {"name": entry["name"], "metadata_size": expected, "downloaded_size": n, "sha256": sha, "page_count": page_count, "ia_md5": entry.get("md5"), "ia_sha1": entry.get("sha1")},
        "scandata": {"file": sd_files[0]["name"] if len(sd_files)==1 else None, "records": len(labels), "pdf_index_mapping_assumed_by_order": True},
        "text_layer": {"characters": len(extracted), "nonempty_pages": sum(1 for p in pages if p.strip()), "purpose": "location only, not authoritative transcription"},
        "candidate_pages": top,
        "rendered_images": images,
        "rights_caution": "Item-level rights fields are reported verbatim. An inherited collection tag, scan age, OCR, or catalog label is not treated as training permission.",
        "safety": {"training_started": False, "dataset_created": False, "weights_changed": False, "blind_test_accessed": False, "answer_key_accessed": False}
    }
    (OUT / "scan_probe_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# Internet Archive scan probe — Bava Metzia 27a:1", "",
             "Item: " + IDENTIFIER, "PDF SHA-256: " + sha,
             "PDF pages: " + str(page_count) + "; scandata records: " + str(len(labels)),
             "Text-layer characters: " + str(len(extracted)) + " (locator only)",
             "", "| PDF page | IA leaf | page label | anchor coverage | ordered similarity |",
             "|---:|---:|---:|---:|---:|"]
    for x in top:
        lines.append("| %s | %s | %s | %.4f | %.4f |" % (
            x["pdf_page_1_based"], x["scan_leaf_num"] or "", x["scandata_page_label"] or "",
            x["anchor_coverage"], x["ordered_similarity"]))
    lines += ["", "OCR is only a locator; a candidate requires visual confirmation of the printed folio and excerpt.",
              "Printed page labels are distinct from PDF page indices.",
              "", "No training, SFT, LoRA, dataset creation, weight modification, blind-test access, or answer-key access."]
    (OUT / "scan_probe_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"identifier": IDENTIFIER, "sha256": sha, "pdf_pages": page_count,
        "scandata_records": len(labels), "nonempty_pages": sum(1 for p in pages if p.strip()),
        "top_candidates": [{k:x[k] for k in ["pdf_page_1_based","scan_leaf_num","scandata_page_label","anchor_coverage","ordered_similarity"]} for x in top],
        "rendered_images": images, "training_started": False, "dataset_created": False, "weights_changed": False},
        ensure_ascii=False, indent=2))

if __name__ == "__main__":
    try: main()
    except Exception as e:
        print("SCAN_PROBE_ERROR: %s: %s" % (type(e).__name__, e), file=sys.stderr)
        raise
