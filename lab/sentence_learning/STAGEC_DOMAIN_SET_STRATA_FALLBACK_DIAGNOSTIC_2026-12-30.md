# Stage C domain-set strata and sparse mixed-domain fallback diagnostic

Date: 30 December 2026  
Purpose: count-only validation of the Train-only fallback for sparse mixed-domain normalized components.

## Reproducibility

- Workflow run: [52841434565](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841434565) — **SUCCESS**.
- Execution branch: `torah-ws2-domain-strata-plan-20261230`.
- Execution head: `771256bbc1bdd42c5a1bb34872a0ea6a6ec38153`.
- Output artifact: [18277393784](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841434565/artifacts/18277393784), containing only `reserved-holdout-plan.json` (16,784 bytes).
- Plan JSON SHA-256: `b885077b5a18eac35c3e22c2d35e7e2fd1acd7095bfa5230012b128ea20cbc7c`.
- Licensed source input: `extra_text.jsonl`, 258,020,149 bytes, SHA-256 `2dbb392e25fe39fc50c4afd64106f318eabbaf83fe0325529c0d184b964f1a45`.
- Seed: 42. Manifest: `stagec-private-blind-reservation-2026-12-30-v1`.

## Exact domain-set strata

Counts are for deduplicated source records and connected source-group components after normalized grouping, explicit forced-split handling, and reserved-holdout overrides.

| Exact domain set | Components | Records | Train records | Validation records | Test records (plan only) | Reserved records |
|---|---:|---:|---:|---:|---:|---:|
| Gemara | 5,357 | 93,572 | 74,589 | 8,958 | 8,952 | 1,073 |
| Shulchan Aruch | 1,282 | 9,861 | 7,847 | 1,086 | 910 | 18 |
| Torah | 901 | 22,912 | 18,495 | 2,210 | 2,097 | 110 |
| **Total** | **7,540** | **126,345** | **100,931** | **12,254** | **11,959** | **1,201** |

All three observed strata are single-domain. No mixed-domain stratum appears in this source snapshot.

## Sparse mixed-domain fallback result

| Metric | Result |
|---|---:|
| Sparse mixed-domain strata (fewer than 3 components) | **0** |
| Candidate components in such strata | **0** |
| Candidate records in such strata | **0** |
| Components actually assigned to Train by this fallback | **0** |
| Records actually assigned to Train by this fallback | **0** |
| Reserved components in sparse mixed strata | **0** |
| Components explicitly forced in sparse mixed strata | **0** |

**Conclusion:** the Train-only fallback did not run on the current licensed source snapshot. It caused no reduction in Validation/Test coverage for this build. Retain the conservative fallback as a defensive rule for future data, but no data-specific policy adjustment is indicated by this snapshot. Synthetic regression tests still cover the fallback, the single-domain fail-closed rule, and the normal three-way split.

## Reservation and leakage checks

- 20 private sources reserved: 13 Stage C sources plus 7 out-of-scope Rambam sources.
- 15 legacy public excerpts reserved.
- 33 source-related components plus 11 excerpt-related components; 44 total reserved components.
- 1,201 records reserved.
- One of the seven out-of-scope Rambam sources matched a Stage C component by normalized 24-gram; six were not present in the included Stage C source corpus.
- Zero reserved-source hash/component leakage into Train, Validation, or Test.
- Zero legacy excerpt leakage into the public splits.
- Zero normalized-text collisions between Train/Validation, Train/Test, and Validation/Test.

## Safety and scope

This is a hash/count-only `plan-only` result. It does **not** create Train/Validation/Test corpus files or Blind questions. The only output was `reserved-holdout-plan.json`; `source_texts_in_plan=false`. All flags remain false: public Blind questions created, answer key created/opened, packet created, inference, scoring, training, and model-weight changes.

The older committed split snapshot still has an operational permission-validator count of **8/20**. This plan proves 20 sources are reserved in the current plan; it does not yet prove 20/20 on a new authoritative Train/Validation snapshot. Continue with a separately built Train/Validation-only artifact and independent hash/component validator. Do not create a Blind packet or answer key.
