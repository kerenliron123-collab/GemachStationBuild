# ASR/editor End-to-End verification report — 31 December 2026

Branch: `torah-ws4-asr-editor-quality-20261230`  
Fix commit: `a1980978cf5048e154dc127bf4b45f143f16d8bb`  
Workflow: [Approved source browser extension smoke test — run 52999347949](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52999347949)  
Job: `extension-package-and-browser`, ID `164101343166`, conclusion `success`.

## Scope

The workflow built the approved-source browser extension in an isolated CI profile, ran the extension Chromium smoke test, then ran the live E2E against a pinned, read-only upstream editor snapshot:

- Repository: `netivdosIL/style-editor-models`
- Commit: `5f6d0b6959994189b6cb6caf827240ccd3f4e120`
- Editor blob SHA: `4ebe8d793f52c0488b56e22bc1c6f63bf39ff871`
- Environment: isolated Chromium profile, localhost, outbound HTTPS blocked.
- Model inference: not run.
- Production files modified: false.

The first E2E attempt failed because the fresh profile displayed the editor's welcome dialog above the source-search control. The research-branch test was corrected to dismiss the dialog through its normal `#welcome-start` UI action and wait for it to close. No editor source or production file was edited.

## Live editor E2E result

**PASS** — all recorded assertions returned true:

| Check | Result |
|---|---|
| Welcome dialog dismissed in first-run profile | PASS |
| Pinned editor loaded and IndexedDB ready | PASS |
| Exact source lookup, exact display and clipboard copy | PASS |
| Copy does not mutate user text | PASS |
| Rejected correction leaves text unchanged | PASS |
| Accepted correction is applied only after explicit approval | PASS |
| Stale suggestion is rejected without text damage | PASS |
| Save and version snapshot | PASS |
| Restore previous saved version | PASS |
| Undo/redo after restore | PASS |
| Restored text can be saved again | PASS |

The separate extension smoke test also passed. Its log recorded `editorUnchanged=true`; the live E2E report recorded `production_files_modified=false`. The exact check JSON is in the workflow log.

## Limits

This is an E2E pass against the pinned upstream editor snapshot and an isolated extension build. It is not a deployment or production integration test; none was performed or authorized. It does not demonstrate ASR model accuracy, model inference, model-weight changes, or a fresh blind-set result.

## Related ASR validation baseline

Before the domain-schema expansion, Stage-C CI run [52961133608](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52961133608) passed 108 Python unit tests, 88 Node tests, and Python compileall. A subsequent branch commit adds explicit `tosafot_reading` and `tanakh_reading` domains, with relevant unit tests. Its validation result is pending.

No main branch, production code or model weights were modified.
