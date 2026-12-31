# Rambam alternate-source audit — Mechon Mamre and Warsaw–Vilna scans
Date: 31 December 2026
Branch: `torah-ws1-sft-format-20261231`
Scope: source discovery and rights triage only. No source text imported, no dataset created, no training, no model loading, and no weight changes.

## Executive result

Two alternate Hebrew Mishneh Torah source routes were examined:

1. **Mechon Mamre:** not cleared. Sefaria labels an alternate Mechon Mamre Hebrew version as Public Domain, but Mechon Mamre's own site-wide terms say all text as displayed on the site is copyrighted by the institute, limit use to private study/teaching, and prohibit copying for use on another site or publication. The National Library catalog record for Mechon Mamre also says "Subject to copyright – no license granted." This conflict is a hard stop pending direct clarification or written permission.
2. **Warsaw–Vilna printed scans (circa 1900):** promising public-domain scan candidates, not yet ready for corpus use. Wikimedia Commons marks the scanned works Public Domain / Public Domain Mark 1.0. The volumes contain the Rambam text together with multiple classic commentaries. Only the exact base text may be considered; commentary layers, headings, marginalia, and any later editorial matter must be excluded or independently cleared. Exact page mapping, title-page/edition verification, and text-to-page matching are not yet complete.

No candidate was promoted to `training_authorized=true`.

## A. Mechon Mamre — rights conflict

Sefaria lists an alternate source version named "Mechon Mamre Mishneh Torah" and identifies the source as `mechon-mamre.org` with a Public Domain label:
- https://www.sefaria.org/Mishneh_Torah,_Transmission_of_the_Oral_Law.6?lang=he&with=About
- https://www.sefaria.org/Mishneh_Torah,_Positive_Mitzvot.159?lang=he&vhe=hebrew%7CWikisource_Mishneh_Torah&with=About

The source institution's own statements are materially different:
- Its Hebrew homepage says that the texts are free to use subject to the institution's copyright.
- Its "Copying and Fair Use" page says all rights in the texts as they appear on the site belong to Mechon Mamre; permitted use is private study/teaching; copying for use on another site or publication is prohibited.
- Its About page says its Hebrew Mishneh Torah was carefully edited according to the majority of Yemenite manuscripts, so the site's version includes an editorial layer and is not simply an unedited public-domain text.
- A National Library of Israel catalog entry for "Mechon Mamre" describes the item as subject to copyright and says no license is granted.

Evidence:
- Mechon Mamre copyright/copying terms: https://new.mechon-mamre.org/copy.htm
- Hebrew homepage statement: https://mechon-mamre.org/indexhe.htm
- Mechon Mamre description of its Hebrew Mishneh Torah: https://mechon-mamre.org/about.htm
- NLI catalog entry: https://www.nli.org.il/en/items/NNL_ALEPH990023273780205171/NLI
- Sefaria About metadata: links above.

Decision:
- `status=blocked_conflicting_rights_metadata`
- `training_authorized=false`
- `dataset_imported=false`
- `source_text_hash=not_created`

The Sefaria Public Domain label cannot override the source institution's express copyright terms. A written permission would need to cover copying into a corpus, SFT/LoRA, model-weight updates, commercial use, and distribution of resulting model/weights, or Sefaria must provide authoritative provenance showing that the specific Hebrew version is not subject to the site restrictions.

## B. Warsaw–Vilna Mishneh Torah scans — promising, pending exact text work

Wikimedia Commons identifies a circa-1900 Warsaw–Vilna Mishneh Torah set in five PDF parts across four volumes:
- Volume I, part 1: 381 pages; contains the Rambam's introduction, Sefer ha-Mada and Sefer Ahavah. The Commons record identifies HebrewBooks.org item 39979 as the source.
- Volume I, part 2: 460 pages; described as containing Sefer Zemanim; Commons identifies HebrewBooks.org item 14278 as the source.
- Volume II: 958 pages; described as Sefer Nashim through Sefer Zeraim / Hilkhot Matenot Aniyyim; source is Internet Archive.
- Volume III: 850 pages; source appears in the Commons category for the Warsaw–Vilna set.
- Volume IV: 904 pages; described as Sefer Nezikin through Sefer Shofetim; source is Internet Archive.

The Commons file records for the opened volume-I part 1, volume II and volume IV pages display Public Domain status and the Creative Commons Public Domain Mark 1.0. The Commons set category lists all six files in the category, including a separate Book of Commandments file; that additional file is not part of this candidate set.

Important limitation on volume I: the Commons description says the original Warsaw–Vilna scan available at Internet Archive contains volumes II–IV but is missing volume I. The two volume-I files are supplied from scans of a later mechanical reprint at HebrewBooks.org. Their exact title-page and edition identity must therefore be verified separately; the Commons page's date field alone is not sufficient.

Source records:
- Volume I, part 1: https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf
- Volume I, part 2: https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_2.pdf
- Volume II: https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_שני.pdf
- Volume III: https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_שלישי.pdf
- Volume IV: https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf
- Set category: https://commons.wikimedia.org/wiki/Category:Mishneh_Torah_Warsaw-Vilna_edition

### Required work before corpus inclusion

1. Obtain and hash the exact PDFs; record original file URLs, source item IDs, file sizes, and SHA-256.
2. Inspect the title pages and colophons to verify printing location, date, publisher/printer, and whether the two volume-I files are later mechanical reproductions of the same public-domain edition.
3. Locate the four existing sample references precisely within the scans: Yesodei HaTorah 5:1; Talmud Torah 1:6; Beit HaBechirah 4:1; Avadim 1:1.
4. Verify each page visually against the printed layout and keep the Rambam's base text separate from every commentary column, marginal note, and later editorial layer.
5. Establish a deterministic extraction method with page/column bounding boxes and a complete provenance record; compare extracted text to the corresponding scanned page and hash both source and extracted text.
6. Only after the preceding checks, update the rights ledger and run independent validation. A generic set-level PD label is not by itself proof that a specific extracted digital layer is textually faithful.

Current status:
- `status=candidate_scan_only_pending_text_mapping`
- `training_authorized=false`
- `dataset_imported=false`
- `source_text_hash=not_created`

## Final decision

Neither alternate route is ready to enter the training corpus. Mechon Mamre is blocked by conflicting and restrictive source terms. The Warsaw–Vilna scans are the next practical candidate because their old printed edition is marked public domain, but the project must first verify the precise edition and isolate the Rambam text from commentary layers. The existing four Torat Emet 363 samples remain pending and unchanged.


## 8. Scan-page mapping pass — 31 December 2026

This pass used the Commons metadata pages, the corresponding Wikisource chapter pages, and PDF text extraction where available. It did not read or use any blind material.

### What can be mapped with current evidence

| Exact passage | Volume route | Scan/page mapping | Evidence status |
|---|---|---|---|
| Yesodei HaTorah 5:1 | Vol. I, part 1 | In the Commons/Wikimedia PDF text extraction, the chapter heading and halakhah 1 occur adjacent to the printed page marker "עמוד 10"; the PDF is addressed with `#page=25`. | Text match found; visual page-image verification still pending. |
| Talmud Torah 1:6 | Vol. I, part 1 | The PDF extraction reaches Hilkhot Talmud Torah, chapter 1, and shows printed page 36 material, but the exact target halakhah phrase was not found in the searchable extraction. | Volume route verified; exact page not verified. |
| Beit Habechirah 4:1 | Vol. III | Vol. III description covers Sefer Zeraim through Sefer Tohorah and its book contents include the intervening Sefer Avodah, where Beit Habechirah belongs. | Volume route only; PDF full-text access/page verification unavailable. |
| Avadim 1:1 | Vol. IV | Vol. IV description covers Sefer Nezikin through Sefer Shofetim, including Sefer Kinyan and Hilkhot Avadim. | Volume route only; PDF full-text access/page verification unavailable. |

### False-positive guard

A search for the Beit Habechirah 4:1 opening wording also returned a hit near the end of the Vol. I, part 1 PDF extraction. Context identifies it as a back-matter/commentary or cross-reference section, not the original Rambam body text for the target. That hit is explicitly **not** accepted as a source-page match. The same caution applies to any hit in marginalia, commentary, indices, or later editorial matter.

### Technical and textual limitations

- The browser text layer could parse the Vol. I, part 1 PDF, but exact target wording for Talmud Torah 1:6 did not appear in the extracted searchable text.
- The original-file links for Vol. III and Vol. IV could be opened as Commons metadata pages, but the 80–96 MB PDF downloads were not accessible to the current inspection route; no OCR/text extraction or local hashing was therefore claimed.
- The PDF screenshot attempt for the Vol. I file did not return an image, so page layout has not been visually verified. No claim is made that body text has already been geometrically separated from commentary columns.
- The Wikisource chapter pages provide useful cross-checks for the chapter/halakhah references and expose the Warsaw–Vilna print layer, but their text is not a substitute for visual matching to the exact Commons scan.
- The page index pages confirm volume/page availability but do not themselves map a particular Rambam passage to a scan page.

### Decision

Keep the four candidates in `candidate_scan_only_pending_text_mapping`. No page-level source bundle or source-text hash was created. No target passage was extracted into JSONL, and no Train/Validation/Test partition was changed. Before a source can advance, the precise scan page must be visually compared against the Rambam's base-text column; commentator columns, marginalia, headers, and later editorial layers must remain excluded. Rights clearance remains a separate gate.

## 9. Visual scan-page confirmation — Yesodei HaTorah 5:1 — 31 December 2026

A page-level visual check was completed through the page image linked from the Commons/Wikisource file record:

- Scan candidate: Wikimedia Commons file `משנה תורה דפוס ווארשא-ווילנא כרך ראשון 1.pdf`, source record HebrewBooks item 39979.
- Commons file metadata describes this as volume I, part 1, 381 pages, 34.32 MB, dated 1900, and explicitly says the content for volume I is supplied from a later mechanical reprint because the IA copy of the Warsaw–Vilna set is missing volume I.
- Wikisource page: `עמוד:משנה תורה דפוס ווארשא-ווילנא כרך ראשון 1.pdf/25`.
- PDF page index: 25 (one-based PDF page number as displayed in the page title).
- Printed page marker visible in the scan image: **10**.
- The page image visibly contains the running heading for Hilkhot Yesodei HaTorah, the chapter heading **פרק חמישי**, and the opening of halakhah 1, beginning **כל בית ישראל מצווין על קדוש השם הגדול הזה**. This is a visual identification of the requested passage on the exact page, not merely a text-layer search hit.
- The page image also shows adjacent commentary material in separate areas/columns. The Rambam base-text area is visually distinguishable, but no geometric extraction/bounding boxes or text extraction were performed.

### Remaining conditions

1. The exact title page/colophon of the mechanical reprint still needs visual examination to identify the printed edition, printer and date. Commons' date field and its file label are not enough to close that bibliographic issue.
2. The complete PDF was not obtained locally; no PDF SHA-256 was calculated. The visual check used the linked 500-pixel page image, not a local full-resolution rendering.
3. The base Rambam text has not been extracted or hashed. Commentary, marginalia, headings and later editorial matter have not been separated into a deterministic extraction recipe.
4. Commons labels the scan Public Domain / Public Domain Mark 1.0, but this candidate remains a scan-only route until its exact edition and text layer are reconciled.

### Decision

Upgrade only the page-mapping sub-status for Yesodei HaTorah 5:1 to `visual_page_match_confirmed`. Keep source status `candidate_scan_only_pending_edition_and_layer_audit`; keep `training_authorized=false`, `dataset_imported=false`, and `source_text_hash=not_created`. No training data, hashes, partition membership or model weights were changed.

## 10. Title-leaf inspection and next-page mapping attempt — 31 December 2026

### Title leaf (PDF page 1)

The Commons thumbnail for PDF page 1 was inspected visually:
- Image: [Commons page-1 preview](https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%A9%D7%95%D7%9F_1.pdf/page1-500px-%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%Aשׁוֹן_1.pdf.jpg).
- The leaf identifies the work as Mishneh Torah / Yad ha-Hazakah by Rambam and visibly carries a HebrewBooks.org reproduction/printing notice at its top and bottom.
- This supports the Commons description that the missing first volume is supplied from a later mechanical reprint sourced from HebrewBooks, rather than from the original Internet Archive Warsaw–Vilna set.
- The viewed leaf does **not** establish the original historical edition's complete printer/date/colophon details. It must not be treated as an original 1900 printer's title page or as proof of a particular edition. Commons' PDM 1.0 label remains a scan-level rights indication, not proof that all later digital/editorial layers are cleared.

### Talmud Torah 1:6 — scan location

- [PDF page 50 image](https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%Aשׁוֹן_1.pdf/page50-500px-%D7%9E%D7%Aשׁנָה_%D7%תּוֹרָה_%D7%דְּפוּס_%D7%וָארְשָׁא-%D7%וִילְנָא_%D7%כֶּרֶךְ_%D7%A8%D7%90%D7%Aשׁוֹן_1.pdf.jpg) was inspected visually.
- It opens Hilkhot Talmud Torah, chapter one, after the preceding end matter of Hilkhot De'ot. The page provides a reliable chapter-start locator, but not a page-level match for halakhah 1:6.
- The next Wikisource page record (PDF page 51) is a redlink/unavailable page, and no independently inspectable page image for that page was obtained. Therefore the exact page/column containing Talmud Torah 1:6 remains unverified.

### Decision

- Yesodei HaTorah 5:1 remains the only one of the four candidates with a visually confirmed target passage on a specific page (PDF p.25 / printed p.10).
- Talmud Torah 1:6 remains `volume_route_confirmed_page_pending`.
- Beit Habechirah 4:1 and Avadim 1:1 remain volume-route-only.
- The title-leaf inspection confirms the HebrewBooks reproduction route but does not close the exact printed edition/colophon identity.
- No full PDF was downloaded; no full-file SHA-256, extracted text hash, or bounding-box extraction was created. No passage was imported, no dataset split changed, and no source received SFT/LoRA authorization.

## 11. Bibliographic metadata cross-check — volume I, part 1 — 31 December 2026

### New evidence

The Commons file record for HebrewBooks item 39979 provides several distinct fields that must not be conflated:

- Its visible file-description date is **1900**.
- The same record describes volume I as a later mechanical reprint sourced from HebrewBooks because the original Internet Archive Warsaw–Vilna scan lacks volume I.
- The embedded PDF metadata reports short title **"משנה תורה - מדע - אהבה"**, image title **"ID 39979 - Available for FREE at www.hebrewbooks.org"**, and keywords **"ורשה"** and **"תרמא"**.
- An independent shared Jewish-books bibliography lists **"מדע אהבה (ורשה תרמ״א)"** among Mishneh Torah editions, while also listing a separate **"מדע אהבה זמנים (ורשה תרמ״א)"** entry. The scan's own short title aligns with the former catalog wording, but this is a bibliographic lead, not a verified colophon match.

Evidence links:
- Commons file record and source/reprint description: https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf
- Shared Jewish-books bibliography, "משנה תורה להרמב״ם": https://wiki.jewishbooks.org.il/mediawiki/wiki/משנה_תורה_להרמב%22ם

### Assessment

The metadata supplies a plausible lead that the underlying Warsaw print represented by HebrewBooks item 39979 may be the **מדע ואהבה, ורשה תרמ״א** edition. It does not yet prove that identification: Commons' file-description date (1900) and embedded keyword (תרמ״א) are not equivalent evidence, and the viewed HebrewBooks reproduction leaf does not provide a complete original printer's colophon. The HebrewBooks page itself remains inaccessible to this inspection route, and the full PDF could not be downloaded.

**Decision:** update only the bibliographic lead; keep exact edition identity pending. Do not label the edition verified, do not infer that a 1900 reprint itself is the original Warsaw 1881 impression, and do not clear any digital/editorial layer or training right based on this metadata.

### Talmud Torah 1:6 — narrower, but still incomplete, page bracket

- Wikisource's page record for PDF page 50 identifies the beginning of Hilkhot Talmud Torah, chapter 1.
- The page record for PDF page 70 identifies Hilkhot Talmud Torah, chapter 7, followed by Hilkhot Avodah Zarah.
- The expected passage therefore lies within the intervening portion of this volume, but these two endpoints do not identify its exact scan page. PDF page 51 remains a redlink in the current Wikisource index, and the direct page/image route did not yield an independently inspectable page image.
- No specific page or column is assigned to Talmud Torah 1:6. The status remains `volume_route_confirmed_page_pending`.

Evidence links:
- Wikisource PDF page 50: https://en.wikisource.org/wiki/Page:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/50
- Wikisource PDF page 70: https://en.wikisource.org/wiki/Page:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/70
- Wikisource index: https://en.wikisource.org/wiki/Index:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf

### Status preserved

- `training_authorized=false`
- `dataset_imported=false`
- `source_text_hash=not_created`
- No scan PDF SHA-256, extracted-text hash, page/column bounding boxes, or source-text bundle was created.
- No dataset split, blind set, model weights, or production branch was changed.

## 12. Independent Warsaw 1881 catalogue record and exact chapter-start image check — 31 December 2026

### Independent catalogue record: Russian State Library / Center for Jewish Art

A separate institutional catalogue record was found for the first part of Mishneh Torah:

- Center for Jewish Art object **43030** identifies the item as **Moses ben Maimon, Mishneh Torah, Helek rishon (Warsaw, 1881)**.
- The catalogue identifies the printer as **Orgelbrand, Samuel ben Chaim, Printing House in Warsaw / Orgelbrand, Sons of Samuel ben Chaim, Printing House in Warsaw**.
- It identifies the holding collection as the Russian State Library, Schneersohn Library, shelfmark **Ш 7/117, 4087-И**.
- The record links to Russian State Library catalogue record **006704302**.
- The CJA catalogue lists **one image**, classified as a **title-page** photograph credited to the Russian State Library / Schneersohn Library (photographed in 2013).

Catalogue links:
- CJA item 43030: https://cja.huji.ac.il/browser.php?id=43030&mode=set
- Russian State Library record: https://search.rsl.ru/en/record/006704302
- CJA object tree showing parts I–III (objects 43030, 43029, 43028): https://cja.huji.ac.il/?f=object&id=400&mode=treefriend

### What this establishes — and what it does not

This is an independent institutional bibliographic anchor for a Warsaw 1881 first part and its printing house. It strengthens the lead that the HebrewBooks 39979 scan metadata (short title "משנה תורה - מדע - אהבה", keywords "ורשה" / "תרמא") may represent the same Warsaw 1881 edition family.

However:
- The CJA/RSL title-page photograph could not be opened through the present inspection route: CJA served a verification interstitial and the RSL record was inaccessible to the browser tool.
- No visual side-by-side comparison was therefore made between the CJA/RSL title page and HebrewBooks item 39979's scanned title leaf.
- The CJA record establishes a catalogue description, not that the CJA/RSL physical copy is the exact copy scanned by HebrewBooks.
- No independent full scan, scan hash, or rights statement for the CJA/RSL photograph was obtained.

**Decision:** mark the Warsaw 1881 / Orgelbrand bibliographic identification as independently corroborated at the catalogue-record level, but keep the exact identity of HebrewBooks item 39979 and its title-leaf match pending. Do not change source approval or training permission.

### Talmud Torah 1:6 — confirmed chapter-start image and page numbering

The Wikisource Page record for the scan's physical PDF page **50** was opened from the Commons file-usage link, and its linked Commons page image was visually inspected.

- PDF page 50 visibly shows printed folio **35** at the top.
- The same image shows the end of Hilkhot De'ot, then the heading **הלכות תלמוד תורה**, **פרק ראשון**, and the beginning of the first halakhah.
- The Wikisource page record text identifies that same sequence: Hilkhot Torah Study, Chapter One, followed by the opening numeral/text of the first halakhah.
- The page's "Next page" link points to Page 51, but that target is a redlink / unavailable page record. It did not yield an independently inspectable page image.

Evidence:
- Page 50 transcription/record: https://en.wikisource.org/wiki/Page:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/50
- Page 50 Commons image is linked from that record: https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/page50-500px-משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf.jpg
- Commons file-usage list includes the available transcribed page 50 and page 70 records: https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf

The page numbering distinction matters: **PDF page 50 is printed folio 35**, not printed folio 50. It is a chapter-start locator only. Page 51 is still unavailable, and no specific page/column for **Talmud Torah 1:6** is established. The prior status therefore remains volume_route_confirmed_page_pending.

### Status preserved

- training_authorized=false
- dataset_imported=false
- source_text_hash=not_created
- No full PDF, scan hash, extracted base-text, or bounding-box extraction was produced.
- No source record was promoted; no dataset, split, blind set, weights, or production branch was changed.

## 13. Exact scan page found for Talmud Torah 1:6 — Hebrew Wikisource page record and page image — 31 December 2026

### Discovery and mapping

The earlier search treated the English Wikisource page 51 as unavailable and did not find the Hebrew Wikisource page record. A direct lookup on **he.wikisource.org** located the exact record:

- Hebrew Wikisource page: https://he.wikisource.org/wiki/עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/51
- Its page transcription contains the sequence for Hilkhot Talmud Torah, chapter 1, halakhot 3–7, including halakhah **ו׳**.
- The linked Commons scan image for PDF page 51 was opened and visually inspected: https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/page51-500px-משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf.jpg
- The scan image clearly displays printed folio **36** and the running header **מדע, הלכות תלמוד תורה פ״א**. Thus the physical-page mapping is **PDF page 51 / printed folio 36**.
- The page record itself is marked **not proofread**. Its text therefore remains a locator/transcription aid, not a certified character-level transcript.

### Corrected status and limits

This supersedes the earlier note that PDF page 51 was an unavailable redlink. That limitation applied to the English Wikisource page record / earlier inspection route; the corresponding Hebrew Wikisource page record is accessible.

- **Page location:** found — PDF p.51 / printed folio 36.
- **Passage locator:** the Hebrew page transcription places Talmud Torah 1:6 on this page.
- **Textual verification:** not yet closed. The page is not proofread, and a high-resolution side-by-side character check of the Rambam base-text column has not been completed.
- **Layer separation:** not yet closed. The page visibly contains commentary material in separate areas; no geometric bounding boxes or extraction method have been prepared.
- **Rights / edition identity:** still pending. The independent Warsaw 1881 / Orgelbrand catalogue lead does not yet prove HebrewBooks item 39979 is the identical copy or edition state.

Use the cautious source status `scan_page_located_text_layer_unverified` for this individual locator. Do not mark the Rambam source approved or training-authorized.

### Preserved controls

- `training_authorized=false`
- `dataset_imported=false`
- `source_text_hash=not_created`
- No text was extracted into the SFT corpus, no dataset split changed, and no blind file was accessed.
- No training run or model-weight update occurred; no production or main-branch change occurred.

## 14. Transcription-to-edition comparison and separate license layers — Talmud Torah 1:6 — 31 December 2026

### Page 51 / printed folio 36: located, with a transcription caveat

The Hebrew Wikisource page record for PDF page 51 is now directly accessible:
- Page record: https://he.wikisource.org/wiki/עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/51
- Scan image: https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/page51-500px-משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf.jpg
- The image shows printed page **36** and the heading **מדע, הלכות תלמוד תורה פ״א**.
- The page transcription has an explicit line headed with **ו** and the passage beginning **מאימתי אביו חייב ללמדו תורה**. The same page record continues with the next halakhah.
- The separate Wikisource chapter transcription labels the corresponding passage **הלכה ו** and reproduces the same wording as the page transcription: https://he.wikisource.org/wiki/רמב%22ם_הלכות_תלמוד_תורה_א_ו
- The page-level transcription is explicitly marked **לא עבר הגהה**. Therefore it confirms a useful locator and a candidate reading, but it is not a verified diplomatic transcription of the scan.

### Textual and numbering variation against another digital text

The Mechon Mamre presentation gives a different reading and numbering for the parallel passage: it labels the paragraph **ז [ו]** and begins **מאימתיי מתחיל אביו ללמדו תורה**; it also renders the next words as **ופסוק ראשון מפרשת שמע**, rather than the Warsaw-page transcription's **ושמע ישראל**. The Mechon Mamre chapter view is here: https://new.mechon-mamre.org/i/1301.htm

This is recorded as a real source/version discrepancy, not silently normalized. The exact difference may reflect version, edition, or numbering conventions; the present evidence does not establish which reading is original to a particular manuscript tradition. The Warsaw page's own printed numbering is **ו**, and its wording is retained only as a candidate pending direct character-level verification from the page image.

### Separate digital-text and scan rights layers

- Commons identifies the underlying PDF scan as Public Domain / Public Domain Mark 1.0 and describes the first-volume file as a later mechanical reprint sourced from HebrewBooks item 39979. See: https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf
- The Hebrew Wikisource page transcription is separately marked Creative Commons Attribution-ShareAlike 4.0 and is not proofread. That transcription license must not be conflated with the Commons scan's PDM mark.
- For any future corpus candidate, do not copy the Wikisource transcription into the training dataset. The base text would have to be independently and deterministically transcribed from the scan, checked against the printed page, and geometrically separated from commentary columns. The underlying scan/edition rights and source provenance still require their own clearance.

### Current decision

- Exact locator: **found** — PDF page 51 / printed folio 36.
- Edition-level text status: **not yet exact-character verified**; unproofread OCR/transcription cannot close this gate.
- Main-text/commentary separation: **pending**; the image includes multiple text regions and no bounding boxes have been set.
- Edition identity: Warsaw 1881 / Orgelbrand is supported by independent catalogue evidence, but HebrewBooks item 39979 has not been visually matched to that institutional title page.
- Rights: Commons scan-level PDM is a positive indication, not a substitute for exact edition and layer provenance; the Wiki transcription's CC BY-SA license remains a separate layer.
- `training_authorized=false`; `dataset_imported=false`; `source_text_hash=not_created`.
- No training execution, weight update, blind-file access, data-split change, main/production edit, or merge occurred.

## 15. Internet Archive scan metadata audit — volumes III and IV — 31 December 2026

### Volume III — Commons / Internet Archive item sefermishnehtora038800

Commons file: https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_שלישי.pdf
Internet Archive item: https://archive.org/details/sefermishnehtora038800

Metadata retrieved from the Internet Archive item page:
- Identifies the item as volume 3 (v.3), publication date 1900, Hebrew language, publisher field **Vilna: Bi-defus ve-hotsa'at Rozenkrantz u-Shriftzetser**.
- Collection/contributor: University of Illinois Urbana-Champaign; call number **Q. 296.02 M85m1900**; OCLC record **1084817754**.
- IA page count: **852**; Commons PDF page count: **850**. Treat the two-page offset as unresolved until page-index alignment is independently checked.
- IA notes: **no copyright page found**, **no table-of-contents pages found**, and some content is affected by narrow inner margins; some physical pages are wavy.
- IA indicates ABBYY FineReader 11.0 OCR at 350 ppi. Its OCR Search Text and Page Numbers JSON download links exist on the item page, but direct retrieval of those files was unavailable to this inspection route. No OCR content or page-number JSON was therefore used.
- Commons marks the PDF Public Domain / Public Domain Mark 1.0. This is a scan-level declaration; it does not by itself clear a separately generated OCR file or editorial transcription layer.

### Volume IV — Commons / Internet Archive item sefermishnehtora048800

Commons file: https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf
Internet Archive item: https://archive.org/details/sefermishnehtora048800

Metadata retrieved from the Internet Archive item page:
- Identifies the item as volume 4 (v.4), publication date 1900, Hebrew language, same publisher field **Vilna: Bi-defus ve-hotsa'at Rozenkrantz u-Shriftzetser**.
- Collection/contributor: University of Illinois Urbana-Champaign; call number **Q. 296.02 M85m1900**; OCLC record **1084817754**.
- IA page count: **906**; Commons PDF page count: **904**. Treat the two-page offset as unresolved until page-index alignment is independently checked.
- IA notes: **no copyright page found**, **no table-of-contents pages found**, and some text is skewed in the physical copy. IA also records a PDF degradation flag (`invalid-jp2-headers`).
- IA indicates ABBYY FineReader 11.0 OCR at 350 ppi. The OCR Search Text and Page Numbers JSON files are listed but could not be retrieved in the current inspection route. No OCR content or page-number JSON was used.
- Commons marks the PDF Public Domain / Public Domain Mark 1.0. This remains a scan-level metadata indication, not independent clearance of a later OCR or editorial data layer.

### Consequences for the two remaining passage candidates

- Beit Habechirah 4:1 (volume III) remains **volume-route only**. No exact PDF page, printed folio, or text column is assigned.
- Avadim 1:1 (volume IV) remains **volume-route only**. No exact PDF page, printed folio, or text column is assigned.
- The Commons PDFs are large (81.28 MB and 95.8 MB) and have multiple classic commentaries. The IA metadata confirms physical-scan quality issues and missing bibliographic leaves/contents. Therefore the project must not infer a page by volume position, rely on OCR-only hits, or assume a simple one-to-one relationship between IA page indices and Commons PDF page numbers.
- A viable next pass needs exact PDF page-index reconciliation, a visually inspected full page image for each target, and clear bounding boxes for the Rambam base text versus commentaries and marginalia. The relevant title page/colophon and a source-specific layer-rights record are also still required.

### Preserved controls

- No PDF was downloaded locally; no scan SHA-256 or extracted-text hash was calculated.
- No OCR text was incorporated, no source text was added to JSONL, and no dataset split was changed.
- Both passages remain unauthorized for SFT/LoRA. No training run, weight update, blind access, main/production edit, or merge occurred.

## 16. Internet Archive BookReader metadata and OCR-access route — volumes III and IV — 31 December 2026

### Additional item-level metadata verified from the live IA detail pages

Volume III item: https://archive.org/details/sefermishnehtora038800
- The IA record identifies volume 3, publication date 1900, publisher field **Vilna: Bi-defus ve-hotsa'at Rozenkrants u-Shriftzetser**, collection University of Illinois Urbana-Champaign, barcode **30112039363400**, call number **Q. 296.02 M85m1900**, OCLC **1084817754**, and IA identifier `sefermishnehtora038800`.
- It records ABBYY FineReader 11.0 OCR and `Page_number_confidence=100`; physical pagination restarts with each section. The IA item counts **852** pages, while the Commons PDF has **850** pages.
- IA notes: no copyright page and no table of contents were found; some content is affected by narrow inner margins and some physical pages are wavy.

Volume IV item: https://archive.org/details/sefermishnehtora048800
- The IA record identifies volume 4, publication date 1900, the same publisher field, University of Illinois collection, barcode **30112042193539**, call number **Q. 296.02 M85m1900**, OCLC **1084817754**, and IA identifier `sefermishnehtora048800`.
- It records ABBYY FineReader 11.0 OCR and `Page_number_confidence=100`; physical pagination restarts with each section. IA counts **906** pages, while the Commons PDF has **904** pages.
- IA notes: no copyright page and no table of contents were found; some content has narrow inner margins, some text is skewed, and the IA record includes `Pdf_degraded=invalid-jp2-headers`.

### Available machine-readable route, and current retrieval result

The live IA detail pages list the following per-item derivatives: ABBYY GZ, CHOCR, HOCR, Full Text, OCR Page Index, OCR Search Text, and Page Numbers JSON. The BookReader page also exposes an experimental book-search API documented at https://doc-tools.readthedocs.io/en/ia-test-gsod/experimental-book-apis.html; it is designed to return page hits, matching snippets, and physical coordinates, while the page-image API can return a scan leaf.

Direct access to the OCR Search Text, Page Numbers JSON, the BookReader search endpoint, and the original Commons PDFs failed in the current inspection environment. Consequently, this pass did **not** obtain or parse the OCR, the page-number JSON, the page coordinates, or any page images from volumes III/IV. The IA `Page_number_confidence=100` field is an aggregate metadata signal; it is not a page-level proof for either target passage.

The Hebrew Wikisource index pages for volumes III and IV list page links, but sampled early page links (PDF pages 1, 7 and 21) resolve as redlinks rather than usable transcribed scan pages. No page-level OCR from those indices was used.

### Exact mapping outcome — unchanged

- **Beit Habechirah 4:1 (volume III):** remains volume-route only; no PDF leaf, printed folio, or text-column coordinates assigned.
- **Avadim 1:1 (volume IV):** remains volume-route only; no PDF leaf, printed folio, or text-column coordinates assigned.
- The two-page discrepancy between the IA page counts and Commons PDF page counts must be reconciled before transferring any IA leaf number to a Commons PDF page index.
- Because both IA records say the printed pagination restarts by section, an OCR result must be recorded with both the physical scan leaf and printed folio/section context; printed folio alone is not a unique page key.

### Next retrieval step

Obtain the IA derivative files (especially the item-specific `*_hocr_searchtext.txt.gz` / `*_hocr.html` and `*_page_numbers.json`) from a network route that can access the Archive downloads, then run text search only as a locator. Every hit still requires visual comparison against a high-resolution scan page and explicit separation of the Rambam body text from commentary and marginalia. Until then, do not infer or populate page numbers.

### Preserved controls

- No OCR text, derivative files, or scan pages were imported into the SFT corpus.
- No full PDF or derivative hash was calculated; no page-number mismatch was resolved.
- No source authorization, dataset split, blind file, training run, model weight, production branch, or main branch was changed.

## 17. Visual confirmation of both remaining Rambam passages — volumes III and IV — 31 December 2026

### A. Beit Habechirah 4:1 — visually matched

- IA item: `sefermishnehtora038800` (volume III).
- `scandata.xml` maps `leafNum=219` to printed page **9**, `pageType=Normal`, `addToAccessFormats=true`, `handSide=LEFT`.
- The scan image visibly shows the running header **עבודה, הלכות בית הבחירה פ״ד**, the centered chapter heading **פרק רביעי**, and the beginning of the Rambam's main-text column marked **א** with the opening **אבן היתה בקדש הקדשים במערבו**.
- The target is located in the main Rambam text area, not merely in a side commentary hit. The adjacent commentary columns remain visible and must still be excluded by a documented extraction recipe.
- IA BookReader image (scale 2): https://ia601407.us.archive.org/BookReader/BookReaderImages.php?zip=/31/items/sefermishnehtora038800/sefermishnehtora038800_jp2.zip&file=sefermishnehtora038800_jp2/sefermishnehtora038800_0219.jp2&scale=2&rotate=0&id=sefermishnehtora038800
- Downloaded review image: `rambam-volIII-leaf-0219-print-9.jpg`; 1,420 × 2,124 pixels; 723,049 bytes; SHA-256 `154981379246042b08938a34714c52f4c87e06efbe5d6e0589dd06765d58eaa4`.
- Image was retrieved through the IA BookReader image endpoint and uploaded only as a temporary GitHub Actions artifact for visual review; no OCR text was exported.

### B. Avadim 1:1 — visually matched

- IA item: `sefermishnehtora048800` (volume IV).
- `scandata.xml` maps `leafNum=341` to printed page **61**, `pageType=Normal`, `addToAccessFormats=true`, `handSide=LEFT`.
- The scan image visibly shows the large heading **הלכות עבדים**, the chapter heading **פרק ראשון**, and the opening of the Rambam's main-text column marked **א**: **עבד עברי האמור בתורה זה ישראלי שמכרו אותו בית דין על כרחו**.
- This confirms the target passage is present in the main-text column on the identified printed page; commentary and surrounding marginal material still need to be excluded by deterministic bounding boxes before any extraction.
- IA BookReader image (scale 2): https://ia601504.us.archive.org/BookReader/BookReaderImages.php?zip=/12/items/sefermishnehtora048800/sefermishnehtora048800_jp2.zip&file=sefermishnehtora048800_jp2/sefermishnehtora048800_0341.jp2&scale=2&rotate=0&id=sefermishnehtora048800
- Downloaded review image: `rambam-volIV-leaf-0341-print-61.jpg`; 1,443 × 2,083 pixels; 664,099 bytes; SHA-256 `3c3cc3984a1a4b06a547fbd2046c1e9fc9dc5178f928c93e89c08167c1c0f8d8`.
- Image was retrieved through the IA BookReader image endpoint and uploaded only as a temporary GitHub Actions artifact for visual review; no OCR text was exported.

### False-positive reconciliation

- The earlier fuzzy candidates in volume III at printed pages 15 and 17 were visually inspected and rejected: their main-text areas are later chapters (chapters 7 and 8), not Beit Habechirah 4:1. Their token hits were caused by nearby/commentary text and must not be treated as passage locations.
- The earlier volume-IV fuzzy candidate at printed page 183 was visually inspected and rejected: its running header and main text are in Hilkhot Melachim, not Hilkhot Avadim.
- The separate multi-token ranking surfaced the correct surrounding sections, but the final passage location is accepted only because the exact scan images were visually checked against the printed header, chapter, halakhah marker and opening wording.

### Technical mapping correction

- The compressed hOCR page-index row count and `scandata.xml` leaf count match exactly for each relevant volume: volume III 858/858; volume IV 906/906.
- The page-index row is zero-based and aligns with the same `leafNum` in `scandata.xml`; do **not** add one when resolving an hOCR row to an IA leaf.
- The earlier fuzzy report's provisional `row_index + 1` leaf assumption was incorrect. This has been corrected in the interpretation of the scan results. The confirmed locations here use the official `scandata.xml` `leafNum` mapping.
- IA physical leaf numbers are not PDF page numbers. The two confirmed keys for the audit are **IA leaf 219 / printed page 9** and **IA leaf 341 / printed page 61**. Do not infer a Commons PDF page index without a separate explicit page-index reconciliation.

### Updated source-specific status

| Passage | Scan location | Visual page match | Exact text extraction | Rights / edition clearance |
|---|---|---|---|---|
| Beit Habechirah 4:1 | Vol III, IA leaf 219 / printed p.9 | Confirmed | Pending | Pending |
| Avadim 1:1 | Vol IV, IA leaf 341 / printed p.61 | Confirmed | Pending | Pending |

These two sub-locators may now be marked `visual_page_match_confirmed`, but the source set remains `candidate_scan_only_pending_edition_and_layer_audit`. Neither passage is approved for corpus inclusion or training.

### Preserved controls

- `training_authorized=false`; `dataset_imported=false`; `source_text_hash=not_created`.
- No OCR transcription, extracted passage, or source text was added to any dataset split.
- No model training, LoRA execution, model-weight change, blind-data access, main/production edit, or merge occurred.

## 18. Main-text spatial masks from page-specific hOCR — 31 December 2026

Both visually confirmed page images now have proposed word-box masks derived from the IA hOCR geometry. The process downloads the full hOCR derivative into memory because IA rejects HTTP `Range` requests, slices only the page byte range selected by `_hocr_pageindex.json.gz`, and exports only line/word bounding boxes. No OCR/source words are included in the reports or artifacts.

### A. Beit Habechirah 4:1 — volume III, leaf 219 / printed page 9

- hOCR page bounds: `[0, 0, 2840, 4248]`; review image: 1420 × 2124 pixels (coordinate scale 2:1).
- Proposed main-text region in hOCR coordinates: `[900, 1370, 2120, 3360]`.
- Word-center inclusion rule: center of word bbox must lie within the region; minimum word-box height: **35 hOCR pixels**.
- Selected geometry: **237 word boxes across 33 OCR lines**. Aggregate candidate word-box union: `[819, 1378, 2197, 3357]` (whole word boxes can extend slightly beyond the center-selection rectangle).
- Visual review of the word-box overlay shows the selected boxes following the central Rambam text column. The small inset `Hasagot HaRa'avad` note is not selected by the large-word-height filter; side commentary columns remain outside the selected center region.
- The right boundary was narrowed after reviewing an earlier overlay: the first wider rectangle included a few edge words from the adjacent commentary column. The final region ends at x=2120.
- Geometry source digests: hOCR file SHA-256 `94317b23ec04a2b3fd98a0d6e8f98abd72aa8ab8c72ca427479760e779ed1b5a`; page fragment SHA-256 `42cd576260bfe22ce6517e43c7cf25a50e4a86e48863c7b54bf3d6b170458ac8`; page-index SHA-256 `42b1dff63c6c6be3f0da00e8caf20805439a93b29c09d974824e1226db1ad65e`.
- Latest region mask artifact from run `53023755324`: artifact `18354187306`, ZIP SHA-256 `1c472e795ab3ee94ab84068da04da6069b882c8a28b040981b30caa406baa1d2`. The volume-III job completed successfully.

### B. Avadim 1:1 — volume IV, leaf 341 / printed page 61

- hOCR page bounds: `[0, 0, 2886, 4165]`; review image: 1443 × 2083 pixels (coordinate scale 2:1).
- Proposed main-text region in hOCR coordinates: `[860, 1150, 2045, 2190]`.
- Word-center inclusion rule: center of word bbox must lie within the region; minimum word-box height: **35 hOCR pixels**.
- Selected geometry: **135 word boxes across 15 OCR lines**. Aggregate candidate word-box union: `[866, 1155, 2042, 2186]`.
- Visual review of the word-box overlay shows the central Rambam text column beginning with halakhah א, without the left/right commentary columns. The bottom boundary lies before the following halakhah ב line.
- Geometry source digests: hOCR file SHA-256 `3f5b77a91f87b5e6d869f6c76375d0143cdc43f4f9a0eccf7cd48f5062ae3130`; page fragment SHA-256 `a53133c43ef4dbab3293724007582ba1e344c90f97124d564c3bf7f235a9e86b`; page-index SHA-256 `9d8f58116993d0c4028aa7b2bcc693fbcd0d3137c8675ad4ee3a9e47baab047b`.
- Completed geometry/line-layout artifact from run `53023368519`: artifact `18354336258`, ZIP SHA-256 `bc1cc5be38a76e179f555e38e54c6d428e313ebd9ec958d6238ad2fc4466a969`. It contains the identical volume-IV region definition, 135 selected word boxes and 15 selected OCR lines. A later re-run of the combined workflow remained active for this volume when this entry was written; the earlier artifact is the successful evidence used here.

### Extraction readiness and limits

- These are **candidate spatial masks**, not extracted text and not yet a source-approved transcription. They identify the large-print central text column using a fixed page bbox plus a word-height threshold; they are not a fully semantic OCR classifier.
- The hOCR page word matching did not identify the expected opening words, even when testing both logical and visually reversed Hebrew token order. This is recorded as an OCR text-recognition limitation; it does not invalidate the visually confirmed page location or the spatial boxes.
- The word-box overlays were visually checked against the scan images. The page-image/word-box coordinate scale is 2:1 for both pages.
- Exact character transcription, deterministic treatment of any remaining interleaved notes, edition/colophon identity, and source-specific rights remain pending. Do not use these masks as permission to ingest the scanned page.
- No OCR words, source text, or extracted passages were included in workflow artifacts, source manifests, or the SFT dataset. `training_authorized=false`; `dataset_imported=false`; `source_text_hash=not_created`.


## 19. Read-only Hebrew OCR spot-check — 31 December 2026

A local OCR engine was tested as an alternative to the Internet Archive hOCR text layer. Tesseract **5.5.0** is installed in the research runtime with the Hebrew (heb) traineddata. The test used enlarged, contrast-adjusted crops from the two already-reviewed scan images. It did not create a source transcript, OCR artifact, source-text hash, or dataset input.

| Passage | Printed reference used for spot-check | Compared OCR tokens | Same token positions | Exact matching prefix | Result |
|---|---|---:|---:|---:|---|
| Beit Habechirah 4:1, Vol III / p.9 | Wikisource page's **print** text (the page itself is marked unreviewed) | 46 | 43/46 (93.5%) | 29 tokens | Strong opening-sequence corroboration; later OCR errors remain |
| Avadim 1:1, Vol IV / p.61 | Wikisource page's **print** text; additionally cross-checked against the Daat transcription | 50 | 49/50 (98.0%) | 1 token before the single OCR misread | Strong opening-sequence corroboration; visual scan review resolves the one OCR misread |

Important interpretation:
- These percentages are positional token-agreement in the limited opening samples after punctuation/marker normalization. They are **not** full-page accuracy, character error rate, word error rate, or proof that all 237 / 135 candidate boxes are correctly classified.
- On Vol IV, Tesseract misread one word in the opening phrase; enlargement of the original scan visibly confirms the printed reading. This is an OCR correction by image inspection, not permission to substitute OCR text for the scan.
- The Vol III test shows a coherent beginning and high agreement, but the later OCR output is noisier. Exact character-by-character transcription of the complete halakhah and all word-level exclusions remain pending.
- The diagnostic OCR was run on rectangular crops. It therefore does not validate the candidate word-mask as a semantic classifier, and it does not establish deterministic exclusion of every interleaved commentary note.
- The Wikisource page for Beit Habechirah is explicitly marked unreviewed. The Avadim opening also agrees with the separate Daat text. These are textual comparison aids only; no source license or training permission is inferred from their availability.

Controls remain unchanged: no OCR text or source text was exported or committed; no source-text hash was created; no source entered the dataset; no training, LoRA, weight change, blind-set access, main/production edit, or merge occurred. Both passages remain exact_character_transcription_verified=false, commentary_separation_fully_verified=false, and training_authorized=false.


## 20. Revision-2 word-box filtering — commentary and next-halakhah exclusions

A second visual pass inspected the selected word boxes themselves, rather than only the enclosing rectangular crop. It found contamination in the first geometry masks and produced revision-2 filtered line selections.

### A. Beit Habechirah 4:1 — volume III / printed p.9

- Original candidate: 237 boxes / 33 hOCR lines.
- Visual review identified the HaRaavad heading/note fragments on hOCR lines **95, 99 and 101**. These are now excluded.
- The following halakhah begins at hOCR line **108** and continues through the lower selected lines; lines **108-112 and 114-121** are excluded from this halakhah-א mask.
- Retained lines: **75-85 and 102-107**.
- Revision-2 geometry: **112 word boxes / 17 lines**, filtered union [819,1378,2197,2463].
- The remaining word-box count is below the 118 tokens in the comparison print transcription. This is a coverage gap, not a claim that exactly six particular words are missing; tokenization and hOCR word segmentation can differ. The passage therefore remains incomplete and not exact-transcription-verified.

### B. Avadim 1:1 — volume IV / printed p.61

- Original candidate: 135 boxes / 15 hOCR lines.
- hOCR line **52** contains the start of the following halakhah ב and is now excluded.
- Retained lines: **38-51**.
- Revision-2 geometry: **126 word boxes / 14 lines**, filtered union [866,1155,2039,2109].
- The new overlay ends before the following halakhah. Exact full-text transcription and rights/edition checks remain pending.

### Validation and limits

- The canonical region map and validator now require these revision-2 counts, unions, included line indexes and excluded line indexes. The previous 237/33 and 135/15 figures are historical, superseded candidate masks and must not be treated as the active filtered result.
- The exclusions are based on visual review of the scan/overlay. They reduce known contamination but do not establish complete semantic classification or full exact transcription.
- OCR remains a diagnostic only. No raw OCR or source text has been committed, hashed, or imported.
- All controls remain unchanged: no dataset import, training, LoRA, weight change, blind data access, main/production edit, or merge. Both passages remain pending rights/edition and exact-text gates.


## 21. Revision-2 validation CI — 31 December 2026

- The revision-2 region map and validator were pushed on the research branch. The validation workflow run [53026549396](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026549396) completed successfully.
- Job `validate-region-map`: success. Both Python compilation and the step “Validate region map and preservation of training gates” passed.
- The earlier run [53026544157](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026544157) was cancelled during rapid sequential updates; it is superseded by the successful run above.
- This validates the metadata, revision-2 line-index filters, counts/unions and false safety flags. It does not prove exact source transcription, commentary classification beyond the visual exclusions, edition identity, or rights.
- No OCR/source text, dataset import, SFT/LoRA, weight change, blind data access, main/production edit, or merge occurred.


## 22. Per-line geometry checks — 31 December 2026

The geometry map now records a compact geometry-only summary for every retained hOCR line: line index, selected word-box count and the union of the selected word-box rectangles. No OCR text is present in these summaries.

- Beit Habechirah 4:1: 17 retained lines; their individual word-box counts sum to **112**, and their per-line unions recompute the overall union [819,1378,2197,2463].
- Avadim 1:1: 14 retained lines; their counts sum to **126**, and their per-line unions recompute [866,1155,2039,2109].
- The validator now checks each line summary, validates its bbox, verifies that its center lies within the declared region, confirms exact line-index ordering, recomputes the total count, and recomputes the overall union.
- The expanded validator CI [run 53027090100](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53027090100) completed successfully. Python compilation and the full map/gate validation both passed.
- This is stronger internal consistency/reproducibility for the geometry map, not full transcription or rights approval. No source text was retained or imported; training/LoRA/weights, blind data, main, production and merge remain untouched.


## 23. Full revision-2 line-crop OCR diagnostics and alternative-model availability — 31 December 2026

### Existing local Tesseract baseline

A read-only per-line diagnostic was run on the exact revision-2 line selections, using Tesseract 5.5.0 with the locally installed `heb` model. Each selected line was cropped from the reviewed scan using the geometry-only word-box union, enlarged 3×, contrast-adjusted, and read with LSTM / PSM 13. Raw OCR and reference passages remained in temporary local diagnostics; neither was committed or imported.

For comparison, the recognized lines were concatenated in selected hOCR line order. Both sides were normalized to Hebrew letters only (punctuation, whitespace and other marks removed), then compared by Levenshtein character edits:

| Passage | OCR Hebrew characters | Reference Hebrew characters | Edit distance | Diagnostic edit ratio |
|---|---:|---:|---:|---:|
| Beit Habechirah 4:1, Vol III / p.9 | 447 | 483 | 56 | 11.6% |
| Avadim 1:1, Vol IV / p.61 | 435 | 480 | 59 | 12.3% |

The references were the Daat print transcriptions for these Rambam passages:
- [Beit Habechirah, chapter 4](https://daat.ac.il/he-il/toshba/rambam/avoda/bet-habhira/bet-habehira4.htm?printview=true)
- [Avadim, chapter 1](https://daat.ac.il/he-il/toshba/rambam/kinyan/avadim/avadim1.htm?printview=true)

These figures are **diagnostic edit ratios, not certified CER/WER**: they are based on a limited, geometry-selected set of lines, include residual marginal/line artefacts recognized as Hebrew characters, and do not independently prove the Daat text's exact agreement with every character of the scanned edition. They do show that the current local OCR output is not ready for exact-text acceptance. The earlier opening-sample agreements recorded in section 19 cover only a short excerpt and do not override this full-mask diagnostic.

### Alternative model review

The Hugging Face model cards and files were reviewed without importing any model or source text:
- `HeOCR/heocr-tess-oldprint` v1.2: Hebrew historical-print Tesseract model, Apache-2.0 weights; model SHA-256 `a60a51ca5764d02b632d43dde2dd04dd307d4e055f44eab098a5daca2c927ebf`. The current v1.2 card says held-out evaluation is pending; the older v1.1 evaluation cannot be carried over to v1.2.
- `HeOCR/heocr-tess-oldprint-r8b`: Apache-2.0; model SHA-256 `8cb22dbeb195c3c0ffbe9c66cf956d8c2052d3b1c4a872234a85c975c4526117`. The card describes it as square-script printed Hebrew, explicitly not Rashi script, and says whole-page accuracy has not been measured. Its scan examples also warn of degradation on small, dark, grainy print.
- `HeOCR/heocr-reader-literature`: Apache-2.0 ONNX line reader for older printed Hebrew; no published held-out result, and faded/worn print is a stated weakness.
- `moshe-kraft/Soncino_Mini`: not adopted. Its model card carries modified OpenRAIL-M use restrictions; its hosted Space was sleeping and exposed no callable MCP endpoint. No remote inference was run and no page image was uploaded to a third-party inference service.

The v1.2 model file could not be downloaded to the local research runtime because the runtime could not resolve `huggingface.co` (DNS failure). No paid Hugging Face sandbox/job or external GPU service was started. Thus none of the alternative models has yet been run against these two target images.

### State and next test

The revision-2 geometry remains the active candidate map, with 112 boxes / 17 lines for Beit Habechirah and 126 boxes / 14 lines for Avadim. Exact character transcription, deterministic exclusion of all commentary fragments, edition/colophon identification, and source rights remain pending. Both passages remain `training_authorized=false`. No OCR/source text or source-text hash was committed; no dataset import, SFT/LoRA, weight change, blind data access, main/production edit, or merge occurred.

The next efficient OCR test is to make the locally obtainable HeOCR historical-print weights available in the research runtime (or select another locally accessible model) and repeat the exact same line-crop comparison. Do not promote these pages to training until exact text, layout separation, edition and rights gates are independently closed.


## 24. Edition-level MARC corroboration for volumes III and IV — 31 December 2026

A direct MARC record was opened for both Internet Archive identifiers:
- `ia:sefermishnehtora038800` (volume III): https://openlibrary.org/show-records/ia:sefermishnehtora038800
- `ia:sefermishnehtora048800` (volume IV): https://openlibrary.org/show-records/ia:sefermishnehtora048800

Both MARC pages expose the same edition-level bibliographic record:
- 008: `900530s1900 li` — publication year 1900; place code `li`.
- 035: `(OCoLC)ocm77310533` — source-edition OCLC **77310533**.
- 245: *Sefer Mishneh Torah: hu ha-yad ha-hazakah*; the expanded title describes the work with its commentaries and references the earlier Vienna and Dihrenfurt printing and additional matter described in a second title page.
- 260: Vilna; printed/published by Rozenkrants and Shriftzetser; 1900.
- 300: **4 volumes, 35 cm**.

This is materially stronger than the generic Commons file date: it is a catalogue record tied directly to each IA identifier and supplies the bibliographic imprint, four-volume extent and source-edition OCLC number. The IA item page itself also identifies volume IV as `v.4`, gives the same 1900 Vilna publisher, and links the source edition to OCLC 77310533. It separately lists `1084817754` under its `external-identifier` field; that identifier should not be confused with the MARC 035 source-edition number 77310533.

### What is and is not closed

- **Bibliographic edition identity:** corroborated at catalogue level for both IA volumes III and IV as the same four-volume Vilna 1900 Rozenkrants–Shriftzetser edition.
- **Physical title page / colophon:** still not visually confirmed. The Commons first-page preview of volume IV shows the bound cover, not an imprint or colophon. The IA item notes say that no copyright page and no contents pages were found; they do not say that the title page itself is absent. The actual title/colophon leaf therefore remains to be located in the physical scan.
- **Scan rights:** Commons records continue to mark the scan Public Domain / Public Domain Mark 1.0. This remains a scan-level status; it does not authorize use of separately produced OCR/editorial layers or prove that every commentary component is separable.
- **Text and layout:** no change; the two passage masks remain revision 2 and exact transcription/commentary separation are still pending.

Accordingly, update the edition field to `catalogue_identified_title_page_unverified`, not `edition_unknown` and not `title_page_verified`. Keep `training_authorized=false` and `dataset_imported=false`. No source text or OCR was imported, no source-text hash created, and no training/LoRA/weight update, blind access, main/production edit or merge occurred.


## 25. Visual title-page confirmation in both scanned volumes — 31 December 2026

The first leaves of the two Commons PDFs were inspected as page images, not inferred from the catalog record. Both volumes contain the printed title page at **PDF page 7**.

### Volume III — `sefermishnehtora038800`
- Commons file: [Warsaw–Vilna Mishneh Torah, volume III](https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_שלישי.pdf)
- Page image: [PDF page 7](https://thumb.wikimedia.org/wikipedia/commons/thumb/5/59/משנה_תורה_דפוס_ווארשא-ווילנא_כרך_שלישי.pdf/page7-960px-משנה_תורה_דפוס_ווארשא-ווילנא_כרך_שלישי.pdf.jpg)
- The image visibly presents the Hebrew title `משנה תורה`, `היד החזקה`, the author attribution to רבינו משה בר מימון ז״ל, and **חלק ג׳**. The lower imprint is bilingual and identifies **Wilna / וילנא**, the Rozenkrantz–Shriftzetser printing house, and **1900**.

### Volume IV — `sefermishnehtora048800`
- Commons file: [Warsaw–Vilna Mishneh Torah, volume IV](https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf)
- Page image: [PDF page 7](https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b7/משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf/page7-960px-משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf.jpg)
- The image visibly presents the same title and author attribution, **חלק ד׳**, and the same Vilna / Rozenkrantz–Shriftzetser imprint with **1900**.

### First-leaf sequence and reconciliation

For volume IV, the preceding scanned leaves inspected were: the bound cover (PDF p.1), University of Illinois bookplate (p.2), blank leaf (p.3), Internet Archive digitization sheet (p.4), library date slip (p.5), blank leaf (p.6), and the printed title page (p.7). Volume III's inspected sequence likewise places the printed title page at p.7; its preceding pages include the binding/ownership and digitization leaves, not a competing imprint.

This visually confirms the edition-level MARC identification in section 24 for both exact scanned volumes. The prior edition state `catalogue_identified_title_page_unverified` is superseded by **`edition_and_title_page_visually_confirmed`** for volumes III and IV. The imprint is consistent with the MARC 260 field: Vilna, Rozenkrants and Shriftzetser, 1900; the source-edition OCLC remains 77310533.

### Remaining separate gates

- Title-page and bibliographic identity are now closed for these two scanned volumes; this does not certify every textual page or resolve the exact text transcription.
- The scan's Commons Public Domain / PDM 1.0 designation remains scan-level evidence. The actual extract considered for use must still be limited to Rambam's base text; all commentaries, marginalia, editorial additions and independently licensed layers remain excluded or pending.
- Revision-2 page masks remain candidates only: Beit Habechirah 4:1 = 112 boxes / 17 lines; Avadim 1:1 = 126 boxes / 14 lines. Exact transcription and deterministic commentary separation are still not approved.
- Both passage records remain `training_authorized=false`; no dataset import, OCR/source text export, source-text hash, training, LoRA, weight update, blind-data access, main/production change or merge occurred.


## 26. Structured title-page evidence and CI guard — 31 December 2026

The geometry-only region map now stores structured edition evidence for each passage record:
- title page PDF page number (7);
- title/author identity and the relevant part designation (III / IV);
- Vilna, Rozenkrantz & Shriftzetser, 1900;
- source-edition OCLC 77310533;
- direct links to the Commons file page and the visually inspected title-page image;
- separate rights state `scan_level_pdm_only_pending_text_layer_review`.

The validator now requires the title-page visual-review flag, page number, part designation, identical bibliographic imprint, source-edition OCLC, HTTPS evidence links, and the still-pending text-layer rights status. This guards against silently regressing the edition state or accidentally treating scan-level PDM as a general training authorization.

GitHub Actions run [53029990754](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53029990754) completed successfully:
- Python validator compilation: success.
- Structured title-page evidence and preserved training-gate validation: success.

The run validates metadata consistency and safety-control values; it does not prove exact passage transcription, full commentary exclusion, or separate digital-layer rights. Both passage records remain `training_authorized=false`; no text or OCR was exported, hashed, imported, or trained on. No LoRA or weight change, blind-set access, main/production edit, or merge occurred.


## 27. Independent halakhah-boundary cross-check — 31 December 2026

A discrepancy between a stale local experimental mask and the canonical revision-2 mask was reviewed against the printed page layout and a chapter-level Rambam text reference.

### Beit Habechirah 4:1 — volume III / printed p.9

- The target record is **halakhah א**.
- Retained hOCR lines 102-107 complete the target passage; the comparison text places the target's concluding sentence before the next halakhah.
- hOCR line **108** begins the next halakhah ב sequence; lines 108-112 and 114-121 are therefore excluded from the target. The one missing index in the range has no selected word boxes.
- Canonical revision-2 retained lines remain **75-85 and 102-107**, totaling 112 word boxes / 17 lines.
- The earlier local-only experiment `refine_masks.py` excluded lines 102-108 and retained 109-121. Its derivative `III-refined-selected.png` therefore crossed into the next halakhah and is obsolete; do not use it or restore that line selection.

Reference used for this boundary comparison: [Rambam, Beit Habechirah 4](https://rambam.alhatorah.org/Full/Beit_HaBechirah/4.1). It is used only to distinguish the end of halakhah א from the start of halakhah ב, not as a training source.

### Avadim 1:1 — volume IV / printed p.61

- The target is halakhah א; the visual boundary check confirms hOCR line **52** starts halakhah ב.
- Canonical revision-2 retained lines remain **38-51**, totaling 126 word boxes / 14 lines; line 52 remains excluded.

### Structured controls

The region map now records `halakhah_boundary_review` separately for both sources, including target halakhah number, visual/cross-text review flags, next-halakhah starting line, exclusion state, and comparison reference URL. The validator requires these fields and exact boundary line numbers. This does not certify exact text or commentary separation outside the reviewed boundary.

No source/OCR text was exported, hashed or imported. Both sources remain `training_authorized=false`; no SFT/LoRA/weight update, blind-data access, main/production edit or merge occurred.


## 28. Boundary-aware region-map CI — passed

The boundary-aware map and validator completed GitHub Actions run [53030764844](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53030764844) successfully:
- validator Python compilation — success;
- title-page/edition evidence validation — success;
- both boundary-review records and next-halakhah start indexes — success;
- geometry totals, per-line unions and included/excluded line indexes — success;
- training/data/weights/blind/main/production/merge safety flags remained false — success.

The successful workflow validates the map's declared metadata and safety constraints. It is not an exact-text acceptance result or a source-rights approval.


## 29. Focused local Tesseract preprocessing/PSM micro-test — 31 December 2026

After the larger 186-job preprocessing matrix exceeded the local execution limit, a reduced test was run on four representative revision-2 line crops:
- volume III, hOCR lines 76 and 83;
- volume IV, hOCR lines 39 and 45.

Each crop was read with Tesseract 5.5.0 / stock `heb` using PSM 6, 11 and 13, both as the existing grayscale crop and after global Otsu thresholding. Twelve reads were completed in approximately 4.2 seconds for the initial two-line sample; the expanded four-line sample completed in approximately 9.4 seconds. Temporary outputs remain local and were not committed.

Findings:
- **Vol III:** PSM 13 produced the cleanest line-shaped output on both tested lines. PSM 6 added unrelated lower/adjacent fragments; PSM 11 frequently split the line into fragments. Otsu thresholding did not improve the PSM 13 output.
- **Vol IV:** PSM 6, 11 and 13 were nearly identical on the tested lines. Otsu produced no consistent improvement and changed one initial character on one sample.
- No preprocessing or page-segmentation setting demonstrated a reliable improvement over the existing line-level PSM 13 baseline. Therefore no OCR configuration change is promoted.
- This was a four-line qualitative micro-test only; it is not a new CER/WER measurement, and it does not change the full-mask diagnostic ratios in section 23.

Decision: retain line-level PSM 13 and the existing revision-2 geometry. Do not claim OCR quality improvement. The next meaningful comparison requires a locally accessible historical-print model or a separately curated, exact line-level reference set. No raw OCR or source text was exported, hashed, committed, or imported. No training, LoRA, weight update, blind access, main/production edit, or merge occurred.


## 30. Search for matching Rambam pages in the public HeOCR line-pair dataset — 31 December 2026

Reviewed the public dataset [HeOCR/hebrew-print-line-pairs](https://huggingface.co/datasets/HeOCR/hebrew-print-line-pairs), including its README, dataset schema, per-row provenance fields, and the `lines100_ia_commons` configuration (33,007 rows).

The dataset README says this configuration contains public-domain Hebrew books from Internet Archive/Wikimedia Commons, with labels aligned to Hebrew Wikisource; each row carries source, edition, attribution, source URL, licence and a rights-evidence record. The released dataset and row labels are CC BY-SA 4.0; scan-image status and transcription status remain separate per row.

Exact metadata filters returned:
- `משנה תורה דפוס ווארשא-ווילנא כרך ראשון 1.pdf`: **2,224 rows**. This is volume I, part 1 — not either current target page.
- `משנה תורה דפוס ווארשא-ווילנא כרך שלישי.pdf`: **0 rows**.
- `משנה תורה דפוס ווארשא-ווילנא כרך רביעי.pdf`: **0 rows**.
- `משנה תורה דפוס ווארשא-ווילנא כרך ראשון 2.pdf`: **0 rows** in this configuration.

The separate `lines100_vilna` configuration is explicitly the Vilna Romm Talmud (1880-1886), not the Warsaw–Vilna Mishneh Torah set. It is not a substitute for the Rambam pages and must not be mixed into their source record.

### Decision

No existing HeOCR line pair was located for the exact volume III / IV scan sources. Do not import or substitute the volume-I rows or Talmud rows into either target passage. They may be considered a separate, separately rights-reviewed source later, but the dataset's CC BY-SA 4.0 label and per-row provenance still require the project's own compatibility review before training.

This search did not access any blind split or private evaluation material. No OCR/source text was downloaded or committed, no row imported, no source hash created, and no SFT/LoRA/weight update, main/production edit, or merge occurred. Both Rambam records remain `training_authorized=false`.


## 31. Deterministic geometry-only review crop generator — 31 December 2026

Added `lab/training_data/generate_rambam_review_crops.py`. It consumes:
1. the canonical geometry-only region map;
2. page reports produced by `map_rambam_maintext_regions.py`;
3. the exact reviewed scan images.

For each page it verifies image SHA-256 and dimensions, hOCR full-file/page-fragment/page-index digests, IA leaf and printed-page identity, false source-review and global safety gates, line inclusion order, each retained line's word-box count and bbox union, the full word-box count, and the overall geometry union. Only after those checks does it crop the selected lines. The output manifest records crop bboxes and SHA-256 values; no OCR/source text is read or emitted.

### Local smoke test

The script was run against the two actual reviewed scan images and the existing hOCR geometry reports, using a local minimal metadata fixture carrying the canonical map fields and line summaries:
- Beit Habechirah: **112 word boxes / 17 line crops**.
- Avadim: **126 word boxes / 14 line crops**.
- All source image hashes, hOCR digests, per-line counts/unions and overall unions passed. The output manifest's OCR/text export, data import, training, weight, blind, main, production and merge controls all remained false.

The local fixture was used because the canonical map was not mounted as a local file during this run; the real canonical map itself remains in the Git branch and is independently checked by the CI validator. The generator is designed to consume that exact map at runtime.

GitHub Actions [run 53033517739](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53033517739) passed. The workflow now compiles both the validator and the crop generator, then validates the canonical region map and safety gates.

### Invocation

Install Pillow, generate the two geometry reports with `map_rambam_maintext_regions.py`, then run:

```bash
python -m pip install Pillow
python lab/training_data/generate_rambam_review_crops.py \
  --region-map lab/training_data/RAMBAM_MAIN_TEXT_REGION_MAP_2026-12-31.json \
  --vol-iii-report /path/to/vol-iii-geometry-report.json \
  --vol-iv-report /path/to/vol-iv-geometry-report.json \
  --vol-iii-image /path/to/rambam-volIII-leaf-0219-print-9.jpg \
  --vol-iv-image /path/to/rambam-volIV-leaf-0341-print-61.jpg \
  --output-dir /path/to/rambam-review-crops
```

The generated files are review crops only, not source text or training examples. This step does not approve the passages for ingestion. Exact transcription, complete commentary separation and text-layer rights remain pending; no dataset import, SFT/LoRA/weight update, blind-data access, main/production change or merge occurred.
