# Meirushuli — 20-file technical audio QA

Date: 1 January 2027  
Research branch: `torah-ws4-asr-editor-quality-20261230`  
Workflow: [53039004002](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53039004002) — **success**  
Workflow head: `eeacde103b2e96488fdfe4312ff6ed071aa73ef9`  
Artifact: [18359704791](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53039004002/artifacts/18359704791)  
Artifact SHA-256: `9e3aa93439bf358855747b46b10695b162f1bf8a4835fd53f284220e21153477`  
Artifact ZIP size: 8,588 bytes; it contains only `technical_qa_records.jsonl` and `technical_qa_report.json`.

## Result

**20/20 technical QA passed.** The workflow re-opened all individual Commons pages, checked their current file identity, downloaded one audio file at a time to an ephemeral runner, verified file integrity, ran ffprobe, then deleted the temporary audio directory.

| Check | Result |
|---|---:|
| Individual Commons file pages re-opened and matched | 20/20 |
| Bytes downloaded temporarily | 20 files / 12,958,923 bytes |
| Commons SHA-1 verified | 20/20 |
| Local SHA-256 computed | 20/20, all distinct |
| Recorded byte size verified | 20/20 |
| ffprobe audio stream checks passed | 20/20 |
| Audio payloads retained or uploaded | 0 |
| Temporary audio deletion flag | true |
| Audio listened to / human alignment reviewed | 0 / 0 |
| ASR inference / model training / split admission | none / none / 0 |
| Project training approvals | 0 |

The shortlist remained balanced: five each from Shabbat, Eruvin, Pesachim and Berakhot. All 20 are Ogg/Vorbis. Fifteen are 16 kHz and five are 48 kHz; fourteen are mono and six stereo. Duration range is 70.080–173.632 seconds. Every probed duration matched the catalogued duration within the QA tolerance.

## Per-file integrity and audio metadata

| Tractate | Canonical Sefaria ref | Commons SHA-1 | Local SHA-256 | Seconds | Hz | Channels | Codec |
|---|---|---|---|---:|---:|---:|---|
| Shabbat | Tosafot on Shabbat 4a:10 | `04f8c5225c59ec11b8f4e489be19edb05814e0eb` | `bc6077653efdd48496ad5a8cbf4dff599e1509e70bf164d4620de67b95d38f83` | 126.384 | 48000 | 2 | vorbis |
| Shabbat | Tosafot on Shabbat 55b:18 | `2d0c713922e4dad9f63bf0eb8df50f6634c1da25` | `60c25043148e19089d61419270093ee1d49eb626db8b54efdcca472b2df94e20` | 161.664 | 16000 | 1 | vorbis |
| Shabbat | Tosafot on Shabbat 95b:4 | `04131d75b94808f85c371286ed2159c33d281f1f` | `9970b7466c9693a1d210ac8ebe4747220ee78432f0ad9cc5cb3369ebc97ee059` | 114.800 | 16000 | 2 | vorbis |
| Shabbat | Tosafot on Shabbat 134a:7 | `5fd3894551bcbce6fd38e66d766115d05cfd342d` | `4b1366156250d2ccda1caa1bf5a7755faf8340639e23144fa1cf14a8e25b8c85` | 81.360 | 48000 | 2 | vorbis |
| Shabbat | Tosafot on Shabbat 157b:2 | `051793c4be51130f0d33d8a3f27b10467b1b4a5a` | `52cb0e93cf5c129711250005f7ec88ac67eb7d0451ca752f26d6856b7dda8934` | 115.136 | 16000 | 1 | vorbis |
| Eruvin | Tosafot on Eruvin 4b:5 | `018238b5671aad450c49389b5f69e2fcbe37a500` | `37ce47e935eb720048e12df16f639f93f257ef9375fad4cab9cfd38d66a43b66` | 173.632 | 16000 | 1 | vorbis |
| Eruvin | Tosafot on Eruvin 28b:10 | `05bd552696702c7676833aaf57f5dc4c10c0bd65` | `1e881a9a8f5a3116c50b4b3e70dd156c571b76cf414fa78306511055ad93603b` | 154.560 | 16000 | 1 | vorbis |
| Eruvin | Tosafot on Eruvin 61b:9 | `320f6404386f7c2daa73992e4aef980efdb0faf0` | `78c8e725d09ee7c183294bc411c7b19716c4772ef7a185fc31f698aca76e3860` | 138.048 | 16000 | 1 | vorbis |
| Eruvin | Tosafot on Eruvin 76a:12 | `044487d36b48020b23dd949a326cc446436b4d6d` | `0340fa9b729f62c82cf643f0cda766a81db3d24d4c45a30c2428a89a5fe15798` | 146.304 | 16000 | 1 | vorbis |
| Eruvin | Tosafot on Eruvin 102a:5 | `1964a41928777343247d7185e938bf5201825fb1` | `13e2c38e1e4a099ad1425f6ec3434b2ec4cacd1546e1ec653c9a44246e5084b9` | 71.744 | 16000 | 1 | vorbis |
| Pesachim | Tosafot on Pesachim 5a:16 | `1d91d6814ac3659a59532e1781ec5201346bb838` | `4fd2a14bc3f688da7e11dd38c3eab163cbfe784eaa92d1c0b0c135f0c2ec45d2` | 142.976 | 16000 | 1 | vorbis |
| Pesachim | Tosafot on Pesachim 17b:9 | `264e398b71db6abd2802f3b43fb57cfb35896113` | `f40929ba323360c7e572eff3a6e51b1f1975144c0911f9f09c778d9fb7edb4d9` | 125.632 | 16000 | 1 | vorbis |
| Pesachim | Tosafot on Pesachim 39b:7 | `1c3b7e2e248f11d3c6c2b91e888fc56a932e8a16` | `b9acfea3634854255a642dc9305fa5bd38b842bae76052dbb82084bb1b0ab3a3` | 134.448 | 48000 | 2 | vorbis |
| Pesachim | Tosafot on Pesachim 50b:6 | `12387c9375579044dbfd86e8c47912109934a82a` | `79e31dc9529f264ac7414aaf20a1a12cea7106124849546adf738b23ac9ecf34` | 97.392 | 48000 | 2 | vorbis |
| Pesachim | Tosafot on Pesachim 64a:8 | `61aa1dfe78bffb3165ea23c7bb6ffdd014b97857` | `f7a5843e0c75aca757ca24d8a1d9696b1c72a9f26fb543497fe2770bc39b8008` | 152.664 | 48000 | 2 | vorbis |
| Berakhot | Tosafot on Berakhot 2a:10 | `0aae290498b16ce4ec3d928a1e8d018f317b0c20` | `d169604f893f57d4d30e1abf680d4a53a85d680ca78856cfb38a3b7437036dd5` | 96.832 | 16000 | 1 | vorbis |
| Berakhot | Tosafot on Berakhot 28a:15 | `31033298bf001a0dc239099b8814a69ec8265428` | `aecbe8ea14bc354e5b14118b28fe5c0310aa40dd320f027fc162d24421997453` | 134.784 | 16000 | 1 | vorbis |
| Berakhot | Tosafot on Berakhot 37b:6 | `1e20328a2014c7099b1ec5341df07a6cb552d494` | `8652c8c6ca4ea1af8e7f4ebdeb31566b4de7e25b5463c545dd56d016d1d08df5` | 164.672 | 16000 | 1 | vorbis |
| Berakhot | Tosafot on Berakhot 51b:8 | `939a922143e926d93ebff7442759b976944f9df9` | `50dfb9fe7fb3da5ae58a30919d2c30631d44a4f7c35d7789349d2dd373025489` | 125.440 | 16000 | 1 | vorbis |
| Berakhot | Tosafot on Berakhot 61a:23 | `4b765e8f3b2e4bc4ecc642df73b49467ece1309c` | `5ed3657fad316f2402969a70c7f6a495891cfd8b7e6d8844a72bfd1b687f8ac5` | 70.080 | 16000 | 1 | vorbis |

## Scope and approval boundary

This establishes file identity, technical readability and integrity. It does **not** establish that the entire audio corresponds to the pinned Sefaria segment, that the 20 clips represent 20 independent original recording sessions/speakers, or that they are suitable for a blind benchmark. Different Commons hashes do not prove independent recording identities.

All 20 retain:
- `audio_listened_to=false`;
- `human_alignment_reviewed=false`;
- `asr_inference_run=false`;
- `model_training_run=false`;
- `split_admission=false`;
- `training_approval=not_approved`.

## Next gate

A human reviewer must listen to each complete clip while model predictions remain hidden, compare the heard content against the exact pinned Sefaria segment, and record full/partial/mismatch/uncertain, clipping and identity/session observations. Only reviewed and approved records may proceed to a separately governed train/validation or blind-test manifest. Do not train weights or count these 20 as a blind test before those gates close.
