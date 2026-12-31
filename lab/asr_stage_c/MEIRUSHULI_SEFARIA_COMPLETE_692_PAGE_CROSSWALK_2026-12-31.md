# Meirushuli — complete Sefaria Vilna crosswalk (692 unique pages)

Date: 31 December 2026  
Research branch: `torah-ws4-asr-editor-quality-20261230`

## Executive result

The metadata-only Sefaria crosswalk now covers **all 692 distinct daf/side pages** parsed from the 2,999 Meirushuli candidate rows that have both an exact filename-stem match and a nearby `תמלול` marker, under the current strict filename parser.

| Tractate | Distinct pages | Exact canonical segment + segment-level PD metadata | Pending |
|---|---:|---:|---:|
| Shabbat | 278 | 260 | 18 |
| Eruvin | 200 | 189 | 11 |
| Pesachim | 124 | 120 | 4 |
| Berakhot | 90 | 75 | 15 |
| **Total** | **692** | **644** | **48** |

- Overall exact segment locator rate: **93.1%** (644/692).
- The 48 unresolved candidates comprise 35 with no exact incipit match and 13 with multiple possible segment matches.
- Each of the 644 successes has one canonical Sefaria segment ref, a returned Hebrew segment SHA-256, and an independent per-segment response declaring `Vilna Edition`, NLI source `NNL_ALEPH001300957`, and `Public Domain`.
- No canonical segment ref duplicates another among the 644 successful rows.
- The earlier 390-page artifact and the later 302-page artifact have zero overlap in Commons SHA-1, file title and daf/side page ref. All 692 are separate unique file records and separate daf/side pages in this metadata inventory.

## Workflow provenance

| Coverage batch | Run | Artifact | Rows | Exact | Pending |
|---|---|---|---:|---:|---:|
| Initial batch | [53033294039](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53033294039) | [18358920764](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53033294039/artifacts/18358920764) | 390 | 360 | 30 |
| Remaining pages, excluding the initial batch | [53036170110](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53036170110) | [18359172933](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53036170110/artifacts/18359172933) | 302 | 284 | 18 |
| **Combined** | — | — | **692** | **644** | **48** |

Initial artifact SHA-256: `6065701cc6b1d9ac10ff3a2003bca51de35a69ef26309d9920ba48678b5063de`.  
Remaining-pages artifact SHA-256: `2029b8786eb104df811235ceedb32406999fca53955bc248db39adf0b0b1416d`.

The remaining-pages workflow used the prior 390-row JSONL as an explicit exclusion file and queried only the 302 not-yet-mapped distinct daf/side pages. Its own summary reports 302 rows, 284 exact segment+rights verifications, 12 no-match and 6 ambiguous rows.

## 48 unresolved candidates

### Shabbat — 18 pending
- No exact match (12 overall Shabbat pending rows in both batches): 80b `למימרא דשיעורא דר' יהודה נפיש`; 63a `וכתוב עליו בשני שיטין יו"ד ה"א מלמעלה וקדש למ"ד למטה`; 35a `מכלל דת"ק סבר ד"ה מחללין`; 15a `לא סבר לה מר למסמך אדיקלא`; 91b `פחות מכביצה אוכלין`; 39b `אמר רבה בר בר חנה אמר רבי יוחנן הלכה כרבי יהודה`; 133b `לועס בשיניו`; 94a `רבי שמעון פוטר`; 16b `אקפח את`; 149b `מטילין חלשים על הקדשים ביו"ט`; 172a `התם למעלה מג'`; 380b filename includes `פרק ב` and is not parsed as an ordinary daf/side locator.
- Ambiguous (6): 63b (segments 18/20); 82b (2/3/4); 9b (1/3/4); 26b (3/4/5); 34b (3/4); 41b (1/2/3).

### Eruvin — 11 pending
- No exact match (7): 42b `כתנאי הוליכוהו לעיר אחרת`; 66a `איקלעו לההוא פונדק`; 95a `ושמואל אמר הלכה כרבי יהודה`; 36a `הכא בשתי כיתי עדים`; 4a `אבא קיים א"ל אבא קיים אימא קיימא א"ל אימא קיימא`; 1b `בפת כ"ע לא פליגי דבחד סגי`; 25b `מערב לכולה מחוזא ערסייתא`.
- Ambiguous (4): 3b (segments 19/20); 71b (10/12); 50a (8/10); 74b (4/6).

### Pesachim — 4 pending
- No exact match (3): 44b `לאו דשרי בין השמשות דידיה`; 42b `טיפולן של בנו' עשירי'`; 97b `ועייל עצי מוקצה`.
- Ambiguous (1): 13b (segments 9/15).

### Berakhot — 15 pending
- No exact match (13): 50a `אבל אי אקדימו ואזמינו עלייהו בדוכתייהו`; 49a `עד כמה מזמנין`; 31a `כיון דאית ליה הנאה מיניה בעי ברוכי`; 29b `הא - דאדכר בתר שומע תפלה`; 54a `שעקר ע"ז מארצנו`; 51a `הלכך נימרינהו לתרוייהו`; 69a `הלכך נימרינהו לתרוייהו. רוב ההודאות ואל ההודאות` (the HTTP 200 response contained no usable Hebrew segment array/version metadata); 3a `מאי טעמא ידו לא נייח`; 62a `רבא מקמי דהוה רישא וכ"ו`; 9b `אלא בין תכלת ללבן שבה`; 26a `ואין שיחה אלא תפלה`; 22b `אלא דכולי עלמא חוזר לראש`; 11a `שכן מצינו בנביאים הראשונים`.
- Ambiguous (2): 59b (segments 16/17); 42b (1/7).

All 48 remain `pending`. No fuzzy text match, nearby wording, segment ordering or adjacent-comment inference is accepted as a definitive reference.

## Commons audio metadata cross-check — 692/692

The combined 692 Sefaria candidate rows were joined by Commons SHA-1 against the full 3,457-row metadata review queue from the previously completed Commons inventory.

- Exact SHA-1 joins: **692/692**; no missing joins and no duplicate SHA-1 rows in the source inventory.
- Author as listed: `מאירושולי`, 692/692.
- Credit: `Own work`, 692/692.
- Audio file-page license label: `CC0`, 692/692.
- Individual Commons file-page URL: present, 692/692.
- Audio payload downloaded: 0/692.
- Local audio SHA-256: 0/692.
- Audio project review: `cc0_metadata_observed_pending_project_review`, 692/692.
- Training approval: `not_approved`, 692/692.

This cross-check joins the existing per-file Commons metadata inventory to the Sefaria candidates. It is not a fresh re-open of all 692 Commons pages, does not constitute project-side legal approval, and does not establish independent original recording sessions or speakers. The Sefaria Public Domain text layer and the Commons CC0 audio file-page declaration remain separate rights layers.

## Unparsed filename recovery queue — 55 additional rows

The 2,999 exact filename+nearby-`תמלול` rows comprise 2,944 parseable candidate rows that resolve to 692 unique pages, plus **55 unparsed rows** (Shabbat 32, Pesachim 9, Eruvin 7, Berakhot 7). They are documented separately in `MEIRUSHULI_FILENAME_PARSE_RECOVERY_55_2026-12-31.md`. Do not add them to the 692 page total until a deterministic, tested parser recovery identifies a tractate/daf/side. This is a parser-recovery queue, not an unexplored page queue.

## Strict approval boundary

The 644 successful rows are reference locators with verified segment-level Sefaria edition/license metadata. They are not 644 verified speech/text pairs and are not 644 independent recordings.

- Full audio listening: 0.
- Blind human alignment reviews: 0.
- Fresh individual Commons page re-open in this combined pass: 0.
- Project audio rights approvals: 0.
- Project training approvals: 0.
- Train / Validation / Test admissions: 0.
- ASR inference / model training / weight changes: none.

Keep this lane labelled `tosafot_reading`, separate from spontaneous `gemara_shiur`, Daf Yomi `gemara_reading`, Yerushalmi, and Tanakh. Do not claim that this series establishes speaker diversity or a fresh blind Gemara-shiur benchmark.

## Next gate

Move from further broad text mapping to a small, explicit audio-review shortlist drawn only from the 644 exact-reference candidates:
1. Re-open each selected Commons file page and verify author/source/license/file SHA-1/size individually.
2. Only after that check, acquire a tightly bounded audio sample and record its local SHA-256 plus technical properties.
3. Fully listen to each recording and blind-review the complete spoken content against the pinned Sefaria Vilna segment. A matching incipit alone does not verify the entire file.
4. Check for repeated/edited/shared original recording sessions before treating any file as independent.
5. Keep every row pending until those gates pass. No split admission or weight training before the source-specific permission and quality gates close.
