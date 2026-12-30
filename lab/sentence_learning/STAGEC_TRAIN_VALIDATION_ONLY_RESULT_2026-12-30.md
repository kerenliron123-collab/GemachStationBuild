# Stage C Train/Validation-only artifact — 30 December 2026

## Result

**PASS — Train/Validation-only build and independent post-download verification.**

- Workflow run: [52845194603](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52845194603)
- Workflow conclusion: SUCCESS. All steps passed, including original Stage C tests, normalized grouping, reserved-holdout patch, Train/Validation-only regressions, build, independent artifact-content checks, and upload.
- Artifact: [18278898258 — stagec-train-validation-only-20sources-15excerpts](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52845194603/artifacts/18278898258)
- Artifact size: 29,828,995 bytes.
- ZIP SHA-256: `da6d0f404315301cf47c8cd25268ff79257fcd9443d3e1feba82799190cf0f79`.
- Downloaded and independently opened after upload; ZIP CRC verified.

## Exact artifact contents

The ZIP contains exactly four files and no others:

| File | Bytes | SHA-256 |
|---|---:|---|
| `train.jsonl.gz` | 26,625,938 | `21bc26c939e2385f67c0e4fd1aa3b53e7393cd2ab8f489569629cb9e9320acd0` |
| `validation.jsonl.gz` | 3,209,675 | `110741a9d7b146be6072e691b9b09b295830fa3ace3ab9568eeacb4c588ac622` |
| `reserved_component_audit.json` | 6,597 | `7d276b1676fb671e833a1b0b3de2528a8a4ab44482f08b0adb283ae07dc9cc14` |
| `manifest.json` | 2,979 | `6b4c1565936a64ea130817e5c4a481710562d0df225c1dc5f307e2155c72ad74` |

## Counts

| Partition | Records |
|---|---:|
| Train | 100,931 |
| Validation | 12,254 |
| Test — withheld, no file emitted | 11,959 |
| Reserved holdout — withheld | 1,201 |
| **Total** | **126,345** |

The reserved holdout contains 44 whole connected components. The 20 protected source IDs comprise 13 Stage C sources and seven Rambam sources outside this Stage C corpus. All 15 affected public excerpt question IDs are reserved outside Train/Validation.

## Independent checks after download

- ZIP CRC: OK; exactly four expected files.
- Train and Validation rows: every row's exact text SHA-256 was independently recomputed and matched `text_sha256`.
- Source provenance hashes: all rows carry a 64-character `source_text_sha256`; the build reports zero text/source hash mismatches in both splits.
- Record IDs: no duplicates across Train and Validation.
- Normalized Train/Validation text intersection: 0.
- Protected source raw-hash matches in Train/Validation: 0.
- Protected excerpt normalized-hash matches in Train/Validation: 0.
- Manifest leakage counters: zero for private-source hashes, private-source components, reserved excerpts, and normalized split overlap.

## Scope and limits

This is a Train/Validation-only artifact for the Stage C corpus, based on the pinned licensed source snapshot. The seven protected Rambam passages outside the Stage C domain remain covered by their separate full-Rambam chapter-level plan; this artifact does not itself provide Rambam Train/Validation records and must not be counted as the final combined 20/20 dataset until that separate data artifact exists and passes its own checks.

No Test data file, Blind question, answer key, packet, inference, scoring, trainer, optimizer, checkpoint, adapter, SFT/LoRA run, or model-weight update was produced. No source permission was expanded. All changes remain in the isolated WS2 research branch; no merge or production/main update occurred.

## Next required step

Create the analogous Rambam Train/Validation-only artifact from the pinned 84-file main-text corpus using its separate chapter-level 9-passage holdout plan (7 metric-eligible passages and 2 public-overlap exclusions). Independently verify that artifact, then validate the combined split isolation against the exact Stage C and Rambam artifacts before updating the operational `current_clean_authorized_sources` count. The quality/evaluation gate remains closed; no Blind packet or inference is authorized by these data-build results.
