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

## 6. עדכון מסלול 1 — מאגר מעורב ובדיקת זכויות משלימה (1 בינואר 2027)

### 6.1 תיקון הסטטוס של מקור NLI
האמירות בסעיף 5 שלפיהן מקטע NLI טרם יובא למאגר מתארות את המצב בעת כתיבת אותו סעיף, והן אינן הסטטוס העדכני. לאחר מכן נבנה מאגר נפרד ומאומת הכולל את חבילת Tanach.us הקנונית ועוד דוגמת NLI Slavuta אחת בלבד:
- Build run: `53130275781`; artifact ID: `18398241759`; artifact name: `tanach-plus-nli-slavuta-bm27a1-sft-preflight-20270101`.
- Artifact SHA-256: `9cd7123ddb13632066eb1e5bca434a25a16e1e8946da2f4e23060a8351b8ceab`.
- Manifest SHA-256: `4d4ac55ad7ea6659e5f6494cb4d53ff600916f1f10b835555d59a0166aeaf46f`.
- Split inventory: Train 33,145; Validation 6,630; public non-blind Test 5,300.
- דוגמת NLI היחידה היא `nli-slavuta-bava-metzia-27a1-1808-1813`, ממוקמת בסוף Train בלבד, וכוללת בדיוק 125 תווים. רשומת המקור, העמוד, גיבובי התמונה/התמליל/טקסט ההשוואה והייחוס נבדקים בנפרד.
- גיבובי Validation ו-Test נשארו זהים לארטיפקט Tanach.us האב. Test נבדק לפי גיבוב גולמי בלבד; תוכנו לא נותח. המאגר אינו כולל את ה-Blind הפרטי, ולא נפתחה גישת Blind.
- מאגר זה הוא ארטיפקט Preflight נפרד; אין לפרש את בנייתו כאישור להרצת אימון או לשינוי משקולות.

### 6.2 חוזה המאמן — הבחנה בין Preflight לביצוע
נמצאה תמיכה בקוד עבור אימות `tanakh_plus_nli_slavuta_bm27a1_authorized` בתוך `validate_dataset_bundle()`: המאמן בודק את רישום הארטיפקט, גיבובי הקבצים, מוני הפיצולים, חלוקת התחומים, provenance של Tanach.us, ואת היקף NLI המדויק. בדיקת NLI דורשת התאמה יחידה של ה-Prompt/Completion, 125 תווים, Canvas `FL128443865`, מספר פריט `NNL_ALEPH990012632140205171`, גיבובי מקור, ייחוס, שיוך Train בלבד והיעדר דליפה ל-Validation.
עם זאת, מסלול הביצוע `run_lora_training()` עדיין דוחה במפורש כל מצב שאינו `tanakh_only_publisher_authorized`; וגם `validate_project_training_authorization()` עדיין קשור לענף המקור ולארטיפקט Tanach.us הקנוני. לכן המסקנה המדויקת היא:
- **Preflight/אימות נתונים מעורבים:** נתמך בקוד.
- **הרצת SFT/LoRA בפועל על המאגר המעורב:** אינה נתמכת עדיין בחוזה הביצוע.
- **אישור ביצוע:** חסום ללא תלות בתמיכה הטכנית, משום ששער האיכות העיוור ו-`execution_eligible_now` עדיין false.
אין לעקוף את בדיקת Tanach.us-only או לשנות אותה באופן שמאפשר ביצוע לפני חוזה נפרד ומאומת למאגר המעורב.

### 6.3 בדיקת CI בענף מסלול 1
ה-Workflow `.github/workflows/nli-slavuta-mixed-trainer-preflight.yml` עודכן כך שיבדוק את ה-commit הנוכחי של `torah-track1-sft-rights-20270101`, ולא יעשה checkout לענף המקור הישן. פקודת המאמן מופעלת ללא `--execute`, ללא pin של מודל, וללא טעינת GPU/מודל.
- ניסיון ראשון בענף החדש: run `53135364457` — נכשל בשלב הורדת הארטיפקט בגלל מציין מקום שלא הוחלף ב-`download-artifact`. לפני הכשל עברו קומפילציית Python ו-22 בדיקות יחידה, כולל `test_nli_mixed_dataset_is_not_authorized_by_tanach_execution_pin`.
- תוקן ה-Workflow; ניסיון חוזר נפתח כ-run `53135458239` בענף הנוכחי וב-commit `b3bae9b67e11b3a4aa739d4eb4c7417552af8254`. יש לעדכן את מצב הריצה רק לאחר קבלת conclusion סופי.
- ריצת Preflight מוצלחת קודמת, `53130707722`, הייתה בענף המקור הישן; היא אינה תחליף לאימות ב-branch החדש.

### 6.4 אימות ראיות ל-15 המקורות
לא התקבלה ראיה מספקת לשינוי החלטה באף אחת מ-15 הרשומות. כולן נשארות `pending`; אין `approved` או `rejected` במאגר ההחלטות.
- **חמש רשומות Tanakh מ-Wikisource:** נדרשת היסטוריית גרסאות מדויקת, זהות תורמים/מקורות, התאמה לנוסח המודפס, וניתוח חובות CC BY-SA והפצת משקולות. רישיון כללי של אתר אינו מוכיח את שרשרת המקור והתרומות של המקטע המסוים.
- **חמש רשומות Bavli המקוריות:** נדרשים מזהה גרסה מדויק ב-Sefaria, מקור פיזי/מהדורה, רישיון אותה גרסה, ייחוס התורמים והבהרת שכבות עריכה/פיסוק. מסמך Sefaria הרשמי מתעד ש-API הגרסאות מחזיר לכל גרסה שדות כגון `versionTitle`, `versionSource`, `license` ו-`versionNotes`; אך ערכי הגרסה המדויקים של חמש הרשומות לא נקבעו כאן. יש להשלים שאילתה לפי מראה מקום וגרסה, ולשמור את התשובה/הייצוא עם גיבוב.
- **ארבע רשומות Yerushalmi:** אותן דרישות לגרסה מדויקת ולרישיון; בנוסף יש להשלים התאמת עמוד-מול-ייצוא, כתיב ומספור. עבור Terumot, עמוד המו"ל של Guggenheimer (2002) מציג את הספר כ-Open Access ואת רישיון CC BY 4.0, אך לא הוכח שהמקטע העברי המסוים ב-Sefaria נלקח מאותו נוסח/קובץ; הסתירה שתועדה מול הודעת הזכויות בעמודי הפתיחה עדיין פתוחה.
- **רשומת Shulchan Aruch אחת:** זוהה מועמד הקטלוג `NNL_ALEPH002084080` של Maginei Eretz, אך נדרש לקשור את שורת הזכויות של אותו פריט לסריקה מסוימת, לעמוד ולייצוא Sefaria, ולבודד את לשון המחבר/הרמ״א משכבות הפירוש. אין להעביר זכויות מפריט NLI אחר בעל כותר דומה.
- מקורות הבדיקה הכלליים שנרשמו לעדכון זה: Sefaria Versions API — https://developers.sefaria.org/reference/get-versions ; Sefaria Texts v1 metadata — https://developers.sefaria.org/reference/get-v1-texts ; De Gruyter DOI 10.1515/9783110908466 — https://www.degruyterbrill.com/document/doi/10.1515/9783110908466/html ; NLI copyright service — https://www.nli.org.il/en/at-your-service/copyright-service .

### 6.5 מצב סופי למסלול זה
- רשומות מאושרות: Tanach.us UXLC 2.6 build 27.7 בחבילת המקור המאושרת; בנוסף, NLI Slavuta Bava Metzia 27a:1 — רק הפריט, ה-Canvas והמקטע המדויקים שבאישור הנפרד.
- הרשאות NLI אינן מקנות הרשאה לרשומת Wikisource/Sefaria המקבילה או לכל קטע/כרך אחר.
- 15 הרשומות המקוריות: 15 pending; 0 approved; 0 rejected.
- מאגר מעורב: נבנה ונרשם, ונתמך בבדיקת שלמות/Preflight; אין אישור לביצוע SFT/LoRA עליו.
- שער Blind: לא עבר. Test הציבורי אינו תחליף ל-Blind ואינו נפתח; אין שימוש ב-Blind בתהליך.
- `training_started=false`; `model_weights_changed=false`; אין שינוי ב-main/production ואין merge.

## 7. עדכון חוזה המאמן והרשאת Track 1 — 1 בינואר 2027, 12:24 UTC

### 7.1 הרשאה נפרדת ל-Track 1
נוסף הקובץ `lab/training_data/TRACK1_MIXED_SFT_PREPARATION_AUTHORIZATION_2027-01-01.json` (authorization ID: `track1-mixed-sft-preflight-authorization-20270101`).
הוא מאשר **הכנת נתונים ו-Trainer Preflight בלבד** בענף `torah-track1-sft-rights-20270101`, ומקבע:
- Tanach.us UXLC 2.6 build 27.7 לפי גיבוב הארכיון והייחוס הקיימים.
- NLI Slavuta — אך ורק רשומת המקור שאושרה בנפרד: פריט `NNL_ALEPH990012632140205171`, Canvas `FL128443865`, מקטע בן 125 תווים וגיבובי התמונה/תמליל/טקסט ההשוואה.
- מאגר משולב Artifact `18398241759`, SHA-256 `9cd7123ddb13632066eb1e5bca434a25a16e1e8946da2f4e23060a8351b8ceab`, Manifest SHA-256 `4d4ac55ad7ea6659e5f6494cb4d53ff600916f1f10b835555d59a0166aeaf46f`, וכל גיבובי הקבצים/מוני הפיצולים.
- 15 המקורות הקודמים נשארים pending; אין קידום אוטומטי של מקור כלשהו.

**הגבלות מפורשות ברשומת Track 1:** `sft_execution_authorized=false`, `lora_execution_authorized=false`, `model_weight_updates_authorized=false`, `training_execution_authorized=false`, `blind_quality_gate_passed=false`, `execution_eligible_now=false`. כמו כן, main/production/merge נשארים false. הרשומה אינה משנה את אישורי המקור הקיימים ואינה מרחיבה אותם.

### 7.2 חוזה המאמן
המאמן עודכן בשני מסלולים נפרדים:
- **Preflight מעורב:** בודק את רשומת Track 1 החדשה, הענף, שני היקפי המקור, ה-artifact וה-manifest הקבועים, כל גיבובי הקבצים, מוני Train/Validation/Test, תחומי כל split, ואת היעדר הרחבת NLI.
- **מסלול ביצוע מעורב:** הוגדר ב-`validate_project_training_authorization()` וב-`run_lora_training()`, אך הוא fail-closed. הוא דורש בעתיד אישור משתמש מפורש ונפרד להרצת SFT/LoRA ולעדכוני משקולות על הענף והארטיפקט המדויקים, אישור שער Blind, אימות שלמות/אי-דליפת Blind ו-SHA-256 לדוח הבדיקה. ההרשאה הנוכחית אינה עומדת בדרישות אלה ולכן מסלול הביצוע נדחה לפני GPU או טעינת מודל.
- החוזה הישן של Tanach.us-only נשמר למסלול הקנוני; הרשומה המקורית וה-manifest ההיסטורי לא שוכתבו.
- מקור NLI נשאר מופרד: provenance, ייחוס, מזהה פריט, Canvas ומקטע נבדקים בנפרד. אין הרשאה למקור בבלי נוסף או להרחבת המקטע.
- בדיקות המקור ואישור הביצוע נשארים שכבות נפרדות: מקור יכול להיות מורשה להכנת/אימות מאגר בלי שהפרויקט מורשה להתחיל אימון.

### 7.3 אימות CI סופי בענף החדש
ריצת [53138037739 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53138037739), על commit `603bf990b925611786cedddf0439f934642064d1`, הסתיימה בהצלחה:
- קומפילציית Python עברה.
- **27/27** בדיקות מאמן עברו, כולל: preflight מורשה אך execution חסום; דחיית branch שגוי; דחיית גיבוב ארטיפקט שגוי; דחיית הרחבת רשומות NLI; וקריאה ישירה ל-`run_lora_training` שנדחית לפני `run_environment_preflight`.
- הארטיפקט `18398241759` הורד ונבדק מול SHA-256 הרשום.
- Preflight החזיר `sft_training_preflight_passed`.
- דוח ההרצה הציג `project_preflight_authorized=true` ו-`project_training_run_authorized=false`.
- `training_execution_blocked_pending_dataset_execution_approval=true`, `training_execution_blocked_pending_project_approval=true`, `training_execution_blocked_pending_blind_quality_gate=true`.
- Train 33,145; Validation 6,630; Test ציבורי 5,300. Test לא נותח; Blind פרטי לא נפתח.
- לא הופעל `--execute`, לא בוצעה טעינת מודל/GPU, לא נוצר Adapter/optimizer, `training_started=false`, `model_weights_changed=false`.

### 7.4 מצב לאחר העדכון
- תשתית Preflight למאגר המעורב: **מוכנה ומאומתת בענף Track 1**.
- חוזה אימון מעורב: **מוגדר בקוד אך חסום במכוון לפי ההרשאות והשערים הנוכחיים**.
- מוכנות ביצוע: **לא קיימת כרגע**.
- מקורות מאושרים: Tanach.us במגבלותיו; NLI Slavuta במגבלות הפריט/Canvas/125 תווים.
- 15 הרשומות המקוריות: 15 pending, 0 approved, 0 rejected.
- לא בוצע SFT/LoRA, לא נוצרו משקולות, ולא שונו main/production או merge.

## 8. תוצאת מטא־נתוני גרסאות Sefaria עבור 15 הרשומות (1 בינואר 2027)

### 8.1 מקור הבדיקה והיקפה
בוצעה קריאה בלבד ל-`GET https://www.sefaria.org/api/texts/versions/{tref}` עבור כל אחד מ-15 המראי-מקומות, לפי חוזה ה-API הרשמי: https://developers.sefaria.org/reference/get-versions .
דוח הראיות נשמר כארטיפקט GitHub Actions:
- Run: [53138471873](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53138471873) — success.
- Artifact ID: `18400567933`; name: `pending-sefaria-version-metadata-20270101`.
- Artifact digest: `sha256:578ad8bb8988b1370f513adaf41a0cabc2cecc5aab358c610f6a4baf68eabe57`.
- תוצאות: 15/15 בקשות HTTP 200; 15/15 כותרות גרסה מדויקות נמצאו; 15/15 רישיונות API תואמים לערך שנרשם ברשומת המקור; 0 שגיאות.
- נשמרו מטא-נתונים בלבד וגיבובי תגובות. לא נשמר תוכן מקטעים, לא נפתח Blind, לא נקרא מאגר נתונים, ולא שונו החלטות/הרשאות.

### 8.2 תוצאות לפי קבוצות

| הרשומות | כותרת גרסה מדויקת ב-Sefaria | רישיון API | versionSource |
|---|---|---|---|
| 5 רשומות Tanakh | `Miqra according to the Masorah` | `CC-BY-SA` | Wikisource — מקרא על פי המסורה |
| 5 רשומות Bavli | `Wikisource Talmud Bavli` | `CC-BY-SA` | Wikisource — תלמוד בבלי |
| 4 רשומות Yerushalmi | `The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015` | `CC-BY` | NLI item `NNL_ALEPH001901012` |
| רשומת Shulchan Aruch אחת | `Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893` | `Public Domain` | NLI item `NNL_ALEPH002084080` |

לכל אחת מ-15 הרשומות נמצאה התאמה מדויקת של `versionTitle` וגם התאמה לערך הרישיון שנרשם במרשם. בכל הרשומות חזר `language=he`. ערך `status=locked` שחזר במטא-נתונים הוא שדה נעילת עריכה במערכת; הוא אינו כשלעצמו אישור זכויות ואינו משנה את החלטת המקור.

### 8.3 מה הראיות החדשות סוגרות ומה עדיין פתוח

- **Tanakh — חמש הרשומות:** כעת מזוהות באופן מדויק כגרסת Wikisource מסוימת ורישיון CC-BY-SA. זה אינו סוגר את היסטוריית התורמים, הייחוס, התאמה למהדורה מודפסת או חובות ShareAlike ביחס לתוצרי SFT/LoRA/הפצת משקולות. כולן נשארות pending.
- **Bavli — חמש הרשומות:** כעת זוהתה הגרסה המדויקת של Wikisource Talmud Bavli ורישיון CC-BY-SA, עם `versionSource` אחיד של Wikisource. הדבר משפר את זיהוי המקור, אך אינו מוכיח את שרשרת התמלול/התורמים או פותר את שאלת שכבת הפיסוק/הסגמנטציה והחובות הנובעות ממנה. כולן נשארות pending. אישור NLI Slavuta עבור בבא מציעא אינו מועבר לרשומת Wikisource.
- **Yerushalmi — ארבע הרשומות:** כל ארבע הפניות מחזירות את אותה מהדורת Guggenheimer, רישיון `CC-BY`, ומקור NLI `NNL_ALEPH001901012`. זהו קישור גרסה-לפריט חשוב, ויש להצליב כעת את פריט הקטלוג והסריקה לעמודים המדויקים. הוא אינו מבטל את הסתירה שתועדה מול הודעת הזכויות הישנה או את ההבדלים האורתוגרפיים בין הסריקה לייצוא. כולן נשארות pending.
- **Shulchan Aruch:** נמצאה התאמה מדויקת בין כותרת גרסת Sefaria, רישיון `Public Domain` ו-`versionSource` של פריט NLI `NNL_ALEPH002084080`. זה סוגר את קישור המטא-נתונים בין ייצוא הגרסה לבין רשומת הקטלוג, אך לא את אימות הסריקה/עמוד בפועל, גיבוב עמוד היעד או הפרדה דטרמיניסטית בין גוף המחבר/הרמ״א לבין 25 שכבות הפירוש. הרשומה נשארת pending.

### 8.4 בדיקת טקסט מדויקת — בתהליך נפרד
נוסף ל-probe שדה `expected_source_text_sha256` לכל אחת מ-15 הרשומות, ונוספה קריאה ל-Texts v3 עם `version=hebrew|<exact versionTitle>`. הבדיקה שומרת רק:
- SHA-256 של הטקסט שחזר;
- מספר תווים וסוג נתון;
- האם הגיבוב שווה לגיבוב `source_text_sha256` הרשום;
- גיבוב תגובת ה-API.

תוכן המקטע עצמו אינו נשמר בדוח. ריצת ה-Workflow המורחבת היא [53138701584](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53138701584); יש לתעד את תוצאות ה-hash רק לאחר הצלחה מלאה ואימות שה-Job של Preflight וה-Job של Sefaria רצו כ-Jobs נפרדים.

### 8.5 החלטות לאחר מטא-נתוני Sefaria
למרות 15 התאמות המטא-נתונים, לא קודמה כרגע אף רשומה ל-`approved` ולא נדחתה אף רשומה. ה-API מאמת את קיום הגרסה ואת המטא-נתונים שלה, אך אינו לבדו מוכיח זכויות תורמים, התאמה מלאה לעותק מודפס, היעדר שכבת עריכה נוספת או את ההרשאה הפרויקטלית הנדרשת.
**סטטוס נשאר: 15 pending, 0 approved, 0 rejected.** שום מקור נוסף לא הוכנס למאגר, ושום הרשאת אימון לא הורחבה.

## 9. תוצאות גיבוב טקסט מול הגרסה המדויקת — 1 בינואר 2027, 12:31 UTC

### 9.1 תוצאת בדיקה סופית
נוסף ל-probe של המטא-נתונים שלב נוסף: קריאה ל-Texts v3 עבור כל מראה מקום, עם `version=hebrew|<exact versionTitle>`. הדוח חישב SHA-256 של הטקסט שהוחזר, והשווה אותו ל-`source_text_sha256` שכבר נשמר ברשומת ההחלטה. **הטקסט עצמו לא נשמר** — רק גיבוב, מספר תווים וגיבוב תגובת ה-API.
- Workflow: [53138701584 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53138701584), commit `bcb26a8371accd29bdea3f42e5d0bb3c1f5eb5f6`.
- שני ה-Jobs הסתיימו בהצלחה: `validate-preflight` ו-`probe-pending-sefaria-version-metadata`.
- Job המאמן: **27/27 בדיקות עברו**, המאגר המעורב עבר Preflight, וכל שערי הביצוע נשארו סגורים.
- Job Sefaria: 15/15 בקשות מטא-נתונים ו-15/15 בקשות טקסט מדויק הצליחו; 0 שגיאות.
- ארטיפקט: ID `18401715271`, שם `pending-sefaria-version-metadata-20270101`, digest `sha256:952b44ad2dd598e27ab61575ffba4037b59d787439aa58b890885272eb1da027`.
- פירוט מלא, כולל גיבובי תגובות, גיבובי המקור הרשומים וגיבובי הטקסט שהוחזרו, נשמר בקובץ `SEFARIA_PENDING_VERSION_METADATA_EVIDENCE_2027-01-01.json`.

### 9.2 התאמות גיבוב מדויקות
**12 מתוך 15** טקסטים שהוחזרו מהגרסה העברית המדויקת תואמים ב-SHA-256 לגיבוב `source_text_sha256` שבמרשם:
- כל חמש רשומות התנ״ך: בראשית ל״א:ל״ט, יחזקאל כ״ז:י״א, ישעיהו י״א:י״ד, ירמיהו ל״ח:י׳, בראשית א׳:ג׳.
- כל חמש רשומות הבבלי: יומא ל״ח ע״א:ו׳, ברכות ל״ו ע״ב:י״ז, סנהדרין ז׳ ע״א:ח׳, חולין צ״ד ע״א:ז׳, בבא מציעא כ״ז ע״א:א׳.
- שתי רשומות ירושלמי: תרומות י״א:ד׳:ג׳ ופסחים ו׳:א׳:ט״ז.

התאמת הגיבוב מאמתת שהטקסט הדיגיטלי שנשמר במרשם תואם לתוכן שחזר עבור הכותרת/גרסה המדויקת ב-Sefaria. היא **אינה** מוכיחה התאמה לסריקה מודפסת, זהות תורמים, היעדר שכבת עריכה או את היקף זכויות המפיץ ביחס למשקולות.

### 9.3 שלוש אי-התאמות שנותרו פתוחות
בשלוש רשומות ה-API החזיר גרסה מדויקת ורישיון שתואם למטא-נתונים, אך גיבוב הטקסט לא התאים לגיבוב הרשום:
1. **ירושלמי סוכה ב׳:ז׳:א׳** — גיבוב רשום `2656a731302523c313a7c4c79f27fb990d10b6fd6f2c02954a0b85d3a23e0cb7`; גיבוב API `fea750e932a0b2adbb3d030cf35687f218303d8c94adabf9c6ad9feb95ddc056`; 495 תווים.
2. **ירושלמי בבא קמא ה׳:ב׳:ב׳** — גיבוב רשום `990933a17740326f99c0681f022f70d12fa068da5264153a1577e25a0dbfd0ae`; גיבוב API `642c1932aab4764be5c93dd2644db01d39430327d183efd0ada806008c4b708c`; 284 תווים.
3. **שולחן ערוך, אורח חיים קי״ז:ד׳** — גיבוב רשום `30cb1126119e55ace3d01988c91cff3efa55bfbef7e833c170273330639a2513`; גיבוב API `6eb4507ac77e850547204d7595c54d41bb61687c8a23a56dbcbb6c3c3aff6539`; 493 תווים.

אין להסיק מהפער לבדו מהו מקור ההבדל. יש להשוות את המקטע שנשמר במרשם מול התוכן שחזר מהגרסה המדויקת ולברר אם מדובר בגרסה/גבולות מקטע/שכבת פירוש/נרמול או שינוי בתוכן. כל שלוש הרשומות נשארות pending עד יישוב מפורש.

### 9.4 השפעה על החלטות
- חמש רשומות Tanakh וחמש רשומות Bavli: זוהתה גרסת Sefaria המדויקת, הרישיון והמקור הדיגיטלי, וגיבוב הייצוא תואם. עדיין חסרים מקור/שרשרת תורמים, ניתוח חובות CC-BY-SA ושאלת שכבות עריכה/התאמה למהדורה.
- Terumot ו-Pesachim: גיבוב הייצוא הדיגיטלי תואם, אך הבדלי סריקה/דפוס שתועדו נשארו פתוחים; Terumot עדיין כולל קונפליקט בין הודעת זכויות ישנה למטא-נתוני CC-BY.
- Sukkah ו-Bava Kamma: בנוסף לחוסרי התאמת דפוס/מספור, גיבוב API אינו תואם לגיבוב המרשם.
- Shulchan Aruch: המטא-נתונים מקשרים את גרסת Sefaria לפריט NLI `NNL_ALEPH002084080` ומציגים `Public Domain`, אך גיבוב הטקסט אינו תואם לגיבוב המרשם; עדיין לא אומתה סריקת עמוד היעד ולא הופרדו שכבות הפרשנות.

**החלטות לא השתנו:** 15 pending, 0 approved, 0 rejected. אין יבוא מקורות חדשים ואין הרשאת ביצוע אימון.

## 10. תיקון סופי: השוואת הטקסט לפי חוזה המאמת הקנוני (1 בינואר 2027, 12:39 UTC)

### 10.1 מדוע תוצאת 12/15 הגולמית הקודמת אינה המסקנה הסופית
הבדיקה הראשונית בסעיף 9 השתמשה ב-Texts v3 בלי שני הפרמטרים שבהם משתמש המאמת הקיים בפרויקט: `return_format=text_only` ו-`fill_in_missing_segments=0`. היא גם חישבה גיבוב על ידי השטחה כללית של מבנה התשובה. לכן שלוש אי-התאמות הגיבוב הגולמי שדווחו שם אינן מוכיחות הבדל בנוסח.
הבדיקה תוקנה כך שתשתמש בדיוק באותה בקשת V3 כמו `lab/sentence_learning/verify_source_reference_candidates.py`, תדרוש עלה טקסט יחיד ולא דו-משמעי, ותשווה לפי הנרמול הקיים שם: Unicode NFC ואיחוד רווחים בלבד. כל סימני הניקוד והטעמים נשמרים; לא בוצעה הסרת סימנים או נרמול לקסיקלי.

### 10.2 ריצה קנונית
- Workflow: [53139643789 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53139643789), commit `ddba04b5b8c9ed466943bc5bcd3fa0b16e5f5098`.
- שני ה-Jobs עברו: `validate-preflight` ו-`probe-pending-sefaria-version-metadata`.
- המאמן עבר Preflight של המאגר המעורב; לא הופעל `--execute`, לא נפתח Blind ולא נטענה סביבת GPU/מודל.
- Sefaria: 15/15 בקשות מטא-נתונים, 15/15 כותרות גרסה מדויקות ורישיונות תואמים, 15/15 בקשות טקסט מדויק, ו-15/15 תשובות בעלות עלה טקסט יחיד.
- גיבוב גולמי תואם ל-12/15; לאחר הנרמול הקנוני — **15/15 התאמות**. 0 שגיאות בקשה.
- Artifact ID `18402005487`; SHA-256 `785e49cbe193c8f85f912a199f92875a6790248a46be9b5b75b71bc9c90497b5`.
- תוצאות מלאות ושדות SHA-256 בלבד נשמרו ב-`SEFARIA_PENDING_VERSION_METADATA_EVIDENCE_2027-01-01.json`, תחת `canonical_recheck_20270101`. תוכן המקור לא נכתב לדוח.

### 10.3 תיקון של שלוש הרשומות שסומנו קודם כלא-תואמות
שלושת המקרים שהופיעו בסעיף 9.3 תואמים לנוסח הרשום לאחר NFC ואיחוד רווחים:
1. **ירושלמי סוכה ב׳:ז׳:א׳** — 468 תווים ברשומת השימור לעומת 467 ב-API; SHA-256 מנורמל בשני הצדדים: `1bfdc00a8a03d2a0958f368ad082e80494ef1cc64729b548bc688f18c7713bcb`.
2. **ירושלמי בבא קמא ה׳:ב׳:ב׳** — 257 לעומת 256 תווים; SHA-256 מנורמל בשני הצדדים: `66e0d3b606f7ce70b7b4f55aae2e5723f45de3b81c530818c0931d7f9d0586d8`.
3. **שולחן ערוך אורח חיים קי״ז:ד׳** — 95 לעומת 92 תווים; SHA-256 מנורמל בשני הצדדים: `b3b318d99cab385171f0b36487b6c1164ebc5a162a53c76d400648a84e228112`.

המסקנה המתוקנת: אין אי-התאמת טקסט לפי שיטת ההשוואה הקנונית של הפרויקט. פערי הגיבוב הגולמי בשלושת המקרים נובעים מהבדלי רווחים בלבד, כפי שנבדק באמצעות גיבובים מנורמלים. אין להסיק מכך שהסריקה הפיזית הושוותה, שנפתרה שרשרת התורמים או שנקבעה הרשאת אימון.

### 10.4 סטטוס זכויות — ללא שינוי
הבדיקה הקנונית סוגרת את אימות זהות הייצוא הדיגיטלי/המקטע עבור כל 15 הרשומות, בכפוף לנרמול הטקסט המדויק שכבר מוגדר בקוד המאמת. היא אינה סוגרת:
- עבור 5 רשומות Tanakh ו-5 Bavli: היסטוריית תורמים, ייחוס וחובות CC-BY-SA ביחס ל-SFT/LoRA/הפצת משקולות.
- עבור 4 רשומות Yerushalmi: התאמת סריקה/עמוד, מספור, זכויות המהדורה העברית וקישור פריט NLI לסריקה; קונפליקט Terumot מול הודעת זכויות ישנה נשאר.
- עבור Shulchan Aruch: קישור בין רשומת הזכויות NLI, מקור הסריקה בפועל, עמוד היעד, הפרדת לשון המחבר/הרמ״א מ-25 שכבות הפרשנות, והמסלול המדויק של רישיון ה-Public Domain.
לכן **15 הרשומות המקוריות נשארות pending, 0 approved, 0 rejected**. לא יובא מקור נוסף ולא הורחבה הרשאה.



## 11. הצלבת רשומות זכויות של הספרייה הלאומית — 1 בינואר 2027

נוספה בדיקה ממוקדת של רשומות NLI שאליהן מצביעים מטא־נתוני Sefaria:

### ירושלמי — מהדורת גוגנהיימר
- מזהה NLI הישן `NNL_ALEPH001901012` מפנה לרשומה הקנונית `NNL_ALEPH990019010120205171`.
- כותרת הרשומה: `The Jerusalem Talmud`; תיאור המהדורה מזהה edition, translation and commentary by Heinrich W. Guggenheimer.
- תנאי השימוש ברשומה הקנונית מציינים במפורש `כפוף לזכויות יוצרים – אין רישיון שימוש`.
- מנגד, מטא־נתוני Sefaria שנבדקו קודם לכן מציגים לגרסה הדיגיטלית המדויקת רישיון `CC-BY`.
- אלה אינם בהכרח מתארים את אותו רכיב או את אותה שכבת זכויות. אין להסיק שאחד מבטל את השני; נדרשת הוכחת מקור/בעל זכויות והיקף רישיון לגרסה הדיגיטלית, למהדורה המודפסת ולסריקה. כל ארבע רשומות הירושלמי נשארות pending.
- NLI: https://www.nli.org.il/he/books/NNL_ALEPH990019010120205171/NLI

### שולחן ערוך — מגיני ארץ, אורח חיים
- מזהה NLI הישן `NNL_ALEPH002084080` מפנה לרשומה הקנונית `NNL_ALEPH990020840800205171`.
- כותרת הפריט: `זה שולחן הטהור`; הכותרת המורחבת מתארת מגיני ארץ [אורח חיים] עם עשרים וחמישה מפרשים.
- תנאי השימוש ברשומת NLI מסמנים את הפריט `נחלת הכלל – שימוש חופשי`, לרבות שימוש מסחרי בכפוף לדין.
- זו ראיית PD חיובית ברמת הפריט הקטלוגי, אך עדיין לא הוכח שהסריקה הנפרדת `NNL_ALEPH001157672` היא אותו עותק/מהדורה או שהיא מקושרת לרשומת הזכויות. לא התקבל מניפסט IIIF יציב ולא בוצע מיפוי Canvas לעמוד המודפס של אורח חיים קי״ז:ד׳.
- הכותרת המאשרת 25 מפרשים מחזקת את הצורך בבידוד דטרמיניסטי של גוף שולחן ערוך (והגהות רמ״א ככל שרלוונטיות) מהערות המפרשים. מיפוי השכבות לא הוכח.
- NLI: https://www.nli.org.il/he/books/NNL_ALEPH990020840800205171/NLI

פירוט הבדיקה, הקישורים, מגבלות הראיות ודרישות הסגירה נשמרו ב-
`lab/training_data/NLI_CATALOG_RIGHTS_RECONCILIATION_2027-01-01.md`.

**החלטות לא השתנו:** 15 pending, 0 approved, 0 rejected. לא הוכנס מקור נוסף ולא הורחבה הרשאת אימון.


## 12. תוצאת Manifest ל-NLI — 1 בינואר 2027

נוסף Workflow ייעודי לענף Track 1: [53146404303](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53146404303). הוא הרחיב את probe הישן כך שיחזיר מזהי Canvas ומזהי תמונה/שירות לכל עמוד במניפסט, בלי לבקש את תמונות העמוד עצמן. כל חמשת ה-Jobs עברו, לרבות בדיקות היחידה והעלאת הדוחות.

| מזהה שנבדק | תפקיד | תוצאת HTTP | Artifact |
|---|---|---:|---:|
| `NNL_ALEPH001901012` | alias ירושלמי | 403 | `18403927678` |
| `NNL_ALEPH990019010120205171` | רשומה קנונית ירושלמי | 403 | `18404002787` |
| `NNL_ALEPH001157672` | מועמד אובייקט סריקה שולחן ערוך | 403 | `18404437553` |
| `NNL_ALEPH002084080` | alias שולחן ערוך | 403 | `18404491579` |
| `NNL_ALEPH990020840800205171` | רשומת זכויות קנונית שולחן ערוך | 403 | `18404272985` |

בכל חמשת הדוחות: `manifest_bytes_downloaded=false`, `page_images_downloaded=false`, `training_authorized=false`, `dataset_created=false`, `model_weights_changed=false`.

### פרשנות נכונה של HTTP 403
בדף המפתחים הרשמי של הספרייה הלאומית מופיעה כעת הודעה מפורשת שתשתיות ה-API עוברות שדרוג משמעותי, ולכן כל השירותים והתוכן באתר המפתחים אינם זמינים כעת:
https://nli-dev.webflow.io/

התיעוד של Presentation API מסביר ש-403 עשוי להינתן גם בשל מגבלת זכויות, ושמניפסט תקין אמור לכלול metadata של זכויות ורשימת Canvas לפי עמוד:
https://nli-dev.webflow.io/presentationapi

לאור הודעת ההשבתה הכללית, אין לייחס את חמשת ה-403 למגבלת זכויות של פריט מסוים, ואין להסיק שאין סריקה. התוצאה נרשמת כחסם טכני של ממשק NLI: `api_unavailable_403`. יש לנסות שוב לאחר שה-API החדש יעלה או להשיג RecordId/Manifest ישירות מהספרייה.

### השפעה
אין Manifest, אין מיפוי Canvas לעמודים ואין הורדת תמונות. החלטות המקור נשארות 15 pending, 0 approved, 0 rejected; לא הורחבו הרשאות ולא בוצע אימון.


## 13. היסטוריית גרסאות וייחוס — עשרת דפי Wikisource המדויקים (1 בינואר 2027)

בדיקת MediaWiki API ייעודית הסתיימה בהצלחה: Workflow [53147493542](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53147493542), ארטיפקט `18405101303`.
- 10/10 דפים נמצאו; 162 גרסאות נאספו; 0 דפים חסרים, 0 היסטוריות שנחתכו, 0 שגיאות.
- נאספו רק מזהי revision, תאריכים, משתמש ציבורי, תקצירי עריכה, גודל וגיבוב SHA-1 של כל הדף. לא הורדו או נשמרו תוכן דפים או תמונות. כתובות IP הוסתרו.
- חמשת דפי MAM הם `/טעמים` למראי המקום המדויקים; היסטוריית כולם מתחילה ב-10.05.2011 תחת `Erel Import Bot`, עם תקציר המייחס תכנות לאורי מילר ואראל סגל. ישנן עריכות טקסט/הערות מאוחרות יותר: געיות, קמץ קטן, רפה, כתיב/קרי והערות נוסח. דף יחזקאל כ״ז/טעמים עבר עדכון נוסף ב-14.12.2026.
- חמשת דפי הבבלי נוצרו על ידי `Testbot` בספטמבר 2008. מיזם התלמוד בוויקיטקסט מתאר בסיס שהוקלד לפי ש״ס וילנא והועלה אוטומטית באלול תשס״ח, ורוב הדפים לא עברו הגהה ידנית. בהמשך נוספו קישורים, תבניות, עוגני רש״י ועריכות נוספות.
- דף ברכות לו ב כולל הרחבה של 165 בתים מ-16.04.2024 ששוחזרה ב-18.04.2024; ה-hash הנוכחי חזר לזה של הגרסה הקודמת. בבבא מציעא כז א קיימת הערת עריכה מ-2017 על אות שלא נמצאה בעין משפט.
- כל חמשת דפי הבבלי מוצגים בדף כ״לא נבדק״. אף שהדפים מפרידים בממשק בין גמרא לבין רש״י/תוספות/עין משפט/ראשונים, לא הוכח עדיין שהמקטע שנשמר ב-Sefaria נשלף אך ורק משכבת הגמרא ובאיזו גרסה.

היסטוריית revision ו-hash הדף המלא אינם מוכיחים שזה snapshot המקור ששימש את Sefaria, ואינם hash של המקטע עצמו. נדרשת השוואת נוסח מול גרסת Sefaria המדויקת, תוך נעילת revision ובידוד שכבת הטקסט; בנוסף נדרש ניתוח ייחוס ו-CC-BY-SA.

דו״ח מלא: `lab/training_data/WIKISOURCE_CONTRIBUTOR_PROVENANCE_2027-01-01.md`; מטא־נתוני 162 הגרסאות: `lab/training_data/WIKISOURCE_REVISION_LINEAGE_EVIDENCE_2027-01-01.json`.

**החלטות לא השתנו:** 15 pending, 0 approved, 0 rejected. אין יבוא חדש או הרשאת אימון.


## 14. MAM: רישיון, בעלי תפקידים ותג ייצוא Sefaria — 1 בינואר 2027

נוסף דו"ח ייעודי `MAM_PROJECT_ATTRIBUTION_AND_SEFARIA_RELEASE_LINEAGE_2027-01-01.md` וחמש רשומות MAM ב-`training_rights_decisions.jsonl` קושרו לנתוני המקור.

- מסמך MAM-basics `DATA-LICENSES.md` מבדיל בין קוד GPL-3.0 לבין נתוני MAM תחת CC-BY-SA 4.0. הוא מחייב ייחוס "ויקיטקסט" בעברית עם קישור לדף העברי, ו-"Hebrew Wikisource" (או תרגום מקביל) בשפות אחרות עם קישור לדף האנגלי.
- דף משתתפי הפרויקט מפרט את תפקידי Dovi (ייסוד ועריכת הטקסט/הערות/מבוא), Nahum (ייעוץ והגהה), Erel Segal (תכנות/העלאה לגיליון), Inkbug (ניווט), Bdenckla (GitHub והעלאה ל-Sefaria). הצהרת הרישיון מייחסת את הכנת חומר MAM ל-Seth (Avi) Kadish בסיוע Erel Segal-Halevi ו-Benjamin Denckla. נשמרו ניסוחי שתי הרשומות בנפרד.
- Pipeline מתועד: Hebrew Wikisource -> MAM-parsed/plus -> MAM-simple -> MAM-for-Sefaria.
- נמצאה נקודת snapshot קונקרטית: tag `mam-for-sefaria-2026-12-14`, object SHA `21df13d1ad423f5342a15f0d652b88e4a189b0e6`, commit `f883a439325ababfbb2b5d7d5eaba317b8f0cecb`, tagger time 2026-12-14T16:09:41Z (unsigned). הערות השחרור מציינות שהנתונים נמשכו מ-Wikisource ב-2026-12-07.
- README מציין שהייצוא אינו מסונכרן ברציפות מאז 2026-09-12 ושחרור נעשה ידנית. לא נמצא receipt של `2026-12-14`; לפי runbook צוות Sefaria טוען כל release בעצמו.

התג נועל קובצי ייצוא, אך לא מוכיח ש-Sefaria החיה משתמשת בהם. נותרו ארבע בדיקות: revision IDs של חמשת דפי המקור נכון ל-2026-12-07; השוואת חמשת שורות CSV מול Sefaria API החי; הוכחת שהגרסה החיה נטענה מן התג; בחינת תחולת CC-BY-SA על אימון/משקולות/הפצה. כל חמשת מקורות MAM נשארים pending.


## 15. נעילת Revision של חמשת דפי MAM בתאריך הורדת הנתונים — 1 בינואר 2027

נבדק commit היסטוריית המאגר `bdenckla/MAM-basics`:
- `ca74c042e72c1af7d81b09a4f624bbae7fd34296`
- 2026-12-07T22:30:14Z
- הודעת commit: `Refresh MAM from Wikisource`
- commit מציין בדיקת גרסאות לכל 929 פרקים ו-36 דפים מיוחדים; 927 הפרקים האחרים וכל הדפים המיוחדים התאימו ל-mirror, ונרשמו שתי עריכות מקור מוגדרות בפרקים בראשית י״ג ושמות כ״ח.
- קובץ manifest: `in/mam-ws-revisions.json`, blob SHA `a043a0a8c51fd9b00863f9a170848c6ceb86e911`.

ה-manifest מקבע את הגרסאות שנמשכו ב-7 בדצמבר:
- בראשית ל״א: 2987618, page 236060, SHA-256 `8d41d6026a5a487f32866ffa263dd3519c0d2d33f9caa3dd53bb8eaec2f0fb18`.
- בראשית א׳: 2987209, page 235906, SHA-256 `23515646005d6fcc38bd7cae939859706ab965fb291363fe27a7e197a14ddeb0`.
- ישעיהו י״א: 2987929, page 237320, SHA-256 `e5aef388bfdb9d9ac07e90a7be144aa89f81f9c0d71589c6073fce8e832f0da0`.
- ירמיהו ל״ח: 2988022, page 237718, SHA-256 `0f9c75c87494fa2176f2ad8590aa65d7b45d66c215b86fbe1c346b9a58abd4b3`.
- יחזקאל כ״ז: 3007130, page 237882, SHA-256 `dde6308cd9245bcb3318a373ff06ec9517a579ee72481331aec9304e72f17aec`.

ארבעה מהדפים זהים ל-revision האחרון בהיסטוריה שנאספה; יחזקאל נמשך בגרסה 3007130, בעוד שהיסטוריית Wikisource החיה הציגה עדכון מאוחר יותר 3108306 ב-14.12.2026. לכן גרסה 3007130 היא הרלוונטית ל-snapshot של 7 בדצמבר.

המידע נרשם גם בחמש רשומות MAM בקובץ ההחלטות: source refresh commit, תאריך, revision ID, page ID ו-SHA-256. זה סוגר את זיהוי גרסת המקור בתאריך ההורדה. עדיין נדרש להשלים השוואת חמש שורות CSV שב-tag מול הגרסה החיה ב-Sefaria; אין בכך אישור משפטי לאימון CC-BY-SA.



## 16. MAM: השוואת CSV מהתג לגרסת Sefaria החיה — 1 בינואר 2027

Workflow [53149628542 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53149628542), ארטיפקט `18406160468`, SHA-256 של ZIP: `5e0db0968cff923dae6da8d7379ed78e3c882e6ea6af2c9e000671f4ad87645f`.

הבדיקה השוותה את חמש שורות הייצוא של MAM בתג `mam-for-sefaria-2026-12-14`, את הגרסה המדויקת שהוחזרה מ-Sefaria API v3 ואת הטקסט המשומר ברשומות ההמתנה. תוצאות:
- 5/5 שורות CSV נמצאו; 5/5 גרסאות חיות יחידות ומדויקות.
- 5/5 התאמות CSV מול Sefaria; 5/5 התאמות CSV מול הטקסט המשומר; 5/5 התאמות Sefaria מול הטקסט המשומר.
- בכל חמש התשובות HTTP 200, `versionTitle=Miqra according to the Masorah`, `license=CC-BY-SA`, ו-`versionSource` תואם לשדה ב-CSV.
- נרמול: NFC וכיווץ whitespace בלבד; ניקוד, טעמים ופיסוק נשמרו. לאחר פענוח HTML בקובצי הייצוא, SHA-256 הגולמי של כל מקטע תאם בשלושת הצדדים.
- לא נשמרו ולא הודפסו מילות הפסוקים; הארטיפקט מכיל hashes, lengths, metadata ו-match flags בלבד.

הדוח המלא: `MAM_TAG_LIVE_SEFARIA_COMPARISON_2027-01-01.md`; ראיות JSON: `MAM_TAG_LIVE_SEFARIA_COMPARISON_EVIDENCE_2027-01-01.json`.
חמש רשומות MAM בקובץ `training_rights_decisions.jsonl` כוללות את מזהי השחרור, ההשוואה, ה-hashes ותוצאות ההתאמה.

### גבולות המסקנה
הוכחה התאמה טקסטואלית מדויקת של חמשת המקטעים שבבדיקה; לא הוכח שכל 39 קובצי ה-CSV נטענו. לא נמצא אישור טעינה ידני נפרד מ-Sefaria; התאמה חיה אינה הוכחה לאירוע הטעינה עצמו. רישיון CC-BY-SA 4.0 דורש עדיין בחינה נפרדת של תחולתו על SFT, fine-tuning, weights והפצת מודל.

**החלטה לא השתנתה:** כל חמשת מקורות MAM נשארים pending; כל המאגר 15 pending, 0 approved, 0 rejected. לא הותר אימון.


## 17. CC BY-SA 4.0 ואימון מודלים — סקירת תנאי רישוי (1 בינואר 2027)

נוסף דו"ח ייעודי `MAM_CC_BY_SA_AI_TRAINING_RIGHTS_REVIEW_2027-01-01.md`.
- Creative Commons מדגישה שרישיונות CC מסדירים שימושים כאשר נדרשת הרשאה לפי זכויות יוצרים; הם אינם גוברים על חריגים בחוק, והשימוש ב-AI עשוי לעורר גם שאלות שאינן נפתרות באמצעות רישוי זכויות יוצרים בלבד.
- מדריך CC לאימון AI מבחין בין העתקות בשלב איסוף/אימון לבין שינון/פלטים. BY ו-SA מופעלים, לפי ההסבר, כאשר היצירה או עיבוד שלה משותפים לציבור. גישת הזהירות שלהם מציעה שאם מודל/פלט מבוסס על תוכן SA ומשותף לציבור, יש לשקול שיתוף באותו רישיון; CC מדגישה שזו גישה שמרנית שעשויה לחרוג מהנדרש משפטית, לא קביעה שכל משקולות הן עיבוד של הטקסט.
- חוות דעת משרד המשפטים בישראל מ-18.12.2022 סבורה שאימון ML מותר בדרך כלל במקרים רבים מכוח שימוש הוגן, שימוש אגבי ובמקרים מצומצמים העתקה זמנית. אך היא מציינת חריגים, אינה חלה על פלטי המודל ומכירה באי-ודאות. היא אינה פסק דין ואינה היתר גורף. מדריך ICLG 2027 מציין שהיחס ל-AI אינו מוסדר במפורש בחוק הישראלי וטרם הוכרע בפסיקה המקומית.
- לא ניתן להסיק מכך אישור משפטי לפרויקט המסוים, בייחוד בלי לקבוע את תחומי השיפוט של איסוף/אימון/הפצה, שרשרת בעלי הזכויות ומעמד Adapter/Checkpoint/weights.

**שער מוצע לפרויקט:** חמשת מקורות MAM נשארים pending עד לקבלת הרשאה כתובה ספציפית מבעלי הזכויות שמתייחסת במפורש לאימון/כיוונון, משקולות/Adapters והפצה, או עד לקביעה משפטית כתובה לפרויקט ולתחומי השיפוט הרלוונטיים. עצם הצגת CC BY-SA 4.0 או חוות דעת משרד המשפטים הכללית אינן נרשמות כאישור אימון.



## 18. Read-only Sefaria version and text fingerprint refresh — 2 January 2027

Workflow [53335815208 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53335815208), artifact `18480459550`. The probe queried the 15 exact references in `training_rights_decisions.jsonl` and retained only metadata, hashes, character counts and match flags. It did not persist passage text, inspect Blind, change a decision, or access a training dataset.

Aggregate results:
- 15/15 HTTP 200; 15/15 exact version titles found; 15/15 version titles and expected license labels matched.
- 15/15 exact-version text probes returned one unambiguous text leaf.
- 12/15 exact raw UTF-8 SHA-256 matches.
- 15/15 matched after the project's canonical normalizer (Unicode NFC plus whitespace folding; Hebrew marks are preserved).
- 0 request errors; no rights decision changed.

### Source-by-source status

| Reference | Live version / license | Raw fingerprint | Normalized fingerprint | Separate open gate |
|---|---|---|---|---|
| Genesis 31:39 | MAM / CC BY-SA | Exact | Exact | MAM rights, attribution and model/weights treatment |
| Ezekiel 27:11 | MAM / CC BY-SA | Exact | Exact | MAM rights, attribution and model/weights treatment |
| Isaiah 11:14 | MAM / CC BY-SA | Exact | Exact | MAM rights, attribution and model/weights treatment |
| Jeremiah 38:10 | MAM / CC BY-SA | Exact | Exact | MAM rights, attribution and model/weights treatment |
| Genesis 1:3 | MAM / CC BY-SA | Exact | Exact | MAM rights, attribution and model/weights treatment |
| Yoma 38a:6 | Wikisource Talmud Bavli / CC BY-SA | Exact | Exact | Exact source revision and Gemara-only layer proof; attribution/SA review |
| Berakhot 36b:17 | Wikisource Talmud Bavli / CC BY-SA | Exact | Exact | Exact source revision and Gemara-only layer proof; attribution/SA review |
| Sanhedrin 7a:8 | Wikisource Talmud Bavli / CC BY-SA | Exact | Exact | Exact source revision and Gemara-only layer proof; attribution/SA review |
| Chullin 94a:7 | Wikisource Talmud Bavli / CC BY-SA | Exact | Exact | Exact source revision and Gemara-only layer proof; attribution/SA review |
| Terumot 11:4:3 | Guggenheimer / CC BY 4.0 | Exact | Exact | Exact Sefaria export lineage and NLI/catalog rights scope |
| Sukkah 2:7:1 | Guggenheimer / CC BY 4.0 | 467 vs 468 chars; raw hash differs | Exact | Raw serialization difference retained; page comparison/edition and rights scope still pending |
| Pesachim 6:1:16 | Guggenheimer / CC BY 4.0 | Exact | Exact | Exact Sefaria export lineage and NLI/catalog rights scope |
| Bava Kamma 5:2:2 | Guggenheimer / CC BY 4.0 | 256 vs 257 chars; raw hash differs | Exact | Raw serialization difference retained; print numbering and rights scope still pending |
| Orach Chayim 117:4 | Maginei Eretz, Lemberg 1893 / Public Domain | 92 vs 95 chars; raw hash differs | Exact | Scan-record linkage and separation of base text/Rema from 25 commentaries |
| Bava Metzia 27a:1 | Wikisource Talmud Bavli / CC BY-SA | Exact | Exact | Wikisource layer/provenance review; separate NLI Slavuta authorization does not transfer |

For the three normalized-only rows, the matching normalized hash shows that the current mismatch is eliminated by NFC and whitespace folding; it is not evidence of a remaining word-sequence difference after that normalization. However, raw source bytes and character counts still differ, so the original fingerprints are not silently overwritten. The relevant preserved queue records and source-specific notes remain the canonical evidence for the raw snapshots.

### Rights evidence and unresolved conflicts

- The four Guggenheimer Yerushalmi rows now have consistent live Sefaria version title/license metadata (CC BY 4.0). That metadata is not sufficient to clear them: the linked NLI canonical record for the same collection displays `כפוף לזכויות יוצרים – אין רישיון שימוש`, while the official De Gruyter eBook product pages show CC BY 4.0. The mismatch in institutional rights notices and the exact export-to-publisher-edition link must be resolved; written publisher scope confirmation and attribution are still absent.
- The one Shulchan Aruch row now has matching Sefaria `Public Domain` metadata and the linked NLI canonical rights record identifies Public Domain/free use. It remains pending because the digitized source object `NNL_ALEPH001157672` has not been linked authoritatively to canonical rights record `NNL_ALEPH990020840800205171`; the scan has 25 commentaries, and the base text/Rema layer is not yet isolated. The raw hash also differs, although the normalized hash matches.
- The four Bavli rows all have the expected Wikisource Talmud Bavli / CC BY-SA version metadata; all four current fingerprints match their preserved source snapshots exactly. Their source pages are still marked `לא נבדק`; page revision metadata does not prove the imported Sefaria fragment is exactly the Gemara layer alone, and CC BY-SA training/weights conditions remain open.
- The five MAM rows have already passed the separate pinned CSV/tag vs live Sefaria exact comparison (5/5 raw exact matches). That result remains narrower than legal approval.

**Decision:** all 15 rows remain pending; zero promoted, zero rejected. The one separately authorized NLI Slavuta Bava Metzia passage remains a separate exact item/passage scope and does not authorize the Wikisource Bava Metzia row or any other Bavli text.


## 19. Raw fingerprint mismatch classification and NLI Manifest cross-reference — 2 January 2027

### A. Three raw hashes differ only by ordinary ASCII spaces

Workflow [53339328311 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53339328311), artifact `18481293855`. The read-only comparison fetched one exact Sefaria version/text leaf per candidate, compared raw strings inside the runner, and persisted only hashes, character counts and Unicode whitespace code-point counts.

All three differences classify as `whitespace_only_after_nfc`:
- **Jerusalem Talmud Sukkah 2:7:1** — preserved queue: 468 characters / 58 U+0020 SPACE characters; live Sefaria: 467 characters / 57 U+0020 SPACE characters.
- **Jerusalem Talmud Bava Kamma 5:2:2** — preserved queue: 257 characters / 28 U+0020 SPACE characters; live Sefaria: 256 characters / 27 U+0020 SPACE characters.
- **Shulchan Arukh, Orach Chayim 117:4** — preserved queue: 95 characters / 22 U+0020 SPACE characters; live Sefaria: 92 characters / 19 U+0020 SPACE characters.

For each record:
- Raw string equality: false.
- NFC-only equality: false.
- Equality after NFC plus whitespace folding: true.
- Every whitespace character reported on both sides is U+0020 SPACE; no NBSP, tabs, line separators or other whitespace code points were found.
- Hebrew letters, niqqud, taamim and punctuation are not stripped or normalized by this comparison.

**Interpretation:** all three raw SHA differences are solely due to one or three extra ordinary spaces in the preserved copy. The normalized text strings are identical under the approved NFC+whitespace-folding comparison. Do not rewrite the preserved originals or their original hashes. The source-text identity question is now closed under the project normalizer, while edition/attribution/rights checks remain separate.

The diagnostic artifact does not contain passage text and did not change any source decision, training set, Blind or model state.

### B. NLI Manifest and rights cross-reference

The corrected numeric-route probe is documented in the NLI reconciliation report above and workflow [53339324629](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53339324629). Source-specific NLI metadata now distinguishes:
- Four Guggenheimer Yerushalmi passage candidates: the same NLI Manifest identity for the Guggenheimer edition and an explicit no-license / subject-to-copyright URI; no page Canvas available.
- Shulchan Aruch Lemberg / Maginei Eretz: a separate two-volume Manifest identifies Lemberg and Public Domain Free Use, but has no page Canvas.
- Sefaria's separate NLI scan-object candidate: a four-volume Jerusalem: Pe'er HaTorah `שלחן ערוך` Manifest, with a no-license / subject-to-copyright URI and no page Canvas. This is not the same returned Manifest ID as the Lemberg Public Domain record.

The latter distinction is a concrete reason to keep the Shulchan Arukh source pending: the Lemberg item-level PD label cannot be transferred to a separate four-volume scan record without an exact edition/copy linkage and page-level proof. Likewise, the Sefaria CC BY 4.0 metadata for the Yerushalmi does not override the returned NLI item-level no-license notice.

**Decision state:** all 15 source decisions remain pending; 0 approved, 0 rejected. No SFT/LoRA training permission, adapter/weight creation or distribution permission is inferred from the hash or catalog results.
