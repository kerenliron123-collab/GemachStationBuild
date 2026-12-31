# Blind evaluation handoff — 20 paired sources — 31 December 2026

## Final status

**20/20 baseline-vs-memory source pairs completed. The exact-source quality check has now been completed automatically; human ratings are not required for this exact-copy task.**

The deterministic audit is recorded in `BLIND_EVALUATION_AUTOMATED_EXACT_FIDELITY_AUDIT_2026-12-31.md`.

## Reused experiment runs

| Run | Artifact | Completed pairs | Result |
|---:|---:|---:|---|
| [52849503119](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849503119) | 18282880136 | 1 — Genesis 1:1 | success |
| [52851396279](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52851396279) | 18282523262 | 14 | success |
| [52920007900](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52920007900) | 18310079889 | 5 — Rambam, Foundations of the Torah 1:1–1:5 | success |

- Total: **20 distinct source pairs**, 0 failed pairs.
- The later Genesis workflow run [52920201139](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52920201139) was **skipped**; it is not a pending or required rerun.
- All 20 reports passed paired controls: same source fingerprint, generator, prompt version and temperature across arms; strict source fidelity in both arms; verified memory injection; baseline with zero approved-memory examples; memory with one approved-memory example.
- Generator: `dicta-il/DictaLM-3.0-1.7B-Instruct`; prompt: `sentence-lab-v3`; temperature: `0.45`.

## Permission and split verification

The 20 approval IDs were checked against the exact-source approval, read-only runtime-retrieval permission, separate private blind-evaluation permission, and current split-isolation registry.

**20/20 passed.** Source-text SHA-256 matched across all four records for every source. Each source remains explicitly ineligible for SFT/LoRA and model-weight updates. The pair experiments used approved read-only inference scope only.

## Deterministic exact-source audit

The first candidate from each arm was compared character-for-character with the exact source text in the experiment report.

| Metric | Baseline | Memory |
|---|---:|---:|
| Exact matches | 12/20 | 17/20 |
| Exact-match rate | 60% | 85% |

- Candidate outputs identical between arms: **12/20**. All 12 were also exact source matches.
- Memory-only exact matches: **5**.
- Both arms failed exact matching: **3**.
- Baseline-only exact matches: **0**.
- Paired improvement: **+0.25**.
- 95% paired bootstrap interval: **[+0.10, +0.45]**, 4,000 samples, seed 42, source-ID order matching the scorecard.

The results remained 12/20 vs 17/20 after whitespace normalization and after removal of niqqud/taamim. Therefore the measured differences are not only spacing or vocalization differences.

**Decision:** the exact-source fidelity quality gate passes for this task. A human subjective rating form is unnecessary for this deterministic copy metric under the user's instruction. This conclusion does not establish semantic, interpretive, explanatory, summarization or halakhic quality.

## Reviewer packet

The local `blind-review-20.html` and private `owner-key.json` were generated earlier. They are no longer required for the exact-source metric and should not be sent for human rating. Keep the owner key private; it reveals the baseline/memory mapping. No private key or source/candidate packet is committed to this repository.

## Training and execution boundary

- The paired experiment tested read-only memory retrieval, **not model-weight training**.
- SFT/LoRA, optimizer, adapter or checkpoint created: **false**.
- Model weights changed: **false**.
- No blind answer key was opened or downloaded.
- No main/production change or merge was made.

The exact-source quality gate passing does not authorize SFT on these 20 sources; their permissions remain read-only retrieval and private blind evaluation only. The separate Tanach.us SFT candidate remains blocked from training until its original conversion hashes are reconciled and the trainer's required three-way split/preflight is correctly satisfied without exposing blind-test content. No synthetic test split may be created and no blind text may be opened to bypass this blocker.

## Next action

Continue SFT data reconciliation and full trainer-preflight compatibility on the isolated research branch. Do not rerun the 20 paired experiments, do not collect the 40 human ratings, do not change weights, and do not merge or modify main/production.
