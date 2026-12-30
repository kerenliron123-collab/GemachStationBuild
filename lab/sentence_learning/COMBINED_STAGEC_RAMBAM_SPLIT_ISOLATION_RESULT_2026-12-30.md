# Combined Stage C + Rambam Train/Validation cross-corpus isolation — 30 December 2026

## Decision

**PASS — combined Train/Validation assignments are aligned across both pinned corpora.**  
This confirms split hygiene for the newly built Stage C and Rambam data artifacts. It does **not** open the blind evaluation gate, create evaluation packets, or authorize inference or training.

## Inputs and independently checked artifacts

### Stage C

- Build run: [52845194603](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52845194603) — SUCCESS.
- Artifact: [18278859698 — stagec-train-validation-only-20sources-15excerpts](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52845194603/artifacts/18278859698).
- ZIP size: 34,528,206 bytes.
- ZIP SHA-256: `4e18ed2c185400bf966b3ad71a55c7d5a42d0a8025e028598614aaba59d00778`.
- It includes exactly five files: Train, Validation, hash-only reserved-component audit, hash-only cross-corpus split hashes, and manifest.
- Train: **100,931** records; Validation: **12,254**.
- Test withheld: **11,959**; reserved holdout withheld: **1,201** records / 44 components.
- Protected source IDs in the cross-corpus reservation set: 20 (13 Stage C in-scope sources + seven Rambam sources from the separate corpus); the 15 known affected public excerpt question IDs are reserved as hash-only values.
- Stage C cross-corpus hash list counts (unique complete normalized segment hashes): Train 100,891; Validation 12,250; Test 11,958; reserved holdout 1,193.
- The compressed hash map contains no text, question prompts or answer material.

### Rambam

- Build run: [52847551297](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847551297) — SUCCESS.
- Artifact: [18279644344 — rambam-train-validation-only-9sources-15excerpts](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847551297/artifacts/18279644344).
- ZIP size: 4,135,145 bytes.
- ZIP SHA-256: `7552bbb7d2a7bd64c8b457ca5196621581838ab87d0abbdb54a1be80dd5f15e3`.
- Pinned source: `Sefaria/database_export`, revision `bcae86630cee5a81feb9126d7e60142468188465`, edition `Wikisource Mishneh Torah`, CC-BY-SA; 84 Hebrew main-text JSON files, 1,004 chapters and 15,055 segments.
- Train: **11,854** records; Validation: **1,487**.
- Test withheld: **1,490**; reserved holdout withheld: **224** records / 16 chapter components.
- Nine protected Rambam passages were reserved: seven metric-eligible and two public-overlap exclusions. The builder also carried all 15 hash-only public excerpt reservations.
- Every Rambam record keeps an exact file/chapter/nested-array locator explicitly marked as **not a verified formal reference**; source text and provenance remain paired.

## Combined allocation

| Partition | Stage C | Rambam | Combined |
|---|---:|---:|---:|
| Train | 100,931 | 11,854 | **112,785** |
| Validation | 12,254 | 1,487 | **13,741** |
| Test — withheld; no file emitted | 11,959 | 1,490 | **13,449** |
| Reserved holdout — withheld | 1,201 | 224 | **1,425** |
| **Total source records** | **126,345** | **15,055** | **141,400** |

The numbers are record counts, not unique-text counts across the two different corpora.

## Cross-corpus matching and split alignment

The Rambam builder consumed the Stage C hash-only split manifest and applied a whole-connected-chapter assignment rule:

- 5 Rambam chapter components matching Stage C Train were assigned to Train.
- 1 component matching Stage C Validation was assigned to Validation.
- 2 components matching Stage C Test or Stage C reserved holdout were withheld in the Rambam reserved holdout.
- No connected Rambam component matched both Stage C Train and Stage C Validation.
- 982 unmatched Rambam public components retained the default Rambam allocation.

Independent post-download verification recomputed full normalized segment SHA-256 hashes from both ZIP artifacts and confirmed:

- Stage C Train × Rambam Train: **6** same-split duplicate hashes.
- Stage C Validation × Rambam Validation: **1** same-split duplicate hash.
- Stage C Train × Rambam Validation: **0**.
- Stage C Validation × Rambam Train: **0**.
- Rambam Train or Validation against Stage C Test and Stage C reserved holdout: **0**.
- Rambam Test against Stage C Train/Validation: **0**.
- Within-corpus normalized Train/Validation intersections: **0** for each corpus.

The seven same-split duplicates retain separate source provenance in their respective records. They are not cross-split leakage; a later combined training-packaging step may optionally deduplicate identical normalized content while retaining all source citations.

## Protected passages and public excerpts

- Stage C: 13 in-scope source passages were matched and reserved, plus seven Rambam source passages tracked by their own corpus plan. The additional seven Rambam passages were not assumed to be present in Stage C; only the observed partial overlap was reserved where found.
- Rambam: all 9/9 protected passages were found in the pinned full corpus; connected chapters containing them were reserved. Two passages marked as public-overlap exclusions remain excluded from independent-source metrics.
- Public excerpts: all 15 known affected public excerpt IDs are carried as hash-only reservations. No Blind question text or answer key was accessed to build these files.
- Rambam's exact full-excerpt match count against these 15 hashes was 0; the hash-only checks remain present and were validated. This does not restore the 15 questions to independent metrics in the public-question audit.

## Strict limits and current gate

- These are Train/Validation-only research artifacts. No Test file, Blind packet, question file, answer key, inference result, scoring result, Trainer, optimizer, adapter, checkpoint, SFT/LoRA run, or model-weight change was created.
- Runtime retrieval, model rewrite, SFT/LoRA and weight-update permissions remain false. No source permission was added or expanded.
- No merge, production update or main-branch write was performed.
- The operational split-isolation manifest is now reconciled to the exact new combined artifacts: **20 split-clean permissioned sources** and **2 blocked public-overlap exclusions**. The older 8/14 classification is preserved under `historical_permissions_review_2026_12_29`.
- Permission validation CI [run 52848480148](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52848480148) completed SUCCESS: **20** split-clean permissioned sources, **2** blocked permissions, **0** additional source approvals required, and **41/41 tests** passed.
- The fields in `quality_gate` deliberately distinguish source hygiene from model quality: `source_split_permission_gate_passed=true`, but `evaluation_gate_passed=false`, `paired_blind_review_completed=false`, and `positive_confidence_interval_verified=false`.
- The permission validator's `evaluation_gate_passed=true` output denotes only that the 20-source permission/split threshold is met. It is not evidence of model improvement or a positive confidence interval.
- Human paired quality comparison, scoring and the positive-confidence-bound gate have not been run. No positive quality-improvement claim is allowed.

## Exact next step

The split/permission threshold is now closed at 20/20. The next authorized evaluation stage is to assemble the paired blind-review materials from completed baseline-versus-candidate outputs, keeping reviewer view and private mapping key separate. Do not run SFT/LoRA or alter weights; do not claim improvement before blind ratings and the predeclared quality/confidence criteria pass.


## Newly authorized single-source paired run — Genesis 1:1 — 30 December 2026

A research-only workflow [run 52849503119](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849503119) was started for the one exact-source pair named by `single_source_experiment_target.json`: Genesis 1:1, Miqra according to the Masorah. No earlier source pair is selected or rerun.

Pre-run gates completed successfully:
- exact approved source row and SHA-256 verified;
- separate read-only runtime-retrieval permission verified for the same approval ID and exact hash;
- runtime scope remains `read_only_exact_source_retrieval`;
- SFT, LoRA, model rewrite and weight-update flags are all false.

At the latest status check, the workflow is still building its local llama.cpp inference server. The model has not yet been downloaded/started and the paired baseline/memory calls have not yet run. Therefore there is **no experiment result yet**.

The workflow is designed to run exactly one paired baseline/memory experiment with strict source fidelity in both arms. All proposed outputs must remain `pending`; it explicitly fails if model weights change, human ratings are claimed, or an output-quality improvement claim is made. This one-source experiment does not satisfy the 20-source blind quality gate by itself.
