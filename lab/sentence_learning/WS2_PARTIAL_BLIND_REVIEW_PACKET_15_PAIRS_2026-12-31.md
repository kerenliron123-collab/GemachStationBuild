# WS2 partial paired blind review packet — 31 December 2026

## Status

**PASS — 15 completed, authorized paired source experiments assembled into a local blind-review form.**

This is a preliminary human-review packet. It does **not** meet the predefined 20-source threshold for a general model-quality claim.

## Input runs and checks

- Genesis 1:1 pair: [workflow 52849503119](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849503119), artifact **18282880136**.
- Fourteen-source pair run: [workflow 52851396279](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52851396279), artifact **18282523262**.
- Combined completed pairs: **15/15**; failed pairs: **0**.
- Exact source approval IDs and source SHA-256 values matched the active permission registry. All 15 entries were separately authorized for private blind evaluation and split-clean in the current split-isolation manifest.
- Every pair passed the paired controls: same source fingerprint, generator, prompt and temperature; strict source fidelity enabled in both arms; memory injection verified.
- The candidate review form contains the first candidate from each arm per source, for **30 candidate ratings** total. Any additional raw candidates remain outside this fixed first-candidate scorecard.

## Reviewer form

A self-contained local HTML reviewer form was created and syntax-checked. It displays the source and two randomly labelled candidates (A/B), and collects:
- source fidelity, clarity and terminology ratings (1–5);
- approve / do not approve;
- number of corrections required.

The reviewer-facing HTML contains no source approval IDs, source IDs, experiment IDs, model fields, or A/B-to-arm mapping. The private mapping is stored separately in the local working environment and is not committed to this public repository. The reviewer packet itself is not uploaded to GitHub because it contains authorized source and candidate text.

## Quality and safety boundary

- all_new_candidates_pending = true.
- Human blind ratings collected: **false**.
- Independent semantic review collected: **false**.
- Model weights changed: **false**.
- SFT/LoRA, optimizer, adapter or checkpoint created: **false**.
- No Test/Blind answer key was opened or downloaded.
- No training, scoring of the full blind set, merge, or production change was performed.

The partial 15-pair form is suitable only for diagnostic human review. It cannot satisfy the 20-pair gate or support a positive general quality claim. The formal quality decision remains **BLOCKED** until the full approved 20-source paired review is complete and the predefined confidence rule is met.

## Remaining blocker

Five additional split-clean, privately blind-approved Rambam passages (Foundations of the Torah 1:1–1:5) still lack separate runtime-retrieval permission. Their exact-source retrieval requests remain pending_user_approval. No runtime retrieval or inference was performed for those five passages. Private blind-evaluation permission does not imply runtime-retrieval permission.

Once the five separate read-only permissions are explicitly authorized, the remaining five paired experiments can be run with the same strict-fidelity controls. Retrieval scope must remain exact-source/read-only; SFT, LoRA, rewriting and weight updates stay disabled.

## File handling

The local review HTML is blind-review-15-pairs.html. It is intentionally not stored in the public repository. Only this status report is committed on the isolated research branch.


## Follow-up — rating intake safeguards and regenerated owner mapping — 31 December 2026

- The reviewer HTML and private owner key were regenerated together from the two original completed experiment artifacts. A fresh 255-bit random seed was used. No arm mapping was inferred from candidate text equality; this is important because some baseline/memory candidate strings can be identical.
- Exact source-text SHA-256 values were checked against the 15 separately approved private-blind permission records before adding them to the new randomized pair packet.
- The regenerated reviewer HTML has exactly 30 unique blind IDs across 15 pairs. It contains no source IDs, source approval IDs, arm labels, model names, prompt names, experiment IDs, or memory-injection metadata.
- The separate owner-only key contains the exact A/B-to-arm mapping and is stored outside the public repository with restrictive local file permissions. It must never be shared with the reviewer. No source text is included in the key.
- Updated `apply_blind_reviews.py` to fail closed before unblinding unless every reviewer has rated every blind ID in the packet, and to verify each pair maps exactly one A and one B to one baseline and one memory arm.
- Added a regression test that proves an incomplete rating packet is rejected.
- GitHub Actions [run 52954630677](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52954630677) completed **SUCCESS** on the isolated review branch. Compilation, permission validation, blind packet/private-page unit tests, scorecard tests, and isolated Stage C synthetic regression tests all passed.
- No human ratings have been received yet. The 15-pair packet remains diagnostic only and cannot support a general positive quality claim before 20 complete paired sources and the predefined confidence rule.
- No runtime retrieval was performed for the five pending Rambam passages. Their separate exact-source read-only retrieval permissions remain pending explicit approval. No SFT, LoRA, rewriting, training or weight updates occurred.

## Scorecard packet-integrity hardening — 31 December 2026

- A separate research branch, `torah-ws2-scorecard-integrity-20261231`, was created from the 15-pair blind-review branch. No production or `main` changes were made.
- Review found that the scorecard itself relied on the preceding private-key application step for complete-packet validation. The scorecard now independently fails closed unless:
  - every blind ID maps to exactly one source and one arm;
  - every source has exactly one blind candidate in each arm;
  - each reviewer rates each blind ID exactly once; and
  - every reviewer completes the same full blind packet.
- Added regression coverage for duplicate ratings, a missing source partner, multiple candidates in one source/arm, incomplete reviewer coverage, and blind-ID reuse across sources/arms. Existing paired-source bootstrap behavior and the minimum 20-source gate remain unchanged.
- GitHub Actions [run 52956521930](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52956521930) completed **SUCCESS** on commit `467eecfde046da5f215444697842d578da3529de`. Python compilation, permission validation, the combined blind/permission/private-page tests (56 tests), and both Stage C regression test commands (8 + 11 tests) passed.
- This is a software-integrity improvement only. No new source was retrieved, no blind key was opened, and no human ratings were collected. The current reviewer packet remains 15 pairs / 30 candidate ratings; it remains diagnostic and cannot satisfy the 20-source gate.
- The five additional Rambam passages still have no separate read-only runtime-retrieval permission in this active branch. No retrieval or inference was performed for them. SFT, LoRA, rewriting, training, optimizer/checkpoint creation, and weight updates remain disabled. No merge or production change was made.
