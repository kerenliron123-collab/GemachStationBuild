# SFT current handoff — authoritative status — 31 December 2026

Repository: `kerenliron123-collab/GemachStationBuild`  
Research branch: `torah-ws1-sft-format-20261231`

> This handoff replaces the older Train/Validation-only instructions below in the previous version. The controlling report is [SFT_FINAL_READINESS_REPORT_2026-12-31.md](SFT_FINAL_READINESS_REPORT_2026-12-31.md). Do not follow any historical instruction to rebuild the Tanach dataset or use the old Train/Validation artifact.

## Canonical Tanach.us SFT package

- Source: Tanach.us Inc., UXLC 2.6, build 27.7.
- Source archive SHA-256: `423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3`.
- CI: [run 52961826684](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52961826684) — completed successfully.
- Artifact: `18328721142`, `tanach-us-uxlc-dictalm-sft-three-way-public-test-20261231`.
- ZIP SHA-256: `2f19fa17ccd60c5ae517ba664a318aeb06c53da7e3187f6464c74e95dd693cc1`.
- Counts: Train 33,144; Validation 6,630; public non-blind Test 5,300; total 45,074.
- Independent checks: zero source-group overlap; zero XML-target SHA overlap; provenance aligned; DictaLM preflight passed; trainer tests 18/18 passed.
- Do not rebuild/re-hash/re-run preflight unless a concrete defect or code change requires it.

The public Test is not blind. It must not be used as the independent blind quality gate. The private blind holdout remains separate; do not expose or read its text or answer key.

## Permissions and execution gates

- Tanach.us publisher permission covers SFT/LoRA, weight updates, commercial use, and model/weight distribution for the exact direct UXLC snapshot, subject to required attribution.
- A separate user project authorization for SFT/LoRA and weight updates on this isolated research branch has now been recorded in [SFT_PROJECT_EXECUTION_AUTHORIZATION_2026-12-31.json](SFT_PROJECT_EXECUTION_AUTHORIZATION_2026-12-31.json).
- This project approval does not grant permission for any other source. The 15 active additional-source records remain 15/15 `pending`, 0 training-authorized.
- The independent blind quality gate has not passed. It requires at least 20 independently blind-rated paired sources, a measurable positive improvement, and a 95% confidence interval whose lower bound is greater than zero.
- Therefore `execution_eligible_now=false`; no SFT/LoRA run has started and no model weights have changed.

The artifact's historical manifest and provenance correctly retain their build-time false execution flags. Do not rewrite those flags. The trainer now consumes the separate project authorization JSON via `--project-authorization` and requires an exact `--research-branch`. It verifies branch scope, Tanach.us source identity, artifact ID/ZIP hash, exact manifest SHA-256, split/provenance file hashes, split sizes and fingerprints; it cannot extend permission to pending sources. CI passed: [trainer authorization tests 53003756091](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53003756091) and [full sentence-learning validation 53003756052](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53003756052). The authorization record marks integration complete.

The independent blind quality gate is still false and `execution_eligible_now=false`. No `--execute`, SFT/LoRA run, or model-weight update may occur until the separate blind evaluation passes and the execution gate is explicitly updated. The public Test split is not a blind substitute.

## Additional sources — not cleared for SFT

- Tanakh / MAM: 5 pending; contributor/revision lineage, authorized rights-holder scope for training/weights, and ShareAlike/distribution analysis remain open.
- Bavli / Wikisource: 5 pending; Wikisource history does not establish the original transcriber; Sefaria metadata for exact revisions is pending; the Koren-derived segmentation/punctuation rights layer remains unresolved. Wikimedia volunteer email is not an official rights-holder authorization. Koren and Sefaria have been contacted; no substantive replies were found by 31 Dec.
- Yerushalmi / Guggenheimer: 4 pending. De Gruyter title pages for all four relevant volumes show CC BY 4.0, but the exact Sefaria Hebrew/Aramaic export layer and its source-to-edition fidelity/attribution are not closed. Sefaria's response was general guidance, not a training permission; De Gruyter has not substantively replied.
- Shulchan Aruch / Maginei Eretz 1893: 1 active pending record. NLI rights metadata is positive, but the exact scan-to-export connection and separation of the base text/Rema from 25 commentary layers remain open. A request for source scans was sent to Sefaria on 31 Dec; only an automatic acknowledgment arrived.

## Rambam and alternative scans

- Mechon Mamre: blocked by conflicting source terms; Sefaria's Public Domain label does not override the source site's restrictive terms.
- Torat Emet 363: four Rambam samples remain pending because Hebrew source-version and API license metadata conflict; no rights-holder permission for the requested training scope has been established.
- Warsaw–Vilna scans: promising scan candidates, but none is cleared for corpus use.
  - Yesodei HaTorah 5:1 — visually matched to PDF page 25 / printed page 10. The Commons title-leaf thumbnail was also inspected and shows a HebrewBooks.org copy/printing notice; Commons explains that volume I is a later mechanical reprint. Exact historical imprint/colophon, full PDF hash, deterministic separation of the Rambam base text from commentaries, and extracted-text match remain pending.
  - Talmud Torah 1:6 — PDF page 50 visually shows the start of Hilkhot Talmud Torah, chapter 1, but not the target halakhah. PDF page 51 is unavailable in the current Wikisource page record; exact page remains pending.
  - Beit Habechirah 4:1 — volume III route identified; exact page unavailable.
  - Avadim 1:1 — volume IV route identified; exact page unavailable.
- No Rambam passage was extracted, hashed, or added to the dataset. The base Rambam text must be isolated from commentaries before any consideration for inclusion.
- A separate Yerushalmi Bomberg 1523 scan check visually identified four excerpts at content level, but 0/4 were exact-character verified and 0/4 mapped fully to the printed folio/column. It is a separate source/edition and cannot inherit Guggenheimer approval.
- Bava Metzia 27a:1 has a promising Vilna–Romm 1882 Duke/Internet Archive scan candidate, but its exact target folio has not been found or visually verified; no source-text hash or replacement was created.

## Repository and safety constraints

- All work stays on `torah-ws1-sft-format-20261231`.
- No changes to `main` or production; no merge.
- No additional source enters the SFT dataset without exact source/edition verification, text match, rights, attribution, and explicit training authorization.
- Preserve separation among project authorization, per-source permission, dataset preparation, blind-quality approval, and actual execution.
- No blind data access or answer-key exposure.
- No training execution or model-weight changes have occurred.

## Next engineering steps — current authoritative status

1. **Do not repeat trainer integration or dataset construction.** The trainer now consumes the separate project-authorization record, and CI passed both its focused tests and a live preflight against immutable artifact `18328721142`. The preflight verified 39,774 Train/Validation provenance rows; the public Test was not parsed; no training or weight change occurred.
2. **Keep the weight-training gate closed.** The general blind preference result is still 6 Memory wins, 2 Baseline wins and 12 ties; paired mean +0.20 with 95% CI [−0.05, +0.45]. The lower bound is not positive. The separate exact-copy result is a PASS only for literal copying; it does not substitute for general quality approval. Do not rerun the completed 20 pairs.
3. **Continue source-specific rights and scan-page reconciliation.** The 15 additional training-rights records remain pending. For Rambam, keep the four Warsaw–Vilna candidates outside the dataset until edition, page, base-text layer, exact match, attribution and training rights are independently closed. Do not use any of the 20 blind-evaluation sources for SFT/LoRA; their permissions are read-only evaluation/retrieval only.
4. **Execution remains prohibited** until a valid independent blind-quality decision is recorded as passed. Preserve the exact three-way dataset artifact and its hashes; never open the blind holdout or answer key to work around the gate.

## DictaLM runtime / hardware evidence

- Software and metadata preflight [52959256349](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52959256349) passed on a CPU-only GitHub runner; artifact `18327816877` explicitly reports zero CUDA devices and `gpu_training_ready=false`. This is not a GPU pass.
- Kaggle notebook logs read by [diagnostic run 52832771568](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832771568) contain a real read-only checkpoint-load report for two Tesla T4 GPUs: ~15.64 GB each, ~3.44 GB model allocation per GPU, ~12.07 GB free per GPU after load, all checkpoint keys loaded. The report says `load_only=true`; no forward pass, training, or weight update occurred.
- Do not treat artifact `18326769033` as independent hardware proof: it validates a committed report only. The actual Kaggle output was observed in notebook logs.
- The original workflow [52832050601](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832050601) was cancelled during output collection because the notebook output included the entire venv. Another attempt failed at `ensurepip`; additional attempts correctly refused to submit while the existing notebook was `RUNNING`.
- No training throughput, steps/sec, training peak VRAM, or multi-epoch stability has been measured. A load-only test is not a training-readiness pass. GPU training readiness remains unproven until a controlled, authorized SFT run can be performed after the independent blind gate passes.

- Latest read-only status refresh: [run 52832771568, attempt 2](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832771568) completed successfully at 2026-12-31 16:49 UTC; Kaggle notebook status was `KernelWorkerStatus.COMPLETE`. No active notebook session remained. The log again showed the same read-only two-T4 checkpoint load and explicit no-training/no-weight-change flags.

## Rambam scan-page update — Yesodei HaTorah 5:1

- Visual page image for Warsaw–Vilna vol. I part 1 PDF page 25 shows printed page 10, the heading for Hilkhot Yesodei HaTorah, chapter five, and the beginning of halakhah 1.
- The Commons PDF page-1 image was also inspected and visibly carries a HebrewBooks.org reproduction/printing notice. Commons says vol. I is supplied from a later mechanical reprint (HebrewBooks item 39979). The complete historical imprint/colophon and exact edition identity remain pending.
- No full PDF SHA-256, extracted text hash, or deterministic body/commentary bounding boxes exist. The scan's base Rambam text was not imported.
- Status remains `candidate_scan_only_pending_edition_and_layer_audit`; `training_authorized=false`; no dataset/split/weight changes.

## Live canonical trainer preflight — completed

[Run 53005183926](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53005183926) passed both trainer tests and live-artifact preflight against immutable artifact `18328721142`. Counts verified: 33,144 Train; 6,630 Validation; 5,300 public non-blind Test. The trainer verified 39,774 Train/Validation provenance rows and exact source permission flags. The public Test was not parsed or loaded into training. The separate project authorization was recognized, but the blind gate remained false; `training_started=false` and `model_weights_changed=false`. This closes the real-artifact/trainer compatibility check, not the general quality gate.

## Rambam scan follow-up — title leaf and Talmud Torah 1:6

- The Commons PDF page-1 thumbnail was visually inspected. It identifies Mishneh Torah/Yad ha-Hazakah and carries a HebrewBooks.org copy/printing notice. This corroborates the Commons note that volume I is a later mechanical reprint sourced from HebrewBooks, not the original IA volume-I scan. It does not supply a full historical colophon or conclusively identify the original printer/date.
- PDF page 50 visibly starts Hilkhot Talmud Torah, chapter 1, but it does not confirm halakhah 1:6. The next page (PDF 51) is a Wikisource redlink and no independent image was obtained.
- Yesodei HaTorah 5:1 retains visual page confirmation at PDF p.25 / printed p.10, while edition/layer audit remains open.
- No full PDF download, full-file SHA, extracted passage hash, or deterministic commentary/base-text extraction was made. No Rambam text entered the dataset.

## Latest Rambam source-audit update — bibliographic lead — 31 December 2026

- Commons record for HebrewBooks item 39979 labels the PDF date as 1900 and says the missing volume-I content comes from a later mechanical reprint. Embedded PDF metadata separately identifies the short title as "משנה תורה - מדע - אהבה" and carries keywords "ורשה" / "תרמא".
- An independent Jewish-books bibliography lists "מדע אהבה (ורשה תרמ״א)" and also a separate "מדע אהבה זמנים (ורשה תרמ״א)". This makes Warsaw 1881 a plausible edition lead for the scanned work, but it does **not** close exact title-page/colophon identity. Do not relabel the print edition as verified.
- The available Wikisource record for PDF page 50 begins Hilkhot Talmud Torah, chapter 1; PDF page 70 has chapter 7 and then Hilkhot Avodah Zarah. This narrows the section but does not identify the page of Talmud Torah 1:6. PDF page 51 remains unavailable/redlinked; no target page is claimed.
- Audit expanded in [RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md), section 11.
- No Rambam text was extracted, no SHA or bounding-box recipe was created, no source was added to any split, and no training/weight update occurred. Keep all four scan candidates pending; all additional-source training authorizations remain unchanged.

## Latest Rambam audit — Warsaw 1881 institutional catalogue and chapter-start image — 31 December 2026

- Independent CJA / Russian State Library catalogue record **43030 / 006704302** identifies Mishneh Torah, first part, **Warsaw 1881**, Orgelbrand printing house / sons, Schneersohn Library shelfmark **Ш 7/117, 4087-И**. CJA lists one title-page photograph. The browser inspection could not access the photograph itself (verification interstitial / RSL access failure), so no side-by-side image comparison with HebrewBooks was made.
- The record strongly corroborates the edition family as Warsaw 1881 / Orgelbrand at catalogue level. It does not establish that HebrewBooks item 39979 is the exact same physical copy or exact title-leaf state. Keep the HebrewBooks copy/edition identity pending.
- The Commons-linked image for Wikisource PDF page 50 was opened visually. It shows printed folio **35**, the heading Hilkhot Talmud Torah, chapter one, and the beginning of halakhah one. The Next page link to PDF page 51 is a redlink/unavailable record. This remains a chapter-start locator, not proof of the page for Talmud Torah 1:6.
- Audit details and evidence links are in section 12 of [RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md).
- All four Rambam scan candidates remain outside the dataset; no target text/hash/page geometry created; no source permission changed; no SFT/LoRA execution or weight change.

## Corrected Rambam locator — Talmud Torah 1:6 — 31 December 2026

- **Exact scan page located:** Hebrew Wikisource page record `/עמוד:...כרך_ראשון_1.pdf/51` contains the transcription for Hilkhot Talmud Torah, chapter 1, halakhot 3–7, including halakhah 6. Its linked Commons image visibly shows printed folio **36** and header **מדע, הלכות תלמוד תורה פ״א**. The mapping is **PDF p.51 / printed p.36**.
- This supersedes the earlier English-Wikisource redlink limitation. The Hebrew Wikisource page record is available.
- The Hebrew page is marked **not proofread**. Exact character fidelity, main-text/commentary separation, deterministic extraction, edition identity and source rights remain open. Per-locator status: `scan_page_located_text_layer_unverified`.
- Evidence and limitations are documented in section 13 of [RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md).
- No Rambam text entered the dataset; no new source is training-authorized; no blind data accessed; no SFT/LoRA run or model-weight change.

## Rambam page 51 — text variation and license-layer check — 31 December 2026

- Hebrew Wikisource page 51 maps the Rambam passage to **PDF p.51 / printed folio 36**. Its transcription gives printed marker **ו** and is marked **not proofread**. The separate Wikisource chapter text labels the passage halakhah 6 and reproduces the same candidate wording. This is a locator, not proof of exact character fidelity.
- The Mechon Mamre display labels the parallel passage **ז [ו]** and has different readings (among them the opening phrase and the rendering of the first Shema verse). Record this as a source/version difference; do not silently normalize or choose a reading from a digital transcript.
- Rights layers differ: Commons marks the scan PDF Public Domain / PDM 1.0; the Hebrew Wikisource transcription is separately CC BY-SA 4.0 and not proofread. Do not import Wiki transcription. A corpus text must be independently extracted and checked from the scan, with commentary excluded.
- Full comparison and decisions: section 14 in [RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md).
- No source authorized; no corpus or split change; no training or model-weight change.

## Additional Rambam scan metadata — volumes III and IV — 31 December 2026

- Commons/IA vol. III (`sefermishnehtora038800`): 1900, Vilna publisher field, University of Illinois collection, call no. Q. 296.02 M85m1900, OCLC 1084817754; IA reports no copyright page or contents, narrow margins and some wavy pages; IA 852 pages vs Commons PDF 850. ABBYY FineReader 11 OCR at 350 ppi is listed, but OCR and page-number JSON were not retrieved or used.
- Commons/IA vol. IV (`sefermishnehtora048800`): same catalog/call-number fields; no copyright page or contents, some skewed text, PDF degradation flag `invalid-jp2-headers`; IA 906 pages vs Commons PDF 904. ABBYY FineReader 11 OCR at 350 ppi is listed but was not retrieved or used.
- Commons marks both PDFs Public Domain / PDM 1.0, but that does not automatically clear an OCR/editorial layer. The two-page counts mismatch; don't infer exact PDF/print folio mappings until reconciled.
- Beit Habechirah 4:1 (vol. III) and Avadim 1:1 (vol. IV) remain volume-route only; no page/folio/column claimed. Full technical findings are in section 15 of [RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md).
- No text or OCR entered the corpus; no source permission, dataset, split, weights or production state changed.

## Rambam vols III/IV — IA BookReader metadata and OCR retrieval — 31 December 2026

- IA vol. III `sefermishnehtora038800`: Vilna publisher field (Rozenkrantz u-Shriftzetser), 1900, University of Illinois, barcode 30112039363400, call no. Q. 296.02 M85m1900, OCLC 1084817754; ABBYY FineReader 11.0 OCR, `Page_number_confidence=100`, pagination restarts each section; IA says 852 pages vs Commons PDF 850. Notes no copyright leaf/TOC, narrow inner margins and some wavy pages.
- IA vol. IV `sefermishnehtora048800`: same publisher/collection/call number/OCLC; barcode 30112042193539; ABBYY FineReader 11.0 OCR, `Page_number_confidence=100`, pagination restarts each section; IA says 906 pages vs Commons PDF 904. Notes no copyright leaf/TOC, narrow margins, skewed text and `Pdf_degraded=invalid-jp2-headers`.
- Both IA detail pages list OCR search text, HOCR, OCR page index and Page Numbers JSON derivatives. The direct download and BookReader search endpoint could not be retrieved in this environment. The aggregate page-number confidence does not prove a target passage's page. No exact page mapping for Beit Habechirah 4:1 or Avadim 1:1 was made.
- The two-page offsets and section-reset pagination must be resolved by recording both physical scan leaf and printed folio. Full details in section 16 of [RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md).
- No OCR/source text was imported; no source permission changed; no training/weights or production/main code changed.

## Latest Rambam visual page confirmations — 31 December 2026

- **Beit Habechirah 4:1:** visually confirmed on volume III, IA item `sefermishnehtora038800`, `leafNum=219`, printed page **9**. Image shows header Hilkhot Beit Habechirah, chapter four, and the beginning of halakhah א in the Rambam's main-text column, opening `אבן היתה בקדש הקדשים במערבו`. Review image SHA-256: `154981379246042b08938a34714c52f4c87e06efbe5d6e0589dd06765d58eaa4`.
- **Avadim 1:1:** visually confirmed on volume IV, IA item `sefermishnehtora048800`, `leafNum=341`, printed page **61**. Image shows heading Hilkhot Avadim, chapter one, and the beginning of halakhah א in the Rambam's main-text column, opening `עבד עברי האמור בתורה זה ישראלי שמכרו אותו בית דין על כרחו`. Review image SHA-256: `3c3cc3984a1a4b06a547fbd2046c1e9fc9dc5178f928c93e89c08167c1c0f8d8`.
- Earlier volume-III fuzzy candidates printed pp.15/17 and volume-IV p.183 were false positives in later chapter/commentary material and are explicitly rejected.
- Page-index rows align 0-based with IA `scandata.xml` leafNum (858/858 in volume III; 906/906 in volume IV). Do not apply the earlier +1 assumption. IA leafNum is not the Commons PDF page number.
- Both locators now have `visual_page_match_confirmed`; exact character extraction, deterministic exclusion of commentaries, exact edition/colophon and source-specific rights remain pending. Neither source is training-authorized or imported.
- Full evidence, image URLs, sizes and file hashes are in section 17 of [RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md).
- No OCR text or passage entered the SFT corpus; no dataset split, blind set, weights, production or main branch changed.


## Source-rights closeout refresh — 31 December 2026, evening

The detailed record is [SFT_SOURCE_RIGHTS_AUDIT_2026-12-31.md](SFT_SOURCE_RIGHTS_AUDIT_2026-12-31.md).

- Reconciled all 15 active source IDs against `training_rights_decisions.jsonl`: 15 unique decisions, 15 `pending`, 0 training-authorized. No source was promoted.
- The five MAM Tanakh passages remain blocked on contributor/revision provenance, version-specific license/attribution and documented ShareAlike/distribution handling.
- The five Wikisource Bavli passages remain blocked on exact revision/contributor history and Koren segmentation/punctuation rights. The Wikimedia response is explicitly a volunteer reply, not a Foundation statement; Koren and Sefaria sent only auto-acknowledgments. Bava Metzia 27a:1 was not in the original four-passage Wikimedia inquiry.
- All four Guggenheimer volumes' title pages were found to show CC BY 4.0. Sefaria's response remains general guidance, not training permission. Page-to-export comparison corrected two earlier mistaken discrepancy claims: Sukkah 2:7:1 and Bava Kamma 5:2:2 match at the reviewed wording; Terumot 11:4:3 and Pesachim 6:1:16 retain spelling/transcription differences. Exact export snapshot/provenance and source-to-edition reconciliation remain open; De Gruyter has not provided a substantive reply.
- Shulchan Aruch OC 117:4 retains positive NLI Public Domain catalog metadata, but the exact scan-to-export relationship, full scan hash, target-section match, and separation of the base text/Rema from 25 commentary layers remain unresolved.
- Alternative source leads recorded: eBible WLC text explicitly Public Domain (lemma/morphology is a separate CC BY-SA layer); NLI Bavli records marked Public Domain unrestricted; Leiden Yerushalmi manuscript Or.4720 scan marked PDM 1.0; Bomberg 1523; Warsaw–Vilna Rambam scans; and Maginei Eretz scans. None has been promoted to the corpus. Mechon Mamre remains blocked by its own restrictive terms; Torat Emet 363 remains blocked by conflicting Hebrew-version/API license metadata.
- Rights decision CI [52624516651](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52624516651) passed: 15 decisions covered, 15 pending, 0 invalid, 0 training-authorized.
- No dataset rebuild, source-text import, Train/Validation/Test change, Blind read, email send, SFT/LoRA run, or weight update occurred. Canonical Tanach.us Artifact `18328721142` remains unchanged.
- The independent blind quality gate remains false; `execution_eligible_now=false`. Previous result remains 6 Memory wins, 2 Baseline wins, 12 ties; paired mean +0.20, 95% CI [−0.05, +0.45]. No execution is permitted.


## Additional Bavli PD candidate — NLI Rieti manuscript, 31 Dec 2026

- New review: [BAVA_METZIA_NLI_RIETI_MANUSCRIPT_REVIEW_2026-12-31.md](BAVA_METZIA_NLI_RIETI_MANUSCRIPT_REVIEW_2026-12-31.md).
- NLI record `NNL_ALEPH990001072730205171` is a manuscript of Bava Metzia 72a–74a from the State Archives of Rieti. NLI states Public Domain Free Use, including commercial use, and supplies exact required credit: `State Archives of Rieti, The National Library of Israel. "Ktiv" Project, The National Library of Israel.`
- The NLI page exposes a full-document download control and a Rosetta image preview (`FL138572573`); the preview was visually inspected. The full scan could not be retrieved in this pass, so no page count, file hash, or folio-to-image map is claimed.
- Status: `metadata_verified_pending_full_scan_download_and_folio_text_mapping`; `training_authorized=false`; `dataset_imported=false`. This is a manuscript witness for 72a–74a, not a printed Vilna/Koren edition and not a replacement for active Bava Metzia 27a:1.
- No text transcription, dataset change, email outreach, Blind access, SFT/LoRA, or weight update occurred.

## Latest main-text spatial masks — 31 December 2026

- **Beit Habechirah 4:1:** volume III, IA leaf 219 / printed p.9; hOCR bbox `[900,1370,2120,3360]`, min word height 35, **237 word boxes / 33 lines**. Visual mask follows the central body column; a small inset Hasagot note falls below the size filter. Right boundary was narrowed to avoid adjacent commentary.
- **Avadim 1:1:** volume IV, IA leaf 341 / printed p.61; hOCR bbox `[860,1150,2045,2190]`, min word height 35, **135 word boxes / 15 lines**. Visual mask covers the central opening halakhah and ends before the next halakhah marker.
- Both scans are 2:1 between hOCR coordinates and reviewed JPEG pixels. Full hOCR SHA, fragment SHA, page-index SHA, bbox unions and artifact IDs are documented in section 18 of [RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md).
- Masks are candidate geometry only. The hOCR word layer did not recognize the exact Hebrew opening terms in either normal or reversed word order. No OCR/source text has been exported or ingested; character-level transcription, any interleaved-note cleanup, edition identification and rights remain pending.
- Latest combined region run `53023755324`: volume III completed successfully and uploaded artifact `18354187306` (237 word boxes / 33 lines); volume IV has a prior successful geometry artifact from run `53023368519`, `18354336258` (135 word boxes / 15 lines).
- No training, LoRA, weight update, blind-set access, dataset split change, main/production change or merge occurred.


## NLI IIIF access follow-up — 31 December 2026

- Rieti manuscript record `NNL_ALEPH990001072730205171`: Presentation manifest returns 403, but single-image IIIF endpoint `FL138572573` succeeds. A 2400×3365 JPEG preview was downloaded and visually inspected; SHA-256 `ad3ab5d8e452ffee40a02ecb575756c518d9fb221f343b464d4487d6b37dddcb`. It shows a two-page manuscript spread with locator-like notes, but no full leaf map or exact transcription.
- Three other candidate image IDs (`FL222593037`, `FL225568324`, `FL228883508`) returned HTTP 500 from `info.json`; treat as endpoint/identifier failures, not proof no scan exists.
- Runs: [53023924991](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53023924991), [53024045938](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53024045938), [53024181313](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53024181313), [53024362991](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53024362991). Artifacts include manifest status and image API JSON/JPEG outputs.
- This improves the Rieti route from catalog-only/thumbnail to one visually inspected 2400px page image; it does not establish full-scan retrieval, source-text hash, folio alignment, exact transcription, or training rights for model use. Keep `training_authorized=false`; no dataset/split/Blind/weights changed.


## רייטי — בדיקת רזולוציה מרבית ונתיבי NLI — עדכון 31.12.2026

### ממצאים חדשים

- `FL138572573` הושג ב-Image API ברוחב המרבי המדווח: **5247×7356**, JPEG בגודל **5,509,316 bytes**, SHA-256 `5f62bd1b10fd27598323c7e576c48b57b828fd3f590644f1bcd2c141451266ba`.
- התמונה נבדקה חזותית. יש בה שני אזורי טקסט עיקריים וסימונים לטיניים עליונים הנראים בקירוב `PAG. 72B–73A` ו-`PAG 72A–72B`. הסימונים הם רמזים בלבד: אין מיפוי מאומת לכל עלה, כיוון קריאה או התאמת אזור לטווח הקטלוגי; חלקים מן הכתב פגועים/מרוחים.
- זהו JPEG של Image API ברוחב המרבי, **לא** קובץ PDF מלא או רצף כתב־היד. אין SHA-256 של המקור המלא ואין ספירת עמודים.
- ניסיון הורדת Rosetta stream עבור אותו PID החזיר HTTP 403 עם דף `Security Check`. לא הוחזרו bytes של סריקה. [Run 53024965247](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53024965247), artifact `18354222582`.
- לפי תיעוד NLI יש נתיב Presentation API ראשי לפי RecordId ונתיב משני לפי DOCID. נבדקו ארבע וריאציות HTTP/HTTPS: נתיב RecordId עם מזהה NNL הקטלוגי הנוכחי החזיר 404; נתיב DOCID החזיר 403. חשוב: מזהה RecordId נפרד ומאומת עדיין לא התקבל, ולכן ה-404 אינו שולל שהנתיב הראשי יעבוד עם RecordId נכון. [Run 53025320221](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53025320221), artifact `18353678025`.
- ארבע שאילתות Search API עם מפתח guest ציבורי המופיע בתיעוד NLI החזירו 429, כך שלא התקבלו מזהי RecordId/PNX. אין לבצע ניסיונות חוזרים צפופים. [Run 53025487542](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53025487542), artifact `18354767916`.
- הורדת תמונת IIIF המקסימלית עצמה עברה בהצלחה ברמת workflow: [Run 53025050287](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53025050287), artifact `18353872674`.

### החלטה וגבולות

- כתב־יד רייטי נשאר מועמד חיובי מבחינת מטא־נתוני זכויות והייחוס של NLI, אבל **pending** מבחינת גישה לרצף המלא, מיפוי עלים, תמלול/קולציה והחלטת מקור פרטנית.
- אין תמלול או OCR, אין ייבוא ל-Train/Validation/Test, אין שינוי ב-15 החלטות הזכויות, אין גישה ל-Blind, ואין SFT/LoRA או שינוי משקולות.
- שער האיכות העיוור הכללי נשאר סגור: 6 Memory wins, 2 Baseline wins, 12 ties; paired mean +0.20; 95% CI [−0.05, +0.45]. אין להריץ משקולות.

### הצעד הבא היחיד למסלול רייטי

להשיג את מזהה `RecordId` הדיגיטלי הנכון או את רצף הדפים דרך מציג Ktiv/הורדת הפריט הרשמית של NLI. אין להניח ש-`NNL_ALEPH990001072730205171` הוא RecordId; הוא DOCID/מזהה הקטלוג שבו השתמשנו עד כה. אם הנתיב הרשמי אינו זמין, יש לעבור למועמד בבלי אחר שמאפשר סריקה מלאה ומיפוי ישיר, ולא לבזבז עוד בקשות על אותם נתיבי NLI החסומים.


## Rambam Hebrew OCR pilot — 31 December 2026

- Tesseract 5.5.0 with Hebrew support (heb) was tested on enlarged crops of the two visually confirmed scans.
- Beit Habechirah 4:1 (Vol III, p.9): 43/46 opening tokens aligned with the Wikisource **print** text; the first 29 tokens were an exact prefix. The reference page is marked unreviewed; this is corroboration, not full transcription approval.
- Avadim 1:1 (Vol IV, p.61): 49/50 opening tokens aligned with Wikisource **print** text; the single OCR confusion is visually resolved from the scan. The opening also agrees with Daat's transcription.
- These are opening-sample agreement figures only, not full-page CER/WER and not proof of complete commentary separation. OCR output was not saved to the repository or added to the dataset.
- Exact full-text verification, deterministic exclusion of every note/commentary word, edition/colophon identification, and rights clearance remain pending. Keep both records training_authorized=false; no data import, training, LoRA, or weight update.
- Details and limitations: [Rambam alternate-source audit, section 19](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md#19-read-only-hebrew-ocr-spot-check--31-december-2026).


## Rambam masks — revision 2 supersedes earlier candidate counts

- **Beit Habechirah 4:1, Vol III / p.9:** the old 237-box / 33-line mask included visible Raavad-note fragments and the next halakhah. Revision 2 excludes lines 95, 99, 101 and 108-112, 114-121; retains lines 75-85 and 102-107. New filtered result: **112 boxes / 17 lines**, union [819,1378,2197,2463]. Coverage remains incomplete relative to the 118-token print-text comparison.
- **Avadim 1:1, Vol IV / p.61:** revision 2 excludes hOCR line 52, the beginning of halakhah ב. New filtered result: **126 boxes / 14 lines**, union [866,1155,2039,2109]; retained lines 38-51.
- The region-map validator now enforces the revision-2 counts, unions and line-index lists. Previous 237/33 and 135/15 values are historical only.
- This correction improves spatial exclusion but does not prove exact transcription, full commentary separation, edition/colophon, or rights. No source text was exported, no data imported, and no training/LoRA/weight change occurred.
- Full audit: [section 20](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md#20-revision-2-word-box-filtering--commentary-and-next-halakhah-exclusions).


## Revision-2 Rambam validator — CI passed

- GitHub Actions run [53026549396](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026549396) completed successfully. Job `validate-region-map`, Python compilation, and the metadata/safety-gate validation all passed.
- The cancelled earlier run [53026544157](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026544157) was superseded by the successful run.
- This confirms the revision-2 region-map metadata and the preserved false training/data/production controls only. It does not verify full source text, all commentary exclusions, edition/colophon, or rights.
- No dataset import, SFT/LoRA, weight update, blind-data access, main/production change or merge.
- Detail: [Rambam alternate-source audit, section 21](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md#21-revision-2-validation-ci--31-december-2026).


## Rambam mask geometry summaries and CI — latest

- The region map now stores each retained line's index, word-box count and aggregate bbox (geometry only, no OCR text).
- Beit Habechirah 4:1: 17 line summaries sum to **112** word boxes and recompute union [819,1378,2197,2463].
- Avadim 1:1: 14 line summaries sum to **126** word boxes and recompute union [866,1155,2039,2109].
- Validator now checks line-index order, bbox validity/center, total word-box counts and the recomputed overall union.
- Expanded validation CI [run 53027090100](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53027090100) passed, including compile and map/safety-gate validation.
- This still does not prove exact transcription, full commentary isolation, edition/colophon or rights. No data import, SFT/LoRA/weight update, blind access, main/production change or merge.
- Details: [audit section 22](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md#22-per-line-geometry-checks--31-december-2026).


## Bava Metzia 27a scan location — Duke / Vilna–Romm 1882 — 31.12.2026

### Verified progress

- Exact Internet Archive item `talmudbavliimkol161unse` identified as Vilna–Romm 1882, volume 16, Bava Metzia; 636 BookReader leaves.
- BookReader manifest and per-page access work. The page-number JSON itself is blank, so the mapping was resolved visually, not from OCR.
- Header sequence in original BookReader image previews:
  - leaf 59: כו
  - leaf 61: כז
  - leaf 63: כח
  - intervening leaf 62 bears running printed page number 54.
- **Target folio 27a is located at BookReader leaf 61**, zero-based page index 60, filename `talmudbavliimkol161unse_jp2/talmudbavliimkol161unse_0061.jp2`; leaf 62 is the following side.
- The preview images were opened and inspected. Leaf 61 preview SHA-256 `12c7e054ac1ca63f06a71f3c8dea713a40456649041f06f6221803e23c6caa12`; leaf 62 `39c6b54bf02286dd8c63521a98858c5364238a0c04e7bb0a4371a76601196a5d`. Both previews are 1634×2584 BookReader JPEG derivatives at scale=2, not the original JP2 master.
- Detailed record: [BAVA_METZIA_VILNA_ROMM_DUKE_1882_REVIEW_2026-12-31.md](BAVA_METZIA_VILNA_ROMM_DUKE_1882_REVIEW_2026-12-31.md).
- The candidate is also recorded in `training_rights_decisions.jsonl` under the existing Bava Metzia 27a:1 Wikisource decision; no rights decision was promoted.

### Still pending / not proven

- The visual check establishes the daf location, **not** exact 27a:1 text identity. No passage was transcribed; no character-level collation, source-text hash, or commentary segmentation was produced.
- The individual IA item provides no affirmative rights/license field. Duke appears as contributor/scanning context, which is not by itself a license or permission for commercial AI training. NLI's separate Romm record and the parent IA collection's Public Domain Mark were not proven to correspond one-to-one to this volume.
- No import/replacement, no split changes, and no change to the existing Wikisource CC BY-SA/Koren-layer pending status.

### Workflow outcomes

- BookReader manifest: [53026644954](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026644954)
- Per-page OCR locator (navigation only): [53026912723](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026912723)
- Initial visual strip (leaves 64–74; corrected the mistaken initial range): [53027425456](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53027425456)
- Corrected visual strip (leaves 59–63; located daf 27): [53027849068](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53027849068)

### Controls remain unchanged

`training_authorized=false`; `dataset_imported=false`; `model_weights_changed=false`. Blind quality gate remains closed (6 Memory wins, 2 Baseline wins, 12 ties; mean +0.20; 95% CI [−0.05, +0.45]). No training/LoRA/weights, Blind/Test access, main/production changes, or merge.

### Single next source blocker

Complete a tightly scoped visual/text collation of the 27a:1 excerpt against leaf 61 and independently close the digital-scan rights/attribution decision. Until both pass, the item remains pending and excluded from SFT.

 
## Rambam OCR diagnostic update — section 23 of audit

- Re-ran local Tesseract 5.5.0 / `heb` on each revision-2 selected line (3× crop, LSTM PSM 13). Geometry was used to create crops; OCR text remained local temporary diagnostics.
- Hebrew-letter-only edit ratios against Daat's print transcriptions: Beit Habechirah 4:1 **56/483 = 11.6%**; Avadim 1:1 **59/480 = 12.3%**. These are diagnostic edit ratios, not certified CER/WER or exact transcription approval; marginal/line artefacts remain in the output.
- Reviewed alternatives: HeOCR oldprint v1.2 (Apache-2.0, no current held-out score published); HeOCR R8b (Apache-2.0, square print, no whole-page accuracy measure and known small/dark scan weakness); HeOCR literature ONNX (Apache-2.0, no held-out score). Soncino_Mini was not used (OpenRAIL-M restrictions; Space sleeping, no MCP endpoint).
- The oldprint v1.2 weight download failed because local runtime DNS could not resolve huggingface.co. No paid sandbox/GPU or remote inference was started.
- Exact transcription, full commentary separation, edition/colophon and rights remain pending; no source text/hash or data import, no SFT/LoRA/weight change, no blind access or main/production/merge.
- Full findings: [Rambam alternate-source audit, section 23](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md#23-full-revision-2-line-crop-ocr-diagnostics-and-alternative-model-availability--31-december-2026).


## Rambam edition identity — catalogue-level match improved

- Direct MARC records tied to both IA items `sefermishnehtora038800` and `sefermishnehtora048800` match the same bibliographic edition: Vilna, 1900; printed/published by Rozenkrants and Shriftzetser; 4 volumes, 35 cm; source-edition OCLC **77310533**.
- The MARC record's 245/260 fields identify the title as *Sefer Mishneh Torah: hu ha-yad ha-hazakah*, with commentary and earlier Vienna/Dihrenfurt printing details. Links: [Vol III MARC](https://openlibrary.org/show-records/ia:sefermishnehtora038800), [Vol IV MARC](https://openlibrary.org/show-records/ia:sefermishnehtora048800).
- IA's `1084817754` is a separate `external-identifier` value; do not treat it as the source-edition OCLC number. Use 77310533 for the MARC source-edition reference.
- Edition status is now `catalogue_identified_title_page_unverified`: stronger than unknown, but no visual title-page/colophon match yet. Commons page1 preview is only the bound cover; IA reports no copyright page or TOC, not that the title page is absent.
- Scan remains marked Public Domain / PDM 1.0 by Commons only at the scan layer; OCR/editorial layers and full commentary separation remain pending. No dataset import or training authorization.
- Details: [Rambam alternate-source audit, section 24](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md#24-edition-level-marc-corroboration-for-volumes-iii-and-iv--31-december-2026).


## Bava Metzia 27a:1 — passage-to-scan text match complete; rights pending — 31.12.2026

### Newly verified

- Exact item: Internet Archive `talmudbavliimkol161unse`, Vilna–Romm 1882, v.16 Bava Metzia.
- Daf 27a and its exact first segment are visible on BookReader leaf 61 (zero-based page index 60), in the central main Gemara column.
- Sefaria's exact version record identifies **Wikisource Talmud Bavli**, source `he.wikisource.org`, license **CC-BY-SA**. The 125-character 27a:1 segment from that version recomputes to stored SHA-256 `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`.
- Visual comparison against the opened BookReader leaf-61 preview confirms the complete segment in print. The next text after the segment begins `א"ל רב נחמן`, matching the next segment boundary.
- This closes the folio locator and exact passage-anchor comparison. No scan transcription or OCR text was made into a dataset.

### Rights blocker remains

- The individual IA item has no affirmative `licenseurl` or rights statement in the inspected metadata.
- IA's own rights guidance says it cannot guarantee item rights metadata and that users must ensure lawful use. Duke's general web permission policy is not a per-item license; the separate Rubenstein guidance distinguishes PD material from Duke-owned copyrighted material.
- No item-level PD mark, written permission, commercial AI-training permission, or verified attribution terms for this exact IA scan have been received.
- Do not infer item rights from the 1882 publication date, parent collection PDM, or a separate NLI Romm catalog record. No outreach has been sent.

### Decision

- Original Wikisource source: `pending`; CC-BY-SA/Koren-derived segmentation layer questions remain unresolved.
- Duke/Romm scan: exact segment visually matched, rights still `pending`; `training_authorized=false`.
- No dataset import, source replacement, split change, SFT/LoRA, model-weight update, Blind/Test access, main/production change, or merge.
- Current branch: `torah-ws1-sft-format-20261231`.

### References

- [Detailed Duke/Romm scan review, section 7](BAVA_METZIA_VILNA_ROMM_DUKE_1882_REVIEW_2026-12-31.md#7-exact-27a1-text-anchor--visually-matched--31-december-2026).
- [Sefaria exact 27a:1 version page](https://www.sefaria.org/Bava_Metzia.27a.1?lang=bi&vhe=hebrew%7CWikisource_Talmud_Bavli).
- [Internet Archive rights guidance](https://archivesupport.zendesk.com/hc/en-us/articles/360014759692-Rights).


## Rambam edition identification — title pages confirmed for both volumes

- Inspected the scanned Commons PDF images directly. Both **volume III and volume IV** show the printed title page on **PDF page 7**.
- Volume III title page: `משנה תורה — היד החזקה`, author attribution to רבינו משה בר מימון ז״ל, **חלק ג׳**, Vilna / Rozenkrantz–Shriftzetser imprint, 1900. [Page image](https://thumb.wikimedia.org/wikipedia/commons/thumb/5/59/משנה_תורה_דפוס_ווארשא-ווילנא_כרך_שלישי.pdf/page7-960px-משנה_תורה_דפוס_ווארשא-ווילנא_כרך_שלישי.pdf.jpg).
- Volume IV title page: same title/author, **חלק ד׳**, same imprint and 1900. [Page image](https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b7/משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf/page7-960px-משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf.jpg).
- This directly corroborates the MARC fields and upgrades edition status to `edition_and_title_page_visually_confirmed` for both volumes. Source-edition OCLC 77310533.
- The earlier leaves of vol IV include cover, UIUC bookplate, blank leaf, IA digitization slip, library date slip, blank leaf; printed title appears p.7.
- **Not yet closed:** exact passage transcription, full deterministic commentary exclusion, the specific text-layer/source rights decision. Commons PDM 1.0 is scan-level evidence only. Both Rambam passages remain `training_authorized=false`; no data import, SFT/LoRA, weights, blind access, main/production change or merge.
- Full review: [Rambam alternate-source audit, section 25](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md#25-visual-title-page-confirmation-in-both-scanned-volumes--31-december-2026).


## Rambam title-page metadata — structured and validated

- The region map now records visual title-page evidence per passage: **PDF p.7**, `חלק ג׳` / `חלק ד׳`, title, Vilna, Rozenkrantz & Shriftzetser, **1900**, source-edition OCLC **77310533**, Commons file page and direct title-page image.
- Rights state is explicitly separate: `scan_level_pdm_only_pending_text_layer_review`. The scan's Commons PDM marker is not treated as training authorization.
- Validator requires all of those edition fields, both evidence URLs, visual-review=true, and the pending rights state. GitHub Actions [run 53029990754](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53029990754) passed compilation and the complete map/gate validation.
- Exact text, complete commentary separation and source-layer rights remain unresolved. No dataset import, SFT/LoRA, weight change, blind access, main/production change or merge.
- Full details: [Rambam alternate-source audit, section 26](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md#26-structured-title-page-evidence-and-ci-guard--31-december-2026).


## Rambam mask boundary review — important correction to stale local experiment

- Rechecked the line selection against the chapter text and the scanned layout. For Beit Habechirah 4:1, lines **102-107** are the end of halakhah א; line **108** begins halakhah ב. Revision 2 correctly retains 75-85 and 102-107 and excludes 108 onward. Current mask: **112 boxes / 17 lines**.
- A stale local-only experiment (`refine_masks.py`, output `III-refined-selected.png`) instead excluded 102-108 and retained 109-121, thereby including the next halakhah. It is superseded and must not be used.
- For Avadim 1:1, line **52** begins halakhah ב; lines 38-51 remain the correct candidate for halakhah א (**126 boxes / 14 lines**).
- Region map and validator now include structured boundary evidence and require exact boundary line indexes. CI run is being checked for this update.
- Boundary cross-check reference: [Rambam, Beit Habechirah 4](https://rambam.alhatorah.org/Full/Beit_HaBechirah/4.1). This is not a training source.
- Exact character transcription, full commentary separation and rights remain pending; both sources remain `training_authorized=false`.
- Detail: [Rambam alternate-source audit, section 27](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md#27-independent-halakhah-boundary-cross-check--31-december-2026).


## Rambam boundary-aware CI — passed

- GitHub Actions [run 53030764844](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53030764844) passed: compile, title-page metadata, halakhah-boundary indexes, per-line geometry, and all preserved safety flags.
- This is a metadata/validator pass only; exact transcription and rights are still pending, and both records remain `training_authorized=false`.
- Full details: [audit section 28](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md#28-boundary-aware-region-map-ci--passed).


## OCR settings micro-test — no improvement found

- A reduced four-line test (Vol III lines 76/83; Vol IV lines 39/45) compared Tesseract 5.5.0 PSM 6/11/13 on grayscale and Otsu-thresholded crops.
- Vol III: PSM 13 was visibly cleaner; PSM 6/11 introduced adjacent fragments or split lines. Vol IV: all three modes were nearly identical. Otsu had no consistent gain.
- The full 186-job matrix exceeded the local timeout; the reduced test completed in about 9.4 seconds. No metric/accuracy claim is made.
- **Decision:** keep current line-level PSM 13; do not change OCR settings or claim a quality gain. Need a locally available historical Hebrew print model or exact human-reviewed line references for the next meaningful test.
- Temporary OCR outputs stayed local; no text export/hash/import, training/LoRA/weight change, blind access, main/production change or merge.
- Full detail: [Rambam alternate-source audit, section 29](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md#29-focused-local-tesseract-preprocessingpsm-micro-test--31-december-2026).


## Bava Metzia 27a:1 — alternate scan audit and exact rights request prepared — 31.12.2026

### What is now closed

- The exact 27a:1 text segment was visually matched against Duke/IA Vilna–Romm 1882, v.16, BookReader leaf 61; the source hash matches the existing 125-character reference segment.
- Alternate scan paths were checked:
  - NLI Salonika ca. 1780 Bava Metzia record: rights label Public Domain Free Use, but the 22 available page images are a late excerpt showing Chapter VI, not daf 27a.
  - NLI Frankfurt/Kellner 1720–1722 multi-volume item: Public Domain Free Use, but high-resolution page 4 shows Berakhot Chapter I.
  - IA talmudbavliimkol131unse: v.13 c.1 is Gittin, not Bava Metzia; Bava Metzia is v.16.
  - HebrewBooks has a direct exact-daf “צורת הדף” link, but its terms found in this audit restrict use to personal/non-commercial purposes. No PDF was fetched.
- The alternative-source outcomes are documented in [BAVA_METZIA_27A1_ALTERNATIVE_PD_SCAN_AUDIT_2026-12-31.md](BAVA_METZIA_27A1_ALTERNATIVE_PD_SCAN_AUDIT_2026-12-31.md).

### The only remaining blocker for the Duke scan path

- The exact Duke/IA item remains the only scanned witness located for the target page and segment. It is identified by IA talmudbavliimkol161unse, ARK ark:/13960/s29j3xn1fnx, barcode D04479905, call number BM499 1882.
- The individual IA item does not expose an affirmative rights/license field. General Duke permission pages and parent-collection/NLI rights records are not treated as an item-specific license.
- A precise rights inquiry prep document is ready: [DUKE_BAVA_METZIA_1882_ITEM_RIGHTS_INQUIRY_PREP_2026-12-31.md](DUKE_BAVA_METZIA_1882_ITEM_RIGHTS_INQUIRY_PREP_2026-12-31.md). **It has not been sent**; no email/outreach was made.

### Decision and controls

- Existing Wikisource source remains pending; CC-BY-SA/Koren segmentation questions persist.
- Duke scan remains pending rights; no alternative PD scan has been shown to contain 27a.
- training_authorized=false; dataset_imported=false; model_weights_changed=false.
- No training/LoRA/weights, Blind/Test access, source replacement, split change, production/main update or merge.
- The single next blocker is an item-specific rights statement or written permission for commercial AI training, model-weight updates/distribution, and required attribution for the exact Duke scan.


## Search for reusable Rambam line pairs — exact volume match not found

- Reviewed [HeOCR Hebrew print line pairs](https://huggingface.co/datasets/HeOCR/hebrew-print-line-pairs), config `lines100_ia_commons` (33,007 rows; row-level source/edition/credit/licence/rights-evidence fields; CC BY-SA 4.0 labels).
- Exact filter results: Warsaw–Vilna Mishneh Torah volume I part 1 = **2,224 rows**; volume III = **0**; volume IV = **0**; volume I part 2 = **0**.
- The separate `lines100_vilna` configuration is Vilna Romm Talmud 1880-1886, not Rambam; it cannot be substituted for these source pages.
- Decision: no rows imported; do not substitute another volume or work. CC BY-SA 4.0 and source-specific image/text rights still require compatibility review before any separate use.
- No blind split access, source/text export/hash, dataset import, SFT/LoRA/weight change, or main/production/merge action.
- Full detail: [Rambam alternate-source audit, section 30](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md#30-search-for-matching-rambam-pages-in-the-public-heocr-line-pair-dataset--31-december-2026).

## עדכון אחרון — Duke: מדיניות רשמית ונתיב בירור זכויות — 31.12.2026

- נבדקה מדיניות Permission & Attribution הרשמית של Duke. תחולתה המוצהרת היא על חומרים באתרי Duke University Libraries; היא מאפשרת שימוש לא-מסחרי בחומרים שבתחולתה ומחייבת פנייה מראש לשימוש מסחרי. Duke מגבילה כל רשות לזכויותיה בלבד ומציינת שייתכנו זכויות של צדדים שלישיים.
- הסריקה הנבדקת מתארחת ב-Internet Archive. לא הוכח שהמדיניות הכללית של אתר Duke חלה עליה ישירות, ולכן אין לראות במדיניות רישיון או איסור פרטני ל-IA item. היא מחזקת שאין בסיס להסתמך על הרשאה כללית.
- נתיב הפנייה הרשמי המתאים שאומת במדריך Digital Humanities: `askdigital@duke.edu` ו-`cip@duke.edu`. כתובת כללית חלופית: `asklib@duke.edu`.
- מסמך הבירור עודכן עם הכתובות והבקשות המדויקות; **לא נשלח מייל ולא נעשתה פנייה**.
- Duke/IA item `talmudbavliimkol161unse` — ARK `ark:/13960/s29j3xn1fnx`, barcode `D04479905`, call no. `BM499 1882` — נשאר `pending`; `training_authorized=false`.
- אין ייבוא, שינוי split, SFT/LoRA, עדכון משקולות, גישה ל-Blind/Test, שינוי production/main או merge.
- המקור החיצוני עדיין נדרש: תשובה כתובה פרטנית שמפרטת את זכויות Duke/צד שלישי ואת הרשאת השימוש המדויקת לאימון מסחרי ולעדכון/הפצת משקולות.


## Deterministic Rambam review-crop tool added

- New script: `lab/training_data/generate_rambam_review_crops.py`.
- Input: canonical region map + reports from `map_rambam_maintext_regions.py` + exact source scan images.
- It verifies image and hOCR hashes, dimensions, source/page identity, false rights/training/global gates, included-line order, all per-line counts/unions and overall mask geometry before cropping.
- Local smoke test using actual scan images and hOCR reports plus a minimal fixture of canonical map metadata succeeded: Beit Habechirah **112 boxes / 17 crops**, Avadim **126 boxes / 14 crops**. No OCR/source text output; manifest gates stayed false.
- Note: the canonical map was not mounted as a local file for this smoke test; the fixture reproduced the relevant map fields/line summaries. The script is intended to consume the canonical GitHub map itself.
- CI [run 53033517739](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53033517739) passed; the workflow compiles the new generator and validates the canonical map.
- Runtime dependency: Pillow. Usage documented in audit [section 31](RAMBAM_ALTERNATE_SOURCE_AUDIT_2026-12-31.md#31-deterministic-geometry-only-review-crop-generator--31-december-2026).
- No source text, dataset import, SFT/LoRA, weight update, blind data access, main/production edit or merge. The passages remain unauthorized for training.


## Rights mailbox recheck — 31 Dec 2026

- Checked the connected mailbox and current 15-row additional-source register. No new training grant was received for pending sources; **15 pending / 0 authorized** remains unchanged.
- Tanach.us publisher's 28 Dec written reply already confirms SFT/LoRA, weight updates, commercial model use and model/weight distribution with the same required attribution. This is already encoded in `tanach_us_uxlc_authorization_2026-12-28.json` and applies only to the exact direct UXLC 2.6 build 27.7 archive; it does not authorize the MAM source rows or historical Sefaria versions.
- Wikimedia volunteer's Bavli answer says the ancient Talmud text is public domain but expressly disclaims being an official Wikimedia Foundation statement; Koren segmentation rights remain open.
- Sefaria's Guggenheimer response says each text/edition has its own rights and directs users to the rightsholder. The Dec 30 text corrections got only an automated acknowledgment. De Gruyter's only reply remains its holiday auto-response through Jan 2, 2027.
- Koren's Dec 30 reply is auto-acknowledgment only. Sefaria's Wikisource Bavli metadata and Maginei Eretz scan requests also received only automated receipts.
- No new emails were sent and no mailbox labels/messages were changed. No pending source promoted, no data import, training, LoRA, weight change, blind access, main/production edit or merge.
- Detailed record: [SFT source-rights audit](SFT_SOURCE_RIGHTS_AUDIT_2026-12-31.md#mailbox-recheck--31-december-2026) and [outreach email status](RIGHTS_OUTREACH_EMAIL_STATUS_2026-12-27.md#בדיקת-דואר-מעודכנת--31-בדצמבר-2026).

## עדכון אחרון — בקשת זכויות נשלחה ל-Duke — 31.12.2026

- בהתאם לאישור המשתמש, נשלחה הודעת בירור זכויות לשתי הכתובות הרשמיות: `askdigital@duke.edu` ו-`cip@duke.edu`.
- Gmail message/thread ID: `1a2cddc15e5d2695`; תאריך: 2026-12-31.
- הנושא: סריקת תלמוד בבלי, בבא מציעא, וילנא–ראם 1882, פריט IA `talmudbavliimkol161unse`, מזהי ARK/barcode/call number.
- נדרשה תשובה כתובה על זכויות Duke או צד שלישי, מצב PD, הסכמי סריקה/תורם, commercial SFT/LoRA, עדכון/הפצת משקולות, וייחוס מדויק.
- הודגש שלא נעשה שימוש בסריקה לאימון ולא הוכנס טקסט למאגר.
- **ממתינים לתשובה; אין הרשאה משתמעת מעצם שליחת הפנייה.** המקור נשאר `pending`, `training_authorized=false`; אין ייבוא או אימון.


## Maginei Eretz — Heidelberg exact-edition candidate discovered

- SLUB Dresden catalog lists an online Heidelberg University Library digitization (2024) of **Sefer Magine erets, Orach Chaim, part I**, printed in **Lemberg by P. Balaban, 1893**. The record says DOI access, full text and free access.
- The catalog separately lists part II as **Lemberg, David Balaban, 1904**. Do not merge the two editions/parts.
- This is a stronger edition match than the Jerusalem reprint PDFs on Commons, but the exact DOI/object ID and direct viewer were not exposed in the opened catalog result. No page labels, METS/ALTO, or file hash yet.
- No mapping yet from this exact digital source to Orach Chaim 117:4. No explicit reuse / commercial / AI-training licence was found: free access is not reuse permission.
- Keep the candidate `catalogue_verified_direct_digitization_pending_doi_page_mapping_and_reuse_rights`; `training_authorized=false`, `dataset_imported=false`. The 25-commentary layer still needs separation.
- Next action: obtain Heidelberg DOI/object ID, then inspect the page viewer, page labels and rights statement before trying siman mapping.
- Details: [Shulchan Aruch exact-edition audit](SHULCHAN_ARUCH_PD_EXACT_EDITION_AUDIT_2026-12-27.md) and [source-rights audit](SFT_SOURCE_RIGHTS_AUDIT_2026-12-31.md#heidelberg-direct-digitization-lead-for-maginei-eretz--31122026).

## עדכון אחרון — תיקון כתובת CIP והעברת בירור זכויות — 31.12.2026

- בפנייה הראשונה ל-`askdigital@duke.edu` ול-`cip@duke.edu`, Gmail קיבל הודעת כשל מסירה מ-Duke עבור `cip@duke.edu`: SMTP `550 5.1.1`, נמען לא קיים.
- הדף הרשמי העדכני של Duke Libraries Copyright and Information Policy מציג `copyright-questions@duke.edu` ו-`library-cip@duke.edu` ככתובות הצוות.
- נשלחה הודעת תיקון אל `copyright-questions@duke.edu` ובהעתק אל `library-cip@duke.edu`; Gmail message ID `1a2cde72443d8829`; ההודעה אומתה ב-Sent.
- `askdigital@duke.edu` נותר נמען בפנייה הראשונה ולא נצפה NDR עבורו. טרם התקבלה תשובה מהותית מאף גורם.
- אין שינוי בהחלטת המקור: `pending`, `training_authorized=false`; לא נעשה ייבוא, אימון או שינוי משקולות.

## כיוון מחקר נוסף — Sefaria Manuscripts לעדי בבלי — 31.12.2026

- זוהה מסלול נוסף לבדיקת בבא מציעא כ״ז ע״א: שכבת Manuscripts של Sefaria מציגה עבור הבבלי את כתב־יד מינכן 95 (1342), דפוס בומברג (1523) ודפוס וילנא–ראם (1880–1886), עם מיפוי שנבנה בסיוע metadata של NLI.
- Sefaria מתעדת API ייעודי `GET /api/manuscripts/{tref}` שמחזיר page_id, image_url ו-anchorRef. בדפי בדיקה אחרים בבבא מציעא הופיעו כל שלושת המקורות.
- לעמוד 27a עצמו עדיין לא התקבל page_id או URL לתמונה; אין לנחש מיפוי לפי דפים אחרים. לכן זה נשאר lead בלבד.
- מקור כתב־יד מינכן מקושר ל-Bayerische Staatsbibliothek/MDZ. תנאי BSB קובעים ששימוש מסחרי תלוי ב-rights statement של הפריט; קובץ המסומן Public Domain זמין לשימוש חופשי. לא נבדק עדיין הסימון הספציפי של 27a.
- דפוס בומברג מקושר ל-NLI Rosetta, אך התאמת פריט/זכויות עבור 27a לא נסגרה.
- אין ייבוא, אין תמלול חדש, אין החלפת מקור ואין הרשאת אימון. פרטי הבדיקה ב-`BAVA_METZIA_27A1_ALTERNATIVE_PD_SCAN_AUDIT_2026-12-31.md`.

## עדכון מקור חשוב — כתב־יד מינכן 95 / BSB, 27a:1 — 31.12.2026

- Sefaria API החזיר מיפוי מדויק לכתב־יד מינכן 95: page ID `Cod. hebr. 95 pg. 0598`, וה-API מציין שהעמוד כולל את `Bava Metzia 27a:1`.
- BSB מזהה את אותו עותק כאובייקט `bsb00003409`, Cod.hebr.95, משנת 1342. מניפסט BSB הפרטני מציג `Public Domain Mark 1.0`; ה-`requiredStatement` מזהה את Bayerische Staatsbibliothek כמחזיקה וכמבצעת הדיגיטציה.
- Sefaria page 0598 הותאם ל-BSB canvas 598, תווית 297v (0598). קובץ התמונה הישיר מ-BSB הושווה לקובץ Sefaria: 1,400 RANSAC inliers מתוך 1,433 התאמות SIFT, עם התאמה חזקה של אותה תמונת עמוד.
- זהו מועמד חלופי מועדף לשכבת הסריקה מבחינת זכויות. **לא** בוצע תמלול/קולציה תו־לתו של 27a:1 מתוך כתב־היד, ולכן המקור נשאר pending ואינו מורשה לאימון.
- דפוס בומברג 1523 ודפוס וילנא–ראם 1880–86 ממופים גם הם ב-Sefaria ל-27a:1; עוגני הדפים נבדקו חזותית. זכויות בומברג ברמת התמונה נותרו בלתי סגורות. מניפסט NLI של וילנא–ראם מציג PD Free Use, אך canvases NLI שנבדקו לא הותאמו לתמונת Sefaria Romm; אין להעתיק את רישיון המניפסט לתמונה שאינה ממופה חד-חד-ערכית.
- דוח מלא: `BAVA_METZIA_27A1_SEFARIA_WITNESSES_VISUAL_RIGHTS_AUDIT_2026-12-31.md`.
- ריצה: [53040321416](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53040321416), artifact `18361236596`.
- אין ייבוא, אין שינוי split, אין גישה ל-Blind/Test, אין אימון ואין שינוי משקולות.

## עד נוסף למחקר — Florence F8/F9, תאריך מתוקן

- Florence II.1.8–9 כולל בבא מציעא וממופה באינדקס NLI ל-27a. תיקון תאריך: 1177 שייך ל-F7 / II.1.7 בלבד; F8/F9 מתוארכים למאה ה־13 לפי מחקר קודיקולוגי אקדמי.
- טבלת כתבי היד התלמודיים של NLI משייכת אותו לבבא מציעא כ״ו ע״א–כ״ז ע״א וגם לכ״ז ע״א–כ״ז ע״ב, ולכן 27a מכוסה.
- אך NLI Ktiv מגביל צפייה בבכתב־היד לבניין הספרייה ומורה לפנות לספריית המקור לכל שימוש נוסף. לא התקבלה הרשאה לשימוש מסחרי/אימון משקולות ולא נמצאה סריקה מרחוק ישירה. אין להשתמש בו לאימון.
- ארבעה קישורי Maagarim מרשומת Ktiv שנבדקו מובילים למסכתות קודשים (מעילה/כריתות/תמורה/תמיד), ולא לבבא מציעא.
- רשומה מובנית נוספה ל-`training_rights_decisions.jsonl` עם `training_authorized=false`.
- דוח העדים המעודכן: `BAVA_METZIA_27A1_SEFARIA_WITNESSES_VISUAL_RIGHTS_AUDIT_2026-12-31.md`.
- עד פירנצה הוא כעת מועמד מחקרי/הרשאות בלבד; אין תמלול, ייבוא, שינוי split או אימון.

## מועמד נוסף — Hamburg Cod. hebr. 19 (165) — 31.12.2026

כתב־היד של ספריית המבורג, קטלוג 7106, כולל את בבא קמא, בבא מציעא ובבא בתרא, ב-223 עלי קלף עם חסרים. המקורות המוסדיים של אוניברסיטת המבורג ומחקר מ-2023 מציינים 1184 (אלול 4944, ג׳ירונה, יצחק הסופר בר חנינאי), אך Hachi Garsinan 2019 מציין 1148; נשמרת הסתירה עד בדיקה ישירה של הקולופון. הקטלוג המבורג מציין fol. 146v כסוף בבא מציעא ו-147r כתחילת בבא בתרא, לא כמיקום של 27a. קיימת פקסימיליה פוטו־מכנית Goldschmidt משנת 1913 ומהדורה חוזרת 1969; לא נמצאה סריקה מלאה מקוונת או הרשאת שימוש מסחרי בקובץ דיגיטלי. לכן המועמד נשאר `pending_exact_folio_and_digital_rights`; אין ייבוא או אימון.

## בדיקת קולציה — כתב־יד מינכן 95 — עדיין חסרה — 31.12.2026

- נבדק צילום BSB Canvas 598 (3292×3972) וחיתוכים ברזולוציה מקורית. נראים גוף טקסט צפוף ואזורי שוליים/הערות.
- למרות מיפוי Sefaria ל-27a:1, לא ניתן היה לקרוא בביטחון את כל המקטע מתוך כתב־היד ולתחום במדויק את גוף הטקסט מול השוליים. לא נעשה OCR ולא נוצר תמלול.
- התאמת Sefaria–BSB (1,400 RANSAC inliers) מוכיחה שזה אותו צילום, לא התאמה תו־לתו של 27a:1.
- לכן Munich 95 נשאר מועמד עם זכויות סריקה PDM 1.0, אך ללא אישור טקסטואלי של המקטע; נדרשת קולציה ידנית של מומחה.

## טווח מסכת בעדים נוספים

Hachi Garsinan, “Complete manuscripts, by tractate”, מסווג את כל מסכת בבא מציעא כמצויה ב-Hamburg Cod. hebr.19 (165), Florence II.1.8, ו-Munich Cod.hebr.95. זה מאמת נוכחות מסכת, אך לא מיקום 27a:1 או זכויות צילום. Florence F8 (II.1.8) הוא מהמאה ה-13; F7 בלבד משנת 1177.

## מצב מענה Duke

נכון לבדיקת Gmail האחרונה, לא אותרה תשובה מהותית לכתובות המעודכנות. אין לבצע פנייה נוספת ללא אישור. פריט Duke/IA נשאר pending.

## מגבלת FJMS / Hachi Garsinan — אין שימוש מסחרי בנתוני הפורטל

- תנאי FJMS מגבילים את הנתונים המוצגים ללימוד ולמחקר אישי ואוסרים שימוש מסחרי.
- תמונות כתבי־היד בפורטל שייכות לבעלים, ואין להוריד/להעתיק/להפיץ אותן ללא הסכמה כתובה מבעלי התמונה ומ-FJMS. גם תעתיקים ונתוני קטלוג מוגנים בזכויות המחברים.
- רשימת העדים משמשת לאיתור ביבליוגרפי בלבד; לא הורדו תמונות או תעתיקים מהפורטל ולא יובאו למאגר.
- אין להשתמש בחומר FJMS/Hachi Garsinan לאימון מסחרי אלא לאחר קבלת הרשאה נפרדת בכתב.

## פריצת דרך מקור — כרך בבא מציעא סלאוויטא של NLI, 1808–1813

- זוהה סריקה של כרך בבא מציעא עצמו: NLI `NNL_ALEPH990012632140205171`, IIIF DocID `NNL_ALEPH21184813640005171`.
- בשער Canvas `FL128443471` מופיע `מסכת בבא מציעא — תלמוד בבלי`.
- מניפסט NLI מציג Public Domain Free Use וייחוס `מאוסף הספרייה הלאומית`.
- העמוד `jpg_00026_B` / Canvas `FL128443865` מסומן `כז` ובו נראה המקטע המבוקש בגוף הגמרא המרכזי. SHA-256: `8b0d97d557950ebd124ef0e184cbf1948b72d6f3c73f4b9f2286e836a2f5dc2d`.
- התאמת הטקסט לעוגן 27a:1 חזותית; הסריקה עצמה אינה מסמנת א/ב, ולכן צד הדף נשען על עוגן הנוסח של Sefaria/Wikisource.
- זכויות הסריקה חיוביות; אישור SFT/LoRA מסחרי נותר pending עד החלטת היקף משפטית.
- לא נעשה OCR, לא נוצר תמלול, לא יובא מקור ולא שונו משקולות.
- False lead שנסגר: מניפסט Romm 252 עמודים התברר כעמודי פסחים; אין לייחס את הרישיון ההוא לסריקת בבא מציעא.

## עדכון תפעולי — NLI Slavuta scan candidate והגבלת main — 01.01.2027

### מקור סרוק מועדף
- NLI record `NNL_ALEPH990012632140205171`, DocID `NNL_ALEPH21184813640005171`, סלאוויטא 1808–1813.
- שער הכרך מזהה במפורש בבא מציעא; מניפסט NLI מציג Public Domain Free Use וייחוס `מאוסף הספרייה הלאומית`.
- Canvas `FL128443865` / `jpg_00026_B`, דף עם סימון כ״ז, מכיל חזותית את המקטע בעמודת גוף הגמרא המרכזית. SHA-256 `8b0d97d557950ebd124ef0e184cbf1948b72d6f3c73f4b9f2286e836a2f5dc2d`.
- ה-amud side אינו מסומן א/ב בנפרד בסריקה; ההתאמה ל-27a:1 נשענת על עוגן הטקסט של Sefaria/Wikisource.
- זכויות הסריקה חיוביות; הרשאת האימון המסחרית נשארת false/pending עד החלטה מתועדת על תחולת NLI Public Domain Free Use על SFT/LoRA ומשקולות.
- אין תמלול חדש, אין OCR, אין ייבוא ואין שינוי משקולות.

### תיקון טעות תפעולית בענף
- ב-01.01.2027 קובץ workflow מחקרי אחד `.github/workflows/research-nli-slavuta-daf27-highres.yml` נוצר בטעות ב-`main` עקב השמטת פרמטר branch.
- הקובץ הוסר מיד מ-`main` ב-commit `923a3c9cbe4977592d7e7a2c5764beaf4c69b002`; נבדק שהנתיב מחזיר 404 ב-`main`.
- אותו workflow נוצר מחדש במפורש בענף `torah-ws1-sft-format-20261231` ב-commit `1dd0e432eadb3b16412b14b678f04805e894f373`; בוצע אימות שהקובץ קיים בענף המחקר ואינו קיים ב-main.
- האירוע יצר ב-main היסטוריית הוספה/מחיקה של קובץ workflow יחיד בלבד; לא שונו קוד מוצר, נתונים או משקולות. ריצת `Package and validate GemachStation` ‏`53117341145` הסתיימה בהצלחה כבדיקת אריזה, לא כשינוי ייצור.
- אין לבצע עוד שינוי ב-main ללא הרשאה מפורשת.
