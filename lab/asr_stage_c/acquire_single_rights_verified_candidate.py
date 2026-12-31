#!/usr/bin/env python3
"""Acquire one individually rights-screened CC0 audio candidate for technical QA only.

The script verifies the Commons SHA-1 and byte size, records a local SHA-256,
and probes container/codec/duration. It performs no ASR, human transcription,
training, split admission, or model-weight modification.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import time
from pathlib import Path
from urllib.request import Request, urlopen

SOURCE = {
    "commons_file_title": "File:תוס_פסחים_3_מט_א_ושורפו_לפני_הבירה.ogg",
    "commons_file_page": (
        "https://commons.wikimedia.org/wiki/File:"
        "%D7%AA%D7%95%D7%A1_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_3_%D7%9E%D7%98_%D7%90_"
        "%D7%95%D7%A9%D7%95%D7%A8%D7%A4%D7%95_%D7%9C%D7%A4%D7%A0%D7%99_%D7%94%D7%91%D7%99%D7%A8%D7%94.ogg"
    ),
    "download_url": (
        "https://upload.wikimedia.org/wikipedia/commons/e/e8/"
        "%D7%AA%D7%95%D7%A1_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_3_%D7%9E%D7%98_%D7%90_"
        "%D7%95%D7%A9%D7%95%D7%A8%D7%A4%D7%95_%D7%9C%D7%A4%D7%A0%D7%99_%D7%94%D7%91%D7%99%D7%A8%D7%94.ogg"
    ),
    "commons_sha1": "4946fb458b52ca7f3bc011f5fb11ff20fa54e1bc",
    "expected_size_bytes": 830468,
    "catalog_duration_seconds": 111.12,
    "author_as_listed": "מאירושולי",
    "credit_as_listed": "Own work",
    "audio_license": "CC0 1.0",
    "audio_license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
    "wikisource_page": (
        "https://he.wikisource.org/wiki/"
        "משתמש:מאירושולי/ביאור:הל%22מ_פסחים_מט_א"
    ),
    "wikisource_revision_id": 3045209,
    "wikisource_revision_timestamp": "2026-08-09T15:33:29Z",
    "wikisource_page_license": "CC BY-SA 4.0",
    "reference": "Tosafot on Pesachim 49a:5",
    "reference_version": "Vilna Edition",
    "reference_source": "https://www.nli.org.il/he/books/NNL_ALEPH001300957",
    "reference_license": "Public Domain",
    "reference_evidence": (
        "Sefaria API version and segment response: heVersionTitle=Vilna Edition, "
        "heLicense=Public Domain; anchor phrase found in the returned Hebrew segment."
    ),
    "alignment_status": "candidate_locator_verified_full_audio_review_pending",
    "human_review_status": "not_started",
    "rights_approved_for_project_training": False,
    "training_approval": "not_approved",
}


def validate_source(source: dict = SOURCE) -> None:
    required = {
        "commons_sha1", "expected_size_bytes", "download_url",
        "audio_license", "reference", "reference_version", "reference_license",
    }
    if not required.issubset(source):
        raise ValueError("source_manifest_missing_required_fields")
    if source["audio_license"] != "CC0 1.0":
        raise ValueError("audio_rights_not_clear")
    if source["reference_license"] != "Public Domain":
        raise ValueError("reference_text_rights_not_clear")
    if source["training_approval"] != "not_approved":
        raise ValueError("unexpected_training_approval")
    if source["rights_approved_for_project_training"] is not False:
        raise ValueError("project_training_must_remain_pending")


def run_ffprobe(audio_path: Path) -> dict:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_streams", "-show_format",
            "-of", "json", str(audio_path),
        ],
        check=True, capture_output=True, text=True, timeout=30,
    )
    payload = json.loads(result.stdout)
    streams = [
        stream for stream in payload.get("streams", [])
        if stream.get("codec_type") == "audio"
    ]
    if len(streams) != 1:
        raise RuntimeError(f"expected_exactly_one_audio_stream_found:{len(streams)}")
    stream = streams[0]
    fmt = payload.get("format", {})
    duration = float(fmt.get("duration") or stream.get("duration") or 0.0)
    if not duration:
        raise RuntimeError("audio_duration_unavailable")
    if abs(duration - float(SOURCE["catalog_duration_seconds"])) > 0.75:
        raise RuntimeError(f"duration_differs_from_commons_metadata:{duration}")
    if stream.get("codec_name") != "vorbis":
        raise RuntimeError(f"unexpected_codec:{stream.get('codec_name')}")
    return {
        "format_name": fmt.get("format_name"),
        "duration_seconds": duration,
        "codec_name": stream.get("codec_name"),
        "sample_rate_hz": int(stream["sample_rate"]) if stream.get("sample_rate") else None,
        "channels": stream.get("channels"),
        "bit_rate": int(stream["bit_rate"]) if stream.get("bit_rate") else None,
    }


def acquire(output_dir: Path) -> dict:
    validate_source()
    output_dir.mkdir(parents=True, exist_ok=True)
    audio_path = output_dir / "tosafot_pesachim_49a_5.ogg"
    request = Request(
        SOURCE["download_url"],
        headers={
            "User-Agent": "TorahEditorSingleCandidateTechnicalQA/1.0 "
            "(https://github.com/kerenliron123-collab/GemachStationBuild)",
        },
    )
    with urlopen(request, timeout=60) as response:
        payload = response.read()
    if len(payload) != SOURCE["expected_size_bytes"]:
        raise RuntimeError(
            f"byte_size_mismatch:{len(payload)}!={SOURCE['expected_size_bytes']}"
        )
    sha1 = hashlib.sha1(payload).hexdigest()
    if sha1 != SOURCE["commons_sha1"]:
        raise RuntimeError(f"commons_sha1_mismatch:{sha1}")
    audio_path.write_bytes(payload)
    sha256 = hashlib.sha256(payload).hexdigest()
    audio_info = run_ffprobe(audio_path)
    report = {
        "status": "acquired_technical_metadata_only_not_approved",
        "source": SOURCE,
        "local_file": audio_path.name,
        "local_size_bytes": len(payload),
        "commons_sha1_verified": sha1,
        "local_sha256": sha256,
        "audio_probe": audio_info,
        "downloaded_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "audio_payload_downloaded": True,
        "audio_listened_to": False,
        "transcript_human_reviewed": False,
        "asr_inference_run": False,
        "model_training_run": False,
        "split_admission": False,
        "training_approval": "not_approved",
        "next_required_step": (
            "human listen to complete audio against the pinned PD text with all ASR "
            "predictions hidden; do not admit to any split until review and duplicate checks pass"
        ),
    }
    (output_dir / "technical_qa_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    report = acquire(args.output_dir)
    print(json.dumps({
        "status": report["status"],
        "local_size_bytes": report["local_size_bytes"],
        "commons_sha1_verified": report["commons_sha1_verified"],
        "local_sha256": report["local_sha256"],
        "audio_probe": report["audio_probe"],
        "audio_listened_to": report["audio_listened_to"],
        "asr_inference_run": report["asr_inference_run"],
        "model_training_run": report["model_training_run"],
        "training_approval": report["training_approval"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
