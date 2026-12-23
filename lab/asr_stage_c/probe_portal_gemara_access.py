import json, os, signal, time
import requests

DATASET = "portal-daf-yomi/daf-yomi-whisper-talmud-reading-1"
MAX_ROWS = 3
AUTH_TIMEOUT = (10, 20)
SAMPLE_TIMEOUT_SECONDS = 180

class SampleTimeout(TimeoutError):
    pass

def _alarm_handler(_signum, _frame):
    raise SampleTimeout("Timed out while reading the first three streamed examples")

def main():
    token = os.environ.get("HF_TOKEN")
    report = {
        "dataset": DATASET,
        "credential_present": bool(token),
        "credential_value_logged": False,
        "max_rows": MAX_ROWS,
        "rows_checked": 0,
        "paired_rows": 0,
        "golden_rows": 0,
        "bad_segment_rows": 0,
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

                # Load in this process: a child process caused native-library aborts
                # on the previous attempt, while the permission check itself passed.
                from datasets import Audio, load_dataset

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
                        transcript = row.get("transcript") or row.get("text")
                        audio = row.get("audio")
                        audio_ok = (
                            bool(audio.get("bytes") or audio.get("path"))
                            if isinstance(audio, dict) else False
                        )
                        if isinstance(transcript, str) and transcript.strip() and audio_ok:
                            report["paired_rows"] += 1
                        if bool(meta.get("golden_segments")):
                            report["golden_rows"] += 1
                        if meta.get("bad_segments") is not None and int(meta.get("bad_segments") or 0) > 0:
                            report["bad_segment_rows"] += 1

                    report["status"] = (
                        "authenticated_paired_data_confirmed"
                        if report["paired_rows"] > 0
                        else "authenticated_no_paired_rows"
                    )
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
    return 0 if report["status"] == "authenticated_paired_data_confirmed" else 1

if __name__ == "__main__":
    raise SystemExit(main())
