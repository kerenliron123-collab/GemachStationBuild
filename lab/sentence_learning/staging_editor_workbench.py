#!/usr/bin/env python3
"""Local-only staging workbench for exact-source preservation.

This is a research preview, not the production editor. It reads the canonical
approval JSONL without modifying it, uses the fail-closed adapter, stores any
operator confirmation only in an in-memory SQLite database, and exports only a
staging report. Nothing here changes approved memory or model weights.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import urlparse

from editor_source_preservation_adapter import evaluate_editor_candidate


PAGE = r"""<!doctype html>
<html lang="he" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>סביבת בדיקת שילוב — שימור מקור מדויק</title>
<style>
:root{color-scheme:light;--ink:#17202a;--muted:#5d6b78;--line:#d8dee5;--panel:#fff;--canvas:#f3f5f7;--blue:#245b91;--red:#9c3333;--green:#26734d}
*{box-sizing:border-box}body{margin:0;background:var(--canvas);color:var(--ink);font:16px/1.6 Arial,sans-serif}
header{background:#173451;color:white;padding:22px max(20px,calc((100% - 1040px)/2))}
header h1{margin:0 0 4px;font-size:24px}header p{margin:0;color:#e0e9f1}
main{max-width:1040px;margin:24px auto;padding:0 16px 50px}
.warning{border:1px solid #d5aa5a;background:#fff8e8;padding:12px 15px;border-radius:10px;margin-bottom:18px}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px;margin:14px 0;box-shadow:0 2px 8px #17202a0b}
h2{font-size:19px;margin:0 0 12px}.muted{color:var(--muted);font-size:14px}
label{display:block;font-weight:700;margin:12px 0 5px}
select,input,textarea{width:100%;border:1px solid #b9c4cf;border-radius:8px;padding:11px;font:inherit;background:white;color:var(--ink)}
textarea{min-height:150px;resize:vertical;line-height:1.8}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f7f9fb;border:1px solid var(--line);border-radius:8px;padding:13px;margin:8px 0}
.actions{display:flex;gap:10px;flex-wrap:wrap;margin-top:14px}
button,.link{border:0;border-radius:8px;padding:10px 16px;background:var(--blue);color:white;font:inherit;text-decoration:none;cursor:pointer}
button.secondary{background:#5d6b78}button:disabled{opacity:.45;cursor:not-allowed}
#result{padding:12px;border-radius:8px;background:#eef2f5;margin-top:12px;white-space:pre-wrap}
#result.good{background:#eaf5ee;color:#205b3d}#result.bad{background:#fbebeb;color:#862929}
table{width:100%;border-collapse:collapse}td,th{text-align:right;border-bottom:1px solid var(--line);padding:8px}
small{color:var(--muted)}.badge{display:inline-block;border-radius:20px;padding:2px 8px;background:#e9edf1;font-size:13px}
footer{color:var(--muted);font-size:13px;margin-top:18px}
@media(max-width:600px){header h1{font-size:20px}.panel{padding:14px}}
</style>
</head>
<body>
<header>
<h1>סביבת בדיקת שילוב — שימור מקור מדויק</h1>
<p>תצוגה, אימות, אישור זמני בסביבת בדיקה וייצוא — ללא חיבור לעורך הפעיל</p>
</header>
<main>
<div class="warning"><strong>סביבת בדיקה בלבד.</strong> אין כאן אישור תורני חדש, אין כתיבה ליומן האישורים או לזיכרון המאושר, ואין שינוי בעורך הפעיל. כל שמירה היא זמנית ונמצאת בזיכרון של תהליך הבדיקה בלבד.</div>
<section class="panel">
<h2>1. בחירת מקור מאושר</h2>
<label for="source">מקורות שעברו את בדיקת המתאם</label>
<select id="source"><option value="">טוען מקורות...</option></select>
<p id="sourceMeta" class="muted">המקור ייבחר מתוך יומן האישורים הקיים, ללא שינוי בו.</p>
<label>נוסח המקור מתוך הרשומה</label>
<pre id="sourceText">בחרי מקור להצגה.</pre>
</section>
<section class="panel">
<h2>2. בדיקת המועמד</h2>
<p class="muted">הנוסח המוצע נטען בתחילה כהעתק מדויק. כל שינוי בתו, בסימן, בניקוד, בטעמים, ברווח או בפיסוק ייחסם.</p>
<label for="candidate">נוסח לבדיקה</label>
<textarea id="candidate" spellcheck="false"></textarea>
<div class="actions"><button id="validate">בדיקת התאמה למקור</button></div>
<div id="result" role="status">טרם בוצעה בדיקה.</div>
</section>
<section class="panel">
<h2>3. אישור זמני ושמירה בסביבת הבדיקה</h2>
<p class="muted">רק לאחר מעבר שער ההתאמה נפתחת אפשרות לשמירה זמנית. השמירה מתעדת פעולת בדיקה של מפעיל, ואינה משנה את האישור המקורי.</p>
<label for="reviewer">מזהה מפעיל הבדיקה</label>
<input id="reviewer" autocomplete="off" placeholder="לצורך תיעוד בסביבת הבדיקה בלבד">
<div class="actions">
<button id="save" disabled>אישור ושמירה זמנית לבדיקה</button>
<a class="link" href="/api/export">ייצוא רשומות הבדיקה (JSONL)</a>
</div>
<div id="saveResult" class="muted" aria-live="polite"></div>
</section>
<section class="panel">
<h2>4. מקורות שנחסמו</h2>
<p class="muted">רשומות legacy, מקורות ממתינים או מקורות עם סתירת רישוי אינם מוצגים לבחירה ואינם ניתנים לשמירה דרך הממשק.</p>
<div id="blockedList" class="muted">טוען...</div>
</section>
<footer>השרת מוגבל לכתובת המקומית 127.0.0.1. מסד הנתונים זמני בזיכרון ונמחק עם סגירת התהליך.</footer>
</main>
<script>
const $=id=>document.getElementById(id);
let sources=[], selected=null, lastValid=false;
function showResult(text,kind){$("result").textContent=text;$("result").className=kind||"";}
function updateSave(){ $("save").disabled=!(lastValid && selected); }
async function api(path,body){
 const response=await fetch(path,{method:body?"POST":"GET",headers:body?{"Content-Type":"application/json"}:{},body:body?JSON.stringify(body):undefined,cache:"no-store"});
 const data=path==="/api/export"?await response.text():await response.json();
 if(!response.ok)throw new Error(typeof data==="string"?data:(data.error||"הבקשה נכשלה"));
 return data;
}
function pickSource(id){
 selected=sources.find(x=>x.approval_id===id)||null;lastValid=false;updateSave();
 $("saveResult").textContent="";
 if(!selected){$("sourceMeta").textContent="";$("sourceText").textContent="בחרי מקור."; $("candidate").value="";return;}
 $("sourceMeta").textContent=[selected.reference,selected.work,selected.version_title].filter(Boolean).join(" · ")+" · "+selected.approval_id;
 $("sourceText").textContent=selected.source_text;
 $("candidate").value=selected.source_text;
 showResult("המקור נטען. יש לבצע בדיקת התאמה לפני שמירה.","");
}
async function init(){
 try{
  const data=await api("/api/sources");
  sources=data.eligible;
  const select=$("source");select.innerHTML="";
  if(!sources.length){select.innerHTML='<option value="">אין מקורות זמינים</option>';}
  else{
   select.innerHTML="";
   const placeholder=document.createElement("option");
   placeholder.value="";
   placeholder.textContent="בחרי מקור...";
   select.appendChild(placeholder);
   sources.forEach((x,i)=>{
    const option=document.createElement("option");
    option.value=String(i);
    option.textContent=[x.reference||x.approval_id,x.work||x.domain].filter(Boolean).join(" — ");
    select.appendChild(option);
   });
   select.addEventListener("change",()=>pickSource(sources[Number(select.value)]?.approval_id||""));
  }
  $("blockedList").textContent=data.blocked.map(x=>(x.reference||x.approval_id)+" — "+x.reason).join("\n")||"אין רשומות חסומות.";
  $("sourceMeta").textContent="נמצאו "+sources.length+" מקורות הזמינים לבדיקה; "+data.blocked.length+" רשומות חסומות.";
 }catch(e){showResult("שגיאה בטעינת המקורות: "+e.message,"bad");}
}
$("validate").addEventListener("click",async()=>{
 if(!selected)return;
 lastValid=false;updateSave();
 try{
  const result=await api("/api/validate",{approval_id:selected.approval_id,candidate_text:$("candidate").value});
  lastValid=result.status==="eligible_for_human_review";
  showResult(lastValid?"הבדיקה עברה: זהו העתק Unicode מדויק. ניתן להעביר לאישור זמני של מפעיל הבדיקה.":"הבדיקה נכשלה: "+result.reason,""+(lastValid?"good":"bad"));
 }catch(e){showResult("שגיאה: "+e.message,"bad");}
 updateSave();
});
$("save").addEventListener("click",async()=>{
 if(!selected||!lastValid)return;
 const reviewer=$("reviewer").value.trim();
 if(!reviewer){$("saveResult").textContent="יש להזין מזהה מפעיל בדיקה.";return;}
 if(!window.confirm("האישור והשמירה הם לסביבת הבדיקה בלבד. אין בכך אישור חדש ליומן המקורות. להמשיך?"))return;
 try{
  const result=await api("/api/save",{approval_id:selected.approval_id,candidate_text:$("candidate").value,reviewer_id:reviewer,confirm_staging_only:true});
  $("saveResult").textContent="נשמר ברשומת בדיקה זמנית בלבד. מזהה: "+result.staging_id+". לא שונה יומן האישורים.";
  lastValid=false;updateSave();
 }catch(e){$("saveResult").textContent="השמירה נחסמה: "+e.message;}
});
init();
</script>
</body></html>
"""


class StagingWorkbench:
    """Read-only source registry plus an ephemeral staging-only result store."""

    def __init__(self, registry_path: Path):
        self.registry_path = Path(registry_path)
        self.records = self._load_registry(self.registry_path)
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self._db_lock = threading.RLock()
        self.db.execute(
            """
            CREATE TABLE staging_copies (
                staging_id INTEGER PRIMARY KEY AUTOINCREMENT,
                approval_id TEXT NOT NULL,
                reference TEXT NOT NULL,
                source_sha256 TEXT NOT NULL,
                source_text TEXT NOT NULL,
                stage_decision TEXT NOT NULL,
                reviewer_id TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        self.db.commit()

    @staticmethod
    def _load_registry(path: Path) -> dict[str, dict[str, Any]]:
        records: dict[str, dict[str, Any]] = {}
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid approval JSONL at line {line_no}: {exc}") from exc
            if not isinstance(item, dict):
                raise ValueError(f"Approval row {line_no} must be a JSON object.")
            approval_id = item.get("approval_id")
            if not isinstance(approval_id, str) or not approval_id.strip():
                raise ValueError(f"Approval row {line_no} has no approval_id.")
            if approval_id in records:
                raise ValueError(f"Duplicate approval_id in registry: {approval_id}")
            records[approval_id] = item
        return records

    def _find(self, approval_id: Any) -> dict[str, Any] | None:
        if not isinstance(approval_id, str) or not approval_id.strip():
            return None
        return self.records.get(approval_id)

    def catalog(self) -> dict[str, list[dict[str, Any]]]:
        eligible: list[dict[str, Any]] = []
        blocked: list[dict[str, Any]] = []
        for approval_id, record in self.records.items():
            source_text = record.get("source_text")
            candidate = source_text if isinstance(source_text, str) else ""
            decision = evaluate_editor_candidate(record, candidate)
            entry = {
                "approval_id": approval_id,
                "reference": record.get("reference", ""),
                "work": record.get("work", ""),
                "domain": record.get("domain", ""),
                "version_title": record.get("version_title", ""),
                "source_text": candidate,
                "status": decision["status"],
                "reason": decision.get("reason", ""),
            }
            (eligible if decision["status"] == "eligible_for_human_review" else blocked).append(entry)
        return {"eligible": eligible, "blocked": blocked}

    def validate(self, approval_id: str, candidate_text: str) -> dict[str, Any]:
        record = self._find(approval_id)
        result = evaluate_editor_candidate(record, candidate_text)
        result["source_text"] = (
            record.get("source_text") if isinstance(record, Mapping) else None
        )
        return result

    def save(
        self,
        approval_id: str,
        candidate_text: str,
        reviewer_id: str,
        confirm_staging_only: bool,
    ) -> dict[str, Any]:
        if confirm_staging_only is not True:
            raise ValueError("explicit_staging_confirmation_required")
        if not isinstance(reviewer_id, str) or not reviewer_id.strip():
            raise ValueError("reviewer_id_required")
        reviewer_id = reviewer_id.strip()
        if len(reviewer_id) > 80 or any(ord(char) < 32 or ord(char) == 127 for char in reviewer_id):
            raise ValueError("reviewer_id_invalid")
        decision = self.validate(approval_id, candidate_text)
        if decision["status"] != "eligible_for_human_review":
            raise ValueError(f"candidate_blocked:{decision['reason']}")

        record = self.records[approval_id]
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        # One shared SQLite connection is used by the local threaded HTTP server.
        # Serialize writes and last_insert_rowid() so concurrent requests cannot
        # receive another request's staging ID.
        with self._db_lock:
            with self.db:
                self.db.execute(
                    """
                    INSERT INTO staging_copies
                    (approval_id, reference, source_sha256, source_text,
                     stage_decision, reviewer_id, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        approval_id,
                        str(record.get("reference", "")),
                        decision["source_sha256"],
                        record["source_text"],
                        "accepted_for_staging_only",
                        reviewer_id,
                        now,
                    ),
                )
                staging_id = self.db.execute("SELECT last_insert_rowid()").fetchone()[0]
        return {
            "staging_id": staging_id,
            "approval_id": approval_id,
            "stage_decision": "accepted_for_staging_only",
            "persisted_to_canonical_registry": False,
            "persisted_to_approved_memory": False,
        }

    def export_jsonl(self) -> str:
        with self._db_lock:
            rows = self.db.execute(
                "SELECT * FROM staging_copies ORDER BY staging_id"
            ).fetchall()
            return "".join(
                json.dumps(dict(row), ensure_ascii=False, sort_keys=True) + "\n"
                for row in rows
            )

    def close(self) -> None:
        with self._db_lock:
            self.db.close()


def make_handler(workbench: StagingWorkbench):
    class Handler(BaseHTTPRequestHandler):
        server_version = "LocalStaging"
        sys_version = ""
        MAX_REQUEST_BYTES = 128_000

        def _security_headers(self) -> None:
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; "
                "connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
            )
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Cross-Origin-Resource-Policy", "same-origin")
            self.send_header("Cross-Origin-Opener-Policy", "same-origin")
            self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")

        def _send(
            self,
            status: int,
            body: bytes,
            content_type: str,
            extra_headers: Mapping[str, str] | None = None,
        ) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self._security_headers()
            for name, value in (extra_headers or {}).items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(body)

        def _json(
            self,
            status: int,
            payload: Mapping[str, Any],
            extra_headers: Mapping[str, str] | None = None,
        ) -> None:
            self._send(
                status,
                json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                "application/json; charset=utf-8",
                extra_headers,
            )

        def _is_local_request(self) -> bool:
            # Host validation mitigates DNS-rebinding access to this loopback service.
            expected_host = f"127.0.0.1:{self.server.server_port}".lower()
            host = self.headers.get("Host", "").strip().lower()
            if host != expected_host:
                return False

            # Browser requests must originate from this exact local UI origin.
            expected_origin = f"http://{expected_host}"
            origin = self.headers.get("Origin")
            if origin is not None and origin != expected_origin:
                return False

            fetch_site = self.headers.get("Sec-Fetch-Site", "").lower()
            if fetch_site and fetch_site not in {"same-origin", "none"}:
                return False
            return True

        def _method_not_allowed(self) -> None:
            self._json(405, {"error": "method_not_allowed"}, {"Allow": "GET, POST"})

        def do_GET(self) -> None:
            if not self._is_local_request():
                self._json(403, {"error": "local_request_only"})
                return

            route = urlparse(self.path).path
            if route == "/":
                self._send(200, PAGE.encode("utf-8"), "text/html; charset=utf-8")
            elif route == "/health":
                self._json(200, {"status": "ok", "mode": "staging_only"})
            elif route == "/api/sources":
                self._json(200, workbench.catalog())
            elif route == "/api/export":
                body = workbench.export_jsonl().encode("utf-8")
                self._send(
                    200,
                    body,
                    "application/x-ndjson; charset=utf-8",
                    {"Content-Disposition": 'attachment; filename="staging-review.jsonl"'},
                )
            else:
                self._json(404, {"error": "not_found"})

        def do_POST(self) -> None:
            if not self._is_local_request():
                self._json(403, {"error": "local_request_only"})
                return

            route = urlparse(self.path).path
            if route not in {"/api/validate", "/api/save"}:
                self._json(404, {"error": "not_found"})
                return

            if self.headers.get("Transfer-Encoding"):
                self._json(400, {"error": "transfer_encoding_not_supported"})
                return

            content_type = self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
            if content_type != "application/json":
                self._json(415, {"error": "application_json_required"})
                return

            content_encoding = self.headers.get("Content-Encoding", "").strip().lower()
            if content_encoding and content_encoding != "identity":
                self._json(415, {"error": "content_encoding_not_supported"})
                return

            raw_length = self.headers.get("Content-Length", "")
            if not raw_length.isascii() or not raw_length.isdecimal():
                self._json(400, {"error": "invalid_content_length"})
                return
            length = int(raw_length, 10)
            if length <= 0:
                self._json(400, {"error": "invalid_request_size"})
                return
            if length > self.MAX_REQUEST_BYTES:
                self.close_connection = True
                self._json(413, {"error": "request_too_large"})
                return

            try:
                body = self.rfile.read(length)
                if len(body) != length:
                    raise ValueError("incomplete_request_body")
                payload = json.loads(body.decode("utf-8"))
                if not isinstance(payload, dict):
                    raise ValueError("request_body_must_be_object")

                if route == "/api/validate":
                    result = workbench.validate(
                        payload.get("approval_id"), payload.get("candidate_text")
                    )
                    self._json(200, result)
                else:
                    result = workbench.save(
                        payload.get("approval_id"),
                        payload.get("candidate_text"),
                        payload.get("reviewer_id"),
                        payload.get("confirm_staging_only"),
                    )
                    self._json(200, result)
            except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
                self._json(400, {"error": str(exc)})

        def do_OPTIONS(self) -> None:
            self._method_not_allowed()

        def do_PUT(self) -> None:
            self._method_not_allowed()

        def do_PATCH(self) -> None:
            self._method_not_allowed()

        def do_DELETE(self) -> None:
            self._method_not_allowed()

        def log_message(self, fmt: str, *args: Any) -> None:
            return

    return Handler

def serve(registry: Path, port: int = 8765) -> None:
    workbench = StagingWorkbench(registry)
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(workbench))
    server.daemon_threads = True
    print(f"Staging only — open http://127.0.0.1:{server.server_port}")
    print("Close this terminal or press Ctrl+C to discard all temporary staging records.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nClosing temporary staging workbench.")
    finally:
        server.server_close()
        workbench.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--registry",
        type=Path,
        default=Path(__file__).with_name("human_approvals.jsonl"),
        help="Read-only canonical approval JSONL.",
    )
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if not args.registry.is_file():
        parser.error(f"Approval registry not found: {args.registry}")
    if not 1024 <= args.port <= 65535:
        parser.error("Port must be between 1024 and 65535.")
    serve(args.registry, args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
