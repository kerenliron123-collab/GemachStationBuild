#!/usr/bin/env python3
"""Convert an authorized Portal Gemara audio/text split into Stage-C WAV + JSONL files.

This only downloads/decodes the requested split. It does not train a model.
No authentication bypass is attempted. Use HF_TOKEN only after access is approved.
"""
from __future__ import annotations
import argparse, hashlib, io, json, os, re, sys
from collections import Counter
from pathlib import Path

TIMESTAMP = re.compile(r"<\|\s*\d+(?:\.\d+)?\s*\|>")

def sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--dataset", default="portal-daf-yomi/daf-yomi-whisper-talmud-reading-1")
    p.add_argument("--split", default="train")
    p.add_argument("--domain", choices=("gemara_reading","gemara_shiur","torah_reading"), default="gemara_reading")
    p.add_argument("--min-quality", type=float, default=0.0)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--limit", type=int, default=5000)
    p.add_argument("--license", default="cc-by-4.0")
    p.add_argument("--rights-confirmed", action="store_true",
                   help="Confirm you have reviewed the dataset license and underlying source terms.")
    p.add_argument("--labels-verified", action="store_true",
                   help="Confirm every imported transcript was checked against its audio/source; required for training.")
    args = p.parse_args()
    if not args.rights_confirmed:
        p.error("Review the dataset license/underlying source terms, then pass --rights-confirmed.")
    if args.limit < 3:
        p.error("--limit must be at least 3")

    try:
        import av
        import numpy as np
        import soundfile as sf
        from datasets import Audio, load_dataset
    except Exception as exc:
        raise SystemExit(f"Missing dependencies. Install datasets, av, numpy and soundfile. {type(exc).__name__}: {exc}")

    token = os.environ.get("HF_TOKEN") or None
    print(f"Loading {args.dataset} split={args.split} (streaming; limit={args.limit})", flush=True)
    try:
        ds = load_dataset(args.dataset, split=args.split, streaming=True, token=token)
        if not ds.features or "audio" not in ds.features:
            raise RuntimeError("Dataset has no audio feature")
        ds = ds.cast_column("audio", Audio(decode=False))
    except Exception as exc:
        raise SystemExit(
            f"Dataset is not readable with current approved access: {type(exc).__name__}: {str(exc)[:500]}. "
            "Request access from the dataset owner; this importer does not bypass gating."
        )

    audio_dir = args.output / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    manifest = args.output / "portal_gemara.jsonl"
    accepted = 0
    rejected = Counter()
    source_counts = Counter()
    duration_total = 0.0
    recording_ids = set()
    has_prev = 0
    has_timestamps = 0

    with manifest.open("w", encoding="utf-8") as out:
        for row_index, row in enumerate(ds):
            if accepted >= args.limit:
                break
            metadata = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}
            transcript = row.get("transcript") or row.get("text") or row.get("transcription")
            if not isinstance(transcript, str) or not transcript.strip():
                rejected["missing_transcript"] += 1
                continue
            recording_id = metadata.get("entry_id") or row.get("recording_id")
            if recording_id is None or not str(recording_id).strip():
                rejected["missing_recording_id"] += 1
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
            wav_path = audio_dir / f"{audio_hash[:24]}.wav"
            try:
                if not wav_path.exists():
                    container = av.open(io.BytesIO(raw))
                    stream = next(s for s in container.streams if s.type == "audio")
                    resampler = av.AudioResampler(format="s16", layout="mono", rate=16000)
                    pieces = []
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
                    signal = np.concatenate(pieces)
                    duration = len(signal) / 16000.0
                    if not 0.5 <= duration <= 20.0:
                        rejected["duration_outside_0_5_to_20s"] += 1
                        continue
                    sf.write(str(wav_path), signal, 16000, subtype="PCM_16")
                else:
                    info = sf.info(str(wav_path))
                    duration = float(info.duration)
                    if not 0.5 <= duration <= 20.0:
                        rejected["duration_outside_0_5_to_20s"] += 1
                        continue
            except Exception:
                rejected["audio_decode_error"] += 1
                continue

            cleaned = " ".join(TIMESTAMP.sub(" ", transcript).split())
            if not cleaned:
                rejected["empty_after_timestamp_strip"] += 1
                continue
            quality = metadata.get("quality_score")
            bad_segments = metadata.get("bad_segments")
            golden = metadata.get("golden_segments")
            if quality is not None and float(quality) < args.min_quality:
                rejected["quality_below_threshold"] += 1
                continue
            if bad_segments is not None and int(bad_segments) > 0:
                rejected["source_flags_bad_segments"] += 1
                continue
            if golden is not None and not bool(golden) and not args.labels_verified:
                rejected["not_marked_golden"] += 1
                continue
            source = str(metadata.get("source") or "")
            source_counts[hashlib.sha256(source.encode("utf-8")).hexdigest()[:12] if source else "unknown"] += 1
            record = {
                "audio_path": str(wav_path.resolve()),
                "transcript": cleaned,
                "duration_seconds": round(duration, 4),
                "domain": args.domain,
                "dataset": args.dataset,
                "source_dataset": args.dataset,
                "source": source,
                "license": args.license,
                "rights_confirmed": True,
                "golden_segment": bool(golden) if golden is not None else None,
                "quality_score": float(quality) if quality is not None else None,
                "bad_segments": int(bad_segments) if bad_segments is not None else None,
                "labels_verified": bool(args.labels_verified),
                "label_verification": "operator_verified" if args.labels_verified else ("dataset_marked_golden" if golden else "unverified"),
                "recording_id": str(recording_id),
                "speaker_id": metadata.get("speaker_id") or metadata.get("name"),
                "source_creator": metadata.get("creator"),
                "has_prev": bool(row.get("has_prev")),
                "prev_transcript": row.get("prev_transcript") or "",
                "has_timestamps": bool(row.get("has_timestamps")),
                "audio_sha256": audio_hash,
                "source_row": row_index,
            }
            out.write(json.dumps(record, ensure_ascii=False) + "\n")
            accepted += 1
            recording_ids.add(str(recording_id))
            duration_total += duration
            has_prev += int(record["has_prev"])
            has_timestamps += int(record["has_timestamps"])
            if accepted % 100 == 0:
                print(f"accepted {accepted}/{args.limit}", flush=True)

    report = {
        "status": "audio_manifest_prepared_not_trained",
        "dataset": args.dataset,
        "split": args.split,
        "license_asserted_by_operator": args.license,
        "domain": args.domain,
        "minimum_quality_score": args.min_quality,
        "rights_confirmed_by_operator": True,
        "labels_verified_by_operator": bool(args.labels_verified),
        "training_eligible_only_after_label_verification": bool(args.labels_verified),
        "authenticated": bool(token),
        "accepted_segments": accepted,
        "rejected": dict(rejected),
        "unique_recordings": len(recording_ids),
        "duration_hours": round(duration_total / 3600, 4),
        "segments_with_previous_context": has_prev,
        "segments_with_timestamps": has_timestamps,
        "source_counts_hashed": dict(source_counts),
        "manifest": str(manifest.resolve()),
        "audio_directory": str(audio_dir.resolve()),
        "note": "This created a local audio/label manifest only. It did not fine-tune GigaAM-He. Stage-C prepare must be run next to create recording-disjoint train/val/test splits."
    }
    (args.output / "import_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
