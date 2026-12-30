# Stage C public Train/Validation-only build and independent audit

Date: 30 December 2026

## Final result

- GitHub Actions workflow run: [52847808323](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847808323) — **SUCCESS**.
- Build branch: `torah-ws2-train-validation-build-20261230`.
- The Stage C builder and tests were read from the reviewed pin `2031efebd13de43ba42c72a74df547eb841dc42`; no Stage C files were modified.
- Input licensed source file: `extra_text.jsonl`, 258,020,149 bytes, SHA-256 `2dbb392e25fe39fc50c4afd64106f318eabbaf83fe0325529c0d184b964f1a45`.
- Public data artifact: [18280447202](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847808323/artifacts/18280447202), `stagec-public-train-validation-only`, 29,561,575 bytes.
- Independent audit artifact: [18281013517](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847808323/artifacts/18281013517), `stagec-public-train-validation-independent-audit`.
- Audit JSON SHA-256: `b4587deffe5767c9589048b9de70295c448e74edddac0ac7c2d46707f10181c3`.

## Public Train/Validation output

Exactly three files were emitted:
- `train.jsonl.gz`: 100,909 records; 26,376,652 bytes; compressed SHA-256 `af7340b4a6d935b642077f2f68478806fbf5d0e74cb8258775166b58a5a2d729`.
- `validation.jsonl.gz`: 12,216 records; 3,172,714 bytes; compressed SHA-256 `b8ca615df425e12c706b03b508e12ebb4a80777f1403704e83c24bb7353e7a4e`.
- `public-splits-manifest.json`.

No Test split was written.

## Whole-source reservation and pending quarantine

Protected, approved private sources:
- 20 source passages reserved: 13 Stage C + 7 out-of-scope Rambam.
- 1,201 records and 44 connected components withheld.
- 15 public excerpt question IDs and their normalized hashes reserved outside Train/Validation.

Unchecked source pages:
- 2 Choshen Mishpat pages remain `pending`, with no Blind permission and no metric eligibility.
- Their two direct builder records and all related matched components were quarantined whole: 60 records across 4 components.
- Removal from the public partitions: 22 Train records and 38 Validation records.
- The source-page text was not written to the quarantine manifest or audit output.

## Independent audit

The separate `independent-artifact-audit` job downloaded the uploaded public data and hash-only reservation inputs afresh, then independently validated every row.

All leakage/collision counts were zero:
- normalized Train↔Validation text collisions: 0
- raw Train↔Validation text collisions: 0
- duplicate record IDs across splits: 0
- shared connected components across splits: 0
- reserved private-source exact SHA leakage: 0
- reserved private-source normalized 24-gram leakage: 0
- pending-source exact SHA leakage: 0
- pending-source normalized 24-gram leakage: 0
- public excerpt full-normalized-hash leakage: 0
- reserved component-ID leakage: 0
- pending component-ID leakage: 0

The audit confirmed the exact three-file output boundary and verified compressed and uncompressed file hashes, record counts, provenance fields, the 20-source/15-excerpt reservations, and the two-page pending quarantine.

## Safety boundary

All of these remained false: Test written, Blind questions created, answer key created/opened, packet created, inference, scoring, training, trainer/optimizer created, adapter/checkpoint created, and model weights changed.

## Current gate and next step

This artifact is an independently verified Train/Validation candidate. It does not itself open the Blind evaluation gate. The committed `blind_evaluation_split_isolation.json` and permission validator still refer to the older snapshot and must be updated against this exact artifact with independently calculated per-source overlap evidence. The validator previously reported 8/20; do not report 20/20 until the refreshed manifest and validator succeed.

No private Blind answer key was downloaded or opened. No permissions were added or expanded. No Train/Validation artifact was merged to Stage C or main.
