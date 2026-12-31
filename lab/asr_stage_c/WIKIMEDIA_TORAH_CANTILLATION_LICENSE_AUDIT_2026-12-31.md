# Wikimedia Torah cantillation — per-file license and reference audit
Date: 31 December 2026
Branch: `torah-ws4-asr-editor-quality-20261230`
Status: `metadata_reviewed_candidate_only_not_training_approved`

## Scope and safety

This audit continues the metadata-only inventory from Stage-C workflow run 52851005819. It reviews the 67 assets tagged CC BY 2.5 and the separate Dovi Samuel series. No audio payload was downloaded, no local SHA-256 was computed, no audio was listened to, no transcript was approved, and no model weights were changed. All assets remain excluded from training and evaluation manifests.

## CC BY 2.5 track — inventory results

- 67 distinct file assets with 67 distinct Commons SHA-1 values.
- 69 Vayavinu mapping rows across 13 index pages.
- 65 Commons uploader labels are `Nevuchadnezzar`; 2 are `Berlowitz`. Uploader, file-page licensor, author and actual reader are separate fields and must not be conflated.
- 29/67 metadata records (43.3%) explicitly say that machine-readable author/source fields are absent and that the uploader/own-work status is assumed from copyright claims. These 29 remain `pending_author_provenance_review`.
- The remaining 38 are not automatically cleared: all 67 still require individual page review and attribution capture.
- Only seven mappings contain explicit verse spans. All seven are on the Bereshit index page under the `Nahum` reader label, and represent the same page-level reading series. They are not seven independent reader sources.

### Seven explicit Bereshit mappings

| Aliyah label | Vayavinu indexed span |
|---|---|
| First | א,א-ב,ג |
| Second | ב,ד-יט |
| Third | ב,כ-ד,כא |
| Fourth | ד,כב-ה,יח |
| Fifth | ה,יט-כו |
| Sixth | ה,א-כד |
| Seventh | ה,כה-ו,ח |

The source page itself warns that customs differ in the division of some aliyot. The indexed sixth span (`ה,א-כד`) overlaps the fifth (`ה,יט-כו`). Preserve the source entries verbatim; do not silently repair, normalize, merge, or infer an alternative range. Reconcile against the audio and a pinned Tanakh edition before accepting references.

### Live Commons page checks

- [Nahum, Bereshit first aliyah](https://commons.wikimedia.org/wiki/File:Aa_Genesis_Bereshit-1_Nahum.oga): the page names Nevuchadnezzar as author and says “Own work”. It offers CC BY 2.5 alongside GFDL and CC BY-SA 3.0, and says the user may select a license. Preserve the exact license option relied upon and the required attribution; do not collapse the alternatives into one license.
- [Berlowitz, Vayyigash third aliyah](https://commons.wikimedia.org/wiki/File:Ak_Genesis_Vayyigash-3_Berlowitz.oga): the page says Berlowitz is the copyright holder/licensor, offers CC BY 2.5 as one option alongside other licenses, and gives attribution to Berlowitz. The source/author fields in the metadata export are unusual (`,עובד'`); retain the exact page attribution rather than inferring a reader identity.

These two live page checks are examples, not a substitute for manual review of all 67 pages. In particular, the 29 records carrying the “assumed based on copyright claims” text remain unresolved.

## Dovi Samuel series — separate CC BY-SA 4.0 lane

Inventory contains ten individual audio assets, all labelled as authored by Dovi / own work and tagged CC BY-SA 4.0. Each has a distinct Commons SHA-1. They form one reader's sequential daily reading series in 1 Samuel, not ten independent speakers or unrelated source collections. Keep all ten in one speaker/source lane when planning train/validation/test splits.

The Vayavinu index uses several non-contiguous ranges in some rows; each span must be retained as a separate span. One notable incompleteness: M05 explicitly gives 1 Samuel 10:17–27, then lists chapters 11 and 12 without verse endpoints. Do not manufacture exact boundaries from chapter labels.

| File | Indexed ranges / notes |
|---|---|
| M01 | 1 Sam 1:1–2:21 |
| M02 | 2:22–36; 3:1–21; 4:1–22 |
| M03 | 5:1–12; 6:1–7:1; 7:2–17 |
| M04 | 8:1–22; 9:1–10:16 |
| M05 | 10:17–27; chapters 11 and 12 are chapter-only in the index details |
| M06 | 13:1–14:45 |
| M07 | 14:46–52; 15:1–35; 16:1–13; 16:14–23 |
| M08 | 17:1–18:5 |
| M09 | 18:6–29; 19:1–24 |
| M10 | 20:1–42 |

### Live Commons check

- [Dovi, Samuel M03](https://commons.wikimedia.org/wiki/File:H_Samuel-M03_Dovi.ogg): the live file page identifies Dovi as author, states “Own work”, and declares CC BY-SA 4.0. It also states attribution and share-alike conditions. This is a live spot-check of M03; the other nine files remain supported by inventory metadata pending individual page review.

Share-alike and model-weight/derivative implications have not been resolved for this project. Do not import or train on this lane until the exact use and redistribution obligations are reviewed and approved.

## Dataset and split implications

- The CC BY 2.5 set can at most contribute seven distinct indexed audio assets with explicit spans in this scan, and all seven are one Bereshit/Nahum reading series; actual recording identity and reference accuracy still require audio review.
- The Dovi set contains ten distinct audio assets, but one author and one sequential 1 Samuel lane. It does not provide 20 independent reader sources and is not a complete standalone blind benchmark.
- The two lanes are Tanakh cantillation. Do not mix them into the Gemara shiur / Daf Yomi spontaneous-speech benchmark.
- Use separate series/speaker grouping to prevent cross-split leakage. The Stage-C test gate still requires at least 20 test clips and 20 distinct recording hashes; no candidate here has been validated against that gate.

## Next gates before any use

1. Individually inspect every selected Commons file page; record exact licensor, author, source, all license options, selected license, attribution text and source-page revision.
2. Only after rights clearance, acquire audio; compute local SHA-256, validate duration/codec, listen to the full file and document recording identity.
3. Reconcile every reference span against the complete audio and one pinned Tanakh text edition. Preserve multiple spans and keep ambiguous references pending.
4. Build split groups by the strongest available speaker/series/source identity; also enforce audio-hash and recording-hash disjointness.
5. Keep `rights_approved=false` and `training_approval=not_approved` until the above gates and explicit project permission pass.

## Evidence links

- [Vayavinu Bereshit index](https://he.wikisource.org/wiki/מקרא_על_פי_המסורה/ויבינו_במקרא/פרשת_בראשית) — states that custom divisions differ and lists the reader-specific verse spans.
- [Nahum Commons file page](https://commons.wikimedia.org/wiki/File:Aa_Genesis_Bereshit-1_Nahum.oga)
- [Berlowitz Commons file page](https://commons.wikimedia.org/wiki/File:Ak_Genesis_Vayyigash-3_Berlowitz.oga)
- [Dovi M03 Commons file page](https://commons.wikimedia.org/wiki/File:H_Samuel-M03_Dovi.ogg)
- Inventory source: Stage-C run 52851005819; metadata artifact SHA-256 `15d81e1c71ff3176cc313a6f853e3f7f87692791b4f0b191374916c113a00b30`.

## Final decision

Both collections remain candidate-only. The CC BY 2.5 set now has a clearer triage: 29 authorship/source records need direct clarification, all 67 still need per-page rights capture, and the seven verse-ranged Bereshit files have a source-index custom-boundary conflict. The Dovi series has stronger author metadata and one live page confirmation, but its CC BY-SA 4.0 obligations and reference completeness still block use. No audio, labels, models or production code changed.