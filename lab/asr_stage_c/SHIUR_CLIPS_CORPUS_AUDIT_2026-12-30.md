# shiur-clips-flac — read-only corpus recheck
Date: 30 December 2026
Repository: https://huggingface.co/datasets/yaacovgg/shiur-clips-flac
Pinned revision observed: `0fe106fc0a9dc776c4def06b72f958a2a160d311`
Project branch: `torah-ws4-asr-editor-quality-20261230`
Status: **pending rights, source provenance, mapping validation and human review**

## Executive result

The earlier source note was incomplete: the repository does contain an explicit text-to-path manifest. This materially improves the technical assessment, but does not remove the rights or validation blockers. No audio was downloaded, no corpus rows were imported into the project, and no transcript was approved.

The corpus also appears English-led with Hebrew words and phrases, based on the inspected manifest sample. It is therefore not a suitable primary benchmark for Hebrew-language ASR in its present, unverified state. It may be considered later as a supplementary Torah-domain / English-Hebrew code-switch diagnostic, subject to all gates below.

## Read-only evidence inspected

- Hugging Face repository metadata: public, not gated; approximately 99,829,914,504 bytes of stored data; no license value or license tag was returned.
- No `README.md` or `LICENSE` file appeared in the repository root listing. Root files observed: `.gitattributes`, `manifest.csv`, `test_shiurim.txt`.
- `manifest.csv`: 119,704,687 bytes. Its header is `shiurid,wav_path,text`. The first 24,000 bytes were read only; this is a bounded sample, not a complete manifest scan.
- The manifest sample has repeated rows under one `shiurid`, a clip path, and a corresponding text transcript. The transcript sample is primarily English, with Hebrew expressions and transliterations.
- `test_shiurim.txt`: 350 bytes, containing 50 numeric shiur IDs.
- The FLAC tree contains numbered directories and sequentially numbered clips. For the sampled shiur directory `824399`, the hosted tree contains `0000.flac`, `0001.flac`, etc., while the manifest sample refers to WAV paths with the same shiur ID and chunk numbering. This supports a *candidate path/basename mapping* for the sampled directory only; it does not prove byte-level or decoded-audio identity.
- The listed test ID `822308` also has a hosted FLAC directory. This does not yet prove that all 50 test IDs have complete manifest coverage, or that the 50 IDs are withheld from every other training/evaluation path.
- The Dataset Viewer still exposes only a 50-row, one-column `text` table rather than the manifest's three-column schema. The Viewer table is not a substitute for an audit of the CSV and FLAC tree.

## Corrected assessment

The earlier statement that no text-to-audio mapping was present is superseded: a mapping manifest exists. However, its `wav_path` values are absolute paths from the uploader's environment, whereas hosted audio is stored as FLAC under numbered directories. A future importer would need a deterministic, audited mapping from `shiurid` plus clip basename/index to the hosted FLAC path, then validate duration/decodability and content identity. No hash equivalence was established in this recheck.

The 50-ID test list is a promising *candidate* for source-level separation because it groups by shiur ID rather than by individual chunks. Its completeness and exclusivity are still unverified. Do not interpret the filename alone as proof of a valid blind split.

The sampled reference text is predominantly English with embedded Hebrew and transliteration. No corpus-wide language-distribution statistic was computed. Do not treat the dataset as a Hebrew-only speech corpus.

## Mandatory blockers before any project use

1. **Rights:** obtain an explicit license that covers both recordings and reference text, or separate documented permissions for each. Public visibility is not permission.
2. **Source provenance:** identify the original hosting site/owner, the source URL or stable source ID for each shiur, and the party authorized to permit copying, processing, model training and redistribution.
3. **Speaker/recording identity:** obtain speaker/teacher metadata where available, and establish that each `shiurid` truly identifies one source recording/lesson. Do not infer speaker identity from folder names.
4. **Mapping audit:** scan the complete CSV and FLAC tree; establish one-to-one/one-to-many completeness; detect duplicate IDs, missing chunks, orphan audio, duration anomalies and any WAV-to-FLAC conversion process. Compare decoded content or trusted source hashes where possible.
5. **Test isolation:** verify all 50 `test_shiurim` IDs against the complete manifest/tree and every other split. Exclude these IDs from training and validation if the uploader confirms they are reserved as test. Run the project's source-overlap audit against the recovered Stage-C corpus and all disclosed model-adaptation sources.
6. **Human review:** every selected reference must be checked against the complete audio with ASR suggestions hidden. Existing manifest text is an unapproved draft, not a gold label.

## Decision

- Classification: `pending_rights_and_provenance`.
- Use status: **do not download, import, train, fine-tune, score or publish derived audio/transcript pairs** until written rights and provenance are resolved.
- Research fit: potential supplementary English-led Torah shiur / code-switch diagnostic only; not the primary Hebrew ASR blind test.
- No training data, blind-test material, model weights, production files or `main` were changed by this recheck.
- Only repository metadata, a bounded 24 KB manifest prefix, the 50-ID text file and file-tree metadata were inspected; no audio payload was read.
## Follow-up metadata verification — 30 December 2026

A further read-only check against the live Hugging Face metadata and Dataset Viewer confirmed:

- Repository remains public and ungated, with observed revision `0fe106fc0a9dc776c4def06b72f958a2a160d311`; the repository metadata still returns no declared license.
- The uploader profile `yaacovgg` has no public bio or social/contact links exposed by the profile endpoint. The account currently lists this dataset as its only repository and has no public discussions on this dataset.
- The Dataset Viewer structure currently exposes exactly one `default/test` split, 50 rows, one string column named `text`; the viewer's Parquet representation is only 1,150 bytes. This is not the full `manifest.csv` schema and does not establish that the 50-row viewer table corresponds to the 50 shiur-level IDs in `test_shiurim.txt`.
- The metadata does not provide a public contact route or an explicit grant. No owner response or permission evidence was found in the repository metadata/profile/community surface checked.

Operational decision is unchanged: keep `pending_rights_and_provenance`; do not download or use the audio/transcript corpus. Next useful action is to obtain written rights/provenance and the complete manifest/tree mapping from the uploader through a verified contact route. Do not treat the lack of a visible contact link as permission or as proof that permission cannot be obtained.
