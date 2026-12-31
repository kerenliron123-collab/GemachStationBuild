# Meirushuli — 390 unique-daf Sefaria mapping audit

Date: 31 December 2026  
Research branch: `torah-ws4-asr-editor-quality-20261230`  
Workflow: [53033294039](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53033294039) — success  
Artifact: [18358920764](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53033294039/artifacts/18358920764), SHA-256 `6065701cc6b1d9ac10ff3a2003bca51de35a69ef26309d9920ba48678b5063de`.

## Verified output integrity

The artifact contains 390 JSONL records and a machine summary. Independent checks of the artifact found:
- 390/390 unique Commons SHA-1 values.
- 390/390 unique Commons audio file titles.
- 390/390 unique Sefaria daf-page refs.
- 360 successful rows have a unique canonical Sefaria segment ref and a non-empty SHA-256 of the returned Hebrew segment.
- No canonical Sefaria segment ref is duplicated among the 360 exact successes.
- **0** successful rows lack the expected per-segment metadata (Hebrew `Vilna Edition`, NLI source catalogue record `NNL_ALEPH001300957`, `Public Domain`).
- No audio or Hebrew text payload was persisted.

Unique file hashes still do not prove independent original recording sessions or different speakers.

## Results

| Tractate | Unique pages queried | Exact segment + per-segment PD metadata | Pending: no match | Pending: ambiguous | Total pending |
|---|---:|---:|---:|---:|---:|
| Shabbat | 100 | 92 | 5 | 3 | 8 |
| Eruvin | 100 | 95 | 4 | 1 | 5 |
| Pesachim | 100 | 98 | 1 | 1 | 2 |
| Berakhot | 90 | 75 | 13 | 2 | 15 |
| **Total** | **390** | **360** | **23** | **7** | **30** |

The Berakhot candidate pool had only 90 distinct pages that passed the current filename parser and minimum-incpit-length rule; the workflow therefore selected 90 there instead of fabricating or repeating ten pages.

## Thirty pending rows

### Shabbat — 8
- No exact phrase match: `תוס_שבת_8_פ_ב_למימרא_דשיעורא_דר'_יהודה_נפיש.ogg` (80b); `תוס_שבת_6_סג_א_וכתוב_עליו_בשני_שיטין_יו"ד_ה"א_מלמעלה_וקדש_למ"ד_למטה.ogg` (63a); `תוס_שבת_19_לה_א_מכלל_דת"ק_סבר_ד"ה_מחללין.ogg` (35a); `תוס_שבת_1_טו_א_לא_סבר_לה_מר_למסמך_אדיקלא.ogg` (15a); `תוס_שבת_10_צא_ב_פחות_מכביצה_אוכלין.ogg` (91b).
- Ambiguous: `תוס_שבת_6_סג_ב_אריג_ותכשיט.ogg` (63b; segments 18 and 20); `תוס_שבת_9_פב_ב_למשמשיה.ogg` (82b; segments 2, 3 and 4); `תוס_שבת_ט_ב_אין_מפסיקין.ogg` (9b; segments 1, 3 and 4).

### Eruvin — 5
- No exact phrase match: `תוס_עירובין_4_מב_ב_כתנאי_הוליכוהו_לעיר_אחרת.ogg` (42b); `תוס_עירובין_6_סו_א_איקלעו_לההוא_פונדק.ogg` (66a); `תוס_עירובין_9_צה_א_ושמואל_אמר_הלכה_כרבי_יהודה.ogg` (95a); `תוס_עירובין_3_לו_א_הכא_בשתי_כיתי_עדים.ogg` (36a).
- Ambiguous: `תוס_עירובין_1_ג_ב_כרבנן_דאמרי_כרם_הוי.ogg` (3b; segments 19 and 20).

### Pesachim — 2
- No exact phrase match: `תוס_פסחים_4_מד_ב_לאו_דשרי_בין_השמשות_דידיה.ogg` (44b).
- Ambiguous: `תוס_פסחים_1_יג_ב_כשירות_היו.ogg` (13b; segments 9 and 15).

### Berakhot — 15
- No exact phrase match: `תוס_ברכות_נ_א_אבל_אי_אקדימו_ואזמינו_עלייהו_בדוכתייהו.ogg` (50a); `תוס_ברכות_מט_א_עד_כמה_מזמנין.ogg` (49a); `תוס_ברכות_לא_א_כיון_דאית_ליה_הנאה_מיניה_בעי_ברוכי.ogg` (31a); `תוס_ברכות_כט_ב_הא_-_דאדכר_בתר_שומע_תפלה.ogg` (29b); `תוס_ברכות_נד_א_שעקר_ע"ז_מארצנו.ogg` (54a); `תוס_ברכות_נא_א_הלכך_נימרינהו_לתרוייהו.ogg` (51a); `תוס_ברכות_סט_א_הלכך_נימרינהו_לתרוייהו._רוב_ההודאות_ואל_ההודאות.ogg` (69a; the HTTP 200 response had no Hebrew segment array or version metadata); `תוס_ברכות_ג_א_מאי_טעמא_ידו_לא_נייח.ogg` (3a); `תוס_ברכות_סב_א_רבא_מקמי_דהוה_רישא_וכ"ו.ogg` (62a); `תוס_ברכות_ט_ב_אלא_בין_תכלת_ללבן_שבה.ogg` (9b); `תוס_ברכות_כו_א_ואין_שיחה_אלא_תפלה.ogg` (26a); `תוס_ברכות_כב_ב_אלא_דכולי_עלמא_חוזר_לראש.ogg` (22b); `תוס_ברכות_יא_א_שכן_מצינו_בנביאים_הראשונים.ogg` (11a).
- Ambiguous: `תוס_ברכות_נט_ב_הטוב_והמטיב.ogg` (59b; segments 16 and 17); `תוס_ברכות_מב_ב_ורב_ששת_אמר_אינו_פוטר.ogg` (42b; segments 1 and 7).

All 30 remain `pending`; no fuzzy match, segment-order guess, or adjacent-comment assumption is treated as proof.

## Searchable candidate inventory coverage

From the 2,999 rows that have both an exact filename-stem match and a nearby `תמלול` marker, the current parser with the five-Hebrew-letter incipit minimum produced 2,944 parseable candidate rows and **692 distinct daf/side page refs**:

| Tractate | Parseable candidate rows | Distinct daf/side pages |
|---|---:|---:|
| Shabbat | 1,358 | 278 |
| Eruvin | 760 | 200 |
| Pesachim | 529 | 124 |
| Berakhot | 297 | 90 |
| **Total** | **2,944** | **692** |

The remaining 55 marker rows could not be parsed under the current filename rules (incomplete/variant daf-side notation, tractate-name typos, or incipits below the minimum length). These are a separate parser-recovery queue; they are not silently counted as missing pages or discarded from the source inventory.

The first 390-page sample covers 100 Shabbat, 100 Eruvin, 100 Pesachim and 90 Berakhot pages. This leaves exactly 302 distinct parseable pages unqueried: 178 Shabbat, 100 Eruvin and 24 Pesachim; Berakhot has no additional distinct page in this candidate pool.

## Approval boundary

- Sefaria reference-text locator and per-segment Public Domain metadata verified for 360 candidate rows.
- Audio individual-page rights re-opened in this pass: 0.
- Audio acquired/listened to: 0 / 0.
- Human blind audio/text alignment review: 0.
- Project audio/training rights approvals: 0 / 0.
- Train / Validation / Test admissions: 0.
- ASR inference / model training / weight change: none.

These are candidate-reference locators, not fully reviewed audio/text pairs and not 390 independent recordings. Keep the full set in `tosafot_reading`; do not admit it to any split.

## Follow-on run

A separate run [53036170110](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53036170110) was launched using an exclusion file from this run to map only the **302 remaining distinct pages**. Its unit tests/compile and both artifact downloads passed; its page/segment queries were still in progress at the last recorded status. Do not count any follow-on result until its artifact is available and inspected.


## Joined Commons per-file metadata for the 390-row sample

A local join by Commons SHA-1 was performed between all 390 Sefaria-mapped rows in artifact `18358920764` and the existing full Commons candidate metadata artifact `18328137625` (file `tosafot_audio_candidates.jsonl`). Exact join result: **390/390** rows matched one candidate metadata record; 0 missing SHA-1 joins.

For all 390 joined candidate file records, the earlier individual Commons file-page metadata contained:
- author as listed: `מאירושולי` (390/390);
- credit: `Own work` (390/390);
- license label: `CC0` (390/390);
- individual Commons file-page URL: present (390/390);
- local audio payload downloaded: false (390/390);
- rights review: `pending_manual_per_file_review` (390/390);
- project training approval: `not_approved` (390/390).

This join links the existing per-file Commons metadata to the 390 Sefaria reference candidates. It does not re-open the 390 Commons pages in this pass, provide a project-side legal authorization, establish recording independence, or approve any file for training. The audio rights evidence remains separate from the Sefaria Public Domain text-layer metadata.

The 55-row parser-recovery queue is documented in `lab/asr_stage_c/MEIRUSHULI_FILENAME_PARSE_RECOVERY_55_2026-12-31.md` (linked author-page distribution: Shabbat 32, Pesachim 9, Eruvin 7, Berakhot 7). No inferred daf/side was added.
