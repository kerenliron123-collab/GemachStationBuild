#!/usr/bin/env python3
"""Export Portal Eval identity metadata through Parquet column projection only.

The reader requests only identity columns from the Parquet row groups. It verifies
HTTP Range support before opening a shard and never reads audio or transcript
columns. A 429 is a stop condition; no retries or alternate access paths are used.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
from collections import Counter
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

DEFAULT_DATASET = "portal-daf-yomi/daf-yomi-whisper-talmud-reading-1"
PARQUET_BRANCH = "refs/convert/parquet"
IDENTITY_FIELDS = (
    "source", "source_id", "entry_id", "source_entry_id", "recording_id",
    "recording_hash", "source_audio_sha256", "audio_sha256", "lesson_id",
    "daf", "creator", "seek", "duration", "quality_score", "number_of_segments",
)
META_FIELDS = IDENTITY_FIELDS + ("id",)
FORBIDDEN_COLUMNS = {"audio", "transcript", "text", "transcription"}


class ExportBlocked(RuntimeError):
    def __init__(self, code, message, status=None, retry_after=None):
        super().__init__(message)
        self.code, self.status, self.retry_after = code, status, retry_after


def get_json(url, token, timeout):
    request = Request(url, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/json",
        "User-Agent": "torah-editor-portal-eval-metadata-audit/1.0",
    })
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
        if not isinstance(payload, dict):
            raise ExportBlocked("invalid_json_shape", "Expected JSON object from Hub API.")
        return payload
    except HTTPError as exc:
        retry = exc.headers.get("Retry-After") if exc.headers else None
        if exc.code == 429:
            raise ExportBlocked("http_429_rate_limited", "HTTP 429; stopped without retry. Respect Retry-After.", 429, retry) from exc
        if exc.code in (401, 403):
            raise ExportBlocked("http_access_not_granted", f"HTTP {exc.code}; configured credential not authorized.", exc.code, retry) from exc
        raise ExportBlocked("http_request_failed", f"HTTP {exc.code}; stopped.", exc.code, retry) from exc
    except (URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ExportBlocked("network_or_parse_error", f"{type(exc).__name__}; stopped without retry.") from exc


def dataset_revision(dataset, revision, token, timeout):
    repo = quote(dataset, safe="/")
    ref = quote(revision, safe="")
    info = get_json(f"https://huggingface.co/api/datasets/{repo}/revision/{ref}", token, timeout)
    sha = info.get("sha")
    if not isinstance(sha, str) or not sha:
        raise ExportBlocked("missing_dataset_revision", f"Hub did not return a SHA for {revision}.")
    return sha


def select_eval_config(splits_payload, split, requested_config=None):
    matches = [
        item for item in splits_payload.get("splits", [])
        if item.get("split") == split and
        (not requested_config or item.get("config") == requested_config)
    ]
    configs = sorted({item.get("config") for item in matches if item.get("config")})
    if len(configs) != 1:
        raise ExportBlocked("split_config_not_unique", f"Expected one config for {split}; found {configs}.")
    return configs[0]


def expected_split_rows(size_payload, config, split):
    matches = [
        item for item in size_payload.get("size", {}).get("splits", [])
        if item.get("config") == config and item.get("split") == split
    ]
    if len(matches) != 1 or not isinstance(matches[0].get("num_rows"), int):
        raise ExportBlocked("split_row_count_unavailable", "No exact row count for selected split.")
    return int(matches[0]["num_rows"])


def select_identity_columns(top_level_fields, nested_metadata_fields):
    """Return only top-level identity columns and selected metadata struct leaves."""
    top = set(top_level_fields)
    nested = set(nested_metadata_fields)
    selected = [name for name in IDENTITY_FIELDS if name in top]
    if "id" in top:
        selected.append("id")
    selected.extend(
        "metadata." + name for name in META_FIELDS if name in nested
    )
    selected = list(dict.fromkeys(selected))
    if not selected:
        raise ExportBlocked("no_identity_columns", "Parquet schema has no recognized identity metadata fields.")
    if any(column.split(".", 1)[0].casefold() in FORBIDDEN_COLUMNS for column in selected):
        raise ExportBlocked("forbidden_column_projection", "Projection attempted to include audio or text content.")
    return selected


def verify_range_support(url, token, timeout):
    request = Request(url, headers={
        "Authorization": "Bearer " + token,
        "Range": "bytes=0-0",
        "Accept-Encoding": "identity",
        "User-Agent": "torah-editor-portal-eval-metadata-audit/1.0",
    })
    try:
        with urlopen(request, timeout=timeout) as response:
            status = getattr(response, "status", response.getcode())
            content_range = response.headers.get("Content-Range", "")
            response.read(1)
        if status != 206 or not re.match(r"^bytes 0-0/[0-9]+$", content_range):
            raise ExportBlocked(
                "http_range_not_supported",
                "Parquet endpoint did not honor a one-byte HTTP Range request; shard not opened.",
            )
    except HTTPError as exc:
        retry = exc.headers.get("Retry-After") if exc.headers else None
        if exc.code == 429:
            raise ExportBlocked("http_429_rate_limited", "HTTP 429 during Range probe; stopped without retry.", 429, retry) from exc
        if exc.code in (401, 403):
            raise ExportBlocked("http_access_not_granted", f"HTTP {exc.code} during Range probe.", exc.code, retry) from exc
        raise ExportBlocked("range_probe_failed", f"HTTP {exc.code} during Range probe.", exc.code, retry) from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise ExportBlocked("range_probe_network_error", f"{type(exc).__name__}; stopped without retry.") from exc


def extract_record(row, row_index, dataset, revision, config, split, parquet_filename, row_group, row_in_group):
    metadata = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}
    values = {}
    for key in IDENTITY_FIELDS:
        value = row.get(key)
        if key == "lesson_id" and value in (None, ""):
            value = metadata.get("lesson_id") or metadata.get("id")
        elif value in (None, ""):
            value = metadata.get(key)
        if value is None or isinstance(value, (str, int, float, bool)):
            if value not in (None, ""):
                values[key] = value

    row_record_id = row.get("id")
    if row_record_id is not None and not isinstance(row_record_id, (str, int, float, bool)):
        row_record_id = None

    # This JSONL mirrors the field locations expected by the existing overlap
    # auditor: source/source_id/entry_id at top level and in metadata.
    metadata_for_auditor = {key: value for key, value in values.items() if key != "lesson_id"}
    if "lesson_id" in values:
        metadata_for_auditor["id"] = values["lesson_id"]

    record = {
        "dataset": dataset,
        "dataset_revision": revision,
        "config": config,
        "original_split": split,
        "row_index": row_index,
        "id": row_record_id,
        "row_record_id": row_record_id,
        "parquet_filename": parquet_filename,
        "parquet_row_group": row_group,
        "parquet_row_in_group": row_in_group,
        "identity": values,
        "identity_field_names": sorted(values),
        "metadata": metadata_for_auditor,
        "identity_status": (
            "identity_fields_present_pending_crosswalk"
            if any(values.get(key) for key in ("source", "source_id", "recording_id"))
            else "missing_source_recording_identity"
        ),
    }
    for key, value in values.items():
        if key != "lesson_id":
            record[key] = value
    return record


def identity_group(record):
    values = record.get("identity", {})
    for key in ("source_id", "recording_id", "lesson_id", "source"):
        if values.get(key) not in (None, ""):
            return key, str(values[key]).strip().casefold()
    return None


def build_report(records, expected_rows, config, main_start, main_end, parquet_start, parquet_end,
                 parquet_files, selected_columns, status, error=None, split="eval"):
    indexes = [record["row_index"] for record in records]
    unique = set(indexes)
    missing = sorted(set(range(expected_rows)) - unique)
    duplicates = sorted(key for key, count in Counter(indexes).items() if count > 1)
    groups, group_basis, no_identity = set(), Counter(), 0
    creator_counts = Counter()
    for record in records:
        group = identity_group(record)
        if group is None:
            no_identity += 1
        else:
            groups.add(group)
            group_basis[group[0]] += 1
        creator = record.get("identity", {}).get("creator")
        if isinstance(creator, (str, int, float)) and str(creator).strip():
            creator_counts[str(creator).strip()] += 1
    report = {
        "status": status,
        "dataset": DEFAULT_DATASET,
        "config": config,
        "original_split": split,
        "dataset_revision_main_start": main_start,
        "dataset_revision_main_end": main_end,
        "dataset_revision_parquet_start": parquet_start,
        "dataset_revision_parquet_end": parquet_end,
        "revisions_stable_during_export": bool(
            main_start and main_end and main_start == main_end and
            parquet_start and parquet_end and parquet_start == parquet_end
        ),
        "expected_rows": expected_rows,
        "rows_received": len(records),
        "unique_row_indexes": len(unique),
        "missing_row_count": len(missing),
        "missing_row_indexes": missing,
        "duplicate_row_indexes": duplicates,
        "parquet_files_inspected": parquet_files,
        "parquet_columns_projected": selected_columns,
        "provisional_identity_group_count": len(groups),
        "provisional_identity_group_basis_counts": dict(group_basis),
        "creator_value_counts": dict(sorted(creator_counts.items())),
        "rows_without_identity_fields": no_identity,
        "metadata_only_manifest": True,
        "audio_column_read": False,
        "transcript_or_text_column_read": False,
        "audio_bytes_requested": False,
        "audio_files_saved": False,
        "transcript_content_saved": False,
        "note": (
            "Parquet was opened with verified HTTP Range support. Only selected identity fields "
            "and metadata struct leaves were projected; audio/text columns were not read. "
            "Provisional identity groups are not proof of distinct recordings or split independence."
        ),
    }
    if error:
        report["blocking_error"] = {
            "code": error.code, "message": str(error),
            "http_status": error.status, "retry_after": error.retry_after,
        }
    return report


def write_outputs(outdir, records, report):
    outdir.mkdir(parents=True, exist_ok=True)
    split = str(report.get("original_split") or "eval").strip().casefold()
    if split not in {"train", "eval"}:
        raise ValueError("unsupported split for metadata output filename")
    (outdir / f"portal_{split}_identity_metadata.jsonl").write_text(
        "".join(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\\n" for record in records),
        encoding="utf-8",
    )
    (outdir / f"portal_{split}_export_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\\n",
        encoding="utf-8",
    )

def read_parquet_metadata_rows(files, token, timeout, dataset, revision, config, split, expected_rows):
    try:
        import fsspec
        import pyarrow as pa
        import pyarrow.parquet as pq
    except Exception as exc:
        raise ExportBlocked("parquet_dependencies_missing", f"{type(exc).__name__}: {str(exc)[:200]}") from exc

    headers = {"Authorization": "Bearer " + token}
    filesystem = fsspec.filesystem("http", headers=headers, block_size=262144)
    records, selected_union, offset = [], set(), 0
    file_summaries = []
    for file_item in files:
        url = file_item.get("url")
        filename = file_item.get("filename")
        if not isinstance(url, str) or not isinstance(filename, str):
            raise ExportBlocked("parquet_file_descriptor_invalid", "Parquet API omitted URL or filename.")
        verify_range_support(url, token, timeout)
        try:
            with filesystem.open(url, "rb", block_size=262144) as remote_file:
                parquet = pq.ParquetFile(remote_file)
                schema = parquet.schema_arrow
                top_fields = schema.names
                nested_fields = []
                if "metadata" in top_fields:
                    field_type = schema.field("metadata").type
                    if pa.types.is_struct(field_type):
                        nested_fields = [field.name for field in field_type]
                columns = select_identity_columns(top_fields, nested_fields)
                selected_union.update(columns)
                row_count = parquet.metadata.num_rows
                file_summaries.append({
                    "filename": filename,
                    "rows": row_count,
                    "row_groups": parquet.num_row_groups,
                    "columns_projected": columns,
                    "range_supported": True,
                })
                local_row = 0
                for group_index in range(parquet.num_row_groups):
                    table = parquet.read_row_group(group_index, columns=columns)
                    for in_group_index, row in enumerate(table.to_pylist()):
                        records.append(extract_record(
                            row, offset, dataset, revision, config, split,
                            filename, group_index, in_group_index,
                        ))
                        offset += 1
                        local_row += 1
                if local_row != row_count:
                    raise ExportBlocked("parquet_row_count_mismatch", f"Read count mismatch for shard {filename}.")
        except ExportBlocked:
            raise
        except Exception as exc:
            raise ExportBlocked("parquet_metadata_read_failed", f"{type(exc).__name__} while reading metadata projection from {filename}.") from exc
        if offset > expected_rows:
            raise ExportBlocked("parquet_rows_exceed_expected", "Parquet shards exceed the expected Eval row count.")
    if offset != expected_rows:
        raise ExportBlocked("parquet_rows_incomplete", f"Parquet metadata yielded {offset} rows; expected {expected_rows}.")
    return records, file_summaries, sorted(selected_union)


def run(args):
    records, config = [], args.config
    main_start = main_end = parquet_start = parquet_end = None
    parquet_files, selected_columns = [], []
    token = os.environ.get("HF_TOKEN", "").strip()
    try:
        if not token:
            raise ExportBlocked("missing_hf_token", "HF_TOKEN missing; no anonymous or alternate access.")
        dataset_path = quote(args.dataset, safe="/")
        main_start = dataset_revision(args.dataset, "main", token, args.timeout)
        parquet_start = dataset_revision(args.dataset, PARQUET_BRANCH, token, args.timeout)
        api = "https://datasets-server.huggingface.co/"
        splits = get_json(api + "splits?" + urlencode({"dataset": args.dataset}), token, args.timeout)
        config = select_eval_config(splits, args.split, args.config)
        size = get_json(api + "size?" + urlencode({"dataset": args.dataset}), token, args.timeout)
        total_rows = expected_split_rows(size, config, args.split)
        if total_rows != args.expected_rows:
            raise ExportBlocked("unexpected_eval_row_count", f"Expected {args.expected_rows}; Hub reports {total_rows}.")
        listing = get_json(api + "parquet?" + urlencode({"dataset": args.dataset}), token, args.timeout)
        if listing.get("partial") is True:
            raise ExportBlocked("parquet_listing_partial", "Dataset Viewer reports a partial Parquet conversion.")
        parquet_files = [
            item for item in listing.get("parquet_files", [])
            if item.get("config") == config and item.get("split") == args.split
        ]
        if not parquet_files:
            raise ExportBlocked("eval_parquet_files_missing", "No Parquet shards returned for the selected Eval split.")
        records, inspected, selected_columns = read_parquet_metadata_rows(
            parquet_files, token, args.timeout, args.dataset,
            parquet_start, config, args.split, total_rows,
        )
        if len(records) != total_rows or {r["row_index"] for r in records} != set(range(total_rows)):
            raise ExportBlocked("row_index_coverage_incomplete", "Parquet export did not cover every Eval row exactly once.")
        main_end = dataset_revision(args.dataset, "main", token, args.timeout)
        parquet_end = dataset_revision(args.dataset, PARQUET_BRANCH, token, args.timeout)
        if main_start != main_end or parquet_start != parquet_end:
            raise ExportBlocked("dataset_revision_changed", "Dataset or Parquet conversion revision changed during export.")
        final = build_report(
            records, total_rows, config, main_start, main_end,
            parquet_start, parquet_end, inspected, selected_columns,
            "complete_metadata_export_no_audio_no_transcript", split=args.split,
        )
        write_outputs(args.output_dir, records, final)
        return 0
    except ExportBlocked as exc:
        report = build_report(
            records, args.expected_rows, config, main_start, main_end,
            parquet_start, parquet_end, parquet_files, selected_columns,
            "blocked_incomplete_metadata_export", exc, split=args.split,
        )
        write_outputs(args.output_dir, records, report)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", default=DEFAULT_DATASET)
    parser.add_argument("--split", default="eval")
    parser.add_argument("--config")
    parser.add_argument("--expected-rows", type=int, default=437)
    parser.add_argument("--timeout", type=int, default=45)
    parser.add_argument("--output-dir", type=Path, default=Path("portal_eval_metadata_export"))
    args = parser.parse_args()
    if args.expected_rows < 1 or not 5 <= args.timeout <= 120:
        parser.error("invalid expected row count or timeout")
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
