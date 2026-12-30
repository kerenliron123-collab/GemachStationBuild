# Torah text-corpus leads — read-only eligibility review
Date: 30 December 2026
Project branch: `torah-ws4-asr-editor-quality-20261230`
Scope: text-only corpora adjacent to the ASR/editor project; discovery only.

## Executive decision

Two new Bavli/Torah text leads were identified. Neither is approved for ingestion or model training yet.

- `thechanster/yeshivish-ai-bavli-source-library` is potentially the strongest structured retrieval/source-memory lead: its card describes 899,656 reference-addressed segments with edition, source, language and license metadata. The repository is automatically gated and the connected account is not granted access. Its public card calls the corpus private and does not declare a single dataset license. Do not bypass access or infer rights.
- `NHLOCAL/otzar-hatorah` is public and declares CC-BY-4.0, but its own card says it aggregates thousands of documents created by many rabbis, students and institutions from a communal archive. The upstream project's legal disclaimer confirms each external text retains its own rights and the code license does not cover it. Status: `blocked_pending_original_rights`.
- `TheRabbiGaon/otzar-hatorah` is a mirror/duplicate of the NHLOCAL corpus, not a separate independent source. Its commit message says “Duplicate from NHLOCAL/otzar-hatorah”; its card and row count are the same, and the Parquet object size is within 717 bytes of the NHLOCAL object. Do not count it as a second corpus or combine it as new data.

These are text resources, not audio. They cannot fill the fresh-shiur audio / human-reviewed blind-test blocker.

## 1. Bavli source library — access-gated

Repository: https://huggingface.co/datasets/thechanster/yeshivish-ai-bavli-source-library

Observed repository metadata:
- Visibility: public; access gate: automatic; the connected account was denied both dataset-structure access and file-path inspection.
- Last modified: 23 November 2026.
- Storage reported by repository metadata: approximately 520 MB.
- Files listed by repository metadata: `bavli_texts.jsonl.gz` (143,946,291 bytes), `bavli_source_manifest.json` (2,040,978 bytes), `source_metadata.json` (2,313,542 bytes), and an English commentary inventory.
- README claims 899,656 reference-addressed segments: 789,603 Hebrew/Aramaic and 110,053 English; 1,750 named editions across 1,229 works; 347,348 Gemara segments and 552,308 commentary segments.
- README says source references, daf/line links where represented, edition, source, language and license metadata are retained in JSONL/manifest files.
- No `license` tag was returned in repository metadata. The README describes the corpus as “Private” and the Hub gate requires explicit acceptance/access.

Potential value:
- A structured source library could help source-aware retrieval, vocabulary/edition matching and text normalization, subject to exact rights and source validation.
- It is not audio and is not a direct ASR acoustic-training candidate.

Blockers:
1. Access approval for account `keren123mor` is not present. No rows or content files were read.
2. No aggregate license was established. The promised per-source/per-edition license metadata must be inspected only after legitimate access.
3. Verify that each source license covers local caching, indexing, retrieval display and any intended model training; keep each source/edition separate.
4. Deduplicate against the existing 145,588-segment / 207-work canonical-text corpus and all existing source IDs before considering import.
5. Validate citation, edition and exact-text integrity against the named source, and keep uncertain items pending.

Status: `pending_access_and_source_rights`. Do not copy, import, index, train on or publish its contents until legitimate access and item-level permissions are verified.

## 2. Otzar HaTorah text corpus — public, rights still pending

Canonical candidate: https://huggingface.co/datasets/NHLOCAL/otzar-hatorah

Observed repository facts:
- Public and ungated; metadata declares `CC-BY-4.0`.
- Dataset Viewer reports exactly 9,306 rows in one `train` split, three columns: `text`, `source`, `metadata`.
- Parquet file: 726,431,710 bytes; observed Xet OID `2ddcc3c8bfbbcb547202133edd0a2a5dca47ae3b`.
- The README describes approximately 12,000 original Word/PDF documents from “Gmach Otzar HaTorah HaChadash”, created by many individual authors and institutions over many years, converted to Markdown.
- README says metadata comes automatically from document properties and directory paths; author fields may be generic placeholders; the corpus was not manually reviewed for personal information or conversion/OCR errors.
- The card has no separate validation or test split and no human-verified text labels.
- The README's CC-BY-4.0 assertion is a dataset-level claim. No document-by-document license/permission ledger or evidence of authority to relicense every contributed work was found during this pass.

Important distinctions:
- The published row count is 9,306, not the approximate 12,000 stated in the card.
- It is a text corpus, not audio, and cannot qualify as an ASR blind set.
- Because the source archive aggregates material from many creators, a blanket license field alone is insufficient evidence that every underlying document was lawfully licensed by someone with authority to do so.

Duplicate mirror:
- https://huggingface.co/datasets/TheRabbiGaon/otzar-hatorah
- It reports the same 9,306-row schema and reproduces the same README. Its commit message explicitly says “Duplicate from NHLOCAL/otzar-hatorah”.
- Parquet file is 726,424,693 bytes with a different object hash; this does not establish independent content or rights. Treat as a mirror, not a second corpus.

Status: `blocked_pending_original_rights`. Do not import or train yet. If the source custodian provides an authoritative license/permission record, perform source-file-level deduplication against the existing canonical text collection, verify citations/editions and conversion quality, preserve attribution, and only then decide whether retrieval use is appropriate.

## 3. Adjacent Torah-reading tools and models (not shiur datasets)

### Torah-reading alignment pipeline
Repository: https://github.com/staviv/Torah-reading-data--alignment-and-slicer

- README describes a pipeline for Torah reading with nikud/te'amim, using YouTube acquisition, VAD segmentation, initial Whisper transcription and iterative alignment to the Masoretic text.
- README claims an expansion from 123 to 337 hours and improved recognition metrics. These are maintainer-reported results, not independently reproduced by this project.
- The repository tree contains source code, small SRT experiments and a text archive, but no audio corpus or the claimed 337-hour training dataset.
- No LICENSE file was present at the root. The acquisition script downloads YouTube audio; a public video URL does not grant training or redistribution rights.
- Domain fit: Torah reading/cantillation, not spontaneous shiur/Gemara speech.

Decision: not a usable audio source and no code reuse until a license is supplied. Keep separate as a technical lead for the distinct Torah-reading task; do not mix it into the Gemara shiur benchmark.

### Yeshivish English Torah-shiur ASR model
Repository: https://huggingface.co/shimonkolodny/whisper-torah

- Model repository declares Apache-2.0 for the model package.
- README says it targets English Yeshivish shiurim, with Hebrew/Aramaic/Yiddish terms written in Latin transliteration. It explicitly lists English as the language and says it is not tested on lectures given mostly in Hebrew/Yiddish.
- It reports WER 15.1% on 550 held-out clips, but states that reference transcripts were not fully human-checked.
- No training dataset is linked in the model metadata/card. The model's Apache-2.0 license does not establish the rights to its underlying training recordings.
- It is not a substitute for Hebrew-script transcription of Hebrew shiurim.

Decision: adjacent model reference only; no weights or training data imported.

## Next safe actions

1. Keep Portal as the priority source for Hebrew Gemara audio; do not retry its gate until actual access changes.
2. For the Bavli text library, the next meaningful event is legitimate access approval, followed by inspection of the per-source license ledger and deduplication.
3. For Otzar HaTorah, require authoritative permission/rights evidence from the archive custodian or contributing rights-holders before considering any import.
4. Keep Torah-reading/cantillation and English-Yeshivish ASR in separate task lanes; neither is a fresh Hebrew-shiur blind benchmark.

No audio or text rows were downloaded/imported. No reference labels were approved. No weights, production files or `main` were modified.
## Additional upstream rights evidence — NHLOCAL/The-Digital-Genizah (30 December 2026)

A direct inspection of the `alonim` branch README of the upstream project `NHLOCAL/The-Digital-Genizah` materially strengthens the rights blocker for `NHLOCAL/otzar-hatorah`:

- The README contains an explicit Hebrew and English legal disclaimer: Apache-2.0 applies **only** to code/scripts created for that project; textual content collected from external sources is not subject to that code license.
- It states that every book/article/pamphlet/etc. has its own use terms, copyright and license, and that users are solely responsible for checking the original rights.
- It says generated datasets are provided “AS IS” with no warranty about the legality of content use.
- Its source list names “Gmach Otzar HaTorah” as a current text source.
- The exact Gmach-specific source subtree on the inspected `alonim` branch contains the conversion script and output placeholder/tests, but no original archive files or document-level permission register. The script expects a separate local `Otzar_Hatorah_Books` directory and extracts DOC/DOCX/PDF content, using paths and file properties for metadata; this is not evidence of rights to those source documents.

This means the Hugging Face card's dataset-level `CC-BY-4.0` metadata is not sufficient to establish that the uploader had authority to grant CC-BY-4.0 rights over every source document. Do not ingest or train on this corpus unless the archive custodian provides a written rights statement or an authoritative per-document/source license ledger that covers the intended use (including model training, caching/indexing, display and redistribution as applicable). Keep every unidentified item pending.

The duplicate mirror `TheRabbiGaon/otzar-hatorah` inherits the same underlying rights uncertainty and is not a separate source.

Evidence:
- Upstream repository: https://github.com/NHLOCAL/The-Digital-Genizah/tree/alonim
- README: https://github.com/NHLOCAL/The-Digital-Genizah/blob/alonim/README.md
- Gmach pipeline script: https://github.com/NHLOCAL/The-Digital-Genizah/blob/alonim/gmach-otzar-hatora/create_dataset_markdown.py
- HF candidate: https://huggingface.co/datasets/NHLOCAL/otzar-hatorah

No source text or audio was downloaded from this follow-up. No model weights or production/main files changed.
## Additional audio lead — Dafyomi.org archive

The public Dafyomi.org FAQ identifies its main archive as Rav Dovid Grossman's English Daf Yomi shiurim recorded from 1985 to 1992. It states that users may download and share the files without charging and with acknowledgement of Dafyomi.org. Its download page says recordings were divided into one-amud-per-file units and offers MP3/WMA/Real files.

This permission is explicit for ordinary free download/sharing, but the FAQ does not specifically authorize machine-learning training, dataset redistribution or model derivatives. Written permission for the intended ASR use is therefore still required. The archive is English, and no machine-readable human transcript corpus was found in the pages inspected. It is a possible secondary English/Yeshivish terminology diagnostic only, not a Hebrew ASR benchmark. Status: `pending_training_permission_and_transcripts`. No recordings or data were downloaded.

Sources:
- https://www.dafyomi.org/faq.php
- https://www.dafyomi.org/download.php
