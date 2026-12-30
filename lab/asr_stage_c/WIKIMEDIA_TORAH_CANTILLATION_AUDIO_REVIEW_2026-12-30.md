# Hebrew Torah-reading audio candidates — Commons / HUJI review
Date: 30 December 2026
Project branch: `torah-ws4-asr-editor-quality-20261230`
Scope: public metadata and license-page review only. No audio or transcript payloads downloaded.

## Executive decision

A stronger source candidate was found for a *separate Torah-reading / cantillation lane*. Wikimedia Commons hosts a large, source-indexed collection of Torah and Haftarah readings, with a matching Wikisource "Vayavinu Bamikra" index that records the exact verse ranges, reader, melody and pronunciation for each linked recording.

This is not Gemara shiur speech and must not be mixed with the spontaneous-speech / Daf Yomi ASR benchmark. It can support a separate Tanakh recitation diagnostic, alignment evaluation and potentially a separate adaptation experiment after per-file rights checks.

Current status: `pending_per_file_rights_and_model_derivative_review`. Metadata mapping is promising and sample files have explicit licenses, but no audio has been retrieved, no complete file-by-file license ledger has been built, and no WAV/Ogg content hashes or human audio verification have been performed.

## 1. Main source — Asael Torah / Haftarah cantillation

Category:
https://commons.wikimedia.org/wiki/Category:Torah_and_Haftarah_cantillation_by_Asael

Observed facts:
- Commons category reports 1,124 files in total; the page currently displays the first 200 and explicitly says the listing is partial.
- The parent "Hebrew cantillation by Asael" description says the same reader recorded the books of the Prophets and Five Megillot, and that the Torah and Haftarot were also recorded in full.
- The collection is self-recorded by the Commons account Asael. An example file records a Haftarah reading and identifies the source as "My record" and author as Asael.
- The category page distinguishes file versions by parashah, aliyah/reading unit, and in some cases pronunciation variant. Examples include separate suffixes for Ashkenazic reading/pronunciation and Israeli pronunciation.
- The category count is a MediaWiki file count, not a verified count of unique passages or independent recording sessions. Do not equate 1,124 files with 1,124 independent speakers or source recordings.

Sample license checks:
- `Aa Genesis Bereshit-1 Asael.oga`: explicit dual GFDL / CC BY-SA 3.0 license; file page identifies uploader as Asael and gives a 6m12s Ogg recording.
- `Aa Genesis Bereshit-1 Asael Ashkenaz.oga`: explicit dual GFDL / CC BY-SA 3.0 license; 5m17s Ogg.
- `Ad Genesis Vayyera-9H Asael.oga`: explicitly described as the Haftarah of Vayera; source "My record", author Asael, CC BY-SA 3.0; 9m15s Ogg.
- These are sample checks only. The license for each file in any future selected subset must be checked individually and stored with that file's metadata.

## 2. Exact audio-to-text reference mapping — Vayavinu Bamikra

Example index:
https://he.wikisource.org/wiki/מקרא_על_פי_המסורה/ויבינו_במקרא/פרשת_בראשית

This page is materially more useful than a simple file listing:
- It lists the weekly Torah reading sections and links each section to audio files.
- The table includes reader, melody, pronunciation and a verse-range column.
- For Bereshit, the first aliyah lists multiple recordings by different readers, including Asael, Nahum, Orel Zion and Itamar Malka.
- The first aliyah's verse range is explicitly written as Genesis 1:1–2:3 (Hebrew chapter/verse notation).
- The page notes that some communities differ in how they divide certain aliyot and asks contributors to identify the exact verses in each recording.
- Example file pages link back to this exact index page, creating a verifiable path from the audio file to the index and the cited biblical passage.

Rights layers:
- Sample audio files checked above use their own file-specific licenses (mostly CC BY-SA 3.0 in the samples; Orel Zion's sample is released to the public domain).
- The Wikisource index page itself states CC BY-SA 4.0 in its footer. This license applies to the page compilation/metadata as published there; it should be tracked separately from each linked audio license and from the underlying biblical text edition.
- A future manifest must keep separate fields for the audio license, the verse-reference/index page license, and the exact Tanakh text edition/license used for reference scoring. Do not flatten these into one license field.

Sample additional readers and license findings:
- `Aa Genesis Bereshit-1 Nahum.oga`: page identifies a 5m04s reading by Nevuchadnezzar; offers CC BY-SA 3.0 and CC BY 2.5 choices.
- `Aa Genesis Bereshit-1 Orel Zion.oga`: 5m42s; the page says the uploader dedicates the recording to the public domain worldwide.
- `Aa Genesis Bereshit-1 Itamar Malka.oga`: 2m23s, Moroccan tradition; CC BY-SA 3.0.
- These sample pages confirm that the larger Vayavinu index contains multiple readers, but the full multi-reader set and all file-level licenses have not yet been audited.

## 3. Supplemental reader — Dovi, Samuel

Sample files:
- https://commons.wikimedia.org/wiki/File:H_Samuel-M03_Dovi.ogg
- https://commons.wikimedia.org/wiki/File:H_Samuel-M05_Dovi.ogg

Both Commons pages describe Hebrew reading with cantillation and give exact Samuel verse ranges; both declare CC BY-SA 4.0. They are long readings (~21 minutes each) and a separate reader from the Asael/Nahum/Orel/Itamar examples. Only two samples were examined, and the source's full 11-file inventory has not been audited. Do not yet add it to a dataset or count it toward independent test size.

## 4. Small auxiliary cantillation group — A0

Category:
https://commons.wikimedia.org/wiki/Category:Cantillation_read_by_A0~commonswiki

- 18 files in total, described as Hebrew Bible cantillation in Sephardic-Jerusalemite pronunciation and melody.
- Sample pages checked for Leviticus and Shir HaShirim declare CC BY-SA 3.0 (plus GFDL legacy terms).
- The category is useful for a small separate pronunciation/melody diagnostic, but it has only 18 files from one uploader/reader and cannot satisfy the project's operational minimum of 20 distinct test recording groups by itself.
- All 18 files and their exact verse references/license terms have not been audited individually.

## 5. Separate general-Hebrew corpus — HUJI Corpus of Spoken Hebrew

Official pages:
- https://huji-corpus.huji.ac.il/node/4
- https://huji-corpus.huji.ac.il/audio-archive

Published metadata:
- 30 telephone conversations, approximately 12 hours of total audio, with approximately 230 minutes transcribed.
- 60 participants across the audio collection.
- Audio and transcripts are openly browsable/downloadable on the project website.
- The official project page says participants consented to publication and use for academic research.
- A third-party Hebrew NLP resource index lists the corpus as CC BY 4.0. This differs materially from the primary project's explicit academic-research-only consent wording. Do not treat the aggregator's CC BY 4.0 label as overriding the primary terms.

Decision: `pending_scope_clarification`; not a Torah-specific corpus. It may be considered only as a general spoken-Hebrew academic diagnostic after the project owner clarifies the rights scope for ASR/model training, commercial use, redistribution and derivative weights with the corpus maintainers. No transcript contents or audio were inspected or imported in this review.

## 6. Required next gates before any use

1. Build a complete metadata manifest from the Vayavinu index pages, one row per audio file: Commons file page, SHA-256 after authorized retrieval, file duration/format, source contributor, reader, melody, pronunciation, parashah/aliyah, exact verse range, file-specific license and stable source URL.
2. Inspect each selected Commons file page's own license, not just the category-level count. Preserve GFDL legacy notices where shown and provide required CC attribution / share-alike compliance.
3. Reconcile the index's verse ranges to one pinned Tanakh text edition. Mark disagreements or differing aliyah customs `pending`; never infer an exact range from a filename alone.
4. Group alternate readings of the same verse range together so they cannot leak across Train/Validation/Test. Preserve recording-level separation. Record speaker IDs only when the source supports them; don't assume uploader equals reader or that one uploader always means one speaker.
5. For a confirmatory test, choose at least 20 distinct recording groups under the project gate and ensure the blind set remains untouched. Because the domain is cantillation, report it as a separate domain and do not present it as Gemara/shiur performance.
6. Review CC BY-SA 3.0 / 4.0 obligations for any trained model weights or other derivative artefacts before weight training or distribution. The audio licenses grant sharing/adaptation subject to their stated conditions; the status of model weights under share-alike has not been resolved here.

## Decision

- Best current candidate for a dedicated Tanakh cantillation lane: Wikimedia Commons `Torah and Haftarah cantillation by Asael` + the Vayavinu Bamikra index.
- Rights status: `pending_per_file_rights_and_model_derivative_review`.
- Exact mapping feasibility: promising; a sample index page gives reader/style and exact verses for each linked audio item.
- Speaker coverage: multiple readers are visible in sample index rows, but full corpus reader IDs and file counts still need auditing.
- Not interchangeable with Gemara shiur ASR.
- No audio/transcript files were downloaded, no project dataset rows imported, no labels approved, no model weights changed, and no production/main files touched.
