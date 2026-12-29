# Orach Chaim source metadata cross-check — 2026-12-29

## Decision

The Lemberg 1893 Orach Chaim text remains an **evaluation candidate only**. Its edition metadata is now understood more precisely, but the exact link between the digital text's NLI source record and the Commons scan's NLI source record is unresolved. Do not freeze an OCR hold-out or claim scan/text identity yet.

## Two distinct Sefaria versionTitle strings

The official pinned Sefaria export index entry uses the machine index string without a colon:

`Maginei Eretz Shulchan Aruch Orach Chaim, Lemberg, 1893`

The JSON payload metadata uses the display/version string with a colon:

`Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893`

An independently maintained GitHub repository, `matanpaul/lean-shulchan-aruch`, documents this distinction in `tools/corpus.py`: it removes the colon when constructing the export URL, then validates the downloaded payload's title, colon-bearing versionTitle, language `he`, and license `Public Domain`. Its source guard pins the raw Orach Chaim JSON SHA-256 as:

`43674e34511a5634e5fdbdf6d4ed13d53c1873e4ad3cab7ebc7f1feb89fc62d7`

That repository also keeps a compressed copy `source/oc.json.gz`. I did not download or independently recompute this raw hash in this environment, so it remains a corroborating external checksum, not a locally verified result.

## NLI source identifiers: unresolved relationship

Three identifiers appear in the provenance chain:

1. **Sefaria version source:** the Sefaria export project records the NLI source URL with legacy identifier `NNL_ALEPH002084080`. The current NLI site redirects this to record `NNL_ALEPH990020840800205171`, displayed as `זה שולחן הטהור`. The current record states Public Domain and includes a subject tag for Shulchan Arukh, Orach Chayim.
2. **Related NLI record:** the current NLI page links a separate record titled `מגיני ארץ`, now `NNL_ALEPH990020976370205171`. Its current usage terms say copyright applies and no usage license is granted. This is a separate related catalogue record; it is not proof that the Sefaria text itself has those terms.
3. **Commons scan source:** the Commons scan description identifies a Sefaria scan of NLI legacy identifier `NNL_ALEPH001157672`, and describes the scanned object as a Jerusalem 1958–1961 mechanical reprint of the Lemberg 1893 edition. Commons marks the scan Public Domain / PDM 1.0. The current NLI catalogue target for this legacy ID was not independently resolved in this audit.

The current evidence does not establish whether these are alternate records for the same physical copy, related copies, or distinct bibliographic objects. Keep the exact scan-to-text source relationship `pending`. Do not transfer a license statement from one NLI record to another.

## Scan/text page anchor

The Commons PDF is a 325-page scan (1,620 × 2,435 pixels). The inspected page image corresponding to Wikisource PDF page 51 visibly contains several columns and commentary regions. Wikisource page 51 labels the content as Orach Chaim siman 25 and the printed page number 23, but its page transcription is marked unproofread and is not Hebrew ground truth. Page 50 and page 52 provide adjacent location context only.

Thus the anchor `PDF page 51 → Siman 25 / printed page 23` is useful for navigation, not yet a line-level scan-to-text alignment.

## Downloader changes

Updated `tools/fetch_orach_chaim_reference.py`:

- Separate exact `INDEX_VERSION_TITLE` (without colon) from exact `PAYLOAD_VERSION_TITLE` (with colon).
- Validate each JSON payload's `title`, `versionTitle`, `language`, and `license` before writing it.
- Record each payload's `versionSource`, exact metadata, and SHA-256 in the local-only manifest.
- Keep downloaded source texts outside Git and keep all training/page-alignment approvals false.

Added tests for both versionTitle forms, exact edition filtering, known Git blob SHA, missing index URLs, payload metadata success, and rejection of an incorrect versionTitle/license.

## Validation

Local command:
`python -m unittest discover -s lab/research_horizontal/tests -v`

Result: **7 tests passed**. These are offline unit tests only. The live index, all 14 JSON payloads, raw source hash, page alignment, and OCR scores were not verified in this runtime.

## Boundaries and next step

- No training approval, SFT/LoRA permission, evaluation-holdout freeze, or OCR accuracy claim is created.
- No model training, GPU, paid cloud, application code, production branch, `torah-lab-stage-c`, train/test data, weights, or central progress report was changed.
- Next: run the corrected dry-run and download utility in a network-enabled local environment. Verify all 14 JSON metadata records and hashes; compare the base text and commentaries with the third-party normalized mirror; then resolve the three NLI identifiers and align selected scan regions manually before any OCR scoring.
