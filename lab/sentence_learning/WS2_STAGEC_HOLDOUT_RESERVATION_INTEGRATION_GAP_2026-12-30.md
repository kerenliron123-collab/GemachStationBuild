# פער שילוב: קיבוץ תוכן מנורמל מול שמירת מקורות Blind — 30 בדצמבר 2026

## ממצא

בענף WS2 קיים תיקון מבודד ל-builder של Stage C שמחבר קבוצות מקור בעלות טקסט זהה לאחר נרמול גלובלי. הוא עבר בדיקות תאימות תוכנה:
- קוד builder המקורי: 8/8 בדיקות.
- אב־טיפוס הקיבוץ: 10/10.
- עותק builder לאחר patch: 9/9.
- workflow: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832421833, artifact 18274423673.

ה-patch עדיין מבודד בענף WS2. הוא אינו משנה את torah-lab-stage-c, אינו בונה את הקורפוס המלא ואינו מוכיח השפעה על ספירות החלוקה.

## הפער שנמצא לאחר תכנון ה-holdout

ה-patch מחבר תוכן זהה ומוודא אפס חפיפות מנורמלות בין Train/Validation/Test, אך אינו כולל כרגע הוראה מפורשת לשמור את המקורות שאושרו להערכה פרטית מחוץ ל-Train/Validation. רכיב מעורב קטן יכול להיות מוקצה ל-Train לפי מדיניות ה-stratum, ולכן אין להחיל את ה-patch לבדו ולצפות ש-20 המקורות יישארו holdout.

תוכנית החלוקה הנקייה שבדוח CLEAN_SPLIT_REPARTITION_CANDIDATE_2026-12-30.md מזהה:
- 22 מקורות הרשאה שה-hash שלהם אומת.
- 20 מקורות ללא חפיפה רציפה באורך 24 תווים לשאלות ה-excerpt הציבוריות.
- 2 מקורות עם חפיפה לשאלות ציבוריות: Sales 19:1 ו-Appraisals and Devoted Property 4:28; הם נשארים מוחרגים ממדד עצמאי.
- 39 רכיבים הקשורים למקורות הרשאה, 36 רכיבים הקשורים לשמונת ה-excerpts הישנים, ובסך הכול 75 רכיבים לשמירה מחוץ ל-Train/Validation.

## תנאים הכרחיים לפני build חדש

1. להוסיף ל-candidate builder שלב מפורש של reserved_holdout לפני _assign_splits. אין לתת לרכיב שמור ליפול ל-Train או Validation, גם כאשר מדובר ב-stratum מעורב/קטן.
2. לא ליצור מהמקורות השמורים public Test questions או answer-key artifacts. reserved_holdout הוא אזור שמור בלבד; הוא אינו split ציבורי ואינו packet.
3. להתאים מקורות לפי SHA-256 ורישום מקור מדויק. אם source hash מאושר אינו נמצא, או נמצא ביותר ממיקום שאי אפשר ליישב, יש לעצור ב-fail-closed. אין להסתמך על 24-gram כדי להוכיח זהות מקור; הוא משמש לאיתור קבוצות קשורות בלבד.
4. לשמור 20 מקורות כשירים להערכה פרטית בלבד. שני המקורות שחופפים לשאלות ציבוריות לא ייספרו ב-20 ולא ייכללו במדד עצמאי.
5. להוסיף plan-only שמחשב מזהי קבוצות, הקצאות, ספירות וחפיפות, אך אינו כותב Train/Validation/Test data, שאלות או מפתח תשובות.
6. להריץ בדיקות סינתטיות עבור: holdout לא זולג ל-Train/Validation; normalized duplicates מקבלים אותו מצב; sparse mixed-domain groups לא עוקפים reservation; source hash missing/ambiguous עוצר את התהליך; אין יצירת packet ב-plan-only.
7. רק לאחר בדיקת תוצאות plan-only מול ה-20 מקורות, אפשר להכין build חדש של Train/Validation. פתיחת Blind packet/inference תישקל רק אחרי שה-validator על ארטיפקטים חדשים מאשר 20/20.

## היקף והרשאות

- אין כאן הרשאה חדשה או הרחבה של הרשאה. 20 המקורות כבר קיימים במרשם ההרשאות הנפרד; שני מקורות אחרים נשארים מוחרגים למדד עצמאי.
- אין שינוי בקובץ המקור של Stage C, ב-main, ב-production או במשקולות.
- לא נפתח/הורד מפתח תשובות; לא נוצר packet; לא הורץ inference או scoring.
- לא הופעל SFT/LoRA.

## החלטה תפעולית

לא להעתיק עדיין את ה-patch ל-Stage C ולא להריץ build מלא. הצעד הבא בענף המחקר הוא להוסיף ולבדוק את מנגנון reserved_holdout ואת מצב plan-only בעותק המבודד, ואז להציג תוצאות והבדיקות לפני כל שינוי בענף המקור.

## עדכון PR מס׳ 8 — בדיקת scope לפני מיזוג

- PR 8: https://github.com/kerenliron123-collab/GemachStationBuild/pull/8, Draft, open, merged=false; head 5ea13d3faa64bca02c470028a3cdb308a0d18022. אין עדיין review.
- בדיקת PR ייעודית עברה: run 52833263591; עותק ה-builder המתוקן עבר 9/9 בדיקות ו-static gates.
- עיון בקובצי PR מאשר שה-patch מקבץ תוכן מנורמל גלובלית, אך אינו קורא את מרשם הרשאות ה-Blind ואינו מסמן את 22 המקורות המאושרים כ-reserved. מדיניות mixed-domain sparse fallback ל-Train עדיין קיימת.
- ה-workflow ששונה ב-PR מופעל ב-push לענף Stage C, ומבצע build מלא שמעלה Train/Validation, שאלות Blind ציבוריות וגם answer-key artifact. לכן מיזוג PR במצב הנוכחי עלול להפיק packet/מפתח תשובות לפני שהשער 20/20 אומת — פעולה שאסור לבצע בשלב זה.

**חסמי מיזוג מעודכנים:** (א) הוספת reserved_holdout מפורש ל-20 המקורות הכשירים ולרכיבים הנלווים, לפני הקצאת split; (ב) plan-only שאינו מפיק שאלות או מפתח תשובות; (ג) הפרדה/השבתה מפורשת של יצירת Blind artifacts אוטומטית עד שהשער עבר ואושר בנפרד; (ד) בדיקות שמוודאות שהמקורות השמורים לא נכללים ב-Train/Validation/Test הציבורי וש-20 המקורות הפרטיים עדיין ניתנים לשימוש רק בערוץ פרטי מאושר.

אין למזג את PR 8. אין לבצע push לענף Stage C או להפעיל את full-build workflow עד לסגירת החסמים ולאישור מפורש.


## Update — real-source plan-only proof now passed (30 Dec 2026, 20:44 UTC)

The earlier CI/fixture issues have been corrected in the WS2 research branch. The new [real-source plan-only run 52836165039](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52836165039) completed SUCCESS and uploaded [hash-only artifact 18276635689](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52836165039/artifacts/18276635689).

Verified artifact facts:
- 13 in-scope Stage C private sources reserved; seven out-of-scope Rambam sources remain outside this Stage C plan.
- 32 source components + 8 legacy public excerpt components = 40 reserved components / 1,144 reserved records.
- Public split counts: Train 100,944; Validation 12,254; Test 12,003.
- Zero protected source hash/component leakage in Train/Validation/Test, zero legacy excerpt leakage, and zero normalized text collisions across the three public splits.
- Artifact contains only \`reserved-holdout-plan.json\`, identifiers/hashes, no source text, no Blind questions and no answer key.
- No packet, inference, scoring, training, or weight changes.

This resolves the real-source **plan-only computation** gap. It does not resolve **adoption/integration** into the authoritative Stage-C corpus build: PR #8 remains Draft and unsafe to merge as-is because it lacks the reserved-holdout guard in the full-build workflow and that workflow may emit Blind questions/answer-key artifacts. The plan artifact does not replace the active Stage-C split manifest and does not authorize a full build or Blind evaluation.


## תוצאת plan-only על קורפוס Stage C האמיתי — 30 בדצמבר 2026

- GitHub Actions run 52836165039 הצליח: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52836165039.
- Artifact 18276635689 מכיל קובץ יחיד בלבד: reserved-holdout-plan.json. SHA-256: 772eb541f1b9744206388a9f2e29df17519ca050cda2dc406e5aeaa48304c247 (6,038 bytes).
- הורד וחולץ רק קובץ המקור extra_text.jsonl מתוך ארטיפקט הקורפוס המורשה. לא נקראו קובצי Blind, לא נפתח ולא הורד answer key.
- התכנון על 126,345 רשומות: Train 100,944 / 5,997 רכיבים; Validation 12,254 / 751; Test (תכנון בלבד) 12,003 / 752; reserved_holdout 1,144 / 40 רכיבים.
- 13/13 מקורות Stage C נשמרו. 12 נמצאו ב-SHA-256 מלא; Genesis 1:1 לא נמצא ב-hash המלא משום שהקורפוס כולל נוסח/מהדורה אחרת, אך נמצאו 11 רצפי 24-gram ב-4 קבוצות מקור — כולן נשמרו. אין שינוי במהדורה או ב-hash המאושר.
- כל 8 קטעי ה-excerpt הציבוריים הישנים נשמרו גם הם. רכיבי reserved: 32 הקשורים למקורות ועוד 8 הקשורים ל-excerpts, סה״כ 40.
- אפס חפיפות תוכן מנורמל בין Train/Validation/Test; אפס leakage של מקורות שמורים (raw SHA או component ID) לכל חלוקה ציבורית; אפס חפיפות של 8 ה-excerpts עם החלוקות הציבוריות.
- הדוח המפורט: STAGEC_REAL_SOURCE_HOLDOUT_PLAN_RESULT_2026-12-30.md.

**גבול חשוב:** זהו plan-only בלבד. לא נוצרו קובצי Train/Validation/Test בפועל, שאלות Blind, packet או מפתח תשובות; לא הורץ inference/scoring או אימון; המשקולות לא השתנו. שבעת מקורות Rambam מתוך 20 המקורות העצמאיים הם מחוץ לתחום בונה Stage C זה, ולכן נדרשת עבורם בדיקת split/holdout נפרדת. שער ההערכה הכולל לא נפתח: עדיין נדרשת הוכחת 20/20 על snapshot חדש ובדיקת validator לפני יצירת Blind packet.


## New evidence — 20-source Stage C plan and separate Rambam plan completed

- Stage-C plan run [52837729727](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52837729727) passed with 20 protected sources: 13 in-scope Stage-C sources plus 7 Rambam sources. Reserved holdout is 1,157 records / 41 components; all protected source and public-excerpt leakage checks are zero.
- The full Rambam corpus was separately checked by [run 52838730733](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52838730733): 84 pinned Hebrew main-text files, 1,004 chapters, 15,055 text segments. All nine Rambam protected passages were located; seven are metric-eligible and two remain public-overlap exclusions. Fourteen chapters / 182 text segments were reserved in the Rambam plan; zero normalized duplicates cross its proposed public splits.
- Both runs are plan-only. No public split corpus, Blind question, answer key, packet, inference or training data was generated.

**Remaining integration gap:** the two holdout plans are still separate artifacts. The active production/reference Stage-C builder and Rambam corpus builder have not been replaced with an authoritative combined build. A research-only integration must make reserved_holdout mandatory before assignment, preserve the two public-overlap exclusions as non-metric, and disable Blind-question/answer-key artifact generation by default. Full-build CI should first run in a plan-only mode and upload only the hash-only plan; any later data build must require a separate explicit approval.

PR #8 remains Draft and must not be merged or run as-is.


## עדכון — ביקורת מאגר טקסט היסטורי למקורות הרמב״ם — 30 בדצמבר 2026

- הורץ audit קריאה בלבד מול ארטיפקט `primary-torah-text-corpus` מהרצת 51168395142 (artifact 17593469248), הכולל 96,758 רשומות ו-21 קטעי משנה תורה.
- workflow run 52838594921 הצליח. הדוח היחיד שהועלה הוא hash-only artifact 18276799234; SHA-256 של ה-JSON: `93a003aa67814bacaecc787c489d2c03fc5ce97257bd38ffa6c8d27547a84dfa`.
- מתוך שבעת מקורות הרמב״ם שבמרשם העצמאי: שישה ללא חפיפה במאגר ההיסטורי; אחד, Mishneh Torah, One Who Injures a Person or Property 3:11, עם 43 hash-ים ייחודיים של 24-gram ב-3 קטעי Shulchan Arukh, Choshen Mishpat, מהדורת Lemberg 1898. לא נמצאה התאמת SHA מלאה באף מקור.
- ממצא זה הוא חפיפה מנורמלת חלקית מול מאגר מקור היסטורי; הוא אינו מוכיח אימון או שינוי משקולות. הוא מסומן כסיכון חשיפה שדורש בירור ולא כקביעה שהמודל אומן על הקטעים.
- נבדקה גם הרצת שכבות השפה Run 51175257421 / artifact 17596499217: ה-workflow מפיק שכיחויות וצירופי מילים ממקורות שנמשכים בנפרד, לא מארטיפקט 17593469248; המניפסט מציין שאין טקסט גולמי בפלט ואין שינוי משקולות. שכבת משנה תורה באותה הרצה כללה 10 קטעים של מהדורת Mechon Mamre לתפילה וברכת כהנים בלבד; שכבת שולחן ערוך השתמשה בגרסאות Wikisource, לא בגרסת Lemberg 1898 שבה נמצאה החפיפה.
- לא נמצא במסלולים שנבדקו workflow שמזין את ארטיפקט 17593469248 לאימון/משקולות. אין בכך הוכחה מוחלטת לגבי שימוש מחוץ למאגר/הריצות שנבדקו.
- דוח: `RAMBAM_LEGACY_PRIMARY_CORPUS_OVERLAP_REVIEW_2026-12-30.md`.
- ההגנות נותרו: אין packet/שאלות/answer-key, אין פתיחת מפתח תשובות, אין inference/scoring או SFT/LoRA, ואין שינוי משקולות, main או production.

**החלטה מעודכנת:** יש לשמור את שלושת קטעי Lemberg והרכיבים הקשורים מחוץ לכל חלוקה עתידית. מקור הרמב״ם שנמצא בחפיפה יישאר `legacy_source_overlap_review_pending` ולא ייחשב נקי לחלוטין עד סגירת הבירור. שער ההערכה הכולל נשאר חסום.
