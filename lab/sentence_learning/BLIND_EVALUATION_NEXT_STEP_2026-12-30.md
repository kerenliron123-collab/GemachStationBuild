# Blind evaluation continuation — 30 December 2026

## Work completed in this continuation

- Rechecked branch `torah-blind-evaluation`; prior head was `7154a56855992256a2e4819c4804de7ec037faae`.
- Rechecked the existing private blind permission registry: 17 source-specific approvals exist, but only 3 sources are currently split-clean. The remaining 14 are blocked by Train/Validation/Blind overlap.
- Rechecked the 18 additional split-clean Rambam candidates. Their source-text fingerprints and split checks are recorded; 13 have visual print-scan comparison (9 exact matches, 4 conventional orthographic variants), and 5 remain pending scan verification. The source pages are still marked unreviewed, source authority review remains pending, and all 18 separate blind permissions remain pending. No candidate was promoted.
- Rechecked the normalized public-question collision audit: 18 cross-split collision pairs (10 Train/Validation, 7 Train/Blind, 1 Validation/Blind); 8 public excerpt question IDs are affected. Raw exact-text SHA-256 collisions across splits: 0.

## Metric disposition

The eight affected excerpt question IDs are now explicitly excluded from independent held-out excerpt metrics in the versioned sidecar:
`blind_public_question_collision_exclusions_2026-12-30.json`.

The original question and Train/Validation artifacts remain unchanged. The exclusion does not reveal or use answer material. Reference-only questions and unaffected excerpt questions remain separately reportable; no model scoring or answer-key operation was performed.

## Current gate

- Existing split-clean and authorized sources: 3.
- Required minimum: 20.
- Additional sources required: 17.
- New candidate blind permissions granted: 0.
- New blind packet / inference / scoring: none.
- Answer key opened or downloaded: no.
- Training, SFT, LoRA, GPU run, or weight changes: none.
- Main / production: unchanged.

The blind evaluation quality gate remains **BLOCKED**. Resolving the eight metric exclusions does not satisfy the 20-source requirement.

## CI

The prior CI run for commit `7154a56855992256a2e4819c4804de7ec037faae` passed. The metric-exclusion updates were committed afterward; a CI run for the latest commit has not yet been observed. Do not describe the latest commit as CI-passing until a run for that SHA completes successfully.

## Next required decision

The 18 new candidates still require final source-authority review and separate explicit `private_blind_evaluation_only` approval. Do not infer evaluation permission from source-text verification, scan comparison, existing source-preservation approval, or training permission. No candidate may be promoted before both checks are complete.
