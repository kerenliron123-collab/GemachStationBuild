#!/usr/bin/env python3
"""Import authorized Portal Gemara audio and create timestamp-aligned <=20s WAV chunks.

This prepares an audio/label manifest only. It never fine-tunes model weights.
No authentication bypass is attempted; HF_TOKEN must belong to an account with access.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import os
import re
from collections import Counter
from pathlib import Path

TIMESTAMP_TOKEN = re.compile(re.escape("<|") + r"\s*(\d+(?:\.\d+)?)\s*" + re.escape("|>"))
DEFAULT_DATASET = "portal-daf-yomi/daf-yomi-whisper-talmud-reading-1"


def sha(value: bytes | str) -> str:
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def parse_timestamp_intervals(
    transcript: str,
    duration: float,
    *,
    max_rounding_seconds: float = 0.5,
    expected_segments: int | None = None,
) -> list[dict]:
    """Extract transcript text between consecutive Whisper timestamp tokens.

    Adjacent end/start tokens contain no text between them and are skipped.
    Non-empty text is accepted only when it has an explicit, valid start/end pair.
    """
    if not isinstance(transcript, str) or not transcript.strip():
        raise ValueError("empty transcript")
    if not math.isfinite(float(duration)) or duration <= 0:
        raise ValueError("invalid audio duration")

    matches = list(TIMESTAMP_TOKEN.finditer(transcript))
    if len(matches) < 2:
        raise ValueError("fewer than two timestamp tokens")
    if transcript[:matches[0].start()].strip():
        raise ValueError("unaligned transcript text before first timestamp")
    if transcript[matches[-1].end():].strip():
        raise ValueError("unaligned transcript text after last timestamp")

    values = [float(m.group(1)) for m in matches]
    if any(not math.isfinite(v) or v < 0 for v in values):
        raise ValueError("non-finite or negative timestamp")
    if any(left > right for left, right in zip(values, values[1:])):
        raise ValueError("timestamps are not monotonic")

    intervals: list[dict] = []
    for left, right in zip(matches, matches[1:]):
        text = transcript[left.end():right.start()].strip()
        if not text:
            continue
        start = float(left.group(1))
        end = float(right.group(1))
        if end <= start:
            raise ValueError("timestamp interval has non-positive duration")
        if end > duration + max_rounding_seconds:
            raise ValueError("timestamp interval extends beyond audio duration")
        end = min(end, float(duration))
        if end <= start:
            raise ValueError("timestamp interval collapsed after duration clamp")
        intervals.append({
            "start": start,
            "end": end,
            "text": " ".join(text.split()),
        })

    if not intervals:
        raise ValueError("no non-empty timestamp/text intervals")
    if expected_segments is not None and int(expected_segments) != len(intervals):
        raise ValueError(
            f"timestamp interval count {len(intervals)} does not match "
            f"metadata number_of_segments {expected_segments}"
        )
    return intervals


def group_timestamp_intervals(
    intervals: list[dict],
    *,
    max_duration: float = 20.0,
    max_gap: float = 1.25,
    min_duration: float = 0.5,
) -> list[dict]:
    """Merge adjacent aligned speech intervals without crossing duration limit."""
    if max_duration <= 0 or max_gap < 0 or min_duration <= 0:
        raise ValueError("invalid chunk duration settings")
    if not intervals:
        return []

    chunks: list[dict] = []
    current = [intervals[0]]

    def emit(group: list[dict]) -> None:
        start = float(group[0]["start"])
        end = float(group[-1]["end"])
        span = end - start
        if span < min_duration:
            raise ValueError("grouped timestamp chunk is shorter than minimum duration")
        if span > max_duration + 1e-6:
            raise ValueError("grouped timestamp chunk exceeds maximum duration")
        chunks.append({
            "start": start,
            "end": end,
            "duration": span,
            "text": " ".join(str(item["text"]).strip() for item in group if str(item["text"]).strip()),
            "interval_count": len(group),
        })

    for nxt in intervals[1:]:
        previous = current[-1]
        gap = float(nxt["start"]) - float(previous["end"])
        proposed_span = float(nxt["end"]) - float(current[0]["start"])
        if gap < -1e-6:
            raise ValueError("timestamp intervals overlap or are out of order")
        if gap <= max_gap and proposed_span <= max_duration + 1e-6:
            current.append(nxt)
        else:
            emit(current)
            current = [nxt]
    emit(current)
    return chunks


def _decode_mp3_16k(raw: bytes, av, np):
    """Decode source audio to mono 16 kHz signed 16-bit samples."""
    pieces = []
    with av.open(io.BytesIO(raw)) as container:
        stream = next((s for s in container.streams if s.type == "audio"), None)
        if stream is None:
            raise RuntimeError("no audio stream")
        resampler = av.AudioResampler(format="s16", layout="mono", rate=16000)
        for frame in container.decode(audio=stream.index):
            converted = resampler.resample(frame)
            if converted is None:
                continue
            if not isinstance(converted, list):
                converted = [converted]
            for item in converted:
                pieces.append(item.to_ndarray().reshape(-1).astype(np.int16, copy=False))
        tail = resampler.resample(None)
        if tail is not None:
            if not isinstance(tail, list):
                tail = [tail]
            for item in tail:
                pieces.append(item.to_ndarray().reshape(-1).astype(np.int16, copy=False))
    if not pieces:
        raise RuntimeError("decoder returned no samples")
    return np.concatenate(pieces)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", default=DEFAULT_DATASET)
    p.add_argument("--split", default="train")
    p.add_argument("--domain", choices=("gemara_shiur", "gemara_reading", "tosafot_reading", "tanakh_reading", "torah_reading"), default="gemara_reading")
    p.add_argument("--min-quality", type=float, default=0.40)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--limit", type=int, default=300, help="Maximum source rows to inspect")
    p.add_argument("--max-duration", type=float, default=20.0)
    p.add_argument("--max-gap", type=float, default=1.25, help="Maximum silence gap to merge adjacent transcript spans")
    p.add_argument("--min-duration", type=float, default=0.5)
    p.add_argument("--license", default="cc-by-4.0")
    p.add_argument("--rights-confirmed", action="store_true",
                   help="Confirm you reviewed the dataset license and underlying source terms.")
    p.add_argument("--labels-verified", action="store_true",
                   help="Confirm every imported transcript was manually checked against its audio; required for non-golden rows.")
    args = p.parse_args()

    if not args.rights_confirmed:
        p.error("Review the dataset license/underlying source terms, then pass --rights-confirmed.")
    if args.limit < 1:
        p.error("--limit must be at least 1")
    if args.max_duration <= 0 or args.max_duration > 20.0:
        p.error("--max-duration must be between 0 and 20 seconds for the pinned GigaAM recipe.")
    if args.min_duration <= 0 or args.min_duration > args.max_duration:
        p.error("--min-duration must be positive and no greater than --max-duration")
    if args.max_gap < 0:
        p.error("--max-gap cannot be negative")

    try:
        import av
        import numpy as np
        import soundfile as sf
        from datasets import Audio, load_dataset
    except Exception as exc:
        raise SystemExit(
            f"Missing dependencies. Install datasets, av, numpy and soundfile. "
            f"{type(exc).__name__}: {exc}"
        )

    token = os.environ.get("HF_TOKEN") or None
    if not token:
        raise SystemExit("HF_TOKEN is missing; no gated-dataset bypass will be attempted.")

    print(
        f"Loading {args.dataset} split={args.split} (streaming; "
        f"max_source_rows={args.limit})",
        flush=True,
    )
    try:
        ds = load_dataset(args.dataset, split=args.split, streaming=True, token=token)
        if not ds.features or "audio" not in ds.features:
            raise RuntimeError("dataset has no audio feature")
        ds = ds.cast_column("audio", Audio(decode=False))
    except Exception as exc:
        raise SystemExit(
            f"Dataset is not readable with current approved access: "
            f"{type(exc).__name__}: {str(exc)[:500]}. "
            "Request access from the dataset owner; this importer does not bypass gating."
        )

    audio_dir = args.output / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    manifest = args.output / "portal_gemara.jsonl"
    accepted_segments = 0
    accepted_rows = 0
    rows_seen = 0
    rejected = Counter()
    duration_total = 0.0
    recording_ids = set()
    clip_ids = set()
    sources = Counter()
    source_quality = Counter()
    timestamped_rows = 0
    untimestamped_rows = 0
    interval_total = 0
    longest_chunk = 0.0
    shortest_chunk = float("inf")
    previous_context_rows = 0

    with manifest.open("w", encoding="utf-8") as out:
        for row_index, row in enumerate(ds):
            if rows_seen >= args.limit:
                break
            rows_seen += 1
            metadata = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}

            transcript = row.get("transcript") or row.get("text") or row.get("transcription")
            if not isinstance(transcript, str) or not transcript.strip():
                rejected["missing_transcript"] += 1
                continue

            source = metadata.get("source")
            entry_id = metadata.get("entry_id") or row.get("recording_id")
            if not isinstance(source, str) or not source.strip():
                rejected["missing_source_recording_key"] += 1
                continue
            if entry_id is None or not str(entry_id).strip():
                rejected["missing_source_entry_id"] += 1
                continue
            if str(entry_id) in clip_ids:
                rejected["duplicate_source_entry_id"] += 1
                continue

            quality = metadata.get("quality_score")
            if quality is not None and float(quality) < args.min_quality:
                rejected["quality_below_threshold"] += 1
                continue
            bad_segments = metadata.get("bad_segments")
            if bad_segments is not None and int(bad_segments) > 0:
                rejected["source_flags_bad_segments"] += 1
                continue
            golden = metadata.get("golden_segments")
            if golden is not None and not bool(golden) and not args.labels_verified:
                rejected["not_marked_golden"] += 1
                continue

            aud = row.get("audio")
            raw = aud.get("bytes") if isinstance(aud, dict) else None
            if isinstance(raw, str):
                raw = raw.encode("latin1")
            if raw is None and isinstance(aud, dict):
                path = aud.get("path")
                if path and Path(str(path)).is_file():
                    raw = Path(str(path)).read_bytes()
            if not raw:
                rejected["missing_audio_bytes"] += 1
                continue

            audio_hash = sha(raw)
            try:
                signal = _decode_mp3_16k(raw, av, np)
                source_duration = len(signal) / 16000.0
                if not 0.5 <= source_duration <= 120.0:
                    rejected["source_duration_outside_0_5_to_120s"] += 1
                    continue

                matches = list(TIMESTAMP_TOKEN.finditer(transcript))
                if matches:
                    expected = metadata.get("number_of_segments")
                    try:
                        intervals = parse_timestamp_intervals(
                            transcript,
                            source_duration,
                            expected_segments=int(expected) if expected is not None else None,
                        )
                        chunks = group_timestamp_intervals(
                            intervals,
                            max_duration=args.max_duration,
                            max_gap=args.max_gap,
                            min_duration=args.min_duration,
                        )
                    except Exception as exc:
                        rejected["invalid_timestamp_alignment"] += 1
                        continue
                    timestamped_rows += 1
                    interval_total += len(intervals)
                else:
                    if bool(row.get("has_timestamps")):
                        rejected["timestamp_flag_without_tokens"] += 1
                        continue
                    if source_duration > args.max_duration:
                        rejected["long_audio_without_timestamps"] += 1
                        continue
                    clean = " ".join(transcript.split())
                    if not clean:
                        rejected["empty_transcript"] += 1
                        continue
                    chunks = [{
                        "start": 0.0,
                        "end": source_duration,
                        "duration": source_duration,
                        "text": clean,
                        "interval_count": 1,
                    }]
                    untimestamped_rows += 1
            except Exception:
                rejected["audio_decode_error"] += 1
                continue

            written_for_row = 0
            seek = metadata.get("seek")
            speaker_hint = metadata.get("speaker_id") or metadata.get("name")
            for chunk_index, chunk in enumerate(chunks):
                start_sample = max(0, int(round(chunk["start"] * 16000)))
                end_sample = min(len(signal), int(round(chunk["end"] * 16000)))
                samples = signal[start_sample:end_sample]
                duration = len(samples) / 16000.0
                text = " ".join(str(chunk["text"]).split())
                if not text:
                    rejected["empty_chunk_transcript"] += 1
                    continue
                if not args.min_duration <= duration <= args.max_duration + 1e-6:
                    rejected["chunk_duration_out_of_range"] += 1
                    continue
                if len(samples) < 1:
                    rejected["empty_audio_chunk"] += 1
                    continue

                chunk_key = f"{audio_hash}|{chunk['start']:.3f}|{chunk['end']:.3f}"
                chunk_hash = sha(chunk_key)
                wav_path = audio_dir / f"{chunk_hash[:24]}.wav"
                if not wav_path.exists():
                    sf.write(str(wav_path), samples, 16000, subtype="PCM_16")

                record = {
                    "audio_path": str(wav_path.resolve()),
                    "transcript": text,
                    "duration_seconds": round(duration, 4),
                    "domain": args.domain,
                    "dataset": args.dataset,
                    "source_dataset": args.dataset,
                    "source": source,
                    "license": args.license,
                    "rights_confirmed": True,
                    "golden_segment": bool(golden) if golden is not None else None,
                    "quality_score": float(quality) if quality is not None else None,
                    "bad_segments": int(bad_segments) if bad_segments is not None else 0,
                    "labels_verified": bool(args.labels_verified),
                    "label_verification": "operator_verified" if args.labels_verified else "dataset_marked_golden",
                    "recording_id": f"{args.dataset}::{source}",
                    "source_entry_id": str(entry_id),
                    "source_seek_seconds": float(seek) if seek is not None else None,
                    "source_creator": metadata.get("creator"),
                    "speaker_id": speaker_hint,
                    "has_prev": bool(row.get("has_prev")),
                    "prev_transcript": row.get("prev_transcript") or "",
                    "has_timestamps": bool(row.get("has_timestamps")),
                    "timestamp_start_seconds": round(float(chunk["start"]), 4),
                    "timestamp_end_seconds": round(float(chunk["end"]), 4),
                    "timestamp_intervals_merged": int(chunk["interval_count"]),
                    "source_audio_sha256": audio_hash,
                    "source_row": row_index,
                }
                out.write(json.dumps(record, ensure_ascii=False) + "\n")
                accepted_segments += 1
                written_for_row += 1
                duration_total += duration
                longest_chunk = max(longest_chunk, duration)
                shortest_chunk = min(shortest_chunk, duration)

            if written_for_row:
                accepted_rows += 1
                clip_ids.add(str(entry_id))
                recording_ids.add(f"{args.dataset}::{source}")
                sources[source] += written_for_row
                source_quality["golden" if golden else "manually_verified"] += written_for_row
                previous_context_rows += int(bool(row.get("has_prev")))

            if accepted_rows and accepted_rows % 100 == 0:
                print(
                    f"accepted source rows {accepted_rows}; chunks {accepted_segments}",
                    flush=True,
                )

    attribution_file = args.output / "ATTRIBUTION.txt"
    attribution_file.write_text(
        "Source dataset: portal-daf-yomi/daf-yomi-whisper-talmud-reading-1 "
        "(Citing of the Gemara).\n"
        "License stated on the Hugging Face dataset card: CC-BY-4.0.\n"
        "Dataset source, source entry IDs, source creator metadata and license "
        "are preserved in portal_gemara.jsonl.\n"
        "When redistributing these derived audio chunks or transcripts, retain "
        "this notice and the per-record source attribution.\n",
        encoding="utf-8",
    )

    report = {
        "status": "timestamp_aligned_audio_manifest_prepared_not_trained",
        "dataset": args.dataset,
        "split": args.split,
        "domain": args.domain,
        "operator_confirmed_license": args.license,
        "rights_confirmed_by_operator": True,
        "labels_verified_by_operator": bool(args.labels_verified),
        "minimum_quality_score": args.min_quality,
        "maximum_chunk_duration_seconds": args.max_duration,
        "maximum_silence_gap_merged_seconds": args.max_gap,
        "minimum_chunk_duration_seconds": args.min_duration,
        "source_rows_scanned": rows_seen,
        "source_rows_accepted": accepted_rows,
        "segments_written": accepted_segments,
        "rejected": dict(rejected),
        "unique_source_recordings": len(recording_ids),
        "unique_source_clips": len(clip_ids),
        "duration_hours_of_output_audio": round(duration_total / 3600, 4),
        "shortest_output_chunk_seconds": round(shortest_chunk, 4) if accepted_segments else None,
        "longest_output_chunk_seconds": round(longest_chunk, 4) if accepted_segments else None,
        "source_rows_with_timestamps": timestamped_rows,
        "source_rows_without_timestamps": untimestamped_rows,
        "timestamped_text_intervals": interval_total,
        "segments_by_source": dict(sources),
        "quality_eligibility_counts": dict(source_quality),
        "source_rows_with_previous_context": previous_context_rows,
        "manifest": str(manifest.resolve()),
        "audio_directory": str(audio_dir.resolve()),
        "attribution_file": str(attribution_file.resolve()),
        "note": (
            "This created timestamp-aligned <=20s WAV chunks and a local audio/label manifest only. "
            "Chunks from the same metadata.source are grouped under one recording_id to prevent "
            "source-level leakage. Run Stage-C prepare with --split-mode recording next. "
            "No model weights were fine-tuned."
        ),
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "import_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    exit_code = main()
    import sys
    sys.stdout.flush()
    sys.stderr.flush()
    # Avoid native PyAV thread teardown crashes after all files are closed/written.
    os._exit(exit_code)
