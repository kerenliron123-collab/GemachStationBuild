import json, os, subprocess, sys, time, textwrap
import requests

DATASET = "portal-daf-yomi/daf-yomi-whisper-talmud-reading-1"
MAX_ROWS = 3
AUTH_TIMEOUT = (10, 20)
SAMPLE_TIMEOUT_SECONDS = 150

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
            # Check the gated-repository permission first, with a bounded HTTP timeout.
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
                # Only after repository permission is confirmed, ask datasets to stream
                # three rows in a separate process so network stalls cannot hang CI.
                worker = textwrap.dedent("""
                    import json
                    from datasets import Audio, load_dataset
                    dataset = load_dataset(
                        %r, split="train", streaming=True, token=%r
                    )
                    if not dataset.features or "audio" not in dataset.features:
                        raise RuntimeError("Dataset schema has no audio column")
                    keys = list(dataset.features.keys())
                    dataset = dataset.cast_column("audio", Audio(decode=False))
                    result = {
                        "feature_keys": keys,
                        "rows_checked": 0,
                        "paired_rows": 0,
                        "golden_rows": 0,
                        "bad_segment_rows": 0
                    }
                    for row in dataset:
                        if result["rows_checked"] >= %d:
                            break
                        result["rows_checked"] += 1
                        meta = row.get("metadata") if isinstance(row.get("metadata"), dict) else {}
                        transcript = row.get("transcript") or row.get("text")
                        audio = row.get("audio")
                        audio_ok = bool(audio.get("bytes") or audio.get("path")) if isinstance(audio, dict) else False
                        if isinstance(transcript, str) and transcript.strip() and audio_ok:
                            result["paired_rows"] += 1
                        if bool(meta.get("golden_segments")):
                            result["golden_rows"] += 1
                        if meta.get("bad_segments") is not None and int(meta.get("bad_segments") or 0) > 0:
                            result["bad_segment_rows"] += 1
                    print(json.dumps(result, ensure_ascii=False))
                """ % (DATASET, token, MAX_ROWS))
                env = os.environ.copy()
                env["HF_HUB_ETAG_TIMEOUT"] = "15"
                env["HF_HUB_DOWNLOAD_TIMEOUT"] = "45"
                proc = subprocess.run(
                    [sys.executable, "-c", worker],
                    text=True,
                    capture_output=True,
                    timeout=SAMPLE_TIMEOUT_SECONDS,
                    env=env,
                )
                if proc.returncode != 0:
                    report["error_type"] = "DatasetSampleReadFailed"
                    report["error"] = (proc.stderr or proc.stdout)[-900:]
                    report["status"] = "authorized_but_sample_read_failed"
                else:
                    try:
                        sample = json.loads(proc.stdout.strip().splitlines()[-1])
                        report.update(sample)
                        report["status"] = (
                            "authenticated_paired_data_confirmed"
                            if sample.get("paired_rows", 0) > 0
                            else "authenticated_no_paired_rows"
                        )
                    except Exception as exc:
                        report["error_type"] = type(exc).__name__
                        report["error"] = "Could not parse bounded sample response: " + str(exc)[:400]
                        report["status"] = "authorized_but_sample_read_failed"
        except requests.Timeout:
            report["error_type"] = "PermissionCheckTimeout"
            report["error"] = "Hugging Face permission endpoint did not respond within the configured timeout"
        except Exception as exc:
            report["error_type"] = type(exc).__name__
            report["error"] = str(exc)[:900]

    report["tested_unix"] = int(time.time())
    with open("portal-gemara-auth-probe.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("PORTAL_GEMARA_AUTH_PROBE", json.dumps(report, ensure_ascii=False), flush=True)
    print("HF_TOKEN value is never printed.", flush=True)
    return 0 if report["status"] == "authenticated_paired_data_confirmed" else 1

if __name__ == "__main__":
    raise SystemExit(main())
