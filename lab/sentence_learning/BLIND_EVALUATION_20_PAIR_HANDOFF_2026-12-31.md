# Blind evaluation handoff — 20 paired sources — 31 December 2026

## Status

**20/20 previously completed baseline-vs-memory source pairs have been assembled into a locally generated, randomized 40-candidate blind-review form.** This supersedes the earlier 15-pair partial-packet status for the current experiment.

No human ratings have been collected yet. No positive quality claim is made.

## Reused experiment runs

| Run | Artifact | Completed pairs | Result |
|---:|---:|---:|---|
| [52849503119](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849503119) | 18282880136 | 1 — Genesis 1:1 | success |
| [52851396279](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52851396279) | 18282523262 | 14 | success |
| [52920007900](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52920007900) | 18310079889 | 5 — Rambam, Foundations of the Torah 1:1–1:5 | success |

- Total: **20 distinct source pairs**, 0 failed pairs.
- The later Genesis workflow run [52920201139](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52920201139) was **skipped**; it is not a pending or required rerun.
- All 20 reports passed the paired controls: identical source fingerprint, same generator model, prompt version and temperature across arms, strict source fidelity in both arms, verified memory injection, baseline with zero approved-memory examples, and memory with one approved-memory example.
- Generator: `dicta-il/DictaLM-3.0-1.7B-Instruct`; prompt: `sentence-lab-v3`; temperature: `0.45`.

## Permission and split verification

The 20 approval IDs were independently checked against the current four registries:
- exact-source human approval;
- read-only exact-source runtime retrieval permission;
- separate private blind-evaluation permission;
- current split-isolation record.

**20/20 passed.** Source-text SHA-256 matched across all four records for every source. Every record remains explicitly ineligible for SFT/LoRA and model-weight updates. The pair experiments used the approved read-only inference scope only.

## Blind-review packet

A local, self-contained Hebrew reviewer page was generated from the 20 completed reports:
- 20 source pairs, 40 candidate ratings, 40 unique blind IDs;
- candidate order randomized and labelled A/B;
- reviewer page excludes arm/model/prompt/source identifiers and all private mapping fields;
- owner-only mapping is stored separately and must not be shared with the reviewer;
- reviewer page and mapping are intentionally not committed to this repository because the page contains approved private source/candidate text and the mapping reveals the experiment arms.

**Important observation:** the first candidate texts are exactly identical in **12 of the 20 pairs**. Reviewers should score identical A/B text equally; this is a genuine tie, not a missing result. Each pair includes the same source text for both candidates.

Local files prepared on 31 December 2026:
- `/mnt/data/blind-review-20.html` — reviewer-facing form; collect all 40 ratings and export `blind-ratings-20.jsonl`.
- `/mnt/data/owner-key.json` — private A/B-to-arm mapping. Keep separate from the reviewer file.

The form's JavaScript syntax and key structure were checked. Each pair maps exactly one A and one B to baseline and memory. The HTML contains no private arm mapping.

## Quality gate and execution boundary

- Human blind ratings collected: **false**.
- Independent semantic review collected: **false**.
- New candidates pending review: **true**.
- Model weights changed: **false**.
- SFT/LoRA, optimizer, adapter or checkpoint created: **false**.
- No blind test answer key was opened or downloaded.
- No main/production change or merge was made.

The current 20-pair form is sufficient for the predefined minimum paired-source count, but it is not itself evidence of improvement. After ratings are received, unblinding must occur only through the owner key and the existing scorecard. A positive signal requires the lower bound of the 95% bootstrap confidence interval for paired human quality-score improvement to be greater than zero.

## Next action

Collect a complete reviewer rating file for all 40 blind IDs. Do not reveal the owner key until ratings are complete. Then apply the key and run the existing scorecard; leave the quality gate closed unless the full 20-pair requirement and positive confidence rule both pass.

No SFT/LoRA training or weight update is permitted on these 20 sources: their permissions are limited to read-only retrieval and private blind evaluation.
