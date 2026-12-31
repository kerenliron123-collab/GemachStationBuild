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
