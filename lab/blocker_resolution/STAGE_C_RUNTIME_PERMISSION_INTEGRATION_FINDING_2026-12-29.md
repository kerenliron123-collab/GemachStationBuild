# Stage-C integration discrepancy — 29 December 2026

## Finding
A read-only comparison of `torah-lab-stage-c` and `torah-lab-blocker-resolution` found that the 19 user-approved retrieval records are already present in stage-c, but the active permission-validation contract is internally inconsistent.

Observed on `torah-lab-stage-c`:
- `runtime_memory_permissions.jsonl`: 19 records.
- `approved_runtime_source_memory_data.js`: 19 records.
- All 19 permission records point to that registry and its current Git blob SHA `cba95f87c1dae96621cf7078a94c33178ac03177`.
- The 19 source IDs in that runtime registry match 19 of the 20 source IDs in the blocker-resolution registry.
- The additional blocker-branch source is `shulchan_aruch-a932a57ff15306a05af8`, the pre-existing separately authorized source.

But stage-c also contains:
- `approved_pd_source_memory_data.js`: only the original one-record registry (blob `ce0f55b05176881fdbaf9043779c99ab72849491`).
- `validate_runtime_memory_permissions.py`: hard-coded to validate `approved_pd_source_memory_data.js`, not `approved_runtime_source_memory_data.js`.
- `test_runtime_memory_permissions.py`: expects 1 permission and 1 JS record, while the current stage-c runtime permission file and runtime registry each contain 19.
- The longitudinal handoff/status text still reports one authorized retrieval source.

## Consequence
Do not describe stage-c as having only one permission without qualification: the 19 approved packet records exist in its separate runtime registry and permission file. However, the committed validator/test contract targets the other one-record registry, so the current state is inconsistent and cannot be treated as a clean, validated activation. No experiment should rely on these records until one canonical runtime registry is selected and the validator, tests, runtime loader, permissions, and blob-SHA references all agree.

## Safe resolution plan
1. On an isolated integration branch based on the latest stage-c, establish the intended canonical registry for runtime retrieval. Preserve the existing 19-record runtime registry unless code inspection proves it is unused; do not copy records into a second competing registry.
2. Update the validator and tests to validate the canonical runtime registry and its exact blob SHA. Explicitly test the 19 approved records and the separate existing permission if it is intended to remain in the same registry.
3. Trace the actual runtime loader/import path and confirm which registry it reads. Add a test that fails if the runtime loads a different registry from the one validated.
4. Run the full relevant CI on that isolated branch and update the longitudinal status/handoff only after the validator and runtime path agree.
5. Keep all permissions read-only. SFT/LoRA, rewriting, blind-holdout eligibility, training execution, and weight updates remain false. No merge or production change is authorized by this report.

## Branch comparison
- Base: `torah-lab-stage-c` at `de06dd1b82fbef79f185cab79d7e3b5818cbc615`.
- Head: `torah-lab-blocker-resolution`; comparison reports 11 commits ahead and 4 behind, with divergent history.
- Because histories diverged and the registry contracts differ, a direct merge or blind file copy is not a safe next step.
