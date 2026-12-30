# תוצאת plan-only על קורפוס Stage C האמיתי — 30 בדצמבר 2026

## תוצאה

GitHub Actions run 52836165039 הסתיים בהצלחה: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52836165039.

התהליך הוריד את ארטיפקט המקור המורשה הקיים, חילץ רק את extra_text.jsonl, בנה מניפסט hash-only מתוך מרשם ההרשאות ומרשם שימור המקור, והפעיל את העותק המבודד של Stage C במצב plan-only. לא נוצרו קובצי Train/Validation/Test, שאלות Blind או מפתח תשובות.

ארטיפקט הדוח היחיד: artifact 18276635689, בשם stagec-reserved-holdout-plan-only. קובץ הדוח הוא reserved-holdout-plan.json בלבד.
- SHA-256 של קובץ התוכנית: `772eb541f1b9744206388a9f2e29df17519ca050cda2dc406e5aeaa48304c247`.
- גודל JSON: 6,038 bytes.

## ספירות החלוקה המחושבות

| חלוקה | רשומות | רכיבי מקור |
|---|---:|---:|
| Train | 100,944 | 5,997 |
| Validation | 12,254 | 751 |
| Test (תכנון בלבד; לא נוצרו שאלות) | 12,003 | 752 |
| reserved_holdout | 1,144 | 40 |
| **סה״כ** | **126,345** | **7,540** |

הרכיבים השמורים מורכבים מ-32 רכיבי תוכן הקשורים ל-13 מקורות Stage C המאושרים ומ-8 רכיבים הקשורים לשמונת קטעי ה-excerpt הציבוריים הישנים. החפיפות בין קבוצות נשמרות לפי union-find; אין לפצל רכיב שמור בין חלוקות.

### חלוקה לפי תחום

| תחום | Train | Validation | Test (תכנון) | Reserved |
|---|---:|---:|---:|---:|
| Gemara | 74,589 | 8,958 | 8,996 | 1,029 |
| Shulchan Aruch | 7,860 | 1,086 | 910 | 5 |
| Torah | 18,495 | 2,210 | 2,097 | 110 |

## התאמת 13 המקורות המורשים

- 13/13 מקורות Stage C נמצאו ונקשרו לרכיבי holdout.
- 12/13 קיבלו התאמת SHA-256 מלאה; גם נמצאו עבורם רצפי 24-gram מנורמלים.
- מקור בראשית א׳:א׳ לא נמצא ב-SHA-256 הגולמי המאושר משום שבקורפוס קיים נוסח/מהדורה אחרת. הוא נמצא לפי 11 רצפי 24-gram ב-4 קבוצות מקור. ארבע הקבוצות נשמרו כולן ב-reserved_holdout; לא שונה ה-hash או נוסח המקור המאושר.
- כל שאר 12 המקורות קיבלו התאמה מדויקת ל-SHA המאושר ונקשרו גם לרכיבי 24-gram שלהם.

## בדיקות הפרדה

- Train↔Validation: 0 קבוצות תוכן מנורמלות משותפות.
- Train↔Test: 0.
- Validation↔Test: 0.
- מקורות פרטיים שמורים שנמצאו ב-Train/Validation/Test: 0 לפי SHA מלא ו-0 לפי רכיב תוכן שמור.
- שמונת ה-excerpts הציבוריים הישנים שנמצאו ב-Train/Validation/Test: 0.
- כל 8 ה-excerpts הישנים זוהו ונשמרו מחוץ לחלוקות הציבוריות.

כלומר, בתוכנית על ה-snapshot האמיתי, ה-holdout של 13 המקורות שבתחום Stage C ושל שמונת ה-excerpts הישנים נשאר מחוץ לכל שלוש החלוקות הציבוריות. הבדיקה אינה הוכחה סמנטית נגד דמיון שאינו רצף טקסטואלי; היא מבוססת על SHA מלא, קיבוץ תוכן מנורמל מלא, ושמירת כל רכיב שיש בו רצף מקור מאושר בן 24 תווים.

## הגבלת תחום — 7 מקורות Rambam נוספים

מתוך 20 המקורות שנמצאו נקיים מול השאלות הציבוריות, 13 הם בתחומי Stage C (Tanakh, Bavli, Yerushalmi, Shulchan Aruch) ושבעה הם Rambam, שאינו נכלל בבונה Stage C הנוכחי. תוכנית זו אינה מסמנת את שבעת מקורות Rambam כ-reserved בתוך מאגר Stage C, ואינה מוכיחה שהם מופרדים בקורפוס Rambam אחר. יש לבנות עבורם בדיקת split/holdout נפרדת לפני הצהרה ש-20/20 מוכנים.

## מצב שער והגנות

- זהו דוח plan-only; לא נוצרו קובצי נתוני split, packet, שאלות Blind או answer key.
- `answer_key_opened=false`; `answer_key_created=false`; `packet_created=false`.
- `inference_run=false`; `scoring_run=false`; `training_started=false`; `model_weights_changed=false`.
- הרשאות runtime retrieval, rewrite, SFT/LoRA ועדכון משקולות נשארו false.
- אין שינוי ב-Stage C המקורי, ב-main או ב-production.

**החלטה:** תוכנית Stage C עברה על המקור האמיתי ומוכיחה 13/13 מקורות בתחום זה ו-8/8 excerpts ישנים נשמרים מחוץ לחלוקות. אין לפתוח עדיין את שער ההערכה הכולל: נדרשת תוכנית holdout נפרדת לשבעת מקורות Rambam, ולאחר מכן בניית Train/Validation artifacts חדשים ובדיקת validator עצמאית שמאשרת את כל 20 המקורות לפני יצירת Blind packet או inference.


## Superseding result — 20 protected sources, 30 December 2026

The earlier 13-source plan was superseded by the newer [run 52837729727](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52837729727), which completed SUCCESS and uploaded [artifact 18276778556](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52837729727/artifacts/18276778556).

- Protected source count: 20 (13 Stage-C sources + 7 Rambam sources from the separate out-of-scope registry).
- One out-of-scope Rambam source matched three normalized 24-grams in one included Stage-C component despite no exact raw hash; that component is included in the reserved holdout. This is a partial text match, not an edition/hash change.
- Reserved total: 1,157 records / 41 components (33 source-related + 8 legacy public excerpt components).
- Train: 100,931; Validation: 12,254; Test: 12,003; Reserved: 1,157.
- Zero protected source hash/component leakage into all three public splits, zero legacy excerpt leakage, zero normalized split collisions.
- Artifact contains only the hash-only plan. No corpus split files, Blind questions, answer key, packet, inference, scoring, training or weight changes.

The seven Rambam sources also received a separate full-corpus chapter-level reservation plan; see \`RAMBAM_SEPARATE_HOLDOUT_RESULT_2026-12-30.md\` on branch \`torah-ws2-rambam-holdout-20261230\`.

**Boundary:** the result proves plan-only isolation; it does not create or replace authoritative Train/Validation/Test artifacts and does not authorize Blind packet generation.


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


## עדכון סופי — ביקורת מול מקורות שכבות השפה בפועל — 30 בדצמבר 2026

- בוצעה ביקורת SHA/24-gram מול כל 102 קובצי המקור המדויקים שהוגדרו במניפסט שכבות השפה: Tanakh 39, Bavli 29, Yerushalmi 31, Shulchan Arukh 2, Mishneh Torah 1.
- כל 102 קובצי המקור אומתו מול SHA-256 שבמניפסט; נסרקו 96,082 קטעים.
- 7/7 מקורות הרמב״ם המיועדים להערכה עיוורת: 0 התאמות SHA מלאות, 0 התאמות normalized 24-gram, ו-0 מקורות עם התאמה כלשהי.
- GitHub Actions run 52840408774 הצליח; artifact 18278600959. SHA-256 של דוח hash-only: `633094bb7afdae12b18bb339bfed4080eb157fbf956e32bc3abdfaa33055fb8f`.
- ממצא זה מבהיר את החפיפה היחידה שנמצאה בארטיפקט הראשי ההיסטורי: היא לא מופיעה בקלטים המדויקים ששימשו בפועל לבניית שכבות השפה. ה-workflow של שכבות השפה מושך את המקורות ממניפסט נפרד ואינו צורך את ארטיפקט `primary-torah-text-corpus`; הפלט הוא שכיחויות וצירופי מילים, ללא טקסט גולמי וללא שינוי משקולות.
- שלושת קטעי Lemberg הישנים נשארים ב-sidecar `legacy_primary_corpus_overlap_exclusions_2026-12-30.json` למקרה שהארטיפקט ההיסטורי ישמש בעתיד כקלט; הם אינם נכללים בתהליך יצירת שכבות השפה שנבדק.
- דוח: `EDITOR_LEXICON_SOURCE_OVERLAP_AUDIT_2026-12-30.md`.

### תוצאת חלוקת Stage C — המספרים הסופיים של run 52837729727

- Train: 100,931 רשומות / 5,996 רכיבים.
- Validation: 12,254 / 751.
- Test (תכנון בלבד; לא נוצרו שאלות): 12,003 / 752.
- reserved_holdout: 1,157 רשומות / 41 רכיבים.
- סך הכול: 126,345 רשומות.
- 13 מקורות Stage C נשמרו; 7 מקורות Rambam נשמרו ברישום הגלובלי, מתוכם אחד נמצא גם ב-Stage C רק באמצעות 3 רצפי 24-gram ברכיב אחד, ושישה אינם מופיעים בקורפוס Stage C.
- 8/8 excerpts ישנים נשמרו מחוץ לחלוקות.
- אפס חפיפות מנורמלות Train–Validation, Train–Test, Validation–Test; אפס leakage של מקור שמור או excerpt שמור לכל חלוקה ציבורית.

**שער:** כל 20 המקורות קיבלו בדיקת holdout בתכנון read-only מול קלט Stage C; 7/7 מקורות Rambam גם נבדקו מול קלטי שכבות השפה בפועל. עם זאת, טרם נכתבו Train/Validation artifacts חדשים ולא רץ validator סופי עליהם. לכן `evaluation_gate_passed=false` עד בניית Train/Validation בלבד, בדיקת hash/leakage חיצונית והרצת validator מחודשת. אין ליצור Blind packet/answer key או להריץ inference/scoring לפני כן.
