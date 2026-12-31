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
