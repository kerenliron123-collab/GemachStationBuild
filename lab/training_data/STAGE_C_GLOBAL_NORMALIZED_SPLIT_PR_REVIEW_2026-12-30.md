# Pull Request review — global normalized split isolation for Stage C
Date: 30 December 2026

## Purpose

This PR proposes a narrow, fail-closed improvement to the Stage C corpus builder so that identical text after normalization is assigned to only one split, even when records belong to different works, references, or top-level domains.

Base branch at PR preparation: `torah-lab-stage-c`, commit `c342e9101641d10d9a6bf12ee9db2c88f9a1eeb8` (the current Stage C head when clean PR #9 was opened).

## Changes in this PR

1. Adds `lab/training_data/apply_normalized_content_split_patch.py`. The workflow uses it after unpacking the pinned compressed builder and tests. It creates a patched candidate copy; exact patch anchors must match once each or the workflow stops.
2. Updates `.github/workflows/prepare-torah-training-test-corpora.yml` to apply the patch before unit tests and before any corpus build.
3. Adds `.github/workflows/stagec-normalized-split-patch-tests.yml`, a PR-only test workflow. It validates the patch against the compressed builder and compressed test suite, without downloading source corpus or producing any artifacts.
4. This review document records behavior and remaining risks.

## Algorithm and intended behavior

- Normalize text using NFKC, HTML entity decoding, lowercase, removal of Unicode Mark characters (including Hebrew niqqud and ta'amim), conversion of punctuation and symbols to spaces, and whitespace collapse.
- Hash the normalized text with SHA-256.
- Link all source-group keys that have the same normalized-text hash through the builder's existing Union-Find component stage, before split assignment.
- Preserve every distinct source record, text, work, reference, attribution, and source metadata. This grouping is for split assignment only.
- Keep the existing exact-text deduplication within a top-level domain unchanged.
- Retain the existing raw-text SHA-256 leakage check and add a second normalized-text leakage check across Train, Validation, and Test. Any nonzero overlap stops the build.
- Record normalization details and normalized leakage counts in the output manifest.
- Where cross-domain linking produces fewer than three independent components in a mixed-domain stratum, the candidate patch defaults every component in that stratum to Train. This intentionally sacrifices Validation/Test coverage for those sparse mixed-domain components rather than fragmenting linked text across partitions. Explicit forced-split rules are applied afterward to the whole component; contradictory forced splits still fail closed.

The blind excerpt questions are generated from the Test records by the existing builder. Therefore, preventing normalized overlap between Test and Train/Validation before question generation also protects the excerpt text exposed in Blind questions.

## Test evidence

The same patch applier and candidate patch were tested in the research branch in GitHub Actions run `52832421833`:
- Original Stage C builder tests: 8/8 passed.
- Standalone normalized-grouping prototype tests: 10/10 passed.
- Patched Stage C candidate builder tests: 9/9 passed.

The PR-only workflow passed on clean PR #9 head `7cef1825cd41c49404a88d7cfae66263ee890107` in GitHub Actions run `52839591465`: **12/12 tests passed**. This includes three focused cases for (a) assigning fewer than three mixed-domain components to Train, (b) retaining the fail-closed error for fewer than three single-domain components, and (c) allowing all three partitions when there are three mixed-domain components. The global normalized-duplicate integration test also passes. The static normalized-leakage and manifest safeguards passed. The workflow intentionally does not download the source corpus, create the Train/Validation/Blind artifacts, or access an answer key.

## Important risks and review points

1. The current source builder is stored as a gzip file. This PR keeps that pinned compressed input unchanged and applies a versioned, exact-anchor patch after decompression. If the compressed source changes and the anchors no longer match exactly, the workflow fails closed; the patcher must then be reviewed and updated.
2. The Train-only fallback for sparse mixed-domain components is conservative for leakage prevention but can reduce Validation/Test representation in the affected domains. It is tested separately from ordinary three-way splits and the existing single-domain fail-closed rule. The real magnitude cannot be known from synthetic tests; before any use, the first full corpus manifest must be reviewed for per-domain split counts and compared with the old manifest. A large skew should block use and require a separately reviewed policy change.
3. This is normalized full-text equality, not fuzzy or semantic matching. It targets the observed collisions; it does not establish semantic equivalence or source correctness.
4. A successful PR-only test proves the patch and regression tests run on a synthetic fixture. It does not prove the full licensed source corpus builds successfully or that the resulting distribution is acceptable.

## Safety and scope

- No source corpus was downloaded or processed during PR preparation.
- No Train/Validation/Blind artifacts were generated or replaced.
- No existing/private Blind artifact or reserved answer key was downloaded or opened. The pre-existing synthetic builder unit test `test_build_separates_test_and_answer_key_and_excludes_rights_conflict` creates a disposable answer-key file from fixture rows in a temporary directory and reads that synthetic file only to verify question/key separation; it is not the private answer key and is not uploaded.
- No inference, scoring, SFT, LoRA, training, model-weight update, or permission expansion occurred.
- The proposed change does not grant source-preservation, runtime retrieval, Blind evaluation, or training rights.
- No change was made to `main` or production.

## Maintainer action after review

Do not merge automatically. Review the patch, its exact-anchor behavior, and the sparse mixed-domain Train-only fallback. Once accepted and merged, the existing Stage C preparation workflow will run on the branch because the patch applier is included in its path filters; that run will download the already-pinned licensed source corpus and generate new, separately uploaded Train/Validation, Blind questions, and answer-key artifacts. Inspect the resulting manifest and normalized leakage counts before using any output.
