# Wikisource contributor and revision provenance — 1 January 2027

Branch: `torah-track1-sft-rights-20270101`  
Scope: five exact MAM Tanakh chapter pages and five exact Wikisource Bavli daf pages linked from the pending Sefaria versions.  
This is a metadata-only provenance audit. No content text, wikitext, OCR, or page images were downloaded or saved.

## 1. Automated results

Workflow: [53147493542 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53147493542)  
Artifact ID: `18405101303`; name: `track1-wikisource-revision-lineage-20270101`.

- 10/10 exact pages returned a revision history.
- 162 revisions total: 119 across five Tanakh pages and 43 across five Bavli pages.
- 0 missing pages, 0 truncated histories, 0 API errors.
- 5 concurrent page requests per batch; only metadata fields requested: revision ID, parent revision ID, timestamp, public account, edit comment, byte count and MediaWiki SHA-1.
- IP-address editors were redacted. Page text and image downloads are explicitly false.

## 2. Exact candidate pages and revision anchors

The SHA-1 shown below is the MediaWiki hash for the *entire page revision*, including its wiki markup and templates. It is not a hash of the extracted Torah/Gemara passage.

| Candidate | Wikisource page | Revisions | Oldest revision | Current revision | Current MediaWiki SHA-1 |
|---|---|---:|---|---|---|
| Genesis 31:39 | [בראשית לא/טעמים](https://he.wikisource.org/w/index.php?oldid=2987618) | 21 | 2011-05-10 · Erel Import Bot · 401830 | 2026-02-16 · 2987618 | `e56af2e272dbac021f3320c0cd92a84635d295da` |
| Genesis 1:3 | [בראשית א/טעמים](https://he.wikisource.org/w/index.php?oldid=2987209) | 42 | 2011-05-10 · Erel Import Bot · 401593 | 2026-02-15 · 2987209 | `efb1d76f66484aef29ae43036a4b95d245f95329` |
| Isaiah 11:14 | [ישעיהו יא/טעמים](https://he.wikisource.org/w/index.php?oldid=2987929) | 18 | 2011-05-10 · Erel Import Bot · 403105 | 2026-02-16 · 2987929 | `a193c3771473d6c096fda1472ac18a32ec85c5df` |
| Jeremiah 38:10 | [ירמיהו לח/טעמים](https://he.wikisource.org/w/index.php?oldid=2988022) | 15 | 2011-05-10 · Erel Import Bot · 403546 | 2026-02-16 · 2988022 | `2b56f68323809f201c494a97b0e64be4f70c9ed3` |
| Ezekiel 27:11 | [יחזקאל כז/טעמים](https://he.wikisource.org/w/index.php?oldid=3108306) | 23 | 2011-05-10 · Erel Import Bot · 403710 | 2026-12-14 · 3108306 | `946689ead81cc70bb3b5cdd33016267f529ed50b` |
| Yoma 38a:6 | [יומא לח א](https://he.wikisource.org/w/index.php?oldid=1422083) | 13 | 2008-09-25 · Testbot · 236406 | 2022-09-05 · 1422083 | `078eaf6d8d8cec00906866d390d208a95574455b` |
| Berakhot 36b:17 | [ברכות לו ב](https://he.wikisource.org/w/index.php?oldid=2851497) | 11 | 2008-09-25 · Testbot · 235654 | 2024-04-18 · 2851497 | `8ed3786288ee1d3057e6d8bc0552a58d38cc0539` |
| Sanhedrin 7a:8 | [סנהדרין ז א](https://he.wikisource.org/w/index.php?oldid=1180958) | 9 | 2008-09-28 · Testbot · 238848 | 2021-09-14 · 1180958 | `bb0d36bcd419c5eb5625cca64e3a7c1e4423a67d` |
| Chullin 94a:7 | [חולין צד א](https://he.wikisource.org/w/index.php?oldid=1062994) | 4 | 2008-09-28 · Testbot · 240024 | 2021-03-15 · 1062994 | `aee5ef17744bb284ca7d65f6cd6d07674233253e` |
| Bava Metzia 27a:1 | [בבא מציעא כז א](https://he.wikisource.org/w/index.php?oldid=1179447) | 6 | 2008-09-28 · Testbot · 238297 | 2021-09-14 · 1179447 | `01cacf83a1b061fceaa2d17aabed6989cca1ec5c` |

Full per-revision metadata and editor-count tables are retained in `WIKISOURCE_REVISION_LINEAGE_EVIDENCE_2027-01-01.json` and in the workflow artifact.

## 3. What the histories establish

### Tanakh — MAM

All five exact `/טעמים` pages begin on 10 May 2011 with an import by `Erel Import Bot`; the initial edit summary says `תיכנות: אורי מילר ואראל סגל`. It records a bot import and attribution note, but does not, by itself, identify the source manuscript/transcription or establish the rights chain for the underlying text.

The histories include substantive work, not only page-template changes:
- Genesis 31:39: a 2017 ge'iya correction and a 2019 textual note about an unusual ge'iya in the Leningrad manuscript.
- Genesis 1:3: a 2023 textual note specific to verse 3 and several subsequent text/page changes. A 2025 bot test edit was reverted in the immediately following revision.
- Isaiah 11:14: a 2018 qamats-qatan correction, a 2022 textual note, and 2024 ge'iya changes described as being according to the Aleppo Codex.
- Jeremiah 38:10: 2024 ge'iya addition according to the Aleppo Codex and later paragraph/template changes.
- Ezekiel 27:11: qamats-qatan and rafe corrections in 2021, followed by a 14 December 2026 bot edit described as regularizing Ketiv/Keri while preserving the vocalized Ketiv and source for Keri.

The most recent visible revisions are February 2026 for four pages and 14 December 2026 for Ezekiel. Thus a current page revision must not automatically be treated as the exact revision consumed by Sefaria's separately-versioned `Miqra according to the Masorah` export.

### Bavli — Wikisource

All five daf pages were created by `Testbot` in September 2008. The Wikisource Talmud project page says its base was typed according to Shas Vilna and automatically uploaded in Elul 5768; it also notes that most pages were not manually proofread, while some received later edits. That supports the broad origin claim but does not identify the typists or prove the provenance of each exact page's initial transcription.

Later contributions include links, page-structure templates, Rashi markers, category operations, and some text/formatting changes. In particular:
- Berakhot 36b: an editor added a 165-byte expansion on 16 April 2024; the 18 April revision reverted that change to the previous ShalomOrobot revision. The current page hash therefore matches that earlier page revision.
- Bava Metzia 27a has an editor note in 2017 referring to an Ein Mishpat letter that could not be found.
- Yoma 38a received human edits in 2011, followed by bot/template/category updates.
- Sanhedrin 7a and Chullin 94a received internal-link and Rashi/template changes.

All five pages currently show the project-level status `לא נבדק` in their page headers. The visible page structure separates `תלמוד בבלי - גמרא`, Rashi, Tosafot, Ein Mishpat and other Rishonim links, but no exact proof has yet been recorded that the Sefaria candidate payload was extracted only from the Gemara layer and from the pinned page revision.

## 4. Rights and source decision

This investigation improves provenance metadata, but it does **not** complete the authorization test:
1. The exact MediaWiki revision currently displayed by Wikisource has now been pinned by revision ID and page hash. It has not been proven that this is the revision/version from which Sefaria generated its separate text export.
2. A page-level SHA-1 is not a hash of the exact text segment and cannot establish text-layer fidelity.
3. For MAM, the import history and later verse-specific textual edits must be compared with the exact Sefaria payload/version. The MAM CC-BY-SA attribution and contribution lineage must be preserved.
4. For Bavli, the original Testbot mass-import does not disclose the underlying typists/contributors. Any manually contributed punctuation, links, segmentation, Rashi/Tosafot and later additions must be distinguished from the base Gemara text. The Wikisource CC-BY-SA obligations require a separate review; this report does not decide how they apply to training or weight distribution.

**Decision:** all ten Wikisource-linked candidates remain `pending`. No candidate is promoted or rejected. The five Yerushalmi records and the Shulchan Aruch record remain subject to the separate NLI issues previously documented.

## 5. Next proof needed

- Pin the Sefaria version's own source snapshot/revision metadata, not only the current Wikisource page revision.
- Compare each exact preserved segment with the pinned MediaWiki revision, using the project's established NFC + whitespace-folding normalizer and preserving Hebrew marks.
- For MAM, inspect the exact revision diffs for the candidate verse and separate text changes from templates/notes.
- For Bavli, extract only the `תלמוד בבלי - גמרא` region from a pinned revision and compare it with the exact segment; keep Rashi/Tosafot/other layers excluded.
- Complete contribution attribution and a separate CC-BY-SA treatment review before any source approval.

## 6. Safety invariants

- The fifteen source decisions remain 15 pending, 0 approved, 0 rejected.
- No new corpus rows were imported.
- SFT/LoRA/model-weight updates remain unauthorized; no Adapter/optimizer was created; no training was started.
- Blind remains unopened and no blind quality gate is passed.
- Only the Track 1 research branch was updated; main, production, and merge remain untouched.

Recorded: 1 January 2027.


## 6. השלמת ייחוס MAM ורישום גרסת ייצוא Sefaria — 1 בינואר 2027

### ייחוס ובעלי תפקידים
דף משתתפי הפרויקט מייחס ל-Dovi את ייסוד הפרויקט ועריכת נוסח התנ״ך, הערות התיעוד והמבוא; ל-Nahum ייעוץ מקצועי והגהה; ל-Erel Segal תכנות וסיוע טכני והעלאה לגיליון; ל-Inkbug בניית מנגנון הניווט; ול-Bdenckla הקמת תשתית GitHub והעלאת הטקסט ל-Sefaria.

הצהרת הרישיון של MAM-basics מנסחת בנפרד כי חומר MAM הוכן בידי Seth (Avi) Kadish מחומרים שפיתח באתר ויקיטקסט, בסיוע טכני מכריע של Erel Segal-Halevi ו-Benjamin Denckla; הנוסח העברי מייחס את הכנתו ל"אבי קדיש". נשמרו שתי ההצהרות כפי שנוסחו, בלי למזג הנחות לגבי שמות משתמש וזהות.

### רישיון וייחוס
- נתוני MAM: CC-BY-SA 4.0. קוד MAM-basics: GPL-3.0 בנפרד; אין להחיל את רישיון הקוד על טקסט MAM.
- ייחוס בעברית: "ויקיטקסט" וקישור ישיר לדף הפרויקט העברי.
- ייחוס באנגלית ובשאר השפות: "Hebrew Wikisource" (או תרגום מתאים) וקישור ישיר לדף האנגלי.
- המקור הרשמי: `bdenckla/MAM-basics/DATA-LICENSES.md`, blob `992e26cb0d857fd936e7392a96a502e5842d8bcb`, ב-main commit `a73973af9ec0e57ad0c092d78b9c8118959061d7`.

### Pipeline ו-snapshot
ה-pipeline המוצהר הוא Hebrew Wikisource -> MAM-parsed/plus -> MAM-simple -> MAM-for-Sefaria. נמצא tag מדויק לייצוא:
- `mam-for-sefaria-2026-12-14`
- tag object `21df13d1ad423f5342a15f0d652b88e4a189b0e6`
- target commit `f883a439325ababfbb2b5d7d5eaba317b8f0cecb`
- tagger time: 2026-12-14T16:09:41Z; unsigned.
הערות השחרור קובעות שהקבצים נוצרו מטקסט Wikisource שהורד ב-2026-12-07, ושהשינויים עד 2026-12-14 היו בהערות התיעוד ולא בטקסט שבקבצים. README של המוצר קובע שהייצוא אינו מתעדכן אוטומטית מאז 2026-09-12 ושחרור מחודש נעשה ידנית.

### מה עדיין פתוח
לא נמצא קובץ receipt מתוארך `doc/mam-for-sefaria-release-record-2026-12-14.md` בתג; ה-runbook אומר ש-Sefaria טוענת כל שחרור ידנית. לכן tag קיים אינו הוכחה לבדו שהגרסה החיה ב-Sefaria זהה לייצוא. עוד לא הוצמדו חמשת דפי Wikisource ל-revision המדויק שנמשך ב-7 בדצמבר, ולא בוצעה השוואה אוטומטית של חמשת שורות CSV בתג מול חמשת קטעי Sefaria החיים. נדרש גם בירור נפרד של תחולת CC-BY-SA 4.0 על אימון משקולות והפצת מודל.

דו"ח: `lab/training_data/MAM_PROJECT_ATTRIBUTION_AND_SEFARIA_RELEASE_LINEAGE_2027-01-01.md`.
רשומות חמשת המקורות ב-`training_rights_decisions.jsonl` עודכנו במזהי התג, ה-commit, תאריך הורדת המקור, כללי הייחוס ובעלי התפקידים. החלטת המקור לא שונתה.

**החלטה:** כל חמשת מקורות MAM נשארים pending.
