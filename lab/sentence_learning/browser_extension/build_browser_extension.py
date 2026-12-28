#!/usr/bin/env python3
"""Build a minimal, isolated, read-only Chrome extension for approved source retrieval."""
from __future__ import annotations

import argparse
import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SOURCES = (
    ("lab/sentence_learning/approved_source_retrieval.js", "approved_source_retrieval.js"),
    ("lab/sentence_learning/approved_pd_source_memory_data.js", "approved_pd_source_memory_data.js"),
    ("lab/sentence_learning/browser_extension/approved_source_retrieval_bootstrap.js",
     "approved_source_retrieval_bootstrap.js"),
)
EXPECTED_ORDER = [name for _, name in SOURCES]


def build_extension(output_dir: Path, match_pattern: str | None = None) -> Path:
    output_dir = output_dir.resolve()
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True)

    for source_rel, packaged_name in SOURCES:
        source = ROOT / source_rel
        if not source.is_file():
            raise FileNotFoundError(source)
        shutil.copyfile(source, output_dir / packaged_name)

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
    # Do not set world=MAIN. Chrome's default ISOLATED world keeps extension
    # code and approved memory inaccessible to page scripts.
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
    forbidden = {"editor_feature_integration.js", "editor_runtime_integration.js",
                 "editor_runtime_integration_bootstrap.js"}
    if forbidden.intersection(path.name for path in output_dir.iterdir()):
        raise ValueError("editing_runtime_must_not_be_packaged")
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
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--zip", type=Path)
    parser.add_argument("--match-pattern", help="CI-only override; never use for the private install package")
    args = parser.parse_args()

    output = build_extension(args.output_dir, args.match_pattern)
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
        "editing_runtime_included": False,
        "external_editor_source_copied": False
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
