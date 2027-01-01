# SFT source-rights closure report — 1 January 2027

**Repository:** `kerenliron123-collab/GemachStationBuild`  
**Research branch:** `torah-ws1-sft-format-20261231`  
**Reviewed branch head before this report:** `e7c364e9b4474a71b7d9244b3220030f7300b307`  
**Scope:** the 15 existing additional-source review records; canonical Tanach.us dataset and trainer contract; plus one separately authorized NLI Slavuta alternate source; no dataset rebuild or training.

## Executive decision

| Status | Records |
|---|---:|
| Existing 15-source review queue: approved | 0 |
| Existing 15-source review queue: rejected | 0 |
| Existing 15-source review queue: pending | 15 |
| Separately approved additional source scope | 1 |

All 15 records in the original review queue remain `pending`. Separately, after the user's explicit approval on 1 January 2027, the exact NLI Slavuta Bava Metzia 27a:1 alternate received its own source-specific project authorization. This approval does not promote the original Wikisource/Sefaria record, clear any other pending source, or authorize immediate execution. No source has been imported into a training dataset.

A dated, one-row-per-source decision snapshot is stored in `SFT_SOURCE_DECISION_REGISTER_2027-01-01.jsonl`. The existing source registry `training_rights_decisions.jsonl` retains all 15 `decision=pending` and `training_authorized=false` values. The separate NLI source authorization does not alter those 15 records.

## 1. Canonical Tanach.us package — preserve unchanged

The existing canonical artifact remains **18328721142**, SHA-256 `2f19fa17ccd60c5ae517ba664a318aeb06c53da7e3187f6464c74e95dd693cc1`.

| Split | Examples |
|---|---:|
| Train | 33,144 |
| Validation | 6,630 |
| Public non-blind Test | 5,300 |
| Total | 45,074 |

No rebuild, re-hash, split rewrite, artifact replacement, or provenance rewrite was performed. The public Test is not a blind substitute.

## 2. Per-source decision register

### Tanakh — five records

| # | Source ID | Reference | Decision | Evidence and reason |
|---:|---|---|---|---|
| 1 | `tanakh-d898ea63697883bb01a8` | Genesis 31:39 | **pending** | CC BY-SA is recorded, but exact revision/contributor lineage, attribution, independent source-to-text match and ShareAlike treatment for SFT/LoRA/weight distribution are not closed. |
| 2 | `tanakh-75c8b23f534463c7b0c9` | Ezekiel 27:11 | **pending** | Same unresolved version history, attribution, independent text match and ShareAlike/distribution analysis. |
| 3 | `tanakh-f0dc58c811cecc5be9c1` | Isaiah 11:14 | **pending** | Same unresolved version history, attribution, independent text match and ShareAlike/distribution analysis. |
| 4 | `tanakh-93f55d26fbecc1ba3654` | Jeremiah 38:10 | **pending** | Same unresolved version history, attribution, independent text match and ShareAlike/distribution analysis. |
| 5 | `tanakh-genesis-1-3-additional-20261224` | Genesis 1:3 | **pending** | Same unresolved version history, attribution, independent text match and ShareAlike/distribution analysis. |

**Decision basis:** A valid SHA-256 proves integrity of the stored record, not the identity of the external revision or its contributor history. The licence family is not itself rejected; the remaining work is to prove the exact licensed contribution chain, attribution and the intended ShareAlike/distribution treatment.

### Bavli — five records

| # | Source ID | Reference | Decision | Evidence and reason |
|---:|---|---|---|---|
| 6 | `gemara_bavli-867f1ff2dafcfcdc9b58` | Yoma 38a:6 | **pending** | Wikisource history identifies an early Testbot revision, not the original transcriber; the Koren-derived segmentation/punctuation layer and downstream reuse scope are unresolved. |
| 7 | `gemara_bavli-8c6b91ce92d51402d086` | Berakhot 36b:17 | **pending** | Same unknown original transcription lineage and unresolved Koren segmentation/punctuation rights. |
| 8 | `gemara_bavli-65c3bb2dddb2b69356ff` | Sanhedrin 7a:8 | **pending** | Same provenance and Koren-layer gaps; no substantive rights-holder response found. |
| 9 | `gemara_bavli-c9ed9b3aae6acfa0a814` | Chullin 94a:7 | **pending** | Same provenance and Koren-layer gaps; Sefaria export revision/snapshot still missing. |
| 10 | `gemara_bavli-86c745d083600e77c26b` | Bava Metzia 27a:1 | **pending** | The original Wikisource/Sefaria source remains pending because its transcription lineage and Koren segmentation rights are unresolved. The separate NLI Slavuta alternate is now authorized under its own source record; that approval does not transfer to this Wikisource record. |

**Rights outreach:** The Koren and Sefaria messages reviewed in Gmail produced acknowledgments/general guidance, not substantive permission or source-layer clarification. Wikisource's CC BY-SA label does not by itself settle the separate Koren segmentation/punctuation layer.

#### New, non-duplicate Bava Metzia 27a:1 route

This is a genuinely new scan/page-identification route, not a repeat of the duplicate-manifest probe.

- NLI catalogue record: `NNL_ALEPH990012632140205171`.
- IIIF document: `NNL_ALEPH21184813640005171`.
- Item: Slavuta printing, 1808–1813; title page in the same manifest identifies *Bava Metzia*.
- Target candidate: canvas `FL128443865`, manifest page 51, marked `כז`.
- High-resolution scan hash recorded in the branch evidence: `8b0d97d557950ebd124ef0e184cbf1948b72d6f3c73f4b9f2286e836a2f5dc2d`.
- The 125-character reference anchor is visually located in the main Gemara column, separate from side commentary columns.
- **High-resolution follow-up (1 January 2027):** GitHub Actions run `53117621116`, artifact `18392088488` (ZIP SHA-256 `934d34301b56757332ac753f3c0597a3d2bbaf93d084902a6908201d35a9ca49`), includes the full-resolution page `jpg_00026_B.jpg` (canvas `FL128443865`, 1863×2982; image SHA-256 `8b0d97d557950ebd124ef0e184cbf1948b72d6f3c73f4b9f2286e836a2f5dc2d`). The target word sequence is visible in the large central Gemara column, separate from the narrower commentary columns. The page header identifies Bava Metzia and the daf marker `כז`.
- **Transcription and text comparison correction (1 January 2027):** a provisional visual transcription was created from the full-resolution central column, without OCR. It contains 125 characters and has SHA-256 `0031c9654057152989fe4da037c006011e86653daa9c0f0374f022e7a050bdfb`. It matches the exact Sefaria version `Wikisource Talmud Bavli` for `Bava Metzia 27a:1` (125 characters; SHA-256 `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`) after normalizing only the quote glyph: the print uses Hebrew gershayim U+05F4 (`ל״ש`), while the export uses U+0022 (`ל"ש`). The prior statement that this digital version expands the abbreviation to `לא שנו` was incorrect; that expansion belongs to a different vocalized Koren/William Davidson rendering. Sefaria's exact version-specific page is https://www.sefaria.org/Bava_Metzia.27a.1?lang=bi&vhe=hebrew%7CWikisource_Talmud_Bavli&with=About. The 125-character transcription was visually checked against the full-resolution scan and the exact version-specific Sefaria text; no OCR was used. This is a source-level visual match, not an independent second-human review.
- **Text comparison status:** all Hebrew letters and words match after quote-glyph normalization; strict Unicode equality differs only at the punctuation code point. No omitted or added lexical word was found in the visual comparison. The text-verification step is closed for this alternate scan, with the transcription and hashes preserved in the registry.
- **Rights scope:** the exact NLI item record is marked Public Domain – Free Use. NLI's official copyright service says that when a work is not copyrighted and is not contract-limited, any lawful use is permitted without separate NLI approval; commercial use is included. Required attribution is `מאוסף הספרייה הלאומית`. This closes the source-rights basis for lawful commercial reuse, subject to applicable law.
- **Project authorization:** the user explicitly approved this exact NLI source for the isolated research-project scope on 1 January 2027. The approval covers SFT, LoRA, model-weight updates, commercial use and model-weight distribution for this catalog item and 125-character passage only; attribution is mandatory. The separate approval is pinned in `NLI_SLAVUTA_BAVA_METZIA_27A1_TRAINING_AUTHORIZATION_2027-01-01.json`. It does not authorize other Bavli/Slavuta material or alter the original Wikisource/Sefaria record.
- **Amud mapping:** the scan does not print a literal `א` glyph, but the daf marker `כז` and standard Talmud pagination convention strongly support 27a. This remains a high-confidence bibliographic inference.
- **Execution limitation:** the blind quality gate remains failed. The current canonical dataset and trainer still use the Tanach.us-only mode; no NLI-inclusive dataset, provenance/split manifest or supported mixed-source training mode exists yet. The trainer validates the new exact-source approval record but explicitly reports that no NLI source is present in the current dataset.
- No dataset import, SFT/LoRA execution or model-weight change occurred. The NLI source is approved in project scope but not execution-eligible now.

Evidence:
- NLI record: https://www.nli.org.il/he/books/NNL_ALEPH990012632140205171/NLI
- IIIF manifest: https://iiif.nli.org.il/IIIFv21/DOCID/NNL_ALEPH21184813640005171/manifest
- Target canvas: https://iiif.nli.org.il/IIIFv21/FL128443865/full/max/0/default.jpg
- NLI PD free-use wording is visible on the exact record's usage section.

### Yerushalmi — four records

| # | Source ID | Reference | Decision | Evidence and reason |
|---:|---|---|---|---|
| 11 | `gemara_yerushalmi-2722de7dd33de4e4859a` | Terumot 11:4:3 | **pending** | Printed p.387 and export differ in spellings and punctuation. De Gruyter eBook product page shows CC BY 4.0, while prior PDF-frontmatter inspection recorded an All Rights Reserved/no-reproduction notice. Export lineage and applicable Hebrew-text licence remain unresolved. |
| 12 | `gemara_yerushalmi-6999f28370d328260dc0` | Sukkah 2:7:1 | **pending** | Correction: the questioned forms `לוכל` and `לילי` appear in both printed p.262 and export. This corrects the earlier false mismatch claim; it is not a full exact-character certification or export-snapshot proof. |
| 13 | `gemara_yerushalmi-96b8fa495c67294126ae` | Pesachim 6:1:16 | **pending** | Printed p.215 and export retain spelling/text differences, including `הרכבתו/הרכָבוֹ` and `ירושלים/ירושלם`. |
| 14 | `gemara_yerushalmi-0cea43ba30caedb73342` | Bava Kamma 5:2:2 | **pending** | Correction: printed p.138 and export both show `הוזק בהן פטור`; the earlier claim that the print read `הזיק` was incorrect. Numbering reconciliation and exact export lineage remain open. |

**Publisher licence evidence:** De Gruyter's official product pages for the Sukkah volume (DOI 10.1515/9783110357486), Pesahim/Yoma volume (DOI 10.1515/9783110315981), and Bava Qamma/Bava Mesi'a/Bava Batra volume (DOI 10.1515/9783110217995) display CC BY 4.0. This materially improves the publisher-level rights evidence for those volumes. It does not establish that the current Sefaria export is the identical Hebrew/Aramaic text layer, or supply a stable export revision/snapshot and required attribution record.

**Terumot-specific conflict:** The current De Gruyter eBook page for DOI 10.1515/9783110908466 displays CC BY 4.0, but the previously inspected 2002 PDF frontmatter included a conflicting rights notice. Keep pending until the applicable terms for the precise Hebrew layer and the Sefaria export are resolved.

### Shulchan Aruch — one record

| # | Source ID | Reference | Decision | Evidence and reason |
|---:|---|---|---|---|
| 15 | `shulchan_aruch-8b59fda9120fb9e9f49d` | Orach Chayim 117:4 | **pending** | NLI rights metadata is positive for the candidate Maginei Eretz/Lemberg 1893 item, but the exact rights record is not yet linked one-to-one to the scan and Sefaria export. No full scan hash/page comparison or deterministic separation of base text/Rema from the 25 commentary layers is recorded. |

## 3. Trainer contract — read-only verification

Files inspected: `lab/sentence_learning/train_dictalm_lora.py`, `test_train_dictalm_lora.py`, `SFT_PROJECT_EXECUTION_AUTHORIZATION_2026-12-31.json`, and the trainer-validation workflow.

Verified guards:
1. **Exact dataset pin:** the project authorization pins Artifact `18328721142`, its ZIP SHA, the manifest SHA, split/provenance file hashes, split sizes/fingerprints and Tanach.us UXLC 2.6 build 27.7 source hashes.
2. **Source restriction:** the current `run_lora_training` path still requires `tanakh_only_publisher_authorized` and exact Tanach provenance. The exact NLI Slavuta source now has a separate approved scope, and the trainer validates its source ID, catalog item, scan hash, transcription hash, comparison hash, rights basis and attribution. That approval does not insert the NLI excerpt into the immutable Tanach dataset or make this current run NLI-inclusive.
3. **Pending-source exclusion:** all 15 original queue records remain pending and are not cleared by the new approval. One separately authorized NLI Slavuta scope is recorded outside that 15-record queue in its own pinned approval record.
4. **Branch restriction:** actual execution requires exact branch `torah-ws1-sft-format-20261231`; main, production and merge permissions remain false.
5. **Blind gate:** actual execution requires a scorecard with `positive_quality_signal`, at least 20 paired sources, a positive quality gain and a positive lower 95% confidence bound. Current gate status remains false.
6. **Model pin:** actual execution requires an immutable 40-character model commit SHA.
7. **Test isolation:** the trainer verifies the public Test file by its raw hash and metadata without parsing/loading its examples for optimization. Private Blind files are not referenced by this trainer or canonical artifact.

**Important contract limitation:** the trainer validates the supplied scorecard's fields and numeric thresholds; it does not itself establish that the scorecard's source ratings were independently blind or authenticate the underlying evaluator evidence. That trust belongs to the separate blind-evaluation pipeline and review. This does not weaken the current fail-closed state, because the recorded scorecard does not pass and execution eligibility is false.

Existing evidence (historical, not rerun):
- Earlier trainer authorization CI: run 53003756091 — success; recorded suite count 18/18.
- Earlier full sentence-learning validation: run 53003756052 — success.
- Canonical immutable-artifact preflight: run 53005183926 — success; 39,774 Train/Validation provenance rows checked; public Test not parsed; no training or weight change.
- **Current NLI-scope integration validation:** run [53128713130](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53128713130) — success. The focused trainer suite passed **21/21** tests and the live canonical artifact preflight passed, confirming the canonical dataset remains `tanakh_only_publisher_authorized` with **zero NLI sources in its splits**.
- **Final transcription-integrity validation:** run [53128850900](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53128850900) — success. The focused trainer suite again passed **21/21** tests; the exact 125-character source text is now stored in the separate approval record and the trainer verified its SHA-256 plus the quote-normalized comparison hash. The live canonical preflight passed: Train 33,144, Validation 6,630, public Test 5,300 (not parsed), no NLI sources in the current dataset. The blind gate remained false, `training_started=false`, and `model_weights_changed=false`.
- The first integration run exposed a mismatch between the separately pinned approval object and the trainer's exact expected fields; that mismatch was corrected before the successful validation runs. No training or dataset import occurred in any run.

## 4. Duplicate-manifest instruction

Run 53115505956 remains a technical success only. Its two candidate identifiers were duplicate manifests and are not counted as a new approved source. This review did not repeat that probe. The Slavuta route is a distinct identification method based on the NLI catalogue's exact print volume, IIIF title page, target canvas and visual page content.

## 5. Final state and actions

- Tanach.us artifact and hashes: unchanged.
- Original 15-record review queue: 15 pending; 0 approved; 0 rejected; none cleared by the new approval.
- One separate source authorization: NLI Slavuta Bava Metzia 27a:1 approved in the exact research scope described above; the original Wikisource/Sefaria Bavli row remains pending.
- One separately approved additional source: NLI Slavuta, Bava Metzia 27a:1, pinned to catalog item `NNL_ALEPH990012632140205171`, canvas `FL128443865`, and the exact transcription/image hashes in its authorization record.
- Slavuta Bava Metzia: source-level authorization approved for this exact passage and scan; text checked against the exact Wikisource reference after punctuation normalization; NLI Public Domain Free Use basis and attribution recorded. Execution remains blocked by the blind gate and lack of an NLI-inclusive dataset/trainer mode.
- No pending source imported.
- The separately approved NLI excerpt has not been imported into a dataset.
- No private Blind opened.
- No SFT/LoRA executed; no weights changed.
- Automated rights-review branch CI: run [53123708655](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53123708655) completed successfully. It ran rights-queue/decision-validator unit tests, rebuilt the 15-source review queue without corpus or blind-test access, validated 15-to-15 decisions with every source pending, and explicitly asserted that no training command, dataset or blind-test input was run.
- No changes to `main`, production, or merge state.
