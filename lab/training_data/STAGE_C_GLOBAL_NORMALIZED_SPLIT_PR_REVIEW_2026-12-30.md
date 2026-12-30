# Stage C review — normalized split isolation and private holdout plan-only
Date: 30 December 2026

## Status and scope

This pull request remains a **Draft for review only**. It is not approved for merge. The PR-only CI validates synthetic fixtures and patch compatibility; it does not download the licensed source corpus or produce any corpus, Blind packet, question, answer-key, inference, score, training run or weight change.

The purpose is to address two separate integrity issues without opening the private evaluation material:

1. Globally link fully normalized duplicate source records before any split assignment, and fail closed on residual normalized leakage.
2. Build a **plan-only** reservation report that identifies all private evaluation sources and legacy public excerpts which must be kept out of public Train/Validation/Test.

## Normalized content grouping

The existing Stage C builder is stored as a pinned gzip source. The PR applies exact-anchor patches only to an isolated decompressed copy. The normalized key uses NFKC, HTML-entity decoding, lowercase, removal of Unicode Mark characters (including Hebrew niqqud and ta'amim), punctuation/symbol-to-space conversion, whitespace collapse and SHA-256.

Source-group keys with identical normalized full text are linked through the existing Union-Find component stage before split assignment. Distinct source records, citations, works, references and provenance remain intact. Existing exact deduplication behavior is not broadened. A separate normalized leakage check requires zero cross-split matches and records counts in the manifest.

The sparse mixed-domain fallback is still a review issue: a component in a mixed-domain stratum with fewer than three independent components is assigned to Train by the current normalized-only patch. It needs a full distribution review before any actual Train/Validation build is considered. The plan-only holdout stage runs before split assignment and therefore reserves these components rather than letting that fallback absorb them.

## Private holdout plan

The hash-only sidecars are based on the separate approved-source permission register and the audited legacy public Blind questions artifact. The package contains no source text and no answer key.

- **22/22** exact private source-text SHA-256 values are required to be found exactly once in the pinned source input. Missing or ambiguous matches fail closed.
- All 22 private sources remain reserved outside public Train/Validation/Test. **20** are eligible for independent private evaluation; **2** are excluded from independent metrics because of overlap with public excerpt questions, but are still reserved.
- The eight already-audited public excerpt questions are fingerprinted. Exact normalized matches or shared normalized 24-grams reserve their whole linked source component; short excerpts use exact normalized hash matching.
- The report emits counts and hashed component identifiers only. It does not emit source text, question IDs, source references or the source SHA values.
- A missing component-map entry or incomplete reservation configuration stops the plan.

The reservation planner currently **computes and reports** which components must be reserved. It does not yet materialize a new Train/Validation corpus or a private Blind packet. The next step after a successful plan is a separate reviewed implementation of the reservation in the split allocator, followed by a fresh build and independent audit. No Blind artifact should be generated as part of that work.

## Plan-only boundary

The builder CLI used by this PR refuses full corpus, Blind-question and answer-key generation. Its only permitted CLI path is `--plan-only` with both pinned fingerprint manifests. It exits before split assignment and writes exactly one `reserved-holdout-plan.json`; it refuses to mix with an existing output directory. There is no override flag to enable public Blind artifacts.

The Stage C preparation workflow has been changed from automatic `push` to **manual `workflow_dispatch` only**, with a single `plan-only` choice. If manually run, it first applies the patches and runs synthetic tests, then downloads only the already-pinned licensed source corpus (run `51358867399`) to calculate the hash-only reservation plan, and uploads only that plan for seven days. It does not generate or upload Train/Validation data, public Blind questions or an answer key.

**The manual plan workflow has not been run.** Running it would download the licensed source corpus. That source-data step has not been authorized or executed in this review task.

## Validation evidence

Local validation on an isolated copy of the exact decompressed builder after applying both patchers:

- Base Stage C builder tests: 8 passed.
- Normalized global-grouping regression test: 1 passed.
- Holdout helper tests: 13 passed.
- Builder/holdout integration tests: 6 passed.
- Total: **28/28 passed**; Python compilation passed.
- Both workflow YAML files parse successfully.
- PR-only workflow static gates confirm it contains no artifact download/upload action and the preparation workflow has no automatic push/PR trigger, requires manual plan-only dispatch, and does not name public Blind/answer-key artifacts.

The local suite uses synthetic fixtures and sidecar fingerprints only. It is not a run on the actual licensed source corpus, and it does not validate final split counts or distribution.

## Bundle inventory

`lab/training_data/reserved_holdout_plan_bundle.tar.xz` contains:

- `apply_reserved_holdout_plan_patch.py`
- `holdout_reservation.py`
- `test_holdout_reservation.py`
- `test_builder_holdout_integration.py`
- `private_blind_holdout_source_hashes.json` (22 SHA-256 values only)
- `legacy_public_excerpt_fingerprints.json` (eight public question fingerprints only)

Bundle SHA-256: `ea04197b30366400e3410b6b34a52095b6ef4c47ec40520fb34037f56055dd86`.

## Explicit stop conditions

- Do not merge this PR automatically or manually as a side effect of CI.
- Do not run the manual plan-only workflow until source-corpus dowload is separately authorized.
- Do not open/download the Blind answer key, create Blind questions/packets, run inference/scoring, start SFT/LoRA, update model weights or deploy to production.
- Do not treat the 28 synthetic tests as evidence that the corpus itself is ready or that the Blind gate passed.
- Do not merge this PR or deploy to production; this update is limited to the draft PR branch.
