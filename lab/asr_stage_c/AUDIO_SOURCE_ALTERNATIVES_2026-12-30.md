# Audio-source alternatives — 30 December 2026

This inventory records source discovery only. No candidate audio or transcripts were imported, no labels were approved, and no model weights were changed.

## Primary domain-matched source: Portal Daf Yomi

| Source | Status | Finding |
|---|---|---|
| `portal-daf-yomi/portal-daf-yomi-parakeet-talmud-dataset` | **Blocked: gated** | Best matching fresh Talmud audio candidate. The authenticated account `keren123mor` still cannot read rows; don't import or bypass the gate. |
| `portal-daf-yomi/portal-daf-yomi-evaluation` and `portal-daf-yomi/portal-daf-yomi-evaluation-il` | **Blocked: gated** | Complete Gemara lesson audio and transcript sources; row-level access denied for the working account. |
| `portal-daf-yomi/daf-yomi-whisper-talmud-reading-1` | **Existing source, not fresh** | The recovered Stage-C corpus was created from this source: 694 segments / 434 recordings. It must not be treated as a new independent test. |

## Best open fallback: Google FLEURS, Hebrew

- Dataset: https://huggingface.co/datasets/google/fleurs
- Pinned repository revision: `70bb2e84b976b7e960aa89f1c648e09c59f894dd`.
- Declared license: CC-BY-4.0.
- Hebrew config `he_il`: Train 3,242; Validation 328; Test 792 (4,362 total).
- Audio feature: 16 kHz; columns include `audio`, `transcription`, `raw_transcription`, `gender`, language and numeric ID.
- Official dataset card and paper state that speakers are disjoint across train/dev/test; the paper describes a crowd-checked read-speech collection. This is a published dataset property, not a speaker-ID audit performed by this project.
- Pinned Parquet files:
  - Test: 470,284,545 bytes; Xet OID `08688afdccddcbc35887dabdd083b536a86d7519`.
  - Train: 2,180,995,846 bytes; Xet OID `8ad5c5b13c4e765416501608c36d273514c0d328`.
  - Validation: 187,601,944 bytes; Xet OID `9381fab6a140bff2f310ef514ee681c627eb2747`.
- The Dataset Viewer row request was rejected during this discovery pass. Repository metadata and the three pinned Parquet file listings were available; the Parquet data has not yet been downloaded or parsed.
- Domain limit: this is prompted, read Hebrew—not spontaneous shiur or Gemara reading. Use it only as an external general-Hebrew read-speech diagnostic or a separately reported benchmark. It does not replace a Torah-domain blind test.
- The current GigaAM-He model card discloses HebDB and ivrit.ai/crowd-transcribe-v5 as Hebrew adaptation sources; FLEURS is not listed there. This is not proof of zero source/audio overlap. Before treating FLEURS as a confirmatory benchmark, compare available IDs/audio fingerprints and check duplicate prompt text, then apply the project's human-review gate. Do not tune model or decoder settings on the held-out test split.
- Recommendation: keep the FLEURS test split untouched as an external diagnostic candidate; do not train on it or claim a confirmatory result yet.

References:
- FLEURS dataset card: https://huggingface.co/datasets/google/fleurs
- FLEURS paper: https://arxiv.org/abs/2205.12446

## Other discovered candidates — not approved for use

| Dataset | Published size / metadata | Reason not to import yet |
|---|---|---|
| `imvladikon/hebrew_speech_campus` | 75,924 train rows; card reports 152 hours, 16 kHz WAV; subtitles aligned to Campus IL video lectures | The card says data were scraped from Campus IL; no explicit dataset license found. Rights/provenance unresolved. |
| `imvladikon/hebrew_speech_kan` | 8,000 train + 2,000 validation; card reports 6.92h + 1.73h | Card says scraped from YouTube; licensing section is unfilled. Rights unresolved. |
| `imvladikon/hebrew_speech_coursera` | HF Viewer shows 15,956 train + 5,076 validation in this pass; card reports 28.88h + 7.23h | Provenance/licensing sections are template placeholders. Do not use without clearance. |
| `Thomcles/YodaLingua-Hebrew` | Card reports 45,877 pairs, 120.3 hours, 2,226 speakers, CC-BY-4.0 | Manual-gated; account `keren123mor` currently lacks access. General Hebrew speech, not Torah-specific. Could be reviewed as auxiliary data after access and source-overlap checks. |
| `verbit/hebrew_medical_audio` | Hebrew audio/text; CC-BY-NC-4.0 | Non-commercial license and off-domain content. Not a candidate for this product's training. |
| `SpeechDataAI/hebrew-conversational-speech` | Card is a service offer, not a published corpus | No existing downloadable dataset; commercial recording service only. |
| `VoxForge Hebrew` | Approximately 32 minutes / 307 utterances; GPL-3.0 listing | Too small and not Torah-specific; licensing implications need separate review. |
| `fixie-ai/common_voice_17_0` | Multilingual Common Voice mirror inspected | Its repository directory list has no Hebrew locale; not a Hebrew candidate in this mirror. |

## Training-source exclusion notes

- `SLPRL-HUJI/HebDB` is already a disclosed GigaAM-He adaptation source; do not use it as a supposedly independent test.
- `ivrit-ai/crowd-transcribe-v5` is also a disclosed adaptation source, under the ivrit.ai license; do not use it as a supposedly independent test.
- The old Portal Whisper corpus is already represented in the recovered Stage-C artifact and is not fresh.
- Public visibility or a metadata-only license tag is not sufficient evidence of permission. Unclear or missing license stays `pending`.

## Decision

1. Keep Portal Parakeet as the preferred Torah-domain candidate, pending actual row-level access for `keren123mor`.
2. Preserve FLEURS he_il as a separately labeled general-Hebrew diagnostic candidate, subject to acquisition, overlap review and human review.
3. Do not import Campus IL, KAN, Coursera or other unclear-license corpora.
4. No new audio, labels or weights have been touched in this research pass.


## FLEURS layered-license review and latest access check — 30 December 2026

A further rights check refined the FLEURS recommendation:

- The Google FLEURS card declares CC-BY-4.0 for the FLEURS dataset and the FLEURS paper states that recordings were collected as read speech from native speakers, with additional-worker quality checks.
- The same card states that FLEURS is built on FLoRes dev/devtest sentences. The FLoRes-101 dataset card and upstream FacebookResearch FLORES repository identify the source sentence corpus as CC-BY-SA-4.0.
- Therefore do **not** record a single undifferentiated `CC-BY-4.0` license for the audio+reference pair. Track at least two rights layers: (1) FLEURS recording/audio under its declared CC-BY-4.0 terms; (2) underlying FLoRes-derived reference text with a CC-BY-SA-4.0 source-license warning pending exact legal interpretation for this derived release.
- No FLEURS audio or transcript was downloaded. Until the layered-license question and intended product use are reviewed, the complete audio/reference pair remains `pending_rights_review`; it is not eligible for training or benchmark publication. No FLEURS importer should set `rights_confirmed=true` automatically.
- The FLEURS test partition is still only a general-Hebrew read-speech diagnostic candidate. The paper says the splits have disjoint speakers and that each recording was checked by additional workers, but this project has not independently audited the actual audio/labels or checked overlap with GigaAM-He's HebDB / ivrit.ai adaptation sources.

Latest Portal access retry:
- Hugging Face identity remains `keren123mor`; the connected OAuth credential reports `read-mcp` and `read-repos` scopes.
- Direct one-row reads of Parakeet, Evaluation and Evaluation-IL were retried sequentially and each still returned a gated/not-granted result. `rows_read=0`.
- Do not retry repeatedly without a permission change. The next meaningful check is after the dataset owner confirms that the grant is active for `keren123mor` or after a new credential with legitimate granted access is connected. Never ask for or log the token value.



## New source discovery pass — 30 December 2026

### Exact-domain candidate: `yaacovgg/shiur-clips-flac`

- Public repository: https://huggingface.co/datasets/yaacovgg/shiur-clips-flac
- Observed revision: `0fe106fc0a9dc776c4def06b72f958a2a160d311`.
- Repository metadata reports approximately 99.9 GB, with many numbered folders containing FLAC clips.
- No license tag was returned; there is no README.md and no LICENSE file. The Dataset Viewer exposes only a small `test` table (50 rows, one text column), not an audio/text schema or an explicit mapping from text rows to the FLAC tree.
- Access is public, but public access is not a usage license. Provenance, recording permissions, transcript provenance, speaker/recording grouping and text-to-audio mapping remain unknown.
- Status: **`pending_rights_and_provenance` — do not download/import/train/evaluate** until the uploader supplies an explicit license, source/permission evidence, and a manifest linking each transcript to the correct FLAC/audio source.

This is the most domain-relevant new lead found in this pass, but it is not currently usable.

### Supplemental general-Hebrew candidate: Knesset committees panel

- Repository: https://huggingface.co/datasets/knesset-asr/knesset-committees-panel-hq
- Observed revision: `d4c508f2b24ff866d34eac209b0d81069bbbf2a8`.
- Declared license: CC-BY-SA-4.0.
- Dataset card describes 10,972 chunks / 40.8 hours, sourced from `ivrit-ai/knesset-committees`, with references from Knesset protocols. It describes a 6,887-chunk plan_v2 with train/dev/test and a separate 6,158-chunk test07 set.
- Card states session-disjoint-by-date splits per speaker, not speaker-disjoint. It describes 12 speakers; the audio tree exposed 14 speaker folders, a count discrepancy to resolve before selecting a split.
- Dataset Viewer has a test table of 13,583 rows. A filtered count query returned 2,463 rows satisfying `part='test'`, `hq=true`, and 0.5–20 second duration. Filtered query counts are metadata-only, not proof of exact audio availability or review quality.
- Alignment quality and word-rule filters are not equivalent to human transcript review. Every selected reference remains unapproved until a human reviews the audio with suggestions hidden.
- GigaAM-He's public model card lists HebDB and ivrit.ai crowd-transcribe-v5 as the two training datasets; it does not list this Knesset dataset. That is encouraging but does not prove zero audio overlap with those training sources. Source-hash/crosswalk audit is still required.
- Domain limit: parliamentary Hebrew, not Torah/Gemara. Status: **`pending_overlap_and_human_review`**, possible external spoken-Hebrew diagnostic only; do not mix into the Torah-domain benchmark.
- CC-BY-SA obligations need a separate product/model-use review before any training or redistribution.

### Small open Hebrew preview: YodaLingua-preview

- Repository: https://huggingface.co/datasets/Thomcles/YodaLingua-preview
- Pinned revision: `fe9fba5f08f494ff25808eada71ec4e1cafac0e5`.
- Declared CC-BY-4.0, 100 Hebrew samples, 24 kHz MP3, columns include speaker_id, gender, DNSMOS and text.
- Read-only metadata inspection confirmed 100 rows, 63 unique speaker IDs, 50/50 gender values; DNSMOS min 2.589, median 3.438, max 3.675.
- The dataset card states that transcripts are produced by ASR models, not human transcription. They are not gold labels and must not be used as approved training/test references.
- The card also says attribution is not required, which conflicts with the CC-BY-4.0 license identifier; no separate LICENSE file exists. Keep the source **`pending_rights_review`** and never mark `rights_confirmed=true` until the license/attribution terms and source provenance are clarified.
- Potential use if rights are resolved: audio-only candidate queue for independent human transcription/review; general Hebrew only, not Torah-specific.

### Source-selection decision after this pass

1. Portal Parakeet remains first priority for the Torah-domain test, but actual row access is still blocked for `keren123mor`.
2. Ask the uploader of `yaacovgg/shiur-clips-flac` for license, audio source/permission, transcript mapping and speaker/recording metadata; it cannot be used before that.
3. Knesset panel and YodaLingua-preview are supplemental general-Hebrew candidates only, subject to their overlap/rights/human-review gates.
4. FLEURS remains pending layered rights: FLEURS audio CC-BY-4.0 vs FLoRes-derived reference text CC-BY-SA-4.0.

No audio or transcript rows were imported in this pass. No labels were approved, no model weights changed and no production files were touched.



## Correction — `shiur-clips-flac` manifest and held-out ID list rechecked — 30 December 2026

The initial note above is superseded where it said no audio/text mapping existed. A read-only recheck at revision `0fe106fc0a9dc776c4def06b72f958a2a160d311` found:
- `manifest.csv` (119,704,687 bytes), with columns `shiurid,wav_path,text`; the first 24 KB were inspected, not the full file.
- `test_shiurim.txt` (350 bytes), containing 50 numeric shiur IDs.
- Numbered FLAC directories. In the sampled `824399` folder, sequential FLAC chunk names match the manifest's WAV basename/index pattern. A listed test ID, `822308`, also has a hosted FLAC folder.
- The mapping is still only a candidate path/basename join: the manifest uses absolute uploader-side WAV paths while the Hub tree contains FLAC; full coverage, file identity, hashes and conversion provenance were not verified.
- The sampled transcript is English-led with Hebrew expressions/transliterations. No corpus-wide language statistics were computed, so this is not a verified Hebrew-only corpus.

The 50-ID file may provide recording-level holdout grouping, but it is not yet proven complete or exclusive against the full manifest/tree. The Dataset Viewer still exposes only a 50-row, one-column text table.

The repository metadata still returns no license; no README/LICENSE was found. Recording and transcript rights, original source provenance, speaker/recording identities, full mapping validation, source-overlap review and human transcript review remain unresolved. Status stays **`pending_rights_and_provenance`**. Do not download/import/train/evaluate/publish derived pairs. See `SHIUR_CLIPS_CORPUS_AUDIT_2026-12-30.md` for the evidence and exact gates.
### Follow-up metadata check — `yaacovgg/shiur-clips-flac`

A live metadata/profile/Viewer check reconfirmed the pinned public revision and no declared license. The uploader profile exposes no public bio or social/contact link, and the dataset has no public discussion thread. The Dataset Viewer exposes only one 50-row, one-column `text` split; it does not expose the full `manifest.csv` schema or prove correspondence to the 50 shiur IDs. No permission response was found. Status remains `pending_rights_and_provenance`; no audio was downloaded and no data used. See `SHIUR_CLIPS_CORPUS_AUDIT_2026-12-30.md`.
## Adjacent Torah-specific research leads — not new audio sources

A further Hugging Face/GitHub search found:
- `thechanster/yeshivish-ai-bavli-source-library`: a gated text-only corpus (README claims 899,656 source-addressed Hebrew/Aramaic and English segments, 1,750 editions across 1,229 works). The connected account is not granted access; no content rows were read and no aggregate license tag is declared. It may be a future source-memory/retrieval lead after access and per-source license validation, but it does not provide audio.
- `NHLOCAL/otzar-hatorah`: a public text corpus declaring CC-BY-4.0, 9,306 rows, but the README describes thousands of files from many independent authors/institutions in a communal archive. No document-level rights ledger or evidence of blanket relicensing authority was found. Keep `pending_document_level_rights_and_provenance`.
- `TheRabbiGaon/otzar-hatorah` is a mirror/duplicate of the NHLOCAL dataset (its commit message says “Duplicate from NHLOCAL/otzar-hatorah”), not an independent second source.
- `staviv/Torah-reading-data--alignment-and-slicer` is a Torah-reading/te'amim preparation pipeline, not a hosted audio corpus; its repository tree has code and SRT tests, no 337-hour audio dataset, and no root LICENSE. YouTube availability is not training permission.
- `shimonkolodny/whisper-torah` is an Apache-2.0 model package for English Yeshivish shiurim that writes Hebrew/Aramaic terms in Latin transliteration. Its own card says references were not fully human checked, and it does not link the training corpus. Not suitable as a Hebrew-script target model.

Full evidence and decisions: `TORAH_TEXT_CORPUS_CANDIDATES_2026-12-30.md`. None of these candidates supplies an approved fresh Hebrew-shiur audio benchmark.
### Rights clarification for `NHLOCAL/otzar-hatorah`

Inspection of the upstream `NHLOCAL/The-Digital-Genizah` `alonim` README found an explicit disclaimer: Apache-2.0 covers only the processing code/scripts; every external text source has its own copyright/license, and users must verify original rights. The README names Gmach Otzar HaTorah as a source. The Gmach-specific code expects a separate local archive directory and the inspected subtree contains no original documents or per-document permission ledger. Therefore the Hugging Face card's aggregate CC-BY-4.0 tag is not enough to establish rights to all underlying works. Keep the corpus `blocked_pending_original_rights`; do not ingest or train until written custodian permission or authoritative per-source license evidence is available. The duplicate mirror has the same blocker. Full details and links: `TORAH_TEXT_CORPUS_CANDIDATES_2026-12-30.md`.
## Additional audio lead — Dafyomi.org archive (30 December 2026)

- Public resource: https://www.dafyomi.org/faq.php and https://www.dafyomi.org/download.php
- The FAQ identifies the main archive as Rav Dovid Grossman's Daf Yomi shiurim recorded from 1985–1992. The recordings were originally cassette tapes and later digitized.
- The FAQ says files may be downloaded and given to others without charging, with acknowledgement of Dafyomi.org. The downloads page confirms one-amud-per-file reslicing, with audio files offered in MP3/WMA/Real formats.
- This is useful evidence of ordinary download/sharing permission, but the public FAQ does **not** explicitly mention machine-learning training, dataset redistribution, model derivatives or commercial use. Do not infer those permissions. Request written clarification before ASR training or adding the recordings to any dataset.
- The main archive is English-language shiurim. It is not a Hebrew-language acoustic benchmark and the page does not provide a machine-readable human transcript set. At best it could support a separate English/Yeshivish Gemara terminology diagnostic after rights clarification and transcription review.
- Current decision: `pending_training_permission_and_transcripts`; no audio was downloaded, no transcript was generated/imported, and no benchmark row was created.

References:
- FAQ, especially questions 2 and 5: https://www.dafyomi.org/faq.php
- Download archive and one-amud-per-file description: https://www.dafyomi.org/download.php
## New Tanakh-reading source candidate — Wikimedia Commons / Vayavinu Bamikra

A strong candidate was found for a **separate cantillation-recognition lane**, not for Gemara shiur ASR:

- Commons category `Torah and Haftarah cantillation by Asael` reports 1,124 files (listing currently partial). The associated parent category describes the same reader's recordings of Prophets and Five Megillot, plus full Torah and Haftarot recordings.
- The Wikisource `Vayavinu Bamikra` index for each parashah maps audio files to the reader, melody, pronunciation and exact verse range. The Bereshit example lists multiple readers for the same aliyah, including Asael, Nahum, Orel Zion and Itamar Malka, and gives the precise verse span for the section.
- Sample file-level license checks: Asael audio CC BY-SA 3.0; Itamar Malka sample CC BY-SA 3.0; Nahum sample offers CC BY-SA 3.0 and CC BY 2.5; Orel Zion sample is dedicated to the public domain. These findings apply only to inspected samples. Every selected file needs its own file-level license record.
- The Vayavinu index itself states CC BY-SA 4.0; record this separately from the audio file's license and the chosen Tanakh text edition.
- Decision: `pending_per_file_rights_and_model_derivative_review`. Do not import audio until the full metadata/license manifest, hash/duplicate checks, precise text-version reconciliation and CC BY-SA model-weight implications are reviewed.
- This corpus is for Torah/Haftarah cantillation and must stay separate from Gemara shiur speech. It is a much better source for the independent Tanakh-recitation lane than the 18-file A0 group alone.

Full evidence: `WIKIMEDIA_TORAH_CANTILLATION_AUDIO_REVIEW_2026-12-30.md`.

## Additional general Hebrew audio — HUJI Corpus of Spoken Hebrew

The official HUJI corpus site reports 30 audio conversations, about 12 total audio hours, 230 minutes of transcribed material and 60 participants. The primary site says participant consent covers publication and academic research; a third-party Hebrew NLP resource index lists CC BY 4.0. Because the primary consent wording is narrower than the aggregator's license label, keep this `pending_scope_clarification` and do not use it for model training or commercial use until the maintainers clarify. It is general conversation, not Torah speech. No audio/transcripts inspected or imported. Full review in `WIKIMEDIA_TORAH_CANTILLATION_AUDIO_REVIEW_2026-12-30.md`.
## Completed full Vayavinu / Commons metadata inventory — 30 December 2026

The metadata-only workflow completed successfully: [run 52849733739](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849733739). It parsed 96 Vayavinu index pages and 2,051 file-mapping rows, yielding 1,867 unique mapped file titles and a 2,000-file union with the Asael Commons category. Coverage includes 54 weekly-parasha pages, 11 calendar/special-reading pages, 11 Ketuvim pages, 8 Neviim pages, 5 Torah-book index pages, 2 Torah-text selection pages, 1 combined-parashot page and 4 other index pages.

Important gaps: 1,913/2,051 mapping rows do not declare exact verse ranges; 52 mapped files are missing Commons metadata; 133 of the 1,124 Asael-category files have no direct Vayavinu mapping. The Commons metadata includes 84 duplicate SHA-1 groups (108 excess filenames) among 1,948 hashed assets. No audio was downloaded and no training permission was approved.

Thirteen individual file pages were checked and surfaced as a narrow CC0/Public Domain candidate queue: seven CC0 AdoniTzedek Lech Lecha aliyot, five Public Domain Nombody Chukat first-aliyah tradition variants, and one Public Domain Orel Zion Bereshit first aliyah. These are not 13 independent passages/speakers: keep all seven Lech Lecha aliyot grouped as one reader's sequential parasha series, and keep all five Chukat variants grouped as the same first aliyah. Only Orel Zion's file has an explicit verse range in the Vayavinu index (`א,א-ב,ג`); exact references for the other 12 remain pending. No project-side training approvals have been issued.

Full inventory: `WIKIMEDIA_TORAH_CANTILLATION_INVENTORY_RESULTS_2026-12-30.md`.
Narrow candidate register: `WIKIMEDIA_TORAH_CANTILLATION_PERMISSIVE_CANDIDATES_2026-12-30.md`.
### Correction: index detail text is not always an exact verse range

A corrected parser now separates explicit verse spans from chapter labels, boundary prose and explanatory notes. Across 2,051 mappings: 1,913 have no detail text; 138 have nonempty detail text; 34 rows contain explicit-looking verse spans (43 spans total: 24 standalone rows, 5 embedded single-span rows, 5 multi-span rows); 51 are chapter-unit/labels, 11 descriptive-boundary notes, and 42 free-text notes/other. A nonempty detail must no longer be described as a precise verse reference. The 13-file CC0/PD shortlist still has only one explicitly ranged row (Orel Zion Bereshit, `א,א-ב,ג`). Corrected inventory: [run 52851005819](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52851005819). See the primary inventory report for full details.
### Additional candidate tracks from the corrected inventory

- **CC BY 2.5:** 67 file assets / 67 distinct Commons SHA-1 values / 69 index mappings across 13 Vayavinu pages. 65 uploaders are `Nevuchadnezzar`, 2 `Berlowitz`; reader labels vary and are not verified speaker IDs. Seven entries have explicit verse spans, all the sequential Bereshit aliyot under the Nahum label. This is a potential attribution-based (not share-alike) source track, but file-page terms and uploader/author identity need individual review. Status: `pending_per_file_page_and_author_review`.
- **Dovi Samuel:** 10 audio files for daily readings from Samuel, with one or more explicit verse spans in the index details. Commons metadata reports CC BY-SA 4.0. They are one reader/book series, not an independent 20-recording test, and model-weight share-alike implications remain pending.

Neither track has been imported or approved. The corrected report records all fields; do not treat index labels as ground-truth transcript or speaker verification.


## Portal Whisper evaluation split recheck — 31 December 2026

The Hugging Face alias `portal-daf-yomi/daf-yomi-talmud-whisper-training` redirects to the already-known `portal-daf-yomi/daf-yomi-whisper-talmud-reading-1`; it is not a new source. The connected Hugging Face dataset tools confirmed the dataset card's declared CC-BY-4.0 license and this schema: audio, transcript, and metadata including `source`, `entry_id`, `seek`, `duration`, `creator`, quality and segment flags. Dataset Viewer structure reports 8,286 `train` rows and 437 `eval` rows.

The existing Stage-C import artifact was built from the `train` split: 8,286 source rows were inspected, 434 source recordings accepted and 694 aligned chunks generated. The previously inspected 73-clip test is inside that old Stage-C split and remains non-confirmatory. The separate 437-row `eval` split is a **candidate reserve**, not yet a fresh test: one bounded Viewer page returned 77 rows with `source` / `entry_id` metadata, but further paging was rate-limited (HTTP 429). No complete distinct-recording count, no old/new source crosswalk, and no recording-level overlap audit has been completed. Do not equate 437 rows with 437 independent recordings.

No audio payload or complete transcript dataset was downloaded, and no row was imported. Before treating any part of `eval` as new test material, export metadata only, compare every `source` / `entry_id` against the full old import plus all three old splits, verify at least 20 distinct recording groups, and then obtain rights confirmation and human-review each selected reference with ASR suggestions hidden. The same dataset's declared CC-BY-4.0 label is not a substitute for checking the underlying source terms or the accuracy of machine-produced transcript segments.


## Yerushalmi Meir Commons audio candidate — 31 December 2026 continuation

New report: `lab/asr_stage_c/YERUSHALMI_MEIR_COMMONS_AUDIO_CANDIDATE_AUDIT_2026-12-31.md`.

- Identified public Commons category `Category:ירושלמי מאיר`, with 39 tractate subcategories. Nineteen visible subcategory counts total **771 Commons file entries** (not deduplicated recording identities).
- Individually checked 13 Ogg file pages across Berakhot, Shekalim, Kiddushin, Sanhedrin, Ketubot, Peah, Pesachim, Sheviit and Chagigah. All 13 name author `מאירושולי`, source Own work, and CC BY-SA 4.0.
- Duration examples range from 4:57 to 28:25. A sample metadata CSV is available at `/mnt/data/yerushalmi-meir-sample.csv` for this conversation; it contains 13 file-page references and Commons checksums only where directly visible.
- Commons file pages link to Hebrew Wikisource `ביאור:ירושלמי מאיר` subpages. These are marked `לא בדוק`; some include a Leiden text layout and a separate modern `באר משה` explanatory layer. Do not assume the whole page is the audio transcript; keep classical Yerushalmi text and commentary separate.
- Correct lane: `gemara_reading`, not spontaneous `gemara_shiur`.
- Creator metadata points to one author/uploader. Voice has not been acoustically reviewed; no speaker diversity or independent original recording hashes are claimed.
- CC BY-SA 4.0 audio license and separate Wikisource text rights require project-specific review of model-weight/derivative implications. Rights-approved rows: 0; audio acquired: 0; local SHA-256: 0; human-reviewed labels: 0; training/inference: 0.
- Next: complete all 39 subcategory file inventory, deduplicate by Commons SHA1, resolve CC BY-SA model-use/text rights, then only after clearance obtain originals and calculate full-file SHA256 against prior corpus material.

No audio or transcript content was downloaded, no inference/training/weight edit occurred, and main/production remained untouched.


## Complete Commons category inventory correction — 31 December 2026

The current Commons parent-category listing explicitly shows **39 of 39 subcategories** and a count for each. The complete category-level total is **1,686 file entries**, not 771. The earlier 771 figure was only the subtotal from the first 19 visible subcategory counts and is superseded by this full inventory.

| Tractate subcategory | Commons file entries |
|---|---:|
| בבא בתרא | 34 |
| בבא מציעא | 37 |
| בבא קמא | 44 |
| ביצה | 22 |
| בכורים | 0 |
| ברכות | 69 |
| גיטין | 53 |
| דמאי | 34 |
| הוריות | 19 |
| חגיגה | 22 |
| חלה | 84 |
| יבמות | 84 |
| יומא | 42 |
| כלאים | 44 |
| כתובות | 72 |
| מגילה | 34 |
| מועד קטן | 19 |
| מכות | 8 |
| מעשר שני | 33 |
| מעשרות | 27 |
| נדרים | 40 |
| נזיר | 47 |
| נידה | 12 |
| סוטה | 47 |
| סוכה | 26 |
| סנהדרין | 57 |
| עבודה זרה | 37 |
| עירובין | 65 |
| ערלה | 20 |
| פאה | 71 |
| פסחים | 71 |
| קידושין | 48 |
| ראש השנה | 21 |
| שבועות | 44 |
| שביעית | 31 |
| שבת | 149 |
| שקלים | 33 |
| תענית | 26 |
| תרומות | 60 |
| **Total** | **1,686** |

Source: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8 (39/39 subcategories; the Commons page labels the counts as file entries).

**Counting caveat:** 1,686 is a category file-entry count only. It is not a count of audio files, unique recordings, speakers, or eligible training examples. It may include duplicate/variant files; a full file-type census across all 39 categories remains outstanding. Do not infer that the separately found QR-code PNG belongs to this 39-category tree. The empty `בכורים` subcategory is counted as zero. No recording-level SHA1 deduplication has yet been completed across these 39 categories.

A 39-row category-count CSV is now stored at `lab/asr_stage_c/yerushalmi_meir_categories_2026-12-31.csv`. The earlier 13-file individually inspected sample remains a separate sample and does not represent the whole series. The previously observed duplicate/variant signals (including two Sheviit daf א entries) remain pending exact file-page and checksum comparison.

**Updated status:** 39/39 category counts inventoried; 1,686 raw file entries; 13 Ogg pages individually checked; full per-file metadata export and SHA1 dedup still incomplete; rights-approved examples 0; audio acquired 0; transcript alignment 0; blind-review candidates admitted 0. Keep this source candidate-only and `gemara_reading`-only. Do not use it for training, inference, or blind evaluation until rights, recording identity, transcript, and split isolation are cleared.


## File-list review and duplicate candidates — 31 December 2026

Two category pages were inspected at the file-list level:

- **Eruvin:** Commons lists 65/65 entries as Ogg audio files, with file names, durations and sizes for the complete category listing. Examples: daf א 7:35 / 4.28 MB; daf סה 11:31 / 6.25 MB. The category's 65 entries form a coherent daf sequence, but file-page metadata/checksums have not yet been harvested for every entry.
- **Peah:** Commons lists 71/71 entries as Ogg audio. The listing contains two naming series for overlapping daf readings. At least eight visible pairs (daf א–ח) have the same displayed duration to the second but materially different sizes, e.g. daf א 21:05 at 10.78 MB vs 8.82 MB; daf ג 22:42 at 11.60 MB vs 9.50 MB; daf ח 15:28 at 8.33 MB vs 6.59 MB. This is a strong re-encoding/duplicate-audio candidate, not a confirmed duplicate: no same-file SHA1 match or acoustic comparison has been established for the pairs. For the file 'ירושלמי מאיר מסכת פאה דף ג.ogg', the Commons page exposes SHA1 3bda8da658a23f940c1fd7662095b0061d79ed33, duration 1,361.8039 seconds, size 12,163,370 bytes, media type application/ogg, author מאירושולי, and CC BY-SA 4.0. The second Peah-gimel filename's checksum has not been captured.
- **Sheviit:** The category listing shows two daf א files with different durations (12:19 / 6.31 MB and 22:40 / 12.79 MB). Do not collapse them as duplicate based on daf title alone; preserve as distinct recording variants pending content/source review.

A small CSV, lab/asr_stage_c/yerushalmi_meir_duplicate_candidates_2026-12-31.csv, records eight Peah same-duration pairs and the Sheviit different-duration pair. It is an audit queue, not a deduplicated corpus.

### Corrected scope note

The 1,686 total is the Commons count of file entries across 39 subcategories. It must not be reported as 1,686 distinct recordings. The category-level listings inspected so far show Ogg audio for Eruvin (65/65) and Peah (71/71); the full file-type and checksum census across all 39 categories remains outstanding. A separately found CC0 QR-code PNG is categorized under 'Hebrew wikisource QR Codes', not shown in the Yerushalmi Meir child-category list; it is therefore not evidence that the 1,686 count includes non-audio items. Duplicate/re-encode inflation, however, is directly demonstrated by the Peah listing.

### CC BY-SA 4.0 / AI-training clarification

Creative Commons' 2025 guidance on using CC-licensed works for AI training says (as a deliberately conservative approach) that where AI models or outputs are based on ShareAlike material and are publicly shared, the same CC license should be considered for the model/output. The guidance also stresses that license terms apply only where copyright permission is required, and that whether a model/output is an adaptation is fact- and law-dependent. This does not establish that the WS4 model weights are legally an adaptation, nor does it itself grant project approval. Record as rights_review_required; obtain a project decision on intended model/weight distribution, attribution and ShareAlike compatibility before using this audio for training or public model release.

Official references:
- Commons Eruvin file list: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%A2%D7%99%D7%A8%D7%95%D7%91%D7%99%D7%9F
- Commons Peah file list: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%A4%D7%90%D7%94
- Commons Sheviit file list: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%A9%D7%91%D7%99%D7%A2%D7%99%D7%AA
- CC BY-SA 4.0 deed: https://creativecommons.org/licenses/by-sa/4.0/
- Creative Commons AI training guidance: https://creativecommons.org/using-cc-licensed-works-for-ai-training-2/

**Counts after this pass:** 39/39 subcategory counts catalogued; 1,686 raw category entries; 136 category-listed Ogg entries reviewed in detail at list level across Eruvin and Peah; 9 explicit duplicate/variant pairs queued (8 likely re-encodes in Peah, 1 different-duration Sheviit pair); 13 individual Ogg file pages previously checked; local full-audio SHA-256 = 0; rights-cleared = 0; aligned transcript pages = 0; blind-review candidates admitted = 0. No audio download, inference, training, model-weight change, merge, deployment or production edit occurred.


## Additional Peah pair and expanded listing sample — 31 December 2026

An additional file page was inspected for the alternate Peah recording `תלמוד ירושלמי מאיר מסכת פאה דף יג.ogg`. Commons lists duration 1,669.766 seconds (displayed as 27:50), size 11,991,568 bytes (11.44 MB), Ogg Vorbis at 57 kbps, SHA1 `1d0bf009bac9393301a3c0109e2c3c91e2d72adc`, creator `מאירושולי`, source `Own work`, date 7 March 2023, license CC BY-SA 4.0. The Peah category listing also contains `ירושלמי מאיר מסכת פאה דף יג.ogg` with displayed duration 27:50 and size 13.24 MB. This adds a ninth same-daf/same-rounded-duration Peah pair to the audit queue. The other version's individual file-page SHA1 has not been captured, and neither audio has been compared acoustically; retain as `duplicate_or_reencode_candidate`, not a confirmed duplicate.

Additional category-list pages surfaced file-series entries for Kiddushin (48), Sukkah (26), Moed Katan (19), Terumot (60), Berakhot (69) and Maaser Sheni (33). The visible entries are Ogg-named readings with duration and file-size metadata. These are added to the search queue only; this pass did not export every file row or inspect every page in those six categories. Eruvin (65) and Peah (71) remain the only categories whose category listings were explicitly reviewed as complete Ogg lists in this pass.

**Latest audit totals:** 39/39 category counts; 1,686 raw category entries; category-list review confirms 65 Eruvin Ogg files and 71 Peah Ogg files; 9 same-daf/same-duration Peah pairs enumerated (including daf ג and יג with individual-page metadata for one side each); 1 Sheviit daf א different-duration variant pair; 10 total pair rows in the duplicate-candidate CSV. Fourteen individual Ogg file pages have now been inspected across the combined audit. Full 39-category metadata export and comprehensive checksum dedup remain outstanding. Full local-file SHA-256 count: 0; rights-cleared count: 0; transcript-alignment and blind-review admissions: 0. No audio was downloaded, and no inference, training or weight modification occurred.


## Expanded tractate-page spot check — 31 December 2026

Six additional category listings were inspected: Kiddushin (48 file entries), Sukkah (26), Moed Katan (19), Terumot (60), Berakhot (69), and Maaser Sheni (33). The visible entries on these Commons pages are Ogg-named readings with duration/size fields. This is a category-page spot check only: no full export or file-page SHA1 harvest was completed for these six categories.

**Additional Terumot variant:** The Terumot category lists `ירושלמי מאיר מסכת תרומות דף נ.ogg` at 14:11 / 6.87 MB and `תלמוד ירושלמי מאיר מסכת תרומות דף נ.ogg` at 5:14 / 2.78 MB. Same tractate/daf label but substantially different durations. Treat them as separate recording variants / alignment candidates pending file-page metadata and content review, not as byte or audio duplicates.

Reference category pages:
- Kiddushin: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%A7%D7%99%D7%93%D7%95%D7%A9%D7%99%D7%9F
- Sukkah: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%A1%D7%95%D7%9B%D7%94
- Moed Katan: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%9E%D7%95%D7%A2%D7%93_%D7%A7%D7%98%D7%9F
- Terumot: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%AA%D7%A8%D7%95%D7%מו%D7%AA
- Berakhot: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%91%D7%A8%D7%9B%D7%95%D7%AA
- Maaser Sheni: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%9E%D7%A2%D7%A9%D7%A8_%D7%A9%D7%A0%D7%99

**Updated running queue:** 39/39 category counts; 1,686 raw category entries; complete Ogg lists explicitly confirmed for Eruvin (65) and Peah (71); six further category lists spot-checked; 9 same-daf/same-rounded-duration Peah candidate pairs; one different-duration Sheviit pair; one different-duration Terumot pair. Total CSV rows (excluding header): 11. Fourteen individual Ogg file pages inspected, with file-page SHA1 visible for selected pages only. No full 39-category metadata export, no complete deduplication, no local full-file SHA-256, no rights clearance, no aligned references and no blind-review admissions. No audio download, inference, training or weight modification.


## Global Hebrew audio category cross-check — 31 December 2026

The Commons parent still reports 39 tractate subcategories. A separate `Category:Audio files in Hebrew` listing (1,735 total files; first 200 displayed) contains many `ירושלמי מאיר` Ogg records with durations and sizes, including Bava Batra (34-file series), Bava Metzia (37), Bava Kamma (44), Beitzah, Challah and additional tractates. This is an independent category-index cross-check that the visible series files are audio, but it does not prove every one of the 1,686 parent-child category entries has a unique recording identity or a fully inspected Ogg MIME field.

**Additional Challah daf-d variant:** The global audio-category listing contains `הירושלמי מאיר מסכת חלה דף ד.ogg` at 18:52 / 8.57 MB and `ירושלמי המאיר מסכת חלה דף ד.ogg` at 18:52 / 9.15 MB. Similar daf label and displayed duration with different file size; author/source/license fields for both exact file pages were not checked in this pass. Queue as `possible_variant_pending_file_page_review`; do not treat as a confirmed duplicate or assume the same rights holder.

Source: https://commons.wikimedia.org/wiki/Category:Audio_files_in_Hebrew . The category is broader than this project and is an index only; use the exact Commons file page as the canonical record for metadata and licensing.

**Updated pair queue:** 9 Peah same-daf/same-rounded-duration pairs; Sheviit daf א and Terumot daf נ different-duration variants; Challah daf ד possible same-duration variant with creator/license pending. Total: 12 pair/variant rows in CSV (excluding header). Full-file SHA-256, comprehensive SHA1 census, license clearance, exact text alignment and blind-review admission remain zero.
