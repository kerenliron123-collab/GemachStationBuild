#!/usr/bin/env python3
"""Read-only Rosetta stream probe for an NLI Ktiv scan file PID."""
from __future__ import annotations
import hashlib, json, mimetypes, urllib.error, urllib.request
from pathlib import Path

PID = "FL138572573"
URL = f"https://rosetta.nli.org.il/delivery/DeliveryManagerServlet?dps_func=stream&dps_pid={PID}"
UA = "TorahSourceAudit/1.0 (NLI Rosetta delivery probe)"
MAX_BYTES = 150 * 1024 * 1024

def main() -> int:
    out = Path("build/nli-rosetta-stream")
    out.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(URL, headers={"User-Agent": UA, "Accept": "*/*"})
    report = {
        "pid": PID, "url": URL, "status": None, "final_url": None,
        "content_type": None, "content_length_header": None,
        "content_disposition": None, "bytes_downloaded": 0,
        "sha256": None, "file_magic_hex": None,
        "saved_file": None, "classification": "not_downloaded",
        "training_authorized": False, "dataset_created": False,
        "model_weights_changed": False,
    }
    try:
        with urllib.request.urlopen(req, timeout=75) as response:
            report["status"] = int(getattr(response, "status", 200))
            report["final_url"] = response.geturl()
            report["content_type"] = response.headers.get("Content-Type", "")
            report["content_length_header"] = response.headers.get("Content-Length")
            report["content_disposition"] = response.headers.get("Content-Disposition")
            body = bytearray()
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                body.extend(chunk)
                if len(body) > MAX_BYTES:
                    report["classification"] = "response_exceeded_150MiB_safety_limit"
                    report["bytes_downloaded"] = len(body)
                    report["file_magic_hex"] = bytes(body[:24]).hex()
                    break
            else:
                pass
            if len(body) <= MAX_BYTES:
                data = bytes(body)
                report["bytes_downloaded"] = len(data)
                report["file_magic_hex"] = data[:24].hex()
                report["sha256"] = hashlib.sha256(data).hexdigest()
                ctype = (report["content_type"] or "").lower()
                is_html = "text/html" in ctype or data.lstrip().lower().startswith((b"<!doctype html", b"<html"))
                if is_html:
                    report["classification"] = "html_response_not_scan"
                    (out / "response_excerpt.txt").write_text(data[:5000].decode("utf-8", errors="replace"), encoding="utf-8")
                    report["saved_file"] = "response_excerpt.txt"
                elif data:
                    suffix = ".pdf" if data.startswith(b"%PDF") else ".jpg" if data.startswith(b"\xff\xd8\xff") else ".tif" if data.startswith((b"II*\x00", b"MM\x00*")) else ".bin"
                    name = f"{PID}-rosetta-stream{suffix}"
                    (out / name).write_bytes(data)
                    report["saved_file"] = name
                    report["classification"] = "binary_file_downloaded"
                else:
                    report["classification"] = "empty_response"
    except urllib.error.HTTPError as exc:
        report.update({"status": exc.code, "content_type": exc.headers.get("Content-Type", ""), "classification": "http_error", "error_excerpt": exc.read(1000).decode("utf-8", errors="replace")})
    except Exception as exc:
        report.update({"classification": "probe_error", "error": str(exc)})
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
