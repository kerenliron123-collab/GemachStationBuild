import json, os, signal, sys, time, io, re
from pathlib import Path
import requests

DATASET = "portal-daf-yomi/daf-yomi-whisper-talmud-reading-1"
MAX_ROWS = 3
AUTH_TIMEOUT = (10, 20)
SAMPLE_TIMEOUT_SECONDS = 180
TIMESTAMP_TOKEN = re.compile(re.escape("<|") + r"\s*(\d+(?:\.\d+)?)\s*" + re.escape("|>"))

class SampleTimeout(TimeoutError):
    pass

def _alarm_handler(_signum, _frame):
    raise SampleTimeout("Timed out while reading the first three streamed examples")

def _audio_bytes(audio):
    if not isinstance(audio, dict):
        return None
    raw = audio.get("bytes")
    if isinstance(raw, str):
        raw = raw.encode("latin1")
    if raw:
        return raw
    path = audio.get("path")
    if path and Path(str(path)).is_file():
        return Path(str(path)).read_bytes()
    return None

def _decode_duration(raw, av):
    with av.open(io.BytesIO(raw)) as container:
        stream = next((s for s in container.streams if s.type == "audio"), None)
        if stream is None:
            raise RuntimeError("No audio stream found")
        total_samples = 0
        sample_rate = int(stream.codec_context.sample_rate or 0)
        for frame in container.decode(audio=stream.index):
            total_samples += int(frame.samples)
            if not sample_rate:
                sample_rate = int(frame.sample_rate or 0)
        if total_samples <= 0 or sample_rate <= 0:
            raise RuntimeError("No decodable audio samples or sample rate")
        return total_samples / sample_rate, sample_rate

def main():
    token = os.environ.get("HF_TOKEN")
    report = {
        "dataset": DATASET,
        "credential_present": bool(token),
        "credential_value_logged": False,
        "max_rows": MAX_ROWS,
        "rows_checked": 0,
        "paired_rows": 0,
        "decoded_audio_rows": 0,
        "golden_rows": 0,
        "bad_segment_rows": 0,
        "eligible_rows": 0,
        "durations_seconds": [],
        "sample_rates": [],
        "quality_scores": [],
        "timestamp_analysis": [],
        "status": "blocked_or_unavailable",
    }

    if not token:
        report["error"] = "HF_TOKEN repository secret is missing"
    else:
        try:
            response = requests.get(
                "https://huggingface.co/api/datasets/" + DATASET,
                headers={"Authorization": "Bearer " + token},
                timeout=AUTH_TIMEOUT,
            )
            if response.status_code != 200:
                report["http_status"] = response.status_code
                report["error_type"] = "DatasetPermissionCheckFailed"
                report["error"] = response.text[:500]
            else:
                report["repo_access"] = "authorized"
                os.environ["HF_HUB_ETAG_TIMEOUT"] = "15"
                os.environ["HF_HUB_DOWNLOAD_TIMEOUT"] = "45"
                from datasets import Audio, load_dataset
                import av

                signal.signal(signal.SIGALRM, _alarm_handler)
                signal.alarm(SAMPLE_TIMEOUT_SECONDS)
                try:
                    ds = load_dataset(DATASET, split="train", streaming=True, token=token)
                    if not ds.features or "audio" not in ds.features:
                        raise RuntimeError("Dataset schema has no audio column")
                    report["feature_keys"] = list(ds.features.keys())
                    ds = ds.cast_column("audio", Audio(decode=False))

                    for row in ds:
                        if report["rows_checked"] >= MAX_ROWS:
                            break
                        report["rows_checked"] += 1
                        meta = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}
                        transcript = row.get("transcript") or row.get("text") or ""
                        raw = _audio_bytes(row.get("audio"))
                        paired = bool(isinstance(transcript, str) and transcript.strip() and raw)
                        if paired:
                            report["paired_rows"] += 1
                        golden = bool(meta.get("golden_segments"))
                        bad_segments = int(meta.get("bad_segments") or 0)
                        if golden:
                            report["golden_rows"] += 1
                        if bad_segments > 0:
                            report["bad_segment_rows"] += 1
                        quality = meta.get("quality_score")
                        if quality is not None:
                            report["quality_scores"].append(round(float(quality), 4))

                        decoded = False
                        duration = None
                        if raw:
                            duration, sample_rate = _decode_duration(raw, av)
                            report["decoded_audio_rows"] += 1
                            report["durations_seconds"].append(round(duration, 4))
                            report["sample_rates"].append(sample_rate)
                            decoded = True

                        ts_values = [float(x) for x in TIMESTAMP_TOKEN.findall(transcript)]
                        intervals = list(zip(ts_values[::2], ts_values[1::2]))
                        report["timestamp_analysis"].append({
                            "has_timestamps_flag": bool(row.get("has_timestamps")),
                            "timestamp_count": len(ts_values),
                            "timestamp_values": ts_values,
                            "paired_intervals": len(intervals),
                            "valid_intervals": sum(1 for start, end in intervals if end > start),
                            "monotonic": all(a <= z for a, z in zip(ts_values, ts_values[1:])),
                            "last_timestamp_seconds": max(ts_values) if ts_values else None,
                            "last_timestamp_within_audio": (
                                bool(duration is not None and ts_values and max(ts_values) <= duration + 0.5)
                            ),
                            "transcript_chars": len(transcript),
                        })

                        if paired and decoded and golden and bad_segments == 0:
                            report["eligible_rows"] += 1

                    timestamp_rows = report["timestamp_analysis"]
                    report["status"] = (
                        "authenticated_audio_decoded_and_paired"
                        if report["decoded_audio_rows"] == report["rows_checked"] == MAX_ROWS
                        and report["eligible_rows"] > 0
                        else "authorized_but_sample_quality_check_incomplete"
                    )
                    report["timestamp_rows_with_tokens"] = sum(x["timestamp_count"] > 0 for x in timestamp_rows)
                    report["timestamp_rows_monotonic"] = sum(x["monotonic"] for x in timestamp_rows)
                finally:
                    signal.alarm(0)
        except SampleTimeout as exc:
            report["error_type"] = "SampleReadTimeout"
            report["error"] = str(exc)
            report["status"] = "authorized_but_sample_read_timed_out"
        except Exception as exc:
            report["error_type"] = type(exc).__name__
            report["error"] = str(exc)[:900]
            if report.get("repo_access") == "authorized":
                report["status"] = "authorized_but_sample_read_failed"

    report["tested_unix"] = int(time.time())
    with open("portal-gemara-auth-probe.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("PORTAL_GEMARA_AUTH_PROBE", json.dumps(report, ensure_ascii=False), flush=True)
    print("HF_TOKEN value is never printed.", flush=True)
    code = 0 if report["status"] == "authenticated_audio_decoded_and_paired" else 1
    sys.stdout.flush()
    sys.stderr.flush()
    # Bypass a native-library shutdown abort observed after successful streamed reads.
    os._exit(code)

if __name__ == "__main__":
    main()
