# WS2 clean Train/Validation candidate — 30 December 2026

## Result

A new candidate Train/Validation snapshot was built from the immutable artifacts of source run `52008908088`, using only:
- the original Train/Validation artifact (`17934748913`);
- the public Blind questions artifact (`17935556904`), reading only `questions.jsonl`;
- the 22 source texts associated with the separately approved private-blind permission records.

The answer-key artifact (`17935272475`) was not downloaded, opened, or inspected.

## Repartition method

1. Revalidated all 22 approved private source text hashes against their permission records.
2. Normalized text with Unicode NFKC, HTML entity decoding, lowercasing, removal of Unicode marks, punctuation/symbol-to-space conversion, and whitespace collapse.
3. Preserved each original whole `split_component_id` / `source_group_key` as an indivisible assignment unit.
4. Joined components carrying identical complete normalized text so a duplicate could not straddle Train and Validation.
5. Reserved every component touched by a contiguous 24-character match to any of the 22 approved private source excerpts.
6. Also reserved components touched by any contiguous 24-character match to the eight public excerpt questions already identified as exact normalized collisions. The public question file itself was not modified.
7. Reassigned remaining duplicate-connected components deterministically by original split majority, with a stable hash tie-break.

Reserved text was not emitted. The audit file contains only component IDs, record IDs and text hashes.

## Counts and checks

| Measure | Result |
|---|---:|
| Original Train | 101,539 |
| Original Validation | 12,480 |
| New Train | 100,029 |
| New Validation | 12,254 |
| Rows withheld from both splits | 1,736 |
| Whole components withheld | 75 |
| Components touched by private-source matches | 39 |
| Components touched by the eight public excerpt collisions | 36 |
| Train → Validation reassignment | 40 |
| Validation → Train reassignment | 80 |

Verified:
- 0 complete normalized-text collisions between the new Train and Validation splits.
- 0 remaining contiguous 24-gram matches against the 22 approved private source excerpts.
- 0 remaining exact normalized matches to the eight previously collided public excerpt questions.
- Every source component remains in one split or is wholly reserved.
- 0 duplicate record IDs across the new Train and Validation files.
- All 22 approved private-source text hashes matched their permission records.
- An independent second-pass validator confirmed the output counts, group boundaries and overlap checks.
- A second full build produced byte-identical member files and the same ZIP digest.

## Artifact

Candidate ZIP: `ws2-clean-train-validation-candidate-20261230.zip`

- SHA-256: `6b583d7868f52ba82139c2a8227b9a6ee6d2619cf8091c2002d4f9ab857f6dab`
- Size: 43,406,210 bytes
- `train.jsonl.gz`: SHA-256 `bdbc92e263bcf455e376c9e923bfb93b12db7915ec69dc0e8ab184bdc3534c85`
- `validation.jsonl.gz`: SHA-256 `2dba96def24be49954d123871d6ae5288219405100521c934dc67bd70dca460b`
- `reserved_component_audit.json`: SHA-256 `07ee3de89ff6541b103f0a05d3e949db03f5a110c6bc3472a3ab23d038dd298f`
- `manifest.json`: SHA-256 `7359d909efb5b6b0bd4ef996a5e4e3ae08f0ee622ec53da9a293b94724218945`

The ZIP contains exactly four files: the two split files, the manifest and the non-text reserved-component audit. It contains no questions, answers, test partition, Blind prompt text or reserved source text.

## Gate and limitations

This is a **candidate split snapshot**, not an evaluation packet and not a training authorization. The existing WS2 permission validator still reports 8/20 split-clean separately authorized sources because its committed split-isolation manifest still points to the older corpus snapshot. That manifest has not yet been promoted to this candidate, and no packet/inference/scoring has been run.

The split repair verifies exact normalized Train/Validation separation and 24-character exclusion against the approved private-source texts and the eight previously collided public excerpts. It is not a full semantic-equivalence audit and does not prove that every other public question is semantically independent.

No source permission, runtime-retrieval permission or training permission was changed. No SFT/LoRA, model inference, optimizer step or weight change occurred. The historical Train/Validation and public-question artifacts, `main` and production were not changed.

## Next step

Run this deterministic build in the repository's GitHub Actions workstream using the pinned artifact IDs and the live source/permission registries; then independently verify the uploaded artifact and calculate the new source-level split-isolation manifest. Only after the validator confirms at least 20 clean, separately authorized sources may packet generation be considered.


## Cross-check: approved sources versus public excerpts

An additional source-to-public-question audit found two of the 22 approved private source excerpts with at least one contiguous 24-character overlap against the public excerpt prompts:
- Mishneh Torah, Sales 19:1 — one public question ID: `f79f5255c9b8fef8245edd2c`.
- Mishneh Torah, Appraisals and Devoted Property 4:28 — six public question IDs: `2c1a7600cd0ea475e33c3421`, `36c3a301246d0c725e46c775`, `42e42d70775983c45f09a993`, `53d52684153d8d098563fa4c`, `683ae03fa0a6757800ba452b`, `f6c9ec438a097b9fb0df09e0`.

These seven IDs are distinct from the eight legacy excerpt IDs already reserved in the repartition. They have **not** been added to the existing metric-exclusion sidecar in this update. Accordingly, only 20/22 source excerpts are presently clean against the public excerpt prompt set; the two Rambam excerpts above must remain outside the independent-source count until those seven public question IDs receive a documented metric disposition. This does not alter the Train/Validation results above, but it is another reason not to mark the WS2 quality gate passed yet.


## Superseded by the integrated Stage C reservation plan — 30 December 2026

The local Train/Validation candidate described above was created from the old Train/Validation artifact before the final integrated Stage C holdout reservation included all 15 affected public excerpt questions. Do not treat that candidate ZIP or its earlier counts as the canonical evaluation split. It remains a research diagnostic only. The superseding real-source plan-only artifact is run 52841322738 / artifact 18278421396 and reserves 20 metric-eligible source passages plus all 15 excerpt IDs; it emits no split data files and does not open the evaluation gate.


## New verified Train/Validation-only artifact — 30 December 2026

- Stage C workflow [run 52845194603](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52845194603) completed SUCCESS. The downloaded artifact [18278898258](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52845194603/artifacts/18278898258) is `stagec-train-validation-only-20sources-15excerpts`, 29,828,995 bytes, ZIP SHA-256 `da6d0f404315301cf47c8cd25268ff79257fcd9443d3e1feba82799190cf0f79`.
- Independent post-download verification passed: ZIP CRC OK; exactly four files; Train 100,931 records; Validation 12,254; withheld Test 11,959; reserved holdout 1,201 records / 44 connected components.
- All 15 public excerpt QIDs and all 20 protected source IDs are accounted for in the hash-only reservation audit. Stage C scope includes 13 private sources; seven additional Rambam sources remain outside this corpus and require their own Train/Validation artifact.
- Zero normalized Train/Validation overlap; zero private source raw-hash, protected component, or excerpt-hash leakage; every output `text_sha256` recomputed; no duplicate record IDs. Independent validation after artifact download also passed.
- ZIP includes only `train.jsonl.gz`, `validation.jsonl.gz`, `reserved_component_audit.json`, and `manifest.json`. No Test file, Blind questions, answer key, packet, inference, scoring, training, or weight changes were made.
- Detailed counts, per-file hashes and scope boundaries: `STAGEC_TRAIN_VALIDATION_ONLY_RESULT_2026-12-30.md`.

**Gate status:** Stage C Train/Validation data now exists and is independently verified. Do not raise the overall clean-source validator from 8/20 yet: the seven Rambam sources are a separate corpus and have not yet been materialized into a corresponding Train/Validation-only artifact. Evaluation gate remains false.

**Next:** build and independently verify Rambam Train/Validation-only output against the pinned 84-file corpus and chapter-level 9-passage holdout, then run combined 20-source split-isolation validation.
