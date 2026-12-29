# Runtime permission and loader audit — 29 December 2026

## Corrected finding
The earlier note describing a live validator/runtime mismatch on `torah-lab-stage-c` was based on comparing two distinct registry roles and is superseded. The current longitudinal branch has a dedicated runtime registry, validator, tests, and browser-extension loader.

## Actual browser-extension loading path
The read-only browser extension uses this order from `browser_extension/manifest.template.json`:
1. `approved_source_retrieval.js`
2. `approved_pd_source_memory_data.js`
3. `approved_runtime_source_memory_data.js`
4. `browser_extension/approved_source_retrieval_bootstrap.js`

The dedicated browser bootstrap reads `host.ApprovedRuntimeSourceMemory`, passes it into `ApprovedSourceRetrieval.createRetriever`, verifies hashes, and mounts only the read-only retrieval panel. The build script explicitly excludes the legacy general editor integration runtime. The extension uses Chrome's default isolated content-script world.

## Verified current longitudinal branch state
On `torah-lab-stage-c`:
- Active runtime registry: 19 records.
- Runtime permission JSONL: 19 rows.
- Validator targets `approved_runtime_source_memory_data.js` and checks the exact Git blob SHA.
- Unit test checks the repository's 19-record chain and license distribution.
- Browser smoke test requires 19 runtime records and verifies retrieval of both the existing Public Domain source and a CC-BY-SA source (Yoma 38a:6), including attribution display and exact text.
- The current guide records successful CI: Python 293/293 and Node 95/95; browser Chromium smoke test passed. See `lab/sentence_learning/RUNTIME_RETRIEVAL_PERMISSION_REVIEW_GUIDE_2026-12-29.md` and its linked Actions runs.

The older `editor_runtime_integration_bootstrap.js` references `ApprovedPdSourceMemory`, but it is explicitly not packaged by the browser-extension build. It is not the active browser-extension loader.

## Genuine discrepancy found in this isolated blocker branch
This branch had copied all 19 packet permissions into `approved_pd_source_memory_data.js`, giving 20 total active entries after adding the pre-existing Orach Chayim source. However, later rights review on stage-c found one packet source must be blocked:
- Source: `shulchan_aruch-a932a57ff15306a05af8`
- Reference: Shulchan Arukh, Choshen Mishpat 388:3
- Edition: Lemberg 1898
- Source SHA-256: `61146903790a1c9de9d6f6f686ebadf033e0a36251a8b21df2a0e6de08949850`
- Sefaria marks the exact version Public Domain, while the exact NLI record `NNL_ALEPH990020977730205171` marks it copyright-restricted with no use license. Exact scan/layer separation is not verified.

The source is retained in the underlying source-approval history, but it must not be active for retrieval until the conflict is resolved. This is a rights blocker, not a user-consent gap.

## Changes made on this isolated blocker branch
- Removed the rights-conflicted Choshen Mishpat record from the active JS source-memory registry.
- Removed its active runtime permission row.
- Preserved the explicit user decision in the approval/audit history.
- Added `runtime_retrieval_permission_exclusions.jsonl` with the exact blocked source ID, approval ID, edition, SHA-256, reason, and evidence URLs.
- Hardened `validate_runtime_memory_permissions.py` to fail if a rights-excluded source appears in either the active permission file or the active JS registry.
- Added a unit test for this fail-closed condition.
- Updated permission blob-SHA references and active source counts.
- Updated the handoff and approval report to distinguish approval of the request packet from final activation after rights review.

## Correct active gate state on this branch
```
runtime_retrieval_authorized_sources = 19
new_runtime_retrieval_authorizations = 18
blocked_rights_conflict_sources      = 1
training_authorized_sources          = 0
project_training_run_authorized      = false
blind_quality_gate_passed            = false
gpu_training_ready                   = false
training_started                     = false
model_weights_changed                = false
```

## Validation result — PASS
- GitHub Actions [#52595933708](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52595933708) completed successfully on commit `d83d83c76502a5a431120f15c26f7c721dac074e`.
- All 8 runtime permission unit tests passed.
- `validate_runtime_memory_permissions.py` passed against the active registry and rights-exclusion file.
- Verified: 19 active permission rows, 19 exact matching runtime records, and 1 separately blocked rights-conflict source.
- All active permission rows point to current registry blob `12cdc767106b35a16bf5aa92e34afe96bb4acf69`.

The earlier statement of a stage-c validator/runtime mismatch is superseded: the current stage-c browser-extension loader, registry, validator, and tests agree. This blocker branch's own extra Choshen Mishpat record was the rights issue corrected here. No merge, PR, production change, inference, training, or weight update was performed.
