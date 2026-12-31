# Bava Metzia 27a — Duke / Internet Archive Vilna–Romm 1882 scan review
**Date:** 31 December 2026  
**Scope:** Locate the exact printed folio for the pending Bava Metzia 27a:1 candidate. This review does not approve training use.

## 1. Exact item identified

- Internet Archive identifier: `talmudbavliimkol161unse`
- Item URL: https://archive.org/details/talmudbavliimkol161unse
- Bibliographic description: Talmud Bavli, Vilna, Romm, 1882; volume 16, Bava Metzia.
- Contributor / scanning context in IA metadata: Duke University Libraries; Durham scan center.
- IA BookReader manifest server: `ia800902.us.archive.org`
- BookReader identifies 636 image leaves. The item metadata lists a 638-page PDF and a 334,825,475-byte PDF file. The PDF and full JP2 ZIP were not downloaded.
- The page-image work below used only a narrow set of BookReader derivatives, not a full-volume image download.

## 2. Page/folio map — visually verified

The IA page-number sidecar contains 636 entries but no usable printed page labels. OCR-derived page text is noisy and was not accepted as evidence of the folio mapping.

Instead, original scan images were requested for leaves 59–63 and inspected visually. The headers establish the following sequence:

| BookReader leaf | Printed header/number observed | Interpretation |
|---:|---|---|
| 59 | כ״ו | Daf 26 |
| 60 | 52 | Following side/page in the scan's running pagination |
| 61 | כ״ז | Daf 27, first side in page order |
| 62 | 54 | Following side/page; daf 27's next side |
| 63 | כ״ח | Daf 28 |

**Located folio:** Bava Metzia 27a is BookReader leaf **61**, image file `talmudbavliimkol161unse_0061.jp2`. The immediately following side is leaf **62**, file `talmudbavliimkol161unse_0062.jp2`, with printed running page number 54.

This assignment uses the visible daf-number sequence and the scan's page order; it does not rely on OCR. The folio markers on neighboring leaves (26, 27, 28) bracket the identified leaf. No text was transcribed in this exercise and no character-level comparison with the pending `27a:1` source segment has yet been completed.

### Integrity data for the visual checks

The following are JPEG previews returned by the BookReader image endpoint at `scale=2`, not original JP2 masters:

| Leaf | Preview size | Dimensions | SHA-256 |
|---:|---:|---:|---|
| 59 | 747,409 bytes | 1634×2584 | `907cff08265f6e2e00d497cd0f3920bdfe392c5c708dcae317b975ef747c1b04` |
| 60 | 708,151 bytes | 1634×2584 | `fbe0f414e1147966624142e3561df3be2ec3e6cc51d34255bfd96536e7fd1198` |
| 61 | 817,783 bytes | 1634×2584 | `12c7e054ac1ca63f06a71f3c8dea713a40456649041f06f6221803e23c6caa12` |
| 62 | 759,210 bytes | 1634×2584 | `39c6b54bf02286dd8c63521a98858c5364238a0c04e7bb0a4371a76601196a5d` |
| 63 | 779,220 bytes | 1634×2584 | `f9986e5bf4aa7b29761193e4bcb2e658f807be86fbe1373bfebda5e10f3bb60b` |

## 3. Retrieval tests and their limits

- Official BookReader JSIA manifest: successful; provides the 636-leaf manifest and page-indexed image paths. Workflow [53026644954](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026644954).
- IA page-number JSON sidecar: downloaded, but all page labels were blank. Workflow [53026058830](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026058830).
- IA full-text endpoint: returned HTTP 200 but its backend failed with `IncompleteRead`; no folio mapping was derived. Workflow [53026773064](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026773064).
- Per-page DjVu XML OCR locator: 96 page requests (indices 35–130) returned HTTP 200; text was used only to narrow the scan range and was not treated as a source transcript. Workflow [53026912723](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026912723).
- Visual strip leaves 64–74: successful; revealed the alternating daf-number/running-page-number convention and that leaf 65 is כ״ט, correcting the initial range assumption. Workflow [53027425456](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53027425456).
- Corrected visual strip leaves 59–63: successful; verifies the sequence כ״ו → כ״ז → כ״ח and the target leaf 61. Workflow [53027849068](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53027849068).

## 4. Rights and attribution — unresolved

- The exact IA item metadata does not expose an affirmative rights statement or license field for this scan.
- The item identifies Duke University Libraries as contributor/scanning context, but this alone does not prove the library owns the underlying text or has granted an AI-training license.
- Duke's general website permission policy distinguishes non-commercial study/research from commercial use and other reproduction, and asks for advance permission for the latter when its policy applies. This is not a specific rights ruling for this exact Internet Archive item. The scan's hosting on IA does not itself establish a license.
- The 1882 publication date is bibliographic evidence, not a complete rights determination for the digital scan, provenance, or any added layers. No rights status has been inferred from other Duke items, other IA collections, or SourceLibrary's distinct derivatives.
- No outreach was sent. A rights-holder request has not been authorized by the user.

## 5. Decision and next blocker

- `folio_27a_scan_leaf=61`: **located by visual header sequence**.
- `folio_27b_scan_leaf=62`: identified as the following side in page order.
- Exact edition-to-source-text alignment and character-level collation of Bava Metzia 27a:1: **pending**.
- Digital scan rights / commercial AI-training permission and exact required attribution: **pending**.
- `training_authorized=false`
- `dataset_imported=false`
- `model_weights_changed=false`

**Do not import this item into SFT.** The next source task is a narrowly scoped collation of the specific 27a:1 passage against the visible leaf 61 print, followed by a separate documented rights decision. The existing Wikisource record and its pending CC BY-SA decision remain unchanged; identifying this alternate print witness does not clear the Koren layer or any ShareAlike obligation.

## 6. Global execution controls

The blind quality gate remains closed: 6 Memory wins, 2 Baseline wins, 12 ties; paired mean +0.20; 95% CI [−0.05, +0.45]. No training, LoRA, weight update, Blind/Test access, production change, or merge was performed.


## 7. Exact 27a:1 text anchor — visually matched — 31 December 2026

### Source-version control

Sefaria's reference page identifies the selected version as **Wikisource Talmud Bavli**, source `he.wikisource.org`, with license **CC-BY-SA**. The Hebrew segment shown for Bava Metzia 27a:1 is:

`בלוקח מן התגר אבל בלוקח מבעל הבית חייב להחזיר וכן תני תנא קמיה דרב נחמן ל"ש אלא בלוקח מן התגר אבל בלוקח מבעל הבית חייב להחזיר`

The string is 125 Hebrew/Latin characters including spaces and the abbreviation quote. Its SHA-256 is exactly:

`86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`

This is the same SHA-256 already preserved in the source-rights record. The Sefaria page's version, source and license metadata are cited separately; the source string was used only as a collation reference.

### Scan comparison

- The opened BookReader JPEG preview for leaf 61 (1634×2584, `scale=2`) displays the complete 27a:1 segment in the large central Gemara text column near the top of the page.
- Visual line sequence matches: `בלוקח מן התגר ... וכן תני תנא קמיה דרב נחמן ... ל"ש אלא בלוקח מן התגר ... חייב להחזיר`. The next printed text begins the following segment, `א"ל רב נחמן`.
- Scan preview SHA-256: `12c7e054ac1ca63f06a71f3c8dea713a40456649041f06f6221803e23c6caa12`.
- The page marker and neighboring daf headers independently bracket the location: leaf 59 = כו, leaf 61 = כז, leaf 63 = כח.
- The match was made by visual inspection of the original BookReader scan preview, not by accepting OCR as source text. No OCR output was turned into a transcript.
- This closes the **folio/page-location and exact passage-anchor** part of the task. It does not create a new independent transcription of the 1882 scan or establish digital-scan rights.

### Rights review — latest

- Internet Archive's official rights guidance says it does not guarantee the copyright status of collection items or the information supplied on their item/collection pages; users must ensure their use is lawful. It explains that an uploader may provide a rights statement or a `licenseurl`; no such per-item license/rights field was found in the inspected metadata for this exact record.
- Duke's general Permission & Attribution page applies to materials on Duke Libraries websites and distinguishes non-commercial website use from commercial uses requiring advance permission. It is not, by itself, a license statement attached to this Internet Archive item.
- Duke's Rubenstein rights guidance says it does not require permission for materials labeled public domain/no copyright, but that if Duke owns copyright interests, a contract may be needed; where Duke does not own the copyright, the user must identify the relevant rights holder. The specific IA item has not been matched to a Duke item-level rights declaration or a specific rights statement.
- The 1882 publication date is relevant bibliographic evidence but is not substituted for an item-level scan rights record or a jurisdiction-specific determination. The parent IA collection's PDM label and the separate NLI Romm PD catalog record have not been proven to apply one-to-one to this exact Duke IA volume.
- No rights-holder inquiry was sent and no written permission was received.

### Decision

| Check | Status |
|---|---|
| Exact volume and edition identification | Verified |
| Daf 27a page location | Visually verified — BookReader leaf 61 |
| Exact 27a:1 segment visually matched | <strong>Verified</strong> |
| Existing source SHA-256 reproduced | Verified |
| Independent scan transcription created | No |
| Individual IA scan rights / attribution | Pending |
| Commercial AI training / weight-update permission | Not established |

The existing Wikisource record remains `pending`; its CC-BY-SA and Koren segmentation/punctuation issues have not been resolved. The Duke/Romm scan candidate remains **pending rights**; `training_authorized=false`, `dataset_imported=false`, `model_weights_changed=false`. Do not promote or import it.

### Official references

- Sefaria exact reference/version: https://www.sefaria.org/Bava_Metzia.27a.1?lang=bi&vhe=hebrew%7CWikisource_Talmud_Bavli
- Internet Archive rights guidance: https://archivesupport.zendesk.com/hc/en-us/articles/360014759692-Rights
- Internet Archive metadata guidance for `licenseurl`: https://internetarchive.readthedocs.io/en/stable/metadata.html
- Duke Permission & Attribution: https://library.duke.edu/about/reuse-attribution
- Duke Rubenstein citations, permissions & copyright: https://library.duke.edu/rubenstein/research/citations-and-permissions
