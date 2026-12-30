# Stage C review — normalized split isolation and private holdout plan-only
Date: 30 December 2026

## Status

This PR remains **Draft for review only** and is not approved for merge. Its PR CI uses synthetic fixtures only. The manual plan workflow has not been run.

## Changes

1. Link globally identical fully normalized source texts before split assignment. Normalize NFKC, HTML entities, lowercase, Unicode Mark removal (including niqqud and ta'amim), punctuation/symbols to spaces, whitespace collapse and SHA-256. Residual normalized matches across partitions fail closed. Distinct provenance records remain intact.
2. Add a hash-only holdout planner. It requires exact single matches for all 22 private source SHA-256 fingerprints; all 22 remain reserved, 20 qualify for independent metrics and 2 are excluded from those metrics due to public-excerpt overlap. Eight legacy public excerpt fingerprints reserve their linked components. The report emits counts and hashed component identifiers only.
3. Replace automatic preparation triggers with manual workflow dispatch, and allow only `plan-only`. The plan workflow retrieves a pinned licensed corpus, so running it requires separate authorization.

## Limitations

The planner reports components to reserve but does **not** yet apply reservations to a final Train/Validation allocator, create a private Blind packet, or build a corpus. A separate reviewed allocator change and independent audit remain necessary. The normalized-only fallback assigns sparse mixed-domain strata with fewer than three independent components to Train; distribution review is required before any actual split build.

The source-corpus artifact's internal file layout has not been verified in this review, and the manual plan workflow has not run. Its input discovery therefore remains unverified until a separately authorized plan-only execution.

## Validation

On an isolated copy of the exact pinned Stage C builder after applying both patchers: 8 base builder tests + 1 normalized-grouping regression + 13 holdout helper tests + 6 builder/holdout integration tests = **28/28 synthetic tests passed**. Python compilation, YAML parsing and local static workflow safeguards passed. This does not validate the actual licensed corpus and does not prove the Blind gate passed.

The PR workflow reassembles the hash-only bundle from nine small binary parts, checks SHA-256 `ea04197b30366400e3410b6b34a52095b6ef4c47ec40520fb34037f56055dd86`, and runs `xz -t` before extraction.

## Stop conditions

- Do not run the manual plan-only workflow until source-corpus access is separately authorized.
- Do not download/open the Blind answer key, create Blind questions or packets, run inference/scoring, start SFT/LoRA, change model weights or deploy.
- Do not treat synthetic tests as a clean corpus or a passed Blind gate.
- Do not merge or deploy this Draft PR.
