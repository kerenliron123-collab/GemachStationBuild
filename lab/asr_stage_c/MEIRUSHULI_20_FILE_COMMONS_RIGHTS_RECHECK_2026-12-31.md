# Meirushuli — 20-file individual Commons metadata recheck

Date: 31 December 2026  
Research branch: `torah-ws4-asr-editor-quality-20261230`  
Workflow: [53037984405](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53037984405) — success  
Artifact: [18360680191](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53037984405/artifacts/18360680191), ZIP SHA-256 `c0728974d45c31c1bf475a33e74ce2e38957574878abfe86a2432618d8316083`.

## Result

The workflow selected 20 rows from the 644 exact Sefaria reference candidates: five per tractate, each 60–180 seconds long. The 20 candidates had unique Commons SHA-1, distinct daf/side pages, distinct canonical refs and distinct source labels.

It then reopened all 20 individual Wikimedia Commons file pages with the MediaWiki API. **20/20 passed every current metadata comparison**:

- Current Commons SHA-1 equals the prior inventory SHA-1: 20/20.
- Current file byte size equals the inventory byte size: 20/20.
- Current Artist metadata contains `מאירושולי`: 20/20.
- Current Credit metadata contains `Own work`: 20/20.
- Current `LicenseShortName` is `CC0`: 20/20.
- Current `LicenseUrl` is the CC0 1.0 Public Domain URL: 20/20.
- Missing or mismatched fields: 0.

| Tractate | File pages re-opened | Full metadata match |
|---|---:|---:|
| Shabbat | 5 | 5 |
| Eruvin | 5 | 5 |
| Pesachim | 5 | 5 |
| Berakhot | 5 | 5 |
| **Total** | **20** | **20** |

Every file page returned the expected CC0 1.0 metadata and exact byte-integrity identifiers. This is a current individual-page metadata recheck, stronger than the earlier join against the archived metadata inventory.

## The 20 pinned Sefaria references

| Tractate | Canonical Sefaria ref | Commons SHA-1 |
|---|---|---|
| Shabbat | Tosafot on Shabbat 4a:10 | `04f8c5225c59ec11b8f4e489be19edb05814e0eb` |
| Shabbat | Tosafot on Shabbat 55b:18 | `2d0c713922e4dad9f63bf0eb8df50f6634c1da25` |
| Shabbat | Tosafot on Shabbat 95b:4 | `04131d75b94808f85c371286ed2159c33d281f1f` |
| Shabbat | Tosafot on Shabbat 134a:7 | `5fd3894551bcbce6fd38e66d766115d05cfd342d` |
| Shabbat | Tosafot on Shabbat 157b:2 | `051793c4be51130f0d33d8a3f27b10467b1b4a5a` |
| Eruvin | Tosafot on Eruvin 4b:5 | `018238b5671aad450c49389b5f69e2fcbe37a500` |
| Eruvin | Tosafot on Eruvin 28b:10 | `05bd552696702c7676833aaf57f5dc4c10c0bd65` |
| Eruvin | Tosafot on Eruvin 61b:9 | `320f6404386f7c2daa73992e4aef980efdb0faf0` |
| Eruvin | Tosafot on Eruvin 76a:12 | `044487d36b48020b23dd949a326cc446436b4d6d` |
| Eruvin | Tosafot on Eruvin 102a:5 | `1964a41928777343247d7185e938bf5201825fb1` |
| Pesachim | Tosafot on Pesachim 5a:16 | `1d91d6814ac3659a59532e1781ec5201346bb838` |
| Pesachim | Tosafot on Pesachim 17b:9 | `264e398b71db6abd2802f3b43fb57cfb35896113` |
| Pesachim | Tosafot on Pesachim 39b:7 | `1c3b7e2e248f11d3c6c2b91e888fc56a932e8a16` |
| Pesachim | Tosafot on Pesachim 50b:6 | `12387c9375579044dbfd86e8c47912109934a82a` |
| Pesachim | Tosafot on Pesachim 64a:8 | `61aa1dfe78bffb3165ea23c7bb6ffdd014b97857` |
| Berakhot | Tosafot on Berakhot 2a:10 | `0aae290498b16ce4ec3d928a1e8d018f317b0c20` |
| Berakhot | Tosafot on Berakhot 28a:15 | `31033298bf001a0dc239099b8814a69ec8265428` |
| Berakhot | Tosafot on Berakhot 37b:6 | `1e20328a2014c7099b1ec5341df07a6cb552d494` |
| Berakhot | Tosafot on Berakhot 51b:8 | `939a922143e926d93ebff7442759b976944f9df9` |
| Berakhot | Tosafot on Berakhot 61a:23 | `4b765e8f3b2e4bc4ecc642df73b49467ece1309c` |

## Approval boundary

This workflow downloaded no audio and performed no listening. It only reopened file-page metadata.

- Individual Commons page metadata recheck: 20/20 matched.
- Audio bytes downloaded: 0.
- Local audio SHA-256 values: 0.
- Full listening / blind audio-text review: 0.
- Project-side training approvals: 0.
- Train / Validation / Test admissions: 0.
- ASR inference, model training or weight changes: none.

The CC0 1.0 declaration is strong source-license evidence for the audio files, but project-side approval is still tracked separately. The Sefaria Public Domain Vilna text layer is also separate from the Commons audio licence. This is a `tosafot_reading` lane, not a general Gemara-shiur benchmark.

## Next technical step

A bounded technical-QA run can now download only these 20 individually rechecked files in an isolated Actions workspace, verify byte count and Commons SHA-1 again, compute local SHA-256, and run ffprobe for codec/sample-rate/channels/duration. The workflow must delete its temporary audio copies after QA and upload only the metadata/hash report. No ASR inference, transcription, listening, split assignment or model training is allowed in that run.


### Technical QA completion update


### 20-file technical audio QA — completed successfully (1 January 2027)

Revised technical-QA workflow [53039004002](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53039004002) completed with **success**. The run re-opened all 20 individual Commons pages (20/20), downloaded each audio payload sequentially to the ephemeral runner, verified Commons SHA-1 and byte size (20/20), computed 20 distinct local SHA-256 hashes, and passed ffprobe on all 20 files. Total temporary media processed: 12,958,923 bytes. All 20 were Ogg/Vorbis; duration range 70.080–173.632 seconds.

The metadata-only artifact [18359704791](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53039004002/artifacts/18359704791) contains only `technical_qa_records.jsonl` and `technical_qa_report.json` (8,588 bytes; SHA-256 `9e3aa93439bf358855747b46b10695b162f1bf8a4835fd53f284220e21153477`). The workflow log confirms all 20 per-file SHA-1/SHA-256/ffprobe passes, `audio_payloads_retained_or_uploaded=0`, and `temporary_audio_deleted=true`. No audio file was included in the artifact.

This **does not** count as listening or speech/text alignment. Full listening: 0; blind human alignment: 0; ASR inference: no; model training: no; Train/Validation/Test admission: 0; project training approvals: 0. Different file hashes do not prove 20 independent original recording sessions or speakers.

Detailed per-file Commons SHA-1, local SHA-256, durations, sample rates, channels and approval boundary: [20-file technical QA report](https://github.com/kerenliron123-collab/GemachStationBuild/blob/torah-ws4-asr-editor-quality-20261230/lab/asr_stage_c/MEIRUSHULI_20_FILE_TECHNICAL_AUDIO_QA_2027-01-01.md).

**Next required gate:** human full-clip listening and blind comparison against the exact pinned Sefaria segment, with model predictions hidden; record clipping, partial coverage, mismatch/uncertainty and possible shared recording-session identity. Keep every item `not_approved` and out of all data splits until that review and project approval are complete. This update supersedes the earlier note that workflow 53039004002 was still in progress and the earlier instruction to run technical QA.
