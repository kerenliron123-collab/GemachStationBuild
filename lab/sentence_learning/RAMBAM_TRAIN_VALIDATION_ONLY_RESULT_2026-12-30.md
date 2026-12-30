# Rambam Train/Validation-only artifact — cross-corpus aligned — 30 December 2026

## Result

**PASS — Rambam Train/Validation-only artifact generated from the pinned 84-file corpus and aligned to the Stage C split map.**

- Workflow: [52847551297](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847551297) — SUCCESS.
- Artifact: [18279644344 — rambam-train-validation-only-9sources-15excerpts](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847551297/artifacts/18279644344).
- ZIP size: 4,135,145 bytes.
- ZIP SHA-256: `7552bbb7d2a7bd64c8b457ca5196621581838ab87d0abbdb54a1be80dd5f15e3`.
- The uploaded ZIP was downloaded and independently opened; CRC OK; exactly four files, with no Test split or Blind/answer-key artifacts.

## Pinned source and exact record counts

- Repository: `Sefaria/database_export`.
- Revision: `bcae86630cee5a81feb9126d7e60142468188465`.
- Edition: `Wikisource Mishneh Torah`.
- License: CC-BY-SA; Hebrew.
- Main text only: 84 files / 7,131,808 bytes; 1,004 chapters; 15,055 non-empty text segments.

| Partition | Records | Chapters/groups |
|---|---:|---:|
| Train | 11,854 | 798 |
| Validation | 1,487 | 93 |
| Test — withheld, no file emitted | 1,490 | 97 |
| Reserved holdout — withheld | 224 | 16 |
| **Total** | **15,055** | **1,004** |

Nine separately approved passages are held out: seven independent-metric sources and two public-overlap exclusions. All reserved connected chapters are withheld in full. All 15 hash-only public excerpt reservations are included in the audit; no question text is present.

Every output record contains its exact source text with recomputed SHA-256 and a provenance locator into the pinned JSON file/chapter/nested array. The locator is deliberately labeled unverified; no claim is made that it is a conventional or independently verified formal citation.

## Cross-corpus alignment to Stage C

This build consumed the hash-only four-partition map from Stage C artifact 18278859698, ZIP SHA-256 `4e18ed2c185400bf966b3ad71a55c7d5a42d0a8025e028598614aaba59d00778`.

The builder connected complete Rambam chapters before assigning them and applied this policy to every normalized segment that matched Stage C:

- Stage C Train match → Rambam Train.
- Stage C Validation match → Rambam Validation.
- Stage C Test or reserved-holdout match → Rambam reserved holdout.
- A connected Rambam component matching both Train and Validation → reserve the whole component.

Actual assignments:
- 5 connected Rambam components forced to Train.
- 1 component forced to Validation.
- 2 components reserved because they match Stage C Test or reserved holdout.
- 0 components had a conflicting Stage C Train/Validation match.
- 982 components without a Stage C match retained the ordinary Rambam allocation.

**Independent post-download cross-corpus SHA-256 verification:**

| Pair | Shared normalized segment hashes |
|---|---:|
| Stage C Train × Rambam Train | 6 |
| Stage C Validation × Rambam Validation | 1 |
| Stage C Train × Rambam Validation | 0 |
| Stage C Validation × Rambam Train | 0 |
| Rambam Train × Stage C Test | 0 |
| Rambam Train × Stage C reserved holdout | 0 |
| Rambam Validation × Stage C Test | 0 |
| Rambam Validation × Stage C reserved holdout | 0 |

The six Train/Train and one Validation/Validation matches are same-split duplicates with distinct source provenance; they are not cross-split leakage. Both corpora have zero internal normalized Train/Validation intersections.

## Independent verification of downloaded ZIP

Exactly four files:

| File | Bytes | SHA-256 |
|---|---:|---|
| `train.jsonl.gz` | 3,669,600 | `73fc139bf830c5dfd9da9bb931ac3e568eaf9e22ed73d60d247232188c233a2f` |
| `validation.jsonl.gz` | 460,547 | `3d9152048a7f0cdf9d5e44ae98e1ab3c3fcdd3ef5ab6037a3d33ca950664db8e` |
| `reserved_component_audit.json` | 10,101 | `6c366a690f7265555f0c7ca87e5478250afdd719cf4aab1ad83eb5aad766b2f8` |
| `manifest.json` | 4,817 | `24b662219f66854a902c6d91b36fdbdc1989ead612db386f03fa91bc9fd4f936` |

The independent container audit also recomputed every emitted text hash and source provenance hash, checked unique record IDs, validated all cross-corpus leakage counters, and confirmed that all reserved source hashes/components and public excerpt hashes were absent from Train/Validation.

## Limits and gate

- No Test file, Blind question file, answer key, packet, inference, scoring, training, trainer, optimizer, adapter, checkpoint or model-weight update was created.
- The Stage C and Rambam data artifacts are now cross-corpus split-aligned.
- The source permission validator on the Stage C research branch completed successfully in [run 52848480148](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52848480148): 20 split-clean permissioned sources, two blocked public-overlap exclusions, zero additional source approvals required, 41 tests passed.
- The 20 split-clean count is the source permission/split hygiene gate only. The project-level quality gate remains false until a paired blind comparison, rating/scoring and positive confidence-bound assessment are completed.
- SFT/LoRA, training and model-weight changes remain prohibited for this workstream. No permissions were expanded, no merge occurred, and no main/production files were written.
