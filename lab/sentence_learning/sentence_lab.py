#!/usr/bin/env python3
"""Human-approved Hebrew sentence variation lab.

This is an isolated research tool. It generates paraphrase candidates only from
user-supplied source text, asks for a conservative preservation review, optionally
adds a Gimmel masked-LM fluency score, and stores every human decision in SQLite.
It never auto-approves a sentence or changes model weights.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Protocol

from source_preservation_output_gate import evaluate_source_preservation


DEFAULT_MODEL = "dicta-il/DictaLM-3.0-1.7B-Instruct"
DEFAULT_ENDPOINT = "http://127.0.0.1:8080/v1/chat/completions"
PROMPT_VERSION = "sentence-lab-v3"
MAX_SOURCE_CHARS = 8000
MAX_VARIANTS = 8
TORAH_SOURCE_DOMAINS = frozenset({
    "tanakh", "torah", "neviim", "ketuvim",
    "gemara", "gemara_bavli", "gemara_yerushalmi",
    "talmud_bavli", "talmud_yerushalmi", "bavli", "yerushalmi",
    "rambam", "shulchan_aruch",
})


def strict_fidelity_for_domain(domain: str, explicitly_requested: bool = False) -> bool:
    """Enable exact-copy-or-abstain by default for canonical Torah source domains."""
    normalized = re.sub(r"[\s-]+", "_", str(domain).strip().casefold())
    return bool(explicitly_requested) or normalized in TORAH_SOURCE_DOMAINS


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def normalize_text(value: str) -> str:
    value = unicodedata.normalize("NFKC", str(value)).lower()
    # Remove Hebrew vowel/cantillation marks, but keep punctuation such as
    # maqaf (U+05BE) so the following punctuation pass treats it as a word boundary.
    value = re.sub(r"[\u0591-\u05BD\u05BF\u05C1-\u05C2\u05C4-\u05C5\u05C7]", "", value)
    value = re.sub(r"[^\w\u05D0-\u05EA]+", " ", value, flags=re.UNICODE)
    return " ".join(value.split())


def normalize_source_identity(value: str) -> str:
    """Normalize source identity while preserving Hebrew niqqud and ta'amim.

    Punctuation and whitespace are normalized to word boundaries, but Hebrew
    combining marks remain in the identity so differently pointed editions do
    not share an approved-memory fingerprint.
    """
    value = unicodedata.normalize("NFKC", str(value)).lower()
    chars: list[str] = []
    for char in value:
        codepoint = ord(char)
        if 0x0591 <= codepoint <= 0x05C7 and unicodedata.category(char).startswith("M"):
            chars.append(char)
        elif char.isalnum() or 0x05D0 <= codepoint <= 0x05EA or char.isspace():
            chars.append(char)
        else:
            chars.append(" ")
    return " ".join("".join(chars).split())

def source_fingerprint(
    source_text: str, domain: str, source_ref: str = "", context: str = ""
) -> str:
    """Key memory by exact Torah text; use normalized identity for general Hebrew.

    Canonical Torah domains preserve punctuation, spacing, niqqud, and ta'amim
    in the fingerprint so an approval for one exact text cannot leak to a
    different textual form at the same reference.
    """
    source_identity = (
        str(source_text)
        if strict_fidelity_for_domain(domain)
        else normalize_source_identity(source_text)
    )
    payload = json.dumps(
        [
            domain.strip(),
            source_ref.strip(),
            source_identity,
            context.strip(),
        ],
        ensure_ascii=False,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def parse_json_object(raw: str) -> dict[str, Any]:
    """Parse a JSON object from a model response."""
    text = str(raw).strip()
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("Model response did not contain a JSON object.")
    result = json.loads(text[start : end + 1])
    if not isinstance(result, dict):
        raise ValueError("Model response JSON must be an object.")
    return result


class ChatClient(Protocol):
    model: str

    def complete_with_metadata(
        self, system: str, user: str, temperature: float = 0.2
    ) -> dict[str, Any]:
        """Return response text plus provider completion metadata for diagnostics."""
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": float(temperature),
            "response_format": {"type": "json_object"},
            "max_tokens": 1800,
            "stream": False,
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = "Bearer " + self.api_key
        request = urllib.request.Request(
            self.endpoint,
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise RuntimeError(f"Model endpoint returned HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(
                f"Cannot reach the local model endpoint at {self.endpoint}: {exc}"
            ) from exc
        try:
            choice = payload["choices"][0]
            content = choice["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("Model endpoint returned an unexpected chat-completion response.") from exc
        if isinstance(content, list):
            content = "".join(
                str(part.get("text", "")) if isinstance(part, dict) else str(part)
                for part in content
            )
        if not str(content).strip():
            raise RuntimeError("Model endpoint returned an empty response.")

        usage_value = payload.get("usage", {}) if isinstance(payload, dict) else {}
        usage = usage_value if isinstance(usage_value, dict) else {}
        content_text = str(content)
        metadata = {
            "metadata_available": True,
            "finish_reason": choice.get("finish_reason"),
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
            "total_tokens": usage.get("total_tokens"),
            "requested_max_tokens": body["max_tokens"],
            "response_character_count": len(content_text),
            "response_id": payload.get("id") if isinstance(payload, dict) else None,
            "response_model": payload.get("model") if isinstance(payload, dict) else None,
        }
        return {"content": content_text, "metadata": metadata}

    def complete(self, system: str, user: str, temperature: float = 0.2) -> str:
        """Backward-compatible text-only interface used by existing callers."""
        return self.complete_with_metadata(system, user, temperature)["content"]


class OpenAICompatibleClient:
    """Local-first adapter for llama.cpp / vLLM / OpenAI-compatible endpoints."""

    def __init__(
        self,
        endpoint: str = DEFAULT_ENDPOINT,
        model: str = DEFAULT_MODEL,
        timeout: int = 150,
        allow_remote: bool = False,
    ) -> None:
        parsed = urllib.parse.urlparse(endpoint)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError("Endpoint must be a valid HTTP(S) URL.")
        host = (parsed.hostname or "").lower()
        if host not in ("127.0.0.1", "localhost", "::1") and not allow_remote:
            raise ValueError(
                "Remote model endpoints are disabled by default. "
                "Use --allow-remote only after reviewing privacy and data handling."
            )
        self.endpoint = endpoint
        self.model = model
        self.timeout = int(timeout)
        self.api_key = os.environ.get("SENTENCE_LAB_API_KEY", "").strip()

    def complete(self, system: str, user: str, temperature: float = 0.2) -> str:
        body = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": float(temperature),
            "response_format": {"type": "json_object"},
            "max_tokens": 1800,
            "stream": False,
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = "Bearer " + self.api_key
        request = urllib.request.Request(
            self.endpoint,
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise RuntimeError(f"Model endpoint returned HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise RuntimeError(
                f"Cannot reach the local model endpoint at {self.endpoint}: {exc}"
            ) from exc
        try:
            content = payload["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("Model endpoint returned an unexpected chat-completion response.") from exc
        if isinstance(content, list):
            content = "".join(
                str(part.get("text", "")) if isinstance(part, dict) else str(part)
                for part in content
            )
        if not str(content).strip():
            raise RuntimeError("Model endpoint returned an empty response.")
        return str(content)


class SentenceStore:
    """Append-only variants and explicit human decisions backed by SQLite."""

    def __init__(self, path: Path | str = Path("data/sentence_memory.sqlite3")) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialise()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _initialise(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS source_groups (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_hash TEXT NOT NULL UNIQUE,
                    domain TEXT NOT NULL,
                    source_text TEXT NOT NULL,
                    source_ref TEXT NOT NULL DEFAULT '',
                    context TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS sentence_variants (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_id INTEGER NOT NULL REFERENCES source_groups(id),
                    version INTEGER NOT NULL,
                    variant_text TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('pending','approved','rejected')),
                    model_name TEXT NOT NULL,
                    prompt_version TEXT NOT NULL,
                    review_json TEXT NOT NULL DEFAULT '{}',
                    gimmel_sum REAL,
                    gimmel_mean REAL,
                    created_at TEXT NOT NULL,
                    decided_at TEXT,
                    decided_by TEXT,
                    decision_note TEXT NOT NULL DEFAULT '',
                    UNIQUE(source_id, version)
                );

                CREATE INDEX IF NOT EXISTS idx_variants_source_status
                    ON sentence_variants(source_id, status, version);
                CREATE INDEX IF NOT EXISTS idx_variants_status
                    ON sentence_variants(status, created_at);
                """
            )

    def get_or_create_source(
        self, source_text: str, domain: str, source_ref: str = "", context: str = ""
    ) -> int:
        fingerprint = source_fingerprint(source_text, domain, source_ref, context)
        preserve_exact = strict_fidelity_for_domain(domain)
        stored_source_text = str(source_text) if preserve_exact else str(source_text).strip()
        with self.connect() as conn:
            row = conn.execute(
                "SELECT id FROM source_groups WHERE source_hash = ?", (fingerprint,)
            ).fetchone()
            if row:
                return int(row["id"])
            cursor = conn.execute(
                """INSERT INTO source_groups
                   (source_hash, domain, source_text, source_ref, context, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (fingerprint, domain.strip(), stored_source_text, source_ref.strip(),
                 context.strip(), utc_now()),
            )
            return int(cursor.lastrowid)

    def approved_memory(self, source_id: int, limit: int = 8) -> list[str]:
        with self.connect() as conn:
            rows = conn.execute(
                """SELECT variant_text FROM sentence_variants
                   WHERE source_id = ? AND status = 'approved'
                   ORDER BY version DESC LIMIT ?""",
                (int(source_id), int(limit)),
            ).fetchall()
        return [str(row["variant_text"]) for row in rows]

    def add_proposals(
        self,
        source_id: int,
        variants: list[dict[str, Any]],
        model_name: str,
        prompt_version: str = PROMPT_VERSION,
    ) -> list[int]:
        inserted: list[int] = []
        with self.connect() as conn:
            source_row = conn.execute(
                "SELECT domain FROM source_groups WHERE id = ?", (int(source_id),)
            ).fetchone()
            if source_row is None:
                raise KeyError(f"Source group {source_id} does not exist.")
            preserve_exact = strict_fidelity_for_domain(str(source_row["domain"]))
            existing = conn.execute(
                "SELECT COALESCE(MAX(version), 0) AS n FROM sentence_variants WHERE source_id = ?",
                (int(source_id),),
            ).fetchone()
            next_version = int(existing["n"]) + 1
            seen: set[str] = set()
            for item in variants:
                raw_text = item.get("text", "")
                text = str(raw_text) if preserve_exact else str(raw_text).strip()
                key = text if preserve_exact else normalize_text(text)
                if not text.strip() or key in seen:
                    continue
                seen.add(key)
                duplicate_query = (
                    "SELECT 1 FROM sentence_variants WHERE source_id = ? AND variant_text = ? LIMIT 1"
                    if preserve_exact else
                    "SELECT 1 FROM sentence_variants WHERE source_id = ? AND lower(trim(variant_text)) = lower(trim(?)) LIMIT 1"
                )
                duplicate = conn.execute(
                    duplicate_query, (int(source_id), text)
                ).fetchone()
                if duplicate:
                    continue
                review = item.get("review", {})
                score = item.get("gimmel_score")
                cursor = conn.execute(
                    """INSERT INTO sentence_variants
                       (source_id, version, variant_text, status, model_name, prompt_version,
                        review_json, gimmel_sum, gimmel_mean, created_at)
                       VALUES (?, ?, ?, 'pending', ?, ?, ?, ?, ?, ?)""",
                    (
                        int(source_id), next_version, text, model_name, prompt_version,
                        json.dumps(review, ensure_ascii=False),
                        score.get("pll_sum") if isinstance(score, dict) else None,
                        score.get("pll_mean") if isinstance(score, dict) else None,
                        utc_now(),
                    ),
                )
                inserted.append(int(cursor.lastrowid))
                next_version += 1
        return inserted

    def decide(
        self, variant_id: int, approve: bool, decided_by: str, note: str = ""
    ) -> None:
        if not decided_by.strip():
            raise ValueError("A human reviewer name/identifier is required.")
        status = "approved" if approve else "rejected"
        with self.connect() as conn:
            row = conn.execute(
                """SELECT v.status, v.review_json, s.domain, s.source_text, v.variant_text
                   FROM sentence_variants AS v
                   JOIN source_groups AS s ON s.id = v.source_id
                   WHERE v.id = ?""",
                (int(variant_id),),
            ).fetchone()
            if row is None:
                raise KeyError(f"Variant {variant_id} does not exist.")
            if row["status"] != "pending":
                raise ValueError("Only pending variants can receive a human decision.")
            if approve:
                try:
                    review = json.loads(row["review_json"])
                except (TypeError, json.JSONDecodeError):
                    review = {}
                override = note.strip().lower().startswith("override:")
                strict_required = (
                    strict_fidelity_for_domain(str(row["domain"]))
                    or review.get("strict_source_fidelity") is True
                )
                anchor_gate = review.get("source_anchor_gate", {})
                if (
                    isinstance(anchor_gate, dict)
                    and anchor_gate.get("passed") is False
                    and not override
                ):
                    raise ValueError(
                        "Required source terms are missing. Approval is blocked; "
                        "re-propose with corrected wording or record a deliberate "
                        "human exception using a note that begins with 'override:'."
                    )
                mark_gate = review.get("source_mark_gate", {})
                if (
                    isinstance(mark_gate, dict)
                    and mark_gate.get("applicable") is True
                    and mark_gate.get("passed") is False
                    and not override
                ):
                    raise ValueError(
                        "Hebrew niqqud/ta'amim from the source were not preserved. "
                        "Approval is blocked; compare the candidate with the source "
                        "and use an explicit 'override:' note only after human review."
                    )
                letter_gate = review.get("source_letter_sequence_gate", {})
                if (
                    isinstance(letter_gate, dict)
                    and letter_gate.get("applicable") is True
                    and letter_gate.get("passed") is False
                    and not override
                ):
                    raise ValueError(
                        "The ordered Hebrew letter sequence differs from the source. "
                        "Approval is blocked in strict source-fidelity mode; compare "
                        "the candidate with the source or record a deliberate human "
                        "exception using an 'override:' note."
                    )
                exact_gate = review.get("source_exact_text_gate", {})
                if (
                    isinstance(exact_gate, dict)
                    and exact_gate.get("applicable") is True
                    and exact_gate.get("passed") is False
                    and not override
                ):
                    raise ValueError(
                        "The candidate is not an exact copy of the source text. "
                        "Strict source-fidelity approval is blocked; compare it "
                        "directly with the source or record an explicit human override."
                    )
                if strict_required and row["variant_text"] != row["source_text"]:
                    raise ValueError(
                        "This Torah source is restricted to exact-copy preservation. "
                        "A changed candidate cannot be approved, even with an override note."
                    )
            conn.execute(
                """UPDATE sentence_variants
                   SET status = ?, decided_at = ?, decided_by = ?, decision_note = ?
                   WHERE id = ?""",
                (status, utc_now(), decided_by.strip(), note.strip(), int(variant_id)),
            )

    def list_variants(self, status: str = "pending", limit: int = 100) -> list[dict[str, Any]]:
        if status not in ("pending", "approved", "rejected", "all"):
            raise ValueError("Status must be pending, approved, rejected, or all.")
        where = "" if status == "all" else "WHERE v.status = ?"
        params: tuple[Any, ...] = (int(limit),) if status == "all" else (status, int(limit))
        with self.connect() as conn:
            rows = conn.execute(
                f"""SELECT v.*, s.domain, s.source_text, s.source_ref, s.context
                    FROM sentence_variants v
                    JOIN source_groups s ON s.id = v.source_id
                    {where}
                    ORDER BY v.created_at DESC, v.id DESC LIMIT ?""",
                params,
            ).fetchall()
        return [dict(row) for row in rows]

    def export_approved(self, output: Path | str) -> int:
        output = Path(output)
        output.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as conn:
            rows = conn.execute(
                """SELECT v.*, s.domain, s.source_text, s.source_ref, s.context
                   FROM sentence_variants v
                   JOIN source_groups s ON s.id = v.source_id
                   WHERE v.status = 'approved'
                   ORDER BY s.id, v.version"""
            ).fetchall()
        with output.open("w", encoding="utf-8") as handle:
            for row in rows:
                item = dict(row)
                item["review"] = json.loads(item.pop("review_json"))
                handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        return len(rows)


GENERATION_SYSTEM = """אתה מנוע עזר לעריכת משפטים בעברית.
תפקידך להציע ניסוחים חלופיים לטקסט שהמשתמש סיפק, ולא ליצור תוכן חדש.
כללים מחייבים:
1. שמור בדיוק על המשמעות והטענות שבטקסט המקור.
2. אל תוסיף עובדות, מסקנות, מקורות, ציטוטים או פרטים שלא הופיעו במקור.
3. אל תשלים קטע חסר ואל תנחש למה התכוון הכותב.
4. שמור מונחים, שמות, מספרים, הפניות ומילות מפתח מהותיות.
5. מותר לשנות סדר מילים, תחביר, פיסוק ורמת בהירות בלבד.
6. הצע כמה גרסאות שונות אך נאמנות למקור.
7. אם אין אפשרות לשמור על המשמעות בביטחון, החזר candidates ריק והסבר זאת.
8. אם סופקו required_source_phrases, כל ביטוי חייב להופיע בכל מועמד בדיוק כרצף מילים, ללא החלפה במילים נרדפות וללא שינויי נטייה.
9. אל תוסיף שאלות, תשובות, הנחות, הסברים או סעיפים שאינם מופיעים במקור.
10. אל תהפוך משפט לשאלה חדשה ואל תסיק מהמקור טענה נוספת.
11. כאשר exact_source_preservation_mode הוא true, החזר רק את נוסח המקור המאושר בדיוק כפי שהוא, ללא שינוי, או החזר candidates ריק אם אינך יכול לעשות זאת בביטחון.
12. אם אינך יכול לקיים את כל תנאי השימור, החזר candidates ריק ו-cannot_rewrite=true.
13. אם מקור הטקסט כולל ניקוד עברי או טעמי מקרא, שמור את הסימנים ואת שיוכם לאותיות בדיוק; אל תסיר ניקוד או טעמים כדי לפשט את הנוסח.
14. אם אינך יכול לשמר את סימני המקור במדויק, החזר candidates ריק במקום להשמיט אותם.
15. כאשר strict_source_fidelity_mode הוא true, אין לשכתב כלל: החזר את source_text_to_rewrite בדיוק, ללא שינוי של אות, סימן או סדר, או החזר candidates ריק עם cannot_rewrite=true.
החזר אובייקט JSON בלבד, במבנה:
{"candidates":[{"text":"...","style":"..."}],"cannot_rewrite":false,"note":""}
אין להציג טקסט מחוץ ל-JSON."""


REVIEW_SYSTEM = """אתה מבקר שמרני של ניסוח עברי.
השווה כל נוסח מוצע למקור שסופק בלבד.
אל תקבע נכונות הלכתית או תוכנית ואל תביא ידע חיצוני.
בדוק אם הנוסח הוסיף טענה, השמיט טענה, שינה מונח מהותי או שינה משמעות.
ציון meaning_preserved הוא הערכה בלבד ואינו הוכחה.
החזר JSON בלבד:
{"reviews":[{"index":0,"meaning_preserved":true,"adds_information":false,
"omits_information":false,"changes_key_terms":false,"risk":"low","notes":""}]}
אם אינך בטוח, השתמש ב-risk "uncertain" וב-meaning_preserved false."""


def _candidate_rows(
    data: dict[str, Any], requested: int, preserve_exact_text: bool = False
) -> list[dict[str, str]]:
    raw = data.get("candidates", data.get("variants", []))
    if not isinstance(raw, list):
        raise ValueError("Generator JSON must contain a candidates array.")
    result: list[dict[str, str]] = []
    seen: set[str] = set()
    for item in raw:
        raw_text = item.get("text", "") if isinstance(item, dict) else item
        text = str(raw_text) if preserve_exact_text else str(raw_text).strip()
        normalized = normalize_text(text)
        key = text if preserve_exact_text else normalized
        # Some generations emit the control sentinel as a candidate string
        # instead of setting the top-level cannot_rewrite flag. Never store it.
        if normalized in {"cannot rewrite", "cannot_rewrite"}:
            continue
        if not text.strip() or key in seen:
            continue
        seen.add(key)
        style = str(item.get("style", "")) if isinstance(item, dict) else ""
        result.append({"text": text, "style": style})
        if len(result) >= requested:
            break
    return result


def source_anchor_check(candidate_text: str, required_terms: list[str]) -> dict[str, Any]:
    """Deterministic exact-phrase gate for operator-specified meaning anchors."""
    normalized_candidate = " " + normalize_text(candidate_text) + " "
    terms = [
        (str(term).strip(), normalize_text(term))
        for term in required_terms if str(term).strip() and normalize_text(term)
    ]
    missing = [
        original for original, normalized in terms
        if (" " + normalized + " ") not in normalized_candidate
    ]
    return {
        "required_terms": [original for original, _ in terms],
        "missing_required_terms": missing,
        "passed": len(missing) == 0 if terms else None,
        "gate_type": "operator_supplied_exact_phrase_presence",
    }


def source_mark_gate(source_text: str, candidate_text: str) -> dict[str, Any]:
    """Conservatively require marked Hebrew letters and their marks to stay in order.

    The signature contains each Hebrew letter that carries at least one Hebrew
    combining mark, paired with the exact ordered marks attached to it. This
    catches dropped or rearranged niqqud/ta'amim. It is a formatting-preservation
    check only; it does not verify meaning, spelling elsewhere, or correctness.
    """
    def marked_letters(value: str) -> list[tuple[str, str]]:
        result: list[tuple[str, str]] = []
        current_letter_index: int | None = None
        for char in str(value):
            if "\u05d0" <= char <= "\u05ea":
                result.append((char, ""))
                current_letter_index = len(result) - 1
                continue
            if "\u0591" <= char <= "\u05c7" and unicodedata.category(char).startswith("M"):
                if current_letter_index is not None:
                    letter, marks = result[current_letter_index]
                    result[current_letter_index] = (letter, marks + char)
                continue
            # Combining marks must attach directly to their base letter.
            if not (unicodedata.category(char).startswith("M")):
                current_letter_index = None
        return [item for item in result if item[1]]

    source_signature = marked_letters(source_text)
    candidate_signature = marked_letters(candidate_text)
    applicable = bool(source_signature)
    missing = list(source_signature)
    extras = list(candidate_signature)
    # Remove exact ordered occurrences to give a useful diagnostic as well as
    # a strict pass/fail result. Full sequence equality is the actual gate.
    if source_signature == candidate_signature:
        missing = []
        extras = []
    else:
        remaining = list(candidate_signature)
        missing = []
        for item in source_signature:
            if item in remaining:
                remaining.remove(item)
            else:
                missing.append(item)
        extras = remaining
    return {
        "applicable": applicable,
        "passed": (source_signature == candidate_signature) if applicable else True,
        "source_marked_letter_count": len(source_signature),
        "candidate_marked_letter_count": len(candidate_signature),
        "missing_mark_clusters": [
            {"letter": letter, "marks": marks} for letter, marks in missing
        ],
        "extra_mark_clusters": [
            {"letter": letter, "marks": marks} for letter, marks in extras
        ],
        "gate_type": "ordered_hebrew_marked_letter_signature",
    }


def source_letter_sequence_gate(source_text: str, candidate_text: str) -> dict[str, Any]:
    """Require the complete Hebrew consonant sequence to remain unchanged.

    This intentionally strict gate catches substitutions or omissions that are
    outside a short operator-supplied anchor list. It ignores punctuation,
    spacing and vowel/cantillation marks (the latter have their own gate).
    It is a lexical-identity check, not a semantic verifier.
    """
    def hebrew_letters(value: str) -> list[str]:
        normalized = unicodedata.normalize("NFKC", str(value))
        return [
            char for char in normalized
            if 0x05D0 <= ord(char) <= 0x05EA
        ]

    source_letters = hebrew_letters(source_text)
    candidate_letters = hebrew_letters(candidate_text)
    mismatch = None
    for index, (source_char, candidate_char) in enumerate(
        zip(source_letters, candidate_letters)
    ):
        if source_char != candidate_char:
            mismatch = index
            break
    if mismatch is None and len(source_letters) != len(candidate_letters):
        mismatch = min(len(source_letters), len(candidate_letters))

    return {
        "applicable": bool(source_letters),
        "passed": source_letters == candidate_letters if source_letters else True,
        "source_letter_count": len(source_letters),
        "candidate_letter_count": len(candidate_letters),
        "first_mismatch_index": mismatch,
        "source_excerpt": "".join(source_letters[max(0, (mismatch or 0) - 8):(mismatch or 0) + 16]) if mismatch is not None else "",
        "candidate_excerpt": "".join(candidate_letters[max(0, (mismatch or 0) - 8):(mismatch or 0) + 16]) if mismatch is not None else "",
        "gate_type": "ordered_hebrew_letter_sequence",
    }


def source_exact_text_gate(source_text: str, candidate_text: str) -> dict[str, Any]:
    """Require byte-for-byte-equivalent Unicode text for strict source trials."""
    source = str(source_text)
    candidate = str(candidate_text)
    mismatch = None
    for index, (left, right) in enumerate(zip(source, candidate)):
        if left != right:
            mismatch = index
            break
    if mismatch is None and len(source) != len(candidate):
        mismatch = min(len(source), len(candidate))
    return {
        "applicable": bool(source),
        "passed": source == candidate if source else True,
        "source_char_count": len(source),
        "candidate_char_count": len(candidate),
        "first_mismatch_index": mismatch,
        "gate_type": "exact_unicode_text",
    }


def build_generation_prompt(
    source_text: str,
    domain: str,
    context: str,
    memory: list[str],
    count: int,
    required_terms: list[str] | None = None,
    strict_source_fidelity: bool = False,
) -> str:
    exact_source_memory = any(item == source_text for item in memory)
    payload = {
        "domain": domain,
        "context_supplied_by_user": context,
        "source_text_to_rewrite": source_text,
        "number_of_variants": count,
        "required_source_phrases": list(required_terms or []),
        "exact_source_preservation_mode": exact_source_memory,
        "strict_source_fidelity_mode": bool(strict_source_fidelity),
        "strict_source_fidelity_rule": (
            "Return source_text_to_rewrite exactly as provided, with no changes to letters, marks, order, wording, or punctuation, or abstain with an empty candidates array."
            if strict_source_fidelity else ""
        ),
        "preserve_hebrew_niqqud_and_taamim": bool(
            re.search(r"[\\u0591-\\u05C7]", source_text)
        ),
        "previous_human_approved_versions_of_this_exact_source": memory,
        "source_faithfulness_rule": (
            "Every required_source_phrase must appear unchanged and contiguously in every candidate. "
            "Do not replace these phrases with synonyms, alter their morphology, or remove them. "
            "Do not add a question, claim, explanation, or clause absent from the source. "
            "If the requirements cannot all be met, return an empty candidates array. " +
            ("In strict source-fidelity mode, do not paraphrase: return an exact copy of the source or abstain." if strict_source_fidelity else "")
        ),
        "memory_rule": (
            "Use approved versions only as examples of human-approved source-faithful wording. "
            "Do not treat them as additional source facts. "
            + (
                "The approved memory is an exact copy of this source. Return that exact text only, "
                "without adding questions or clauses, or abstain with no candidates."
                if exact_source_memory
                else "Do not add any content that is not supported by the source text."
            )
        ),
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def build_review_prompt(source_text: str, candidates: list[dict[str, str]]) -> str:
    payload = {
        "source_text": source_text,
        "candidate_variants": [
            {"index": index, "text": item["text"]}
            for index, item in enumerate(candidates)
        ],
        "task": "Check each candidate against the source. Do not rewrite it.",
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


class GimmelSentenceScorer:
    """Optional Gimmel masked-LM sentence fluency score.

    This is a language-likelihood signal only. It is not a semantic or factual
    verifier and must never approve or reject a candidate automatically.
    """

    def __init__(self, model_dir: Path | str, batch_size: int = 24) -> None:
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer

        root = Path(model_dir)
        info_path = next(root.rglob("model_info.json"), None)
        model_path = next(root.rglob("model.onnx"), None)
        tokenizer_path = next(root.rglob("tokenizer.json"), None)
        if not all((info_path, model_path, tokenizer_path)):
            raise FileNotFoundError(
                "Gimmel package requires model_info.json, model.onnx and tokenizer.json."
            )
        self.np = np
        self.info = json.loads(info_path.read_text(encoding="utf-8"))
        self.tokenizer = Tokenizer.from_file(str(tokenizer_path))
        self.session = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
        self.batch_size = int(batch_size)
        self.cls_id = int(self.info["cls_id"])
        self.sep_id = int(self.info["sep_id"])
        self.mask_id = int(self.info["mask_id"])
        self.unk_id = int(self.info["unk_id"])
        self.max_len = int(self.info.get("max_len", 512))
        input_names = {x.name for x in self.session.get_inputs()}
        if input_names != {"input_ids", "attention_mask", "positions", "cand_ids"}:
            raise RuntimeError(f"Unexpected Gimmel ONNX input names: {sorted(input_names)}")
        output_names = {x.name for x in self.session.get_outputs()}
        if "cand_logp" not in output_names:
            raise RuntimeError("Gimmel ONNX model does not expose cand_logp.")

    def score(self, text: str) -> dict[str, float | int]:
        ids = self.tokenizer.encode(str(text), add_special_tokens=False).ids
        if not ids:
            raise ValueError("Cannot score an empty sentence.")
        full = [self.cls_id] + list(ids) + [self.sep_id]
        if len(full) > self.max_len:
            raise ValueError(
                f"Sentence has {len(full)} model tokens; Gimmel maximum is {self.max_len}."
            )
        positions = list(range(1, len(full) - 1))
        total = 0.0
        for start in range(0, len(positions), self.batch_size):
            part = positions[start : start + self.batch_size]
            batch_ids = []
            candidate_ids = []
            for position in part:
                masked = list(full)
                candidate_ids.append(full[position])
                masked[position] = self.mask_id
                batch_ids.append(masked)
            n = len(part)
            feeds = {
                "input_ids": self.np.asarray(batch_ids, dtype=self.np.int64),
                "attention_mask": self.np.ones((n, len(full)), dtype=self.np.int64),
                "positions": self.np.asarray([[p] for p in part], dtype=self.np.int64),
                "cand_ids": self.np.asarray([[[x]] for x in candidate_ids], dtype=self.np.int64),
            }
            values = self.session.run(["cand_logp"], feeds)[0]
            total += sum(float(values[index, 0, 0]) for index in range(n))
        return {
            "pll_sum": round(total, 6),
            "pll_mean": round(total / max(1, len(ids)), 6),
            "subword_tokens": len(ids),
        }


def create_sentence_proposals(
    store: SentenceStore,
    client: ChatClient,
    source_text: str,
    domain: str = "general_hebrew",
    source_ref: str = "",
    context: str = "",
    count: int = 4,
    gimmel_scorer: GimmelSentenceScorer | None = None,
    reviewer: ChatClient | None = None,
    required_terms: list[str] | None = None,
    strict_source_fidelity: bool = False,
) -> dict[str, Any]:
    strict_source_fidelity = strict_fidelity_for_domain(
        domain, explicitly_requested=bool(strict_source_fidelity)
    )
    source_text = str(source_text)
    if not source_text.strip():
        raise ValueError("Source text is required.")
    if not strict_source_fidelity:
        source_text = source_text.strip()
    if len(source_text) > MAX_SOURCE_CHARS:
        raise ValueError(f"Source text is too long; maximum is {MAX_SOURCE_CHARS} characters.")
    if not 2 <= int(count) <= MAX_VARIANTS:
        raise ValueError(f"Variant count must be between 2 and {MAX_VARIANTS}.")

    source_id = store.get_or_create_source(source_text, domain, source_ref, context)
    memory = store.approved_memory(source_id)
    generated_raw = client.complete(
        GENERATION_SYSTEM,
        build_generation_prompt(
            source_text, domain, context, memory, int(count),
            required_terms=list(required_terms or []),
            strict_source_fidelity=bool(strict_source_fidelity),
        ),
        temperature=0.45,
    )
    generated = parse_json_object(generated_raw)
    candidates = _candidate_rows(
        generated, int(count), preserve_exact_text=bool(strict_source_fidelity)
    )
    if generated.get("cannot_rewrite") or not candidates:
        return {
            "status": "no_candidates",
            "source_id": source_id,
            "note": str(generated.get("note", "The generator did not offer safe variants.")),
            "saved_ids": [],
        }

    blocked_candidates: list[dict[str, Any]] = []
    if strict_source_fidelity:
        exact_candidates: list[dict[str, Any]] = []
        for candidate_index, item in enumerate(candidates):
            gate = evaluate_source_preservation(source_text, item["text"])
            if gate["passed"]:
                item["source_preservation_output_gate"] = gate
                exact_candidates.append(item)
            else:
                blocked_candidates.append({
                    "candidate_index": candidate_index,
                    "failure_reasons": gate["failure_reasons"],
                    "first_mismatch_index": gate["first_mismatch_index"],
                    "source_mismatch_character": gate["source_mismatch_character"],
                    "candidate_mismatch_character": gate["candidate_mismatch_character"],
                })
        candidates = exact_candidates
        if not candidates:
            return {
                "status": "source_preservation_gate_blocked",
                "source_id": source_id,
                "candidate_count": 0,
                "generated_candidate_count": len(blocked_candidates),
                "output_gate": {
                    "mode": "exact_source_preservation",
                    "passed_candidate_count": 0,
                    "blocked_candidate_count": len(blocked_candidates),
                    "auto_approved": False,
                    "human_approval_required": True,
                },
                "blocked_candidates": blocked_candidates,
                "saved_ids": [],
            }

    review_client = reviewer or client
    # A second object pointing to the same configured model is still self-review.
    # Distinct model names are a conservative configuration-level proxy for a
    # separate reviewer; they do not prove statistical or architectural independence.
    review_is_separate_model = bool(
        reviewer is not None
        and str(getattr(reviewer, "model", "")).strip().casefold()
        != str(getattr(client, "model", "")).strip().casefold()
    )
    review_data: dict[str, Any] = {}
    try:
        review_raw = review_client.complete(
            REVIEW_SYSTEM,
            build_review_prompt(source_text, candidates),
            temperature=0.05,
        )
        review_data = parse_json_object(review_raw)
    except Exception as exc:
        review_data = {
            "review_error": f"{type(exc).__name__}: {exc}",
            "review_status": "unavailable",
        }

    reviews = review_data.get("reviews", [])
    if not isinstance(reviews, list):
        reviews = []
    review_by_index = {
        int(row.get("index", -1)): row
        for row in reviews
        if isinstance(row, dict) and str(row.get("index", "")).lstrip("-").isdigit()
    }

    for index, item in enumerate(candidates):
        gate_results: dict[str, dict[str, Any]] = {
            "source_anchor_gate": source_anchor_check(
                item["text"], list(required_terms or [])
            ),
            "source_mark_gate": source_mark_gate(source_text, item["text"]),
        }
        if strict_source_fidelity:
            gate_results["source_preservation_output_gate"] = item[
                "source_preservation_output_gate"
            ]
            gate_results["source_letter_sequence_gate"] = source_letter_sequence_gate(
                source_text, item["text"]
            )
            gate_results["source_exact_text_gate"] = source_exact_text_gate(
                source_text, item["text"]
            )
        mechanical_gate_failures = [
            name for name, result in gate_results.items()
            if result.get("passed") is False
        ]
        item["review"] = {
            **review_by_index.get(index, {}),
            **gate_results,
            "mechanical_gates_passed": not mechanical_gate_failures,
            "mechanical_gate_failures": mechanical_gate_failures,
            "review_status": "model_review_only" if index in review_by_index else "unavailable",
            "reviewer_model": review_client.model,
            "review_is_separate_model": review_is_separate_model,
            "model_review_role": (
                "separate_model_advisory"
                if review_is_separate_model
                else "generator_self_review_advisory"
            ),
            "strict_source_fidelity": bool(strict_source_fidelity),
            "approval_scope": (
                "exact_source_preservation_only"
                if strict_source_fidelity else "human_review_required"
            ),
            "human_approval_required": True,
        }
        if gimmel_scorer is not None:
            try:
                item["gimmel_score"] = gimmel_scorer.score(item["text"])
            except Exception as exc:
                item["gimmel_score"] = {
                    "scoring_error": f"{type(exc).__name__}: {exc}"
                }

    saved_ids = store.add_proposals(source_id, candidates, client.model)
    return {
        "status": "proposals_saved_for_human_review",
        "source_id": source_id,
        "candidate_count": len(candidates),
        "output_gate": {
            "mode": "exact_source_preservation" if strict_source_fidelity else "paraphrase",
            "passed_candidate_count": len(candidates) if strict_source_fidelity else None,
            "blocked_candidate_count": len(blocked_candidates),
            "auto_approved": False,
            "human_approval_required": True,
        },
        "blocked_candidates": blocked_candidates,
        "saved_ids": saved_ids,
        "approved_memory_examples_used": len(memory),
        "strict_source_fidelity": bool(strict_source_fidelity),
        "generator_model": client.model,
        "reviewer_model": review_client.model,
        "review_is_separate_model": review_is_separate_model,
        "review_note": (
            "The model review is advisory, not proof of meaning preservation. "
            "It is not treated as a separate model unless a different model name is configured. "
            "No candidate was automatically approved."
        ),
    }


def _print_rows(rows: list[dict[str, Any]]) -> None:
    for row in rows:
        print(
            f'#{row["id"]} | {row["status"]} | v{row["version"]} | '
            f'{row["domain"]} | {row["variant_text"]}'
        )
        if row.get("review_json"):
            try:
                review = json.loads(row["review_json"])
                print("   model-review:", json.dumps(review, ensure_ascii=False))
            except Exception:
                pass


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path("data/sentence_memory.sqlite3"))
    sub = parser.add_subparsers(dest="command", required=True)

    propose = sub.add_parser("propose", help="Generate and store sentence variations for human review.")
    propose.add_argument("--text", required=True)
    propose.add_argument("--domain", default="general_hebrew")
    propose.add_argument("--source-ref", default="")
    propose.add_argument("--context", default="")
    propose.add_argument(
        "--required-term", action="append", default=[],
        help="Exact source phrase that must remain in each approved candidate; repeat as needed.",
    )
    propose.add_argument("--count", type=int, default=4)
    propose.add_argument("--endpoint", default=DEFAULT_ENDPOINT)
    propose.add_argument("--model", default=DEFAULT_MODEL)
    propose.add_argument("--allow-remote", action="store_true")
    propose.add_argument("--review-endpoint", default=None)
    propose.add_argument("--review-model", default=None)
    propose.add_argument("--review-allow-remote", action="store_true")
    propose.add_argument("--gimmel-dir", type=Path, default=None)
    propose.add_argument(
        "--strict-source-fidelity",
        action="store_true",
        help="Require exact source text or abstention; no wording, punctuation, or mark changes.",
    )

    approve = sub.add_parser("approve", help="Human-approve one pending variant.")
    approve.add_argument("--id", type=int, required=True)
    approve.add_argument("--approved-by", required=True)
    approve.add_argument("--note", default="")

    reject = sub.add_parser("reject", help="Human-reject one pending variant.")
    reject.add_argument("--id", type=int, required=True)
    reject.add_argument("--rejected-by", required=True)
    reject.add_argument("--reason", default="")

    listing = sub.add_parser("list", help="List variants and their review status.")
    listing.add_argument("--status", choices=("pending", "approved", "rejected", "all"), default="pending")
    listing.add_argument("--limit", type=int, default=100)

    export = sub.add_parser("export", help="Export only human-approved variants to JSONL.")
    export.add_argument("--output", type=Path, required=True)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    store = SentenceStore(args.db)

    if args.command == "propose":
        client = OpenAICompatibleClient(
            endpoint=args.endpoint, model=args.model, allow_remote=args.allow_remote
        )
        scorer = GimmelSentenceScorer(args.gimmel_dir) if args.gimmel_dir else None
        reviewer = None
        if args.review_endpoint or args.review_model:
            reviewer = OpenAICompatibleClient(
                endpoint=args.review_endpoint or args.endpoint,
                model=args.review_model or args.model,
                allow_remote=args.review_allow_remote,
            )
        strict_mode = strict_fidelity_for_domain(
            args.domain, explicitly_requested=args.strict_source_fidelity
        )
        result = create_sentence_proposals(
            store, client, args.text, args.domain, args.source_ref, args.context,
            args.count, scorer, reviewer, args.required_term,
            strict_source_fidelity=strict_mode,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "approve":
        store.decide(args.id, True, args.approved_by, args.note)
        print(json.dumps({"id": args.id, "status": "approved"}, ensure_ascii=False))
        return 0

    if args.command == "reject":
        store.decide(args.id, False, args.rejected_by, args.reason)
        print(json.dumps({"id": args.id, "status": "rejected"}, ensure_ascii=False))
        return 0

    if args.command == "list":
        _print_rows(store.list_variants(args.status, args.limit))
        return 0

    if args.command == "export":
        count = store.export_approved(args.output)
        print(json.dumps({"exported_approved_variants": count, "output": str(args.output)}))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
