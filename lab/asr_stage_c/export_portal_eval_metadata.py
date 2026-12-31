#!/usr/bin/env python3
"""Metadata-only Portal Eval exporter. Never opens audio URLs or persists transcript text."""
from __future__ import annotations

import argparse
import json
import os
import time
from collections import Counter
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

DEFAULT_DATASET = "portal-daf-yomi/daf-yomi-whisper-talmud-reading-1"
IDENTITY_FIELDS = (
    "source", "source_id", "entry_id", "source_entry_id", "recording_id",
    "recording_hash", "source_audio_sha256", "audio_sha256", "lesson_id",
    "daf", "seek", "duration", "quality_score", "number_of_segments",
)


class ExportBlocked(RuntimeError):
    def __init__(self, code, message, status=None, retry_after=None):
        super().__init__(message)
        self.code, self.status, self.retry_after = code, status, retry_after


def get_json(url, token, timeout):
    req = Request(url, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/json",
        "User-Agent": "torah-editor-portal-eval-metadata-audit/1.0",
    })
    try:
        with urlopen(req, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
        if not isinstance(data, dict):
            raise ExportBlocked("invalid_json_shape", "Expected JSON object.")
        return data
    except HTTPError as exc:
        retry = exc.headers.get("Retry-After") if exc.headers else None
        if exc.code == 429:
            raise ExportBlocked("http_429_rate_limited", "HTTP 429; stopped without retry. Respect Retry-After.", 429, retry) from exc
        if exc.code in (401, 403):
            raise ExportBlocked("http_access_not_granted", f"HTTP {exc.code}; configured credential not authorized.", exc.code, retry) from exc
        raise ExportBlocked("http_request_failed", f"HTTP {exc.code}; stopped.", exc.code, retry) from exc
    except (URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ExportBlocked("network_or_parse_error", f"{type(exc).__name__}; stopped without retry.") from exc


def extract_record(item, dataset, revision, config, split):
    row = item.get("row") if isinstance(item.get("row"), dict) else {}
    meta = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}
    values = {}
    for key in IDENTITY_FIELDS:
        value = row.get(key)
        if key == "lesson_id" and value in (None, ""):
            value = meta.get("lesson_id") or meta.get("id")
        elif value in (None, ""):
            value = meta.get(key)
        if value is None or isinstance(value, (str, int, float, bool)):
            if value not in (None, ""):
                values[key] = value
    row_record_id = row.get("id")
    if row_record_id is not None and not isinstance(row_record_id, (str, int, float, bool)):
        row_record_id = None
    row_index = item.get("row_idx")
    if not isinstance(row_index, int):
        raise ExportBlocked("row_index_missing", "Dataset Viewer row index missing.")

    # Mirror identity fields at the top level and under metadata so the existing
    # audit_portal_source_overlap.py can consume this JSONL without an adapter.
    nested_identity = {
        key: value for key, value in values.items()
        if key != "lesson_id"
    }
    if "lesson_id" in values:
        nested_identity["id"] = values["lesson_id"]
    record = {
        "dataset": dataset,
        "dataset_revision": revision,
        "config": config,
        "original_split": split,
        "row_index": row_index,
        "id": row_record_id,
        "row_record_id": row_record_id,
        "identity": values,
        "identity_field_names": sorted(values),
        "metadata_field_names": sorted(k for k in meta if k in set(IDENTITY_FIELDS) | {"id"}),
        "metadata": nested_identity,
        "identity_status": (
            "identity_fields_present_pending_crosswalk"
            if any(values.get(k) for k in ("source", "source_id", "recording_id"))
            else "missing_source_recording_identity"
        ),
    }
    for key, value in values.items():
        if key != "lesson_id":
            record[key] = value
    return record

def report_for(records, expected, config, rev_start, rev_end, status, error=None):
    idx = [r["row_index"] for r in records]
    unique = set(idx)
    missing = sorted(set(range(expected)) - unique)
    groups, basis, no_identity = set(), Counter(), 0
    for rec in records:
        ident = rec["identity"]
        group = next(((k, str(ident[k]).strip().casefold()) for k in
                      ("source_id", "recording_id", "lesson_id", "source")
                      if ident.get(k) not in (None, "")), None)
        if group is None:
            no_identity += 1
        else:
            groups.add(group)
            basis[group[0]] += 1
    out = {
        "status": status, "dataset": DEFAULT_DATASET, "split": "eval", "config": config,
        "dataset_revision_start": rev_start, "dataset_revision_end": rev_end,
        "revision_stable_during_export": bool(rev_start and rev_end and rev_start == rev_end),
        "expected_rows": expected, "rows_received": len(records),
        "unique_row_indexes": len(unique), "missing_row_count": len(missing),
        "missing_row_indexes": missing,
        "duplicate_row_indexes": sorted(k for k, n in Counter(idx).items() if n > 1),
        "provisional_identity_group_count": len(groups),
        "provisional_identity_group_basis_counts": dict(basis),
        "rows_without_identity_fields": no_identity,
        "audio_bytes_requested": False, "audio_files_saved": False,
        "transcript_content_saved": False, "raw_dataset_rows_saved": False,
        "metadata_only_manifest": True,
        "note": "Only whitelisted identity metadata is persisted. Transcript fields and signed audio URLs in API row responses are discarded in memory; no audio URL is opened. Group counts are provisional, not proof of independent recordings.",
    }
    if error:
        out["blocking_error"] = {
            "code": error.code, "message": str(error),
            "http_status": error.status, "retry_after": error.retry_after,
        }
    return out


def write_outputs(outdir, records, report):
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "portal_eval_identity_metadata.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in records),
        encoding="utf-8",
    )
    (outdir / "portal_eval_export_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def run(args):
    records, config, rev_start, rev_end = [], args.config, None, None
    token = os.environ.get("HF_TOKEN", "").strip()
    try:
        if not token:
            raise ExportBlocked("missing_hf_token", "HF_TOKEN missing; no anonymous or alternate access.")
        encoded = quote(args.dataset, safe="/")
        rev_start = get_json(f"https://huggingface.co/api/datasets/{encoded}", token, args.timeout).get("sha")
        if not rev_start:
            raise ExportBlocked("missing_revision", "Hub did not return a dataset revision SHA.")
        base = "https://datasets-server.huggingface.co/"
        splits = get_json(base + "splits?" + urlencode({"dataset": args.dataset}), token, args.timeout)
        candidates = [x for x in splits.get("splits", [])
                      if x.get("split") == args.split and
                      (not config or x.get("config") == config)]
        configs = sorted({x.get("config") for x in candidates if x.get("config")})
        if len(configs) != 1:
            raise ExportBlocked("split_config_not_unique", f"Expected one config for {args.split}; found {configs}.")
        config = configs[0]
        size = get_json(base + "size?" + urlencode({"dataset": args.dataset}), token, args.timeout)
        matches = [x for x in size.get("size", {}).get("splits", [])
                   if x.get("config") == config and x.get("split") == args.split]
        if len(matches) != 1 or not isinstance(matches[0].get("num_rows"), int):
            raise ExportBlocked("split_row_count_unavailable", "No exact row count returned for selected split.")
        total = matches[0]["num_rows"]
        if total != args.expected_rows:
            raise ExportBlocked("unexpected_eval_row_count", f"Expected {args.expected_rows}, Hub reports {total}.")
        offset = 0
        while offset < total:
            length = min(100, total - offset)
            params = {"dataset": args.dataset, "config": config, "split": args.split,
                      "offset": offset, "length": length}
            page = get_json(base + "rows?" + urlencode(params), token, args.timeout)
            if page.get("num_rows_total") != total or not isinstance(page.get("rows"), list) or len(page["rows"]) != length:
                raise ExportBlocked("incomplete_or_changed_page", f"Unexpected page at offset {offset}.")
            for item in page["rows"]:
                rec = extract_record(item, args.dataset, rev_start, config, args.split)
                if not 0 <= rec["row_index"] < total:
                    raise ExportBlocked("row_index_out_of_range", "Viewer returned an out-of-range row index.")
                records.append(rec)
            offset += length
            write_outputs(args.output_dir, records, report_for(
                records, total, config, rev_start, None, "partial_metadata_export"))
            if offset < total:
                time.sleep(args.page_delay_seconds)
        rev_end = get_json(f"https://huggingface.co/api/datasets/{encoded}", token, args.timeout).get("sha")
        if rev_start != rev_end:
            raise ExportBlocked("dataset_revision_changed", "Dataset revision changed during export.")
        if len(records) != total or {r["row_index"] for r in records} != set(range(total)):
            raise ExportBlocked("row_coverage_incomplete", "Not all Eval row indexes were received exactly once.")
        write_outputs(args.output_dir, records, report_for(
            records, total, config, rev_start, rev_end,
            "complete_metadata_export_no_audio_no_transcript"))
        return 0
    except ExportBlocked as exc:
        write_outputs(args.output_dir, records, report_for(
            records, args.expected_rows, config, rev_start, rev_end,
            "blocked_incomplete_metadata_export", exc))
        print(json.dumps(report_for(
            records, args.expected_rows, config, rev_start, rev_end,
            "blocked_incomplete_metadata_export", exc), ensure_ascii=False, indent=2))
        return 2


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dataset", default=DEFAULT_DATASET)
    p.add_argument("--split", default="eval")
    p.add_argument("--config")
    p.add_argument("--expected-rows", type=int, default=437)
    p.add_argument("--page-delay-seconds", type=float, default=3.0)
    p.add_argument("--timeout", type=int, default=45)
    p.add_argument("--output-dir", type=Path, default=Path("portal_eval_metadata_export"))
    a = p.parse_args()
    if a.expected_rows < 1 or not 0 <= a.page_delay_seconds <= 30 or not 5 <= a.timeout <= 120:
        p.error("invalid expected rows, page delay or timeout")
    return run(a)


if __name__ == "__main__":
    raise SystemExit(main())
