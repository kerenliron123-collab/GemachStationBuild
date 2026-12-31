#!/usr/bin/env python3
"""Read-only probe of both documented NLI Presentation API URL forms."""
from __future__ import annotations
import json
import urllib.error
import urllib.request
from pathlib import Path

DOCID = "NNL_ALEPH990001072730205171"
UA = "Mozilla/5.0 (compatible; TorahSourceAudit/1.0; +https://github.com/kerenliron123-collab/GemachStationBuild)"

URLS = [
    ("https_recordid", f"https://iiif.nli.org.il/IIIFv21/{DOCID}/manifest"),
    ("https_docid", f"https://iiif.nli.org.il/IIIFv21/DOCID/{DOCID}/manifest"),
    ("http_recordid", f"http://iiif.nli.org.il/IIIFv21/{DOCID}/manifest"),
    ("http_docid", f"http://iiif.nli.org.il/IIIFv21/DOCID/{DOCID}/manifest"),
]

def probe(name: str, url: str) -> dict:
    req = urllib.request.Request(
        url, headers={"User-Agent": UA, "Accept": "application/ld+json, application/json, */*"}
    )
    out = {"name": name, "url": url, "status": None, "final_url": None,
           "content_type": None, "manifest_downloaded": False,
           "canvas_count": None, "first_canvas_image_id": None,
           "last_canvas_image_id": None, "error_excerpt": None}
    try:
        with urllib.request.urlopen(req, timeout=40) as resp:
            body = resp.read(10 * 1024 * 1024 + 1)
            out.update({"status": int(getattr(resp, "status", 200)),
                        "final_url": resp.geturl(),
                        "content_type": resp.headers.get("Content-Type", "")})
            if len(body) > 10 * 1024 * 1024:
                out["error_excerpt"] = "response exceeded 10 MiB safety limit"
                return out
            try:
                data = json.loads(body.decode("utf-8"))
            except Exception:
                out["error_excerpt"] = body[:800].decode("utf-8", errors="replace")
                return out
            canvases = []
            sequences = data.get("sequences") or []
            if sequences:
                canvases = sequences[0].get("canvases") or []
            if not canvases:
                canvases = data.get("items") or []
            def img_id(canvas):
                anns = canvas.get("images") or []
                if anns:
                    res = anns[0].get("resource") or {}
                    service = res.get("service") or {}
                    if isinstance(service, list):
                        service = service[0] if service else {}
                    return service.get("@id") or service.get("id") or res.get("@id") or res.get("id")
                items = canvas.get("items") or []
                if items:
                    body = items[0].get("items") or []
                    if body:
                        target = body[0].get("body") or {}
                        services = target.get("service") or []
                        if isinstance(services, dict):
                            services = [services]
                        if services:
                            return services[0].get("id") or services[0].get("@id")
                        return target.get("id")
                return None
            out.update({"manifest_downloaded": True,
                        "manifest_label": data.get("label"),
                        "canvas_count": len(canvases),
                        "first_canvas_label": (canvases[0].get("label") if canvases else None),
                        "last_canvas_label": (canvases[-1].get("label") if canvases else None),
                        "first_canvas_image_id": (img_id(canvases[0]) if canvases else None),
                        "last_canvas_image_id": (img_id(canvases[-1]) if canvases else None)})
    except urllib.error.HTTPError as exc:
        out.update({"status": exc.code, "content_type": exc.headers.get("Content-Type", ""),
                    "error_excerpt": exc.read(800).decode("utf-8", errors="replace")})
    except Exception as exc:
        out["error_excerpt"] = f"{type(exc).__name__}: {exc}"
    return out

def main() -> int:
    reports = [probe(name, url) for name, url in URLS]
    outdir = Path("build/nli-presentation-route-probe")
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "report.json").write_text(json.dumps(reports, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(reports, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
