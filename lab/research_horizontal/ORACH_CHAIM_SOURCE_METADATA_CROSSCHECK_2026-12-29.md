# Orach Chaim source metadata cross-check — corrected 2026-12-29

## Decision

The exact Sefaria text-source catalogue record has now been resolved. The previous note that conflated it with similarly named NLI records was incorrect and is superseded by this report.

The Hebrew base text remains an **evaluation candidate only**. Its exact source NLI record is currently marked Public Domain — Free Use. The Commons scan is also marked Public Domain / PDM 1.0. However, the catalogue identity of the physical scan and the digital text's source record has not been proved to refer to the exact same physical copy, and page-to-text alignment remains pending.

## Exact Sefaria text-source NLI record

Sefaria's source metadata points to legacy NLI identifier `NNL_ALEPH002084080`. The current NLI system page is:

https://www.nli.org.il/he/books/NNL_ALEPH990020840800205171/NLI

The current record is titled **זה שולחן הטהור**. Its catalogue tags include the Shulchan Arukh, Orach Chayim. The NLI page states:

- Usage terms: **Public Domain – Free Use**.
- The item is not subject to copyright in Israel and can be used for any lawful purpose, including commercial use.
- The page still notes that users must check for additional legal restrictions.

This confirms the usage claim for the exact digital text-source record. It supersedes the earlier statement that this exact record had restrictive terms. Other NLI records with similar titles/description strings are distinct catalogue entries and must not be conflated with this legacy source record.

NLI page checked 2026-12-29: https://www.nli.org.il/he/books/NNL_ALEPH990020840800205171/NLI

## Commons scan record

The Commons file `שולחן ערוך אורח חיים חלק ראשון.pdf` records the scanned item as a Jerusalem 1958–1961 mechanical reprint of the Lemberg 1893 edition, scanned by Sefaria from legacy NLI identifier `NNL_ALEPH001157672`.

Commons records:
- 325 pages, 1,620 × 2,435 pixels, 110.45 MB.
- Public Domain; Creative Commons Public Domain Mark 1.0.
- Commons-reported SHA-1: `8a44ff43bfcc1b2b3e3bcc1f07e099bf91fd58fd`.

Source: https://commons.wikimedia.org/wiki/File:שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf

The Commons source identifier `NNL_ALEPH001157672` is different from Sefaria's digital-text source identifier `NNL_ALEPH002084080`. Both records' respective rights statements are now clear, but the exact physical-copy relationship is not. Keep `scan_text_copy_identity = pending` until the catalog records or the physical title pages establish it.

## Independent raw JSON SHA-256 pin

A separate public repository, `matanpaul/lean-shulchan-aruch`, pins the raw, uncompressed Sefaria Orach Chayim JSON response in `tools/corpus.py`:

`43674e34511a5634e5fdbdf6d4ed13d53c1873e4ad3cab7ebc7f1feb89fc62d7`

The repository's current main branch points to commit `7850b1b2c4e2b8a931f136272da532404e4410bc`. Its code downloads the exact Lemberg 1893 export URL, calculates SHA-256 over the raw response bytes, and checks the payload title, colon-bearing versionTitle, Hebrew language and Public Domain license. The repository also retains a compressed source copy.

This is an **external digest pin**. It has not yet been recomputed here because the current environment cannot fetch the original GCS object or decompress the external binary mirror. The retrieval utility now checks the downloaded base JSON against this pin; if the digest differs, it stops instead of silently accepting changed content. Do not treat this pin as locally verified until that download check succeeds.

Repository source:
https://github.com/matanpaul/lean-shulchan-aruch/blob/7850b1b2c4e2b8a931f136272da532404e4410bc/tools/corpus.py

## Updated downloader

`tools/fetch_orach_chaim_reference.py` now checks:
1. Pinned Sefaria Export commit and exact `books.json` Git blob.
2. The 14 exact-version Hebrew records and their JSON URLs.
3. Each downloaded payload's exact title, versionTitle, language and Public Domain license.
4. The base Shulchan Arukh JSON SHA-256 against the independent pin above.
5. SHA-256 and source metadata for every downloaded text in the local-only manifest.

The 13 commentary JSON files receive metadata validation and their own recorded digest, but no independent digest pin was found for them. Downloaded text remains local-only; no training approval is created.

## Current status

- Exact Sefaria text-source NLI record and its Public Domain – Free Use usage terms: **verified from current NLI page**.
- Commons scan page and PDM 1.0 label: **verified**.
- Independent raw JSON SHA-256 pin: **found in external source code; not locally recomputed**.
- Exact physical-copy identity between the Commons scan and the Sefaria text source: **pending**.
- Download of all 14 current JSON payloads: **pending network access**.
- Page-to-segment alignment, model overlap audit, OCR hold-out freeze and CER/WER: **not performed**.
- No training, GPU or paid cloud use; no changes to stage-c, production code, weights, train/test data or central progress report.


## Offline verification run — 2026-12-29

The exact committed downloader and test contents were copied into a temporary local verification folder. The following command was run:

`python -m unittest discover -s /tmp/ocr-verify/lab/research_horizontal/tests -v`

Result: **10 tests passed**. The verified cases cover the Git blob header, exact index selection, rejection of incomplete/missing-URL records, edition metadata validation, the pinned base JSON SHA-256 acceptance/rejection paths, and the fact that commentary files are not compared against the base-text pin.

The local files' Git blob SHA-1 values were also calculated and matched the exact remote GitHub blobs:
- downloader: `0dcf84a5cc4c87220bd9ab2d465a62593d1283bd`
- unit tests: `66b529e8757ba0dcb7e857d9d01b573f55e201d2`

The CLI `--help` command also completed successfully. No live source download was attempted in this verification; DNS/network access remains the blocker. Therefore no downloaded bytes, locally recomputed base JSON SHA-256, page alignment, or OCR score is claimed.


## Targeted section retrieval route

Sefaria's current Texts v3 API documentation states that a request can select one exact edition with `version=language|versionTitle`, and that `fill_in_missing_segments=0` prevents missing sections from being filled from another version. This provides a smaller first retrieval to align a printed page before downloading the entire 14-record export.

Documented sample target for this project:
- Ref: `Shulchan_Arukh,_Orach_Chayim.25`
- Exact version: `hebrew|Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893`
- `fill_in_missing_segments=0`
- API documentation: https://developers.sefaria.org/reference/get-v3-texts

The API request itself could not be fetched by this runtime. No API response, section text bytes, or response hash is claimed. If retrieved locally, preserve the returned versionTitle, versionSource, license and raw response SHA-256, and do not treat a single siman as the complete export or as a training permission.


## Physical scan image review

The Commons cover preview and PDF page 51 thumbnail were visually inspected through the Commons/Wikisource rendering. The cover reads `מגיני ארץ / שולחן ערוך אורח חיים / חלק ראשון / ירושלים`; page 51 is a dense multi-column page with central body text and commentary regions. Wikisource labels it Orach Chaim 25 and printed page 23, but its English text is marked not proofread. This provides a section/page navigation anchor and layout evidence, not verified Hebrew transcript or proof that the scanned physical copy is the same catalogue copy as the Sefaria digital text source.

The browser-rendered page thumbnail could not be downloaded into the local runtime. No scan SHA-256, local crop, OCR, or text-line alignment has been produced.


## Sefaria section text lookup — 2026-12-29

A search-indexed Hebrew page for [Shulchan Arukh, Orach Chayim 25:12](https://www.sefaria.org/Shulchan_Arukh,_Orach_Chayim.25.12?lang=he) now exposes the entire Hebrew siman 25, all 13 seifim. The page's displayed default text includes seifim 12 and 13, which are the candidate segments indicated by the PDF-page-51 Wikisource navigation anchor.

Sefaria's [About view for Orach Chayim 417:1](https://www.sefaria.org/Shulchan_Arukh,_Orach_Chayim.417.1?lang=bi&with=About) confirms the current work-wide version: **Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893**; source NLI; digitization Sefaria; license Public Domain.

Important boundary: the section text was obtained from a search-indexed default browser page, not from the version-parameterized API or the raw JSON export. No source payload bytes or local SHA-256 were received. Treat it as an exact-version candidate for manual sample alignment, not as file-level provenance closure or a frozen OCR reference.
