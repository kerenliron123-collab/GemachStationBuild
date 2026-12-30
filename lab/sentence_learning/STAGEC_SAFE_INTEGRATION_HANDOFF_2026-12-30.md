# Stage C reserved-holdout safe integration — handoff

Date: 30 December 2026  
Branch: \`torah-stagec-reserved-safe-integration-20261230\`  
Base Stage C source: \`c342e9101641d10d9a6bf12ee9db2c88f9a1eeb8\`  
Integration commit containing workflow: \`b3dd1ee20276cda32ecb452a3a52359a4ba9bf05\`

## Result

The isolated integration workflow [run 52839533125](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52839533125) completed **SUCCESS**.

Artifact: [18278520044 — stagec-reserved-holdout-plan-only](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52839533125/artifacts/18278520044)

The downloaded artifact ZIP was independently inspected. It contains exactly one file:
- \`reserved-holdout-plan.json\`
- 8,990 bytes
- SHA-256: \`eb9cfca890f2083e0a4440dc5665df42376c13da192377ec3e970c8fe6135085\`

## What was integrated and tested

The branch contains the exact normalized-content grouping patch, the private reserved-holdout patch, the hash-only manifest builder, source/permission registries and a separate safe workflow.

The workflow:
1. Downloads only the pinned historical licensed source artifact.
2. Unpacks the expected source JSONL.
3. Fetches the exact Stage C builder and test suite from the pinned base commit \`c342e9101641d10d9a6bf12ee9db2c88f9a1eeb8\`.
4. Runs the original Stage C tests.
5. Applies normalized grouping and then reserved-holdout to isolated copies.
6. Runs the reserved-holdout synthetic test suite.
7. Builds the hash-only source manifest from the permission registry.
8. Executes only \`--plan-only\` against the full licensed source file.
9. Validates the plan-only output contract and uploads only the one JSON plan.

It does not write to \`torah-lab-stage-c\` or \`main\`.

## Independently verified result

| Measure | Result |
|---|---:|
| Deduplicated source records | 126,345 |
| Train (planned only) | 100,931 |
| Validation (planned only) | 12,254 |
| Test (planned only) | 12,003 |
| Reserved holdout | 1,157 |
| Reserved components | 41 |
| Protected sources | 20 |
| Stage C domain sources | 13 |
| Additional Rambam permissions | 7 |
| Legacy public excerpts reserved | 8 |

The 1,157 reserved records comprise 33 source-related components and eight legacy excerpt components.

All 20 protected source IDs are represented in the plan. One of the seven out-of-scope Rambam passages is additionally found in the Stage C source file by three normalized 24-gram matches despite no exact raw SHA match; its matching component is reserved. This does not change the approved source edition or source SHA.

Independent isolation counts in the artifact:
- Protected source hash leakage in Train/Validation/Test: 0 / 0 / 0.
- Protected source component leakage in Train/Validation/Test: 0 / 0 / 0.
- Legacy public-excerpt leakage in Train/Validation/Test: 0 / 0 / 0.
- Normalized-content collisions Train–Validation, Train–Test, Validation–Test: 0 / 0 / 0.

## Strict boundary

The result is **plan-only**. No corpus split files were written. No Blind questions, answer key, packet, inference, scoring, training, optimizer, adapter, checkpoint or model-weight changes were produced.

The two public-overlap Rambam sources remain excluded from independent metrics; they are included only in split-hygiene reservations.

## Next safe engineering step

Extend the isolated builder with a separately tested \`--public-splits-only\` mode that writes only the public Train and Validation data (and, only if explicitly defined and needed, non-Blind public metadata), while:
- treating reserved_holdout as mandatory before split assignment;
- never writing protected source text to public partitions;
- never creating public Blind questions, answer keys, packets or reviewer bundles;
- failing closed if any protected source or normalized component leaks;
- preserving source text, attribution, edition and license metadata;
- running deterministic rebuild and a second independent audit.

Do not use the default/full build path. Do not merge or push to Stage C/main until the safe output contract and independent audit pass and an explicit approval is received.


## Public Train/Validation-only build — 30 December 2026, 21:17 UTC

Workflow [52841478679](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841478679) completed **SUCCESS**.

Artifact [18278715782 — stagec-public-train-validation-only](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841478679/artifacts/18278715782) was downloaded and independently inspected.

### Artifact contents

The ZIP contains exactly three files:
- \`train.jsonl.gz\` — 100,931 records; 26,383,044 bytes; compressed SHA-256 \`1f2a19708b02b42628609022e7ee1fe571e35a7378f008d285f88ff008421f5d\`; uncompressed JSONL SHA-256 \`15dba9ec213f4efec765d2cea5083766ad25771df6e2533fbf9f5c46be0fdebd\`.
- \`validation.jsonl.gz\` — 12,254 records; 3,181,367 bytes; compressed SHA-256 \`e9537ecf6f846ed4a3fe90a23b1963187d88d6625082ef4afe8b7695d58d8cab\`; uncompressed JSONL SHA-256 \`6d68d6a18fbff33dc6a17972d99ba5000e1d176c3c496221e74b1f5c945daba7\`.
- \`public-splits-manifest.json\` — 2,163 bytes; SHA-256 \`1a81aa5157455aada21a63bff57d0cba7fd0bdd6a54653cc0f93d5bc8d3e4106\`.

ZIP size: 29,574,015 bytes. ZIP SHA-256: \`9957f9429346d4ebdcbef20a5acc0206a6d98d84cc18209e392a0c3d42620866\`.

### Independent verification after download

- File list exactly matches the three allowed outputs.
- Train: 100,931 JSONL records, 100,931 unique record IDs, every row labelled \`train\`, no empty text.
- Validation: 12,254 records, 12,254 unique IDs, every row labelled \`validation\`, no empty text.
- Train/Validation IDs are disjoint; normalized content collisions are 0.
- Manifest reports 20 protected sources, 1,157 reserved records / 41 components, including all 13 Stage-C permissions plus seven separate Rambam permissions; eight legacy public excerpts are reserved.
- Manifest's forbidden-output flags are all false: no Test split, Blind questions, answer key, packet, reviewer bundle, reserved text, inference, scoring, training, Trainer/Optimizer, adapter, checkpoint or model-weight change.
- The workflow's second independent auditor additionally checked every public row against all 20 protected-source exact hashes and normalized 24-gram hashes plus all eight legacy excerpt hashes. It passed.

### Scope boundary

This is the first actual **public Train/Validation data artifact** from the safe isolated integration. It is not a Blind evaluation packet and it contains no Test split or reserved-holdout records. No model training has been run. Do not use the artifact as authorization to train or to run Blind inference. Keep it on the research branch until separately reviewed and approved.

## Audit note — temporary main-branch file correction

The handoff file itself was initially created without the explicit branch argument and therefore briefly landed on the repository default branch. It was immediately copied to this research branch and deleted from \`main\` in a corrective commit. Current \`main\` is \`3fb4ccf98571e8b33f0138a6648f087b9d31caf1\`; comparing it to the prior reference \`87ade0f988e725881e3b2f0e16c33061d462707e\` shows zero net file changes. The two add/delete commits remain in history; no production or builder code was changed on \`main\`.
