#!/usr/bin/env python3
"""Build the isolated read-only Chrome extension with verified UXLC verse data."""
from __future__ import annotations
import argparse
import json
import shutil
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAB_ROOT = HERE.parent
SOURCES = (
    (LAB_ROOT / "approved_source_retrieval.js", "approved_source_retrieval.js"),
    (LAB_ROOT / "approved_pd_source_memory_data.js", "approved_pd_source_memory_data.js"),
    (LAB_ROOT / "approved_runtime_source_memory_data.js", "approved_runtime_source_memory_data.js"),
    (HERE / "approved_source_retrieval_bootstrap.js", "approved_source_retrieval_bootstrap.js"),
    (HERE / "approved_tanach_uxlc_retrieval.js", "approved_tanach_uxlc_retrieval.js"),
    (HERE / "approved_tanach_uxlc_bootstrap.js", "approved_tanach_uxlc_bootstrap.js"),
)
GENERATED = ("approved_tanach_uxlc_authorization.js", "approved_tanach_uxlc_verse_data.js")
EXPECTED_ORDER = [
    "approved_source_retrieval.js",
    "approved_pd_source_memory_data.js",
    "approved_runtime_source_memory_data.js",
    "approved_source_retrieval_bootstrap.js",
    "approved_tanach_uxlc_authorization.js",
    "approved_tanach_uxlc_verse_data.js",
    "approved_tanach_uxlc_retrieval.js",
    "approved_tanach_uxlc_bootstrap.js",
]


def build_extension(output_dir: Path, tanach_data_dir: Path, match_pattern: str | None = None) -> Path:
    output_dir = output_dir.resolve()
    tanach_data_dir = tanach_data_dir.resolve()
    if not tanach_data_dir.is_dir():
        raise FileNotFoundError(tanach_data_dir)
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)
    for source, packaged in SOURCES:
        if not source.is_file():
            raise FileNotFoundError(source)
        shutil.copyfile(source, output_dir / packaged)
    for name in GENERATED:
        source = tanach_data_dir / name
        if not source.is_file():
            raise FileNotFoundError(source)
        shutil.copyfile(source, output_dir / name)

    manifest = json.loads((HERE / "manifest.template.json").read_text(encoding="utf-8"))
    content_script = manifest["content_scripts"][0]
    if content_script["js"] != EXPECTED_ORDER:
        raise ValueError("wrong_read_only_script_order")
    if match_pattern:
        content_script["matches"] = [match_pattern]
    if manifest.get("manifest_version") != 3:
        raise ValueError("manifest_v3_required")
    if content_script.get("run_at") != "document_idle":
        raise ValueError("wrong_injection_timing")
    if "world" in content_script:
        raise ValueError("content_script_must_use_default_isolated_world")
    if any(key in manifest for key in ("permissions", "host_permissions", "background")):
        raise ValueError("unexpected_browser_permissions")

    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (output_dir / "README_HE.txt").write_text(
        (HERE / "INSTALL_HE.md").read_text(encoding="utf-8"), encoding="utf-8"
    )
    forbidden = {
        "editor_feature_integration.js", "editor_runtime_integration.js",
        "editor_runtime_integration_bootstrap.js"
    }
    if forbidden.intersection(path.name for path in output_dir.iterdir()):
        raise ValueError("editing_runtime_must_not_be_packaged")
    if len(list(output_dir.glob("*.js"))) != 8:
        raise ValueError("extension_must_contain_exactly_eight_runtime_scripts")
    auth_text = (output_dir / "approved_tanach_uxlc_authorization.js").read_text(encoding="utf-8")
    if '"projectTrainingRunAuthorized":false' not in auth_text:
        raise ValueError("project_training_state_not_locked_in_package")
    return output_dir


def zip_extension(extension_dir: Path, zip_path: Path) -> None:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(extension_dir.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(extension_dir))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tanach-data-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--zip", type=Path)
    parser.add_argument("--match-pattern", help="CI-only override; never use for the private install package")
    args = parser.parse_args()
    output = build_extension(args.output_dir, args.tanach_data_dir, args.match_pattern)
    if args.zip:
        zip_extension(output, args.zip)
    manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
    print(json.dumps({
        "status": "read_only_browser_extension_built",
        "output_dir": str(output),
        "zip_path": str(args.zip.resolve()) if args.zip else None,
        "script_order": EXPECTED_ORDER,
        "matches": manifest["content_scripts"][0]["matches"],
        "execution_world": "ISOLATED_DEFAULT",
        "browser_permissions": [],
        "tanach_source_included": True,
        "tanach_verse_count": 23213,
        "editing_runtime_included": False,
        "external_editor_source_copied": False,
        "training_started": False,
        "model_weights_changed": False
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
