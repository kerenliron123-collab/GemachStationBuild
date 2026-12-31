# Meirushuli — Sefaria exact segment crosswalk (100-candidate pilot)

Date: 31 December 2026  
Branch: `torah-ws4-asr-editor-quality-20261230`  
Workflow: [53032127608](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53032127608) — success  
Artifact: [18356219652](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53032127608/artifacts/18356219652), ZIP SHA-256 `c77b443bc70b7e5cd49d986d0fdd716f22629c7173e637343d3eb2051c20d612`.

## Method

Input: the completed metadata-only Commons/Wikisource crosswalk with 3,298 author-subpage candidate rows. The deterministic sample selected 25 transcript-marker candidates per tractate (Shabbat, Eruvin, Pesachim, Berakhot), one candidate per distinct daf/side page. The mapper parsed the daf, side and Hebrew incipit from each Commons filename, queried the corresponding Sefaria page, and searched the Hebrew Vilna text segments. For every unique incipit hit, it made a separate canonical segment request and checked that this segment itself reported:
- `heVersionTitle=Vilna Edition`
- `heVersionSource` pointing to NLI catalogue item `NNL_ALEPH001300957`
- `heLicense=Public Domain`

The persisted output includes the audio filename/page locator, Commons SHA-1, Sefaria canonical ref, version/license metadata, status flags and SHA-256 of the returned Hebrew segment. It does not persist Hebrew text or audio bytes.

## Results

| Tractate | Candidate pages checked | Exact segment + per-segment PD metadata | Pending |
|---|---:|---:|---:|
| Shabbat | 25 | 24 | 1 |
| Eruvin | 25 | 24 | 1 |
| Pesachim | 25 | 24 | 1 |
| Berakhot | 25 | 20 | 5 |
| **Total** | **100** | **92** | **8** |

- Exact canonical segment + segment-level Public Domain/NLI/Vilna metadata: **92/100 (92%)**.
- Page metadata: all 100 Sefaria page responses were HTTP 200 and carried the Hebrew Vilna Edition/NLI/Public Domain metadata.
- Exact canonical segment requests made: 92.
- No exact incipit match: 6.
- Multiple page segments matched: 2.

This extends the first 20-candidate pilot, which had 18/20 exact segment results. The 100-row result is the controlling aggregate for this sample; do not add pilot rows to it, as the sets overlap.

## Eight pending rows

| Tractate | Candidate filename | Outcome |
|---|---|---|
| Shabbat 80b | `תוס_שבת_8_פ_ב_למימרא_דשיעורא_דר'_יהודה_נפיש.ogg` | No exact incipit match among 2 page segments. |
| Eruvin 3b | `תוס_עירובין_1_ג_ב_כרבנן_דאמרי_כרם_הוי.ogg` | Two matches, segment numbers 19 and 20; no arbitrary choice. |
| Pesachim 44b | `תוס_פסחים_4_מד_ב_לאו_דשרי_בין_השמשות_דידיה.ogg` | No exact incipit match among 14 page segments. |
| Berakhot 50a | `תוס_ברכות_נ_א_אבל_אי_אקדימו_ואזמינו_עלייהו_בדוכתייהו.ogg` | No exact incipit match among 22 page segments. |
| Berakhot 49a | `תוס_ברכות_מט_א_עד_כמה_מזמנין.ogg` | No exact incipit match among 19 page segments. |
| Berakhot 31a | `תוס_ברכות_לא_א_כיון_דאית_ליה_הנאה_מיניה_בעי_ברוכי.ogg` | No exact incipit match among 27 page segments. |
| Berakhot 29b | `תוס_ברכות_כט_ב_הא_-_דאדכר_בתר_שומע_תפלה.ogg` | No exact incipit match among 18 page segments. |
| Berakhot 59b | `תוס_ברכות_נט_ב_הטוב_והמטיב.ogg` | Two matches, segment numbers 16 and 17; no arbitrary choice. |

All eight remain `pending`. Six have no exact normalized incipit substring in the page data returned by Sefaria; two have ambiguous multi-segment matches. A near/fuzzy wording or segment order is not enough to assign a definitive ref. The page-level Vilna/NLI/Public Domain metadata is present for all eight, but no unique segment-level reference was verified for them.

## Approval boundary

This validates a filename-incipit-to-canonical-segment locator and the selected segment's version metadata. It does **not** prove that the full audio reads the selected paragraph verbatim, that it contains no other speech, or that files correspond to independent recording sessions.

- Audio downloaded/listened to by this workflow: 0 / 0.
- Human full-recording or blind alignment reviews: 0.
- Project audio-rights approvals / project training approvals: 0 / 0.
- Train / Validation / Test admissions: 0.
- Model inference / training / weight changes: none.
- Distinct Commons SHA-1 values and distinct daf pages are not proof of independent original recordings.

Commons CC0/Own-work file-page metadata and Sefaria's Public Domain classical text metadata are separate rights layers. No project-side training permission is inferred from this crosswalk.

## Next step

Expand the metadata-only crosswalk to 100 candidates per tractate (up to 400 total), still one candidate per daf/side page. Preserve all eight existing pending statuses unless a separate, deterministic follow-up resolves them. After mapping, prioritize a small set for individual Commons audio-page rights checks, authorized one-file acquisition, local SHA-256, full listening, recording-identity checks and blind human audio/text alignment. Do not populate any split or train weights before those gates pass.
