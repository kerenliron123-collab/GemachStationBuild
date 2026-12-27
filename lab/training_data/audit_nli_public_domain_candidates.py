#!/usr/bin/env python3
"""Audit NLI catalogue rights metadata for candidate Torah source scans.

This probes catalogue records only. It does not download book scans, transcribe text,
approve any source, create a training dataset, or grant training permission.
"""
from __future__ import annotations

import argparse
import json
import re
import time
import unicodedata
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


class VisibleText(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.title_parts: list[str] = []
        self.in_h1 = 0
        self.skip_depth = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.casefold()
        if tag in {"script", "style", "noscript", "svg"}:
            self.skip_depth += 1
        if tag == "h1" and not self.skip_depth:
            self.in_h1 += 1

    def handle_endtag(self, tag: str) -> None:
        tag = tag.casefold()
        if tag == "h1" and self.in_h1:
            self.in_h1 -= 1
        if tag in {"script", "style", "noscript", "svg"} and self.skip_depth:
            self.skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if self.skip_depth:
            return
        cleaned = data.strip()
        if cleaned:
            self.parts.append(cleaned)
            if self.in_h1:
                self.title_parts.append(cleaned)


def normalise(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", text)).strip()


def classify_page(html: str) -> dict:
    parser = VisibleText()
    parser.feed(html)
    text = normalise(" ".join(parser.parts))
    lower = text.casefold()

    public_domain = ("נחלת הכלל" in text) or ("public domain" in lower)
    free_use = ("שימוש חופשי" in text) or ("free use" in lower)
    noncommercial_only = (
        "שימוש לא מסחרי בלבד" in text
        or "שימוש לא-מסחרי בלבד" in text
        or "non-commercial use only" in lower
        or "noncommercial use only" in lower
    )
    commercial_explicit = (
        "מותר להשתמש בפריט לכל מטרה לרבות שימוש מסחרי" in text
        or ("all uses" in lower and "commercial" in lower)
    )
    attribution_required = (
        "בכל שימוש יש לציין את מקור הפריט בנוסח הבא" in text
        or "credit line" in lower
        or "required attribution" in lower
    )

    if noncommercial_only:
        classification = "public_domain_restricted_noncommercial" if public_domain else "restricted_noncommercial"
    elif public_domain and free_use and commercial_explicit:
        classification = "verified_public_domain_unrestricted"
    elif public_domain:
        classification = "public_domain_scope_unclear"
    else:
        classification = "public_domain_not_verified"

    return {
        "classification": classification,
        "public_domain_label_found": public_domain,
        "free_use_label_found": free_use,
        "commercial_use_explicit": commercial_explicit,
        "noncommercial_only": noncommercial_only,
        "attribution_required": attribution_required,
        "catalogue_title": normalise(" ".join(parser.title_parts)),
        "page_text_sha256": __import__("hashlib").sha256(text.encode("utf-8")).hexdigest(),
    }


def fetch_page(url: str, timeout: int = 30) -> tuple[int, str, str]:
    request = Request(
        url,
        headers={
            "User-Agent": "GemachStation-PublicDomainSourceAudit/1.0",
            "Accept": "text/html,application/xhtml+xml",
        },
    )
    with urlopen(request, timeout=timeout) as response:
        body = response.read().decode("utf-8", errors="replace")
        return int(getattr(response, "status", 200)), response.geturl(), body


def load_candidates(path: Path) -> list[dict]:
    rows = []
    seen = set()
    for line_no, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not raw.strip():
            continue
        row = json.loads(raw)
        candidate_id = row.get("candidate_id")
        if not isinstance(candidate_id, str) or not candidate_id or candidate_id in seen:
            raise ValueError(f"Invalid or duplicate candidate_id at line {line_no}")
        if row.get("expected_rights_class") != "public_domain_unrestricted":
            raise ValueError(f"Unexpected rights expectation at line {line_no}")
        if not row.get("record_url", "").startswith("https://www.nli.org.il/"):
            raise ValueError(f"Non-NLI candidate URL at line {line_no}")
        seen.add(candidate_id)
        rows.append(row)
    if not rows:
        raise ValueError("Candidate list is empty.")
    return rows


def audit(candidates: list[dict], sleep_seconds: float = 0.25) -> dict:
    results = []
    for index, candidate in enumerate(candidates, 1):
        row = {
            "candidate_id": candidate["candidate_id"],
            "domain": candidate["domain"],
            "title_expected": candidate["title"],
            "nli_record_id": candidate["nli_record_id"],
            "record_url": candidate["record_url"],
            "scope": candidate.get("scope"),
            "source_type": candidate.get("source_type"),
            "notes_he": candidate.get("notes_he"),
            "training_authorized": False,
            "dataset_imported": False,
        }
        try:
            status, final_url, html = fetch_page(candidate["record_url"])
            rights = classify_page(html)
            row.update(rights)
            row["http_status"] = status
            row["final_url"] = final_url
            row["record_id_visible_in_page_or_url"] = candidate["nli_record_id"] in (final_url + html)
            row["attribution_expectation_met"] = (
                rights["attribution_required"] if candidate.get("attribution_required") else True
            )
            row["source_content_access_hint"] = any(
                marker in rights.get("catalogue_title", "") + html
                for marker in ("הורדה", "לקריאה מקוונת", "iframe")
            )
            page_has_expected_rights = rights["classification"] == "verified_public_domain_unrestricted"
            row["rights_metadata_verified"] = bool(
                page_has_expected_rights
                and row["record_id_visible_in_page_or_url"]
                and row["attribution_expectation_met"]
            )
            row["status"] = (
                "metadata_verified_candidate_pending_text_and_edition_audit"
                if row["rights_metadata_verified"]
                else "requires_manual_review"
            )
        except (HTTPError, URLError, TimeoutError, UnicodeError, ValueError) as exc:
            row["status"] = "fetch_or_parse_failed"
            row["error"] = f"{type(exc).__name__}: {exc}"
            row["rights_metadata_verified"] = False
        results.append(row)
        print(json.dumps({
            "progress": f"{index}/{len(candidates)}",
            "candidate_id": row["candidate_id"],
            "status": row["status"],
            "classification": row.get("classification"),
        }, ensure_ascii=False), flush=True)
        if sleep_seconds and index < len(candidates):
            time.sleep(sleep_seconds)

    verified = sum(item["rights_metadata_verified"] for item in results)
    restricted = sum(item.get("classification") == "public_domain_restricted_noncommercial" for item in results)
    return {
        "status": "nli_public_domain_candidate_audit_completed",
        "candidate_count": len(candidates),
        "rights_metadata_verified_count": verified,
        "requires_manual_review_count": len(results) - verified,
        "restricted_noncommercial_count": restricted,
        "training_authorized_count": 0,
        "dataset_imported_count": 0,
        "note": (
            "Catalogue rights metadata only. This does not verify the exact textual segment, "
            "edition completeness, image contents, transcription fidelity, chain of title, or "
            "the legal treatment of the intended model-training use. No training authorization "
            "or dataset entry is created."
        ),
        "results": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = audit(load_candidates(args.input))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: report[key] for key in (
        "status", "candidate_count", "rights_metadata_verified_count",
        "requires_manual_review_count", "restricted_noncommercial_count",
        "training_authorized_count", "dataset_imported_count"
    )}, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "nli_public_domain_candidate_audit_completed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
