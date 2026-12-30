# Blind evaluation continuation — 30 December 2026

## Work completed in this continuation

- Rechecked branch `torah-blind-evaluation`; prior head was `7154a56855992256a2e4819c4804de7ec037faae`.
- Rechecked the existing private blind permission registry: 17 source-specific approvals exist, but only 3 sources are currently split-clean. The remaining 14 are blocked by Train/Validation/Blind overlap.
- Rechecked the 18 additional split-clean Rambam candidates. Their source-text fingerprints and split checks are recorded; 13 have visual print-scan comparison (9 exact matches, 4 conventional orthographic variants), and 5 remain pending scan verification. The source pages are still marked unreviewed, source authority review remains pending, and all 18 separate blind permissions remain pending. No candidate was promoted.
- Rechecked the normalized public-question collision audit: 18 cross-split collision pairs (10 Train/Validation, 7 Train/Blind, 1 Validation/Blind); 8 public excerpt question IDs are affected. Raw exact-text SHA-256 collisions across splits: 0.

## Metric disposition

The eight affected excerpt question IDs are now explicitly excluded from independent held-out excerpt metrics in the versioned sidecar:
`blind_public_question_collision_exclusions_2026-12-30.json`.

The original question and Train/Validation artifacts remain unchanged. The exclusion does not reveal or use answer material. Reference-only questions and unaffected excerpt questions remain separately reportable; no model scoring or answer-key operation was performed.

## Current gate

- Existing split-clean and authorized sources: 3.
- Required minimum: 20.
- Additional sources required: 17.
- New candidate blind permissions granted: 0.
- New blind packet / inference / scoring: none.
- Answer key opened or downloaded: no.
- Training, SFT, LoRA, GPU run, or weight changes: none.
- Main / production: unchanged.

The blind evaluation quality gate remains **BLOCKED**. Resolving the eight metric exclusions does not satisfy the 20-source requirement.

## CI

The prior CI run for commit `7154a56855992256a2e4819c4804de7ec037faae` passed. The metric-exclusion updates were committed afterward; a CI run for the latest commit has not yet been observed. Do not describe the latest commit as CI-passing until a run for that SHA completes successfully.

## Next required decision

The 18 new candidates still require final source-authority review and separate explicit `private_blind_evaluation_only` approval. Do not infer evaluation permission from source-text verification, scan comparison, existing source-preservation approval, or training permission. No candidate may be promoted before both checks are complete.


## Follow-up update — 30 December 2026

- Reviewed the proofread Wikisource scan pages 16 and 17 for Mishneh Torah, Foundations of the Torah 1:1–1:5. Both page records display the proofread status; their page images were visually inspected.
- Recorded a separate scan-review sidecar and a source-specific permission request. The five candidate records remain pending; no source-preservation approval or private blind-evaluation permission was created.
- Bibliographic correction: Commons dates the file to 1900, but states that the missing first-volume content is supplied from a later mechanical reprint scan. Do not represent pages 16–17 as a direct scan of an original 1900 impression.
- Private blind CI run 52804877429 passed 37/37 tests on code commit `b7c9708d3e36e19127fc0215ab7725cd833bf12a`. The later branch-head change is documentation-only.
- Gate unchanged: 3 clean authorized sources out of 20; 17 additional authorizations/checks still needed. No answer key access, new packet, inference, training, SFT/LoRA, GPU run or weight change.


## עדכון לאחר אישור חמש ההלכות — 30 בדצמבר 2026

- התקבל אישור מפורש ונפרד לשימור מקור מדויק ולהערכה עיוורת פרטית בלבד עבור חמש ההלכות הראשונות של יסודי התורה.
- נוספו חמש רשומות שימור מקור וחמש רשומות הערכה נפרדות.
- מרשם שימור המקור הופרד ממרשם השליפה הכללית; `approved_runtime_source_memory_data.js` ו-`runtime_memory_permissions.jsonl` לא שונו.
- חמש ההרשאות החדשות ננעלו כך ששליפה כללית, שכתוב, SFT, LoRA ואימון נשארים false.
- מצב המקורות הנקיים והמורשים: 8/20. נותרו 12.
- שמונה שאלות ה-excerpt החופפות נשארות מחוץ למדד ה-held-out העצמאי; מפתח התשובות לא נפתח.
- לא הופק packet חדש ולא הורץ inference או אימון. שער ההערכה עדיין חסום.


## אימות סופי לאחר רישום ההרשאות — 30 בדצמבר 2026

- חמשת המקורות נרשמו בהצלחה עם אישור שימור מדויק והרשאת `private_blind_evaluation_only` נפרדים.
- אימות ה-SHA-256, התאמת המהדורה והמקור, התאמת מרשם המקור, והפרדת ההרשאות עברו ב-CI.
- GitHub Actions run `52815746588` הסתיים בהצלחה: 37/37 בדיקות. המאמת דיווח: 22 הרשאות הערכה פעילות, 8 מקורות נקיים ומורשים, 14 הרשאות חסומות, 13 חלופות ממתינות, ו-12 מקורות נקיים נוספים נדרשים.
- הוגדר מרשם `approved_exact_source_preservation_data.js` נפרד. `approved_runtime_source_memory_data.js` נשאר ללא שינוי; הרשאות השליפה הכללית לא הורחבו.
- כל חמש ההרשאות החדשות משאירות `runtime_retrieval_allowed`, `sft_eligible`, `lora_eligible`, `model_rewrite_allowed` ו-`model_weights_update_allowed` על false.
- שמונה שאלות excerpt החופפות עדיין מוחרגות ממדד held-out עצמאי; קובצי השאלות המקוריים לא שונו.
- מפתח התשובות לא נפתח ולא הורד. לא נוצר packet חדש, לא הופעל inference או אימון, לא הופעל GPU ולא השתנו משקולות.
- שער ההערכה המלאה עדיין **חסום**: 8/20.


## סקירת 13 המועמדים שנותרו — 30 בדצמבר 2026

- נבדקו מחדש 13 המועמדים הנקיים מחפיפה: 4 מהלכות תלמוד תורה, 5 מהלכות עבדים, 4 מהלכות תפילה וברכת כהנים.
- סריקות כרך א׳ קיימות למועמדי תלמוד תורה ולמועמדי תפילה, אך התעתיקים בעמודים שנבדקו מסומנים לא מוגהים; בקבוצת תפילה נרשמו גם הבדלי קיצורים/כתיב ולכן אין טענת התאמה תו-בתו.
- אותר כרך ד׳ של מהדורת וורשא–ווילנא כמקור סריקה אפשרי למועמדי עבדים, אך טרם מופה עמוד דפוס מדויק לכל מועמד.
- נמצאה סתירה בין `blind_evaluation_split_clean_candidate_requests.jsonl` (בדיקות מקור מסומנות true) לבין `blind_evaluation_split_isolation.json` (אותם מקורות מסומנים `source_text_checked=false` ו-`pending_independent_text_verification`). עד ליישוב הסתירה יש להתייחס לכל 13 המועמדים כ-pending.
- לא נוצרו הרשאות חדשות ולא שונו קובצי הרשאות או מניפסטים; לא נפתח מפתח התשובות, לא הופק packet ולא הורץ inference או אימון.
- מצב השער נשאר 8/20; נדרשים עוד 12 מקורות נקיים ומאומתים עם הרשאות נפרדות.
- דוח סקירה מפורט: [BLIND_EVALUATION_CANDIDATE_REVIEW_2026-12-30.md](BLIND_EVALUATION_CANDIDATE_REVIEW_2026-12-30.md).


## עדכון לאחר סנכרון 13 המועמדים ובדיקת כרך ד׳ — 30 בדצמבר 2026

- סונכרנו 18 רשומות המועמדים בדוח הפיצול מול המרשם המפורט: כל 18 מסומנות `source_text_checked=true` ו-`exact_text_match_to_pinned_wikisource_print_section; source_page_unreviewed`.
- התיקון מבהיר שהתאמת המקטע הדיגיטלי היא שלב נפרד מאימות דף מודפס/הגהה/סמכות מקור. מספר דפי המקור שנבדקו נשאר 0; 13 בדיקות סמכות מקור עדיין ממתינות.
- נוספה בדיקת יחידה המשווה בין מרשם המועמדים לדוח הפיצול ומוודאת התאמה של hash, סטטוס הטקסט, דף המקור, סמכות המקור והסריקה.
- כרך ד׳ של מהדורת וורשא–ווילנא אותר כעד דפוס אפשרי למועמדי עבדים. Commons מציין 904 דפי PDF ורישום Public Domain Mark 1.0; פריט Internet Archive מאשר שמדובר בכרך IV אך מציין שאין דפי תוכן עניינים ושמספור הדפים מתאפס בכל חטיבה.
- ה-PDF לא נפתח בכלי הבדיקה ולכן לא אומת עמוד דפוס ספציפי לחמשת מועמדי עבדים. הם נשארים pending.
- 13 המועמדים עדיין ללא הרשאת blind-evaluation; לא נוצרה הרשאה חדשה. השער עדיין 8/20.
- אין פתיחת מפתח תשובות, packet, inference, אימון, שינוי משקולות, הרשאות שליפה או שינוי main/production.
- דוח סקירה מפורט: [BLIND_EVALUATION_CANDIDATE_REVIEW_2026-12-30.md](BLIND_EVALUATION_CANDIDATE_REVIEW_2026-12-30.md).


## אימות CI לאחר תיקון הסנכרון

- GitHub Actions run: `52817985511` — הצלחה.
- Commit הקוד/בדיקות שנבדק: `68a448890effd65ee7cb02967e4ca278b9d7b9f7`.
- תוצאת בדיקות היחידה: 38/38, `OK` (2.331 שניות).
- מאמת ההרשאות: `validated`.
- 22 הרשאות רשומות, 8 נקיות ומורשות, 14 חסומות, 8 מקורות מאושרים ליצירת חבילת הערכה, 13 מועמדים נקיים ממתינים, ו-12 אישורים/בדיקות נוספים נדרשים.
- שער ההערכה נשאר חסום; `evaluation_gate_passed = false`.
- נבדק שוב כי 18 רשומות המועמדים בדוח הפיצול תואמות לשדות האימות במרשם המועמדים המפורט.
- טביעת קובץ מרשם השליפה הכללית `approved_runtime_source_memory_data.js` נשארה `d413e7ddacb3e4e8ae17d3cc0569ac12a8b1c7fc`.
- בדיקת CI התבצעה על commit הקוד/בדיקות; העדכונים המאוחרים יותר לדוחות הם תיעוד בלבד.

## עדכון לאחר זיהוי קובץ כרך ד׳ — 30 בדצמבר 2026

- זוהה קובץ Commons משנה תורה דפוס ווארשא-ווילנא כרך רביעי.pdf, המתואר ככרך IV ומכיל מספר נזיקין עד ספר שופטים; רשומת IA מזהה אותו כ-v.4.
- רישום Commons: תאריך קטלוג 1900 ו-Public Domain Mark 1.0; קובץ ה-PDF כולל 904 עמודים. רשומת IA מציינת 906 דפים ו-OCR של ABBYY FineReader 11.0.
- IA מציין שאין דפי תוכן עניינים ושמספור הדפים מתאפס בכל חטיבה. מפתח ויקיטקסט מציג דפי 1–904, אך קישורי הדפים הפרטניים הם redlinks ולא סיפקו תמונות/תעתיקים.
- חמשת מועמדי הלכות עבדים עודכנו ב-3 מרשמים כך שיצביעו על קובץ כרך ד׳ הנכון ויכללו את הערת הספירה 904/906. לכל החמישה אין מיפוי עמוד (scan_page_index=null) ולא בוצעה השוואה חזותית; סטטוס סריקה וסמכות מקור נשאר pending.
- CI run 52819287388 עבר 39/39 בדיקות. המאמת מדווח 8/20 מקורות נקיים ומורשים, 13 מועמדים pending, ו-12 מקורות נוספים נדרשים.
- הסתירה בין מרשם המועמדים לדוח הפיצול נשארה מתוקנת; 18 הרשומות תואמות.
- לא ניתנה הרשאה חדשה, לא הופק packet ולא נפתח מפתח התשובות. לא הורץ inference, אימון או GPU; משקולות המודל, הרשאות השליפה ו-main/production לא שונו.
- דוח סקירה מפורט: [BLIND_EVALUATION_CANDIDATE_REVIEW_2026-12-30.md](BLIND_EVALUATION_CANDIDATE_REVIEW_2026-12-30.md).


## עדכון לאחר פתיחת שתי תמונות סריקה בכרך א׳ — 30 בדצמבר 2026

- תמונת עמוד 50 נפתחה ישירות: הכותרת "הלכות תלמוד תורה", פרק ראשון ותחילת הלכה א׳ נראים בסריקה. התעתיק לא מוגה; דף המקור הדיגיטלי revision 557055 נשאר unreviewed.
- תמונת עמוד 156 נפתחה ישירות: הכותרת "הלכות תפילה וברכת כהנים", פרק ראשון ומיקום ההלכות הראשונות נראים בסריקה. התעתיק לא מוגה; דף המקור הדיגיטלי revision 2833681 נשאר unreviewed, והווריאנטים האורתוגרפיים נשארים מתועדים.
- ארבעה מועמדים קושרו לראיות תמונה ישירה: תלמוד תורה 1:1; תפילה וברכת כהנים 1:1, 1:2, 1:3.
- ניסיונות פתיחה מחודשת לעמודים 51 ו-157 החזירו redlinks/קישורים לא נגישים; ההשוואות החזותיות הקודמות נשמרו אך לא נוספה טענת בדיקה חדשה.
- אין קידום סמכות מקור: מספר דפי המקור שנבדקו נשאר 0 ו-13 בדיקות סמכות מקור עדיין ממתינות. לא נוספו הרשאות blind-evaluation או אימון.
- לא בוצע SHA-256 חדש של ה-JSON; קריאה ישירה מ-Hugging Face הוגבלה זמנית (429).
- שער ההערכה נשאר 8/20. מפתח התשובות לא נפתח, packet לא נוצר, inference ואימון לא הורצו; לא שונו הרשאות שליפה, SFT/LoRA או משקולות.
- דוח סקירה מפורט: [BLIND_EVALUATION_CANDIDATE_REVIEW_2026-12-30.md](BLIND_EVALUATION_CANDIDATE_REVIEW_2026-12-30.md).


## CI לאחר תיעוד בדיקת תמונות הסריקה הישירות

- GitHub Actions run `52821758359` — הצלחה.
- Commit שנבדק: `b671daf8ae4e19056ea0471de57d3fe86c5cfb35`.
- תוצאת בדיקות: 40/40, `OK` (2.276 שניות).
- מאמת ההרשאות: `validated`.
- 22 הרשאות פעילות ברישום, 8 נקיות ומורשות, 14 חסומות, 8 מקורות מורשים לחבילת הערכה, 13 מועמדים ממתינים ו-12 מקורות נוספים נדרשים.
- שער ההערכה עדיין חסום; `evaluation_gate_passed = false`.
- ארבעת קישורי הראיות החדשים לתמונות סריקה נבדקו מול שלושת מרשמי המועמדים; אין שינוי בהרשאות או בסטטוס סמכות המקור.
- `approved_runtime_source_memory_data.js` נשאר ללא שינוי (blob SHA `d413e7ddacb3e4e8ae17d3cc0569ac12a8b1c7fc`); `runtime_memory_permissions.jsonl` נשאר ללא שינוי (blob SHA `94f04aa446e21e55ab2c5c75fe14785751864da6`).
- מפתח התשובות לא נפתח, לא נוצר packet ולא הופעל inference או אימון.

## סגירת ביקורת WS2 — 30 בדצמבר 2026

- ענף: `torah-ws2-blind-evaluation-20261230`.
- דוח מפורט ומרוכז: `lab/sentence_learning/BLIND_EVALUATION_GATE_CLOSEOUT_2026-12-30.md`.
- ה-HEAD שנבדק ב-GitHub Actions: `9bf2a7633e809eb3e0db08e5bc0a8dfdf5c516f4`.
- ריצת CI `52824445929`: success; קומפילציה עברה; מאמת הרשאות `validated); כל 40 בדיקות היחידה עברו ב-2.858 שניות.
- תוצאת השער נשארה `evaluation_gate_passed=false): 8/20 נקיים ומורשים; 14 הרשאות ישנות חסומות; 13 מועמדים נקיים ממתינים; דרושים 12 נוספים.
- כל 13 המועמדים נבדקו במרשמים. ל-13 קיימים revision/OID/hash/אורך ופיצול נקי ברמת הקטע; ל-8 יש מיפוי סריקה קיים אך דפי התעתיק לא מוגהים, ול-5 הלכות עבדים אין עמוד סריקה ממופה.
- לא הוענקה הרשאת Blind חדשה. אישורי שימור/אימון/שליפה אינם הומרו להרשאת Blind.
- ביקורת הפיצול הגלובלית עדיין מציגה 18 זוגות חפיפה מנורמלת (10 Train–Validation, 7 Train–Blind, 1 Validation–Blind); 8 שאלות excerpt הוחרגו ממדדים עצמאיים, אך הארטיפקטים לא נבנו מחדש. אין לטעון להפרדה גלובלית מלאה.
- מפתח תשובות לא נפתח/הורד; לא נוצר packet; לא הורץ inference או scoring; אימון ומשקולות לא שונו.
- אין שינוי ב-`main` או בייצור. עדכון workflow ותיעוד בוצעו בענף WS2 בלבד.
- מסמך התיאום שבבקשה `PARALLEL_WORKSTREAMS_2026-12-30.md` לא נמצא בנתיב המבוקש; הדוח מסביר באילו מסמכים קיימים נעשה שימוש.
- הצעד הבא: לקבל אישורי Blind נפרדים רק למועמדים שיעברו אימות עמוד/סריקה וסמכות מקור; להשלים עדכון snapshot Train/Validation/Blind ללא חפיפות מנורמלות; ורק לאחר 20 מקורות נקיים ומורשים לשקול פתיחת השער.


## המשך לאחר סגירת WS2 — שחזור ארטיפקטים ואימות עבדים

- בוצע שחזור עצמאי ישירות מארטיפקטי Train/Validation ו-public Blind questions של run 52008908088. נקראו רק `train.jsonl.gz`, `validation.jsonl.gz`, `questions.jsonl` ומניפסטים. מפתח תשובות לא הורד או נפתח.
- שוחזרו במדויק 10 חפיפות Train↔Validation, 7 Train↔Blind, 1 Validation↔Blind ואפס raw exact SHA-256 collisions; 8 מזהי ה-excerpt תואמים ל-sidecar. הארטיפקטים נשארו ללא שינוי.
- נבדקו דפי Wikisource של הלכות עבדים א–ו: בכל הדפים סטטוס page-level הוא "לא נבדק"; בכל אחד יש הפרדה בין "הגהה על פי כתבי-יד" לבין "דפוס וורשא-ווילנא". המועמדים משתמשים בקטע הדפוס, ולכן הגהת כתבי-היד אינה מאמתת אותם.
- קישור HebrewBooks המופיע בדפי המקור לא היה נגיש בכלי הבדיקה; לא נמצאה סריקה חלופית שמאפשרת לקבוע עמוד דפוס מדויק לכל חמשת מועמדי עבדים.
- סטטוס נותר 8/20 נקיים ומורשים; 13 pending; 14 הרשאות ישנות חסומות. אין קידום ואין הרשאות Blind חדשות.
- ריצת CI 52824445929 על commit 9bf2a7633e809eb3e0db08e5bc0a8dfdf5c516f4 עברה 40/40; שער ההערכה עדיין false.
- הצעד הבא: לבנות snapshot Train/Validation/Blind חדש שבו אשכולות תוכן מנורמל מוקצים לסט יחיד; לאחר מכן להרחיב את מאגר המועמדים בעזרת סריקות דפוס שניתנות לאימות ולבקש הרשאות Blind נפרדות רק לאחר אימות מלא.


## בדיקת חלופת עד דפוס למועמדי עבדים — 30 בדצמבר 2026

- נמצא בקטלוג מכון הלכה ברורה רישום של כרך "איזה הלכות מיד החזקה", פטרבורג תרי״, 1,074 עמודים; הרישום מציין שספר קנין מתחיל בעמוד 255.
- בדיקת תיעוד ביבליוגרפי נוסף מראה שזו מהדורת רמב״ם מצונזרת שהופקה ביוזמת שלטון רוסיה הצארית, ושמקורות ביבליוגרפיים מתארים שינויים/השמטות וסדר טקסט משובש. לכן היא נפסלה כעד מקור לנוסח המועמדים; עמוד 255 אינו מיפוי של הלכות עבדים א׳ ואינו הוכחת התאמה.
- לא הועתק ממנה טקסט, לא חושב hash, ולא שונה מקור/מהדורה במרשם המועמדים.
- חמשת מועמדי עבדים נשארים ללא מיפוי עמוד, ללא השוואה חזותית, וללא סמכות מקור מאומתת. כולם נשארים pending.
- דוח נימוק והקישורים: `SLAVES_CANDIDATE_ALTERNATIVE_WITNESS_REVIEW_2026-12-30.md`.
- סטטוס השער ללא שינוי: 8/20 מקורות נקיים ומורשים; דרושים עוד 12. לא נוספה הרשאת Blind, לא נפתח מפתח תשובות, לא נוצר packet, ולא הורץ inference או אימון.


## אב־טיפוס לקיבוץ תוכן מנורמל — 30 בדצמבר 2026

נוסף אב־טיפוס עצמאי בענף WS2:
- `lab/sentence_learning/content_split_grouping_prototype.py`
- `lab/sentence_learning/test_content_split_grouping_prototype.py`
- `lab/sentence_learning/CONTENT_SPLIT_GROUPING_PROTOTYPE_2026-12-30.md`

האב־טיפוס יוצר קבוצות גלובליות לפי SHA-256 של נוסח מנורמל, בלי לאחד או למחוק מראי מקום ובלי לשנות את רשומות המקור. הוא מספק בדיקת fail-closed שלפיה קבוצה אינה יכולה להתפצל בין Train, Validation ו-Blind. 10/10 בדיקות יחידה עברו מקומית; לא נטען למעבר CI על הקבצים החדשים.

נבדק מחדש snapshot הקורפוס הקיים: 101,539 Train, ‏12,480 Validation, ‏12,326 שאלות Blind מסוג excerpt. קובצו 126,345 פריטים ל-126,292 קבוצות; נמצאו מחדש 18 קבוצות חוצות חלוקה (10/7/1 לפי זוג החלוקות), ללא התאמת SHA-256 לטקסט גולמי. מפתח התשובות לא נקרא.

**מגבלה חשובה:** ה-workflow שמפעיל את בניית הקורפוס נמצא ב-WS2, אך הבונה עצמו שמור שם כקובץ gzip; לא בוצע שינוי בו ולא נטענה בדיקה מלאה של תוכנו. לכן זהו אב־טיפוס מאומת על snapshot קיים, לא תיקון משולב בבונה.

הצעד הבא הוא למסור לבעל ענף Stage C את קובצי האב־טיפוס וההצעה, לבדוק את קוד הבונה המלא בענף המקור, ולשלב את הקיבוץ לפני הקצאת חלוקות רק לאחר אישור בעלים. לאחר מכן יש להפיק snapshot חדש ולדרוש אפס חפיפות גלובליות מנורמלות לפני כל פתיחת שער.

השער נשאר **8/20**. 13 מקורות מועמדים נשארים pending; אין אישורי Blind חדשים, packet, פתיחת מפתח תשובות, inference, scoring או אימון.


## תיקון קיבוץ מנורמל בבונה Stage C — 30 בדצמבר 2026

בוצעה קריאה בלבד של קוד בונה המאגר המקורי. שורש התקלה נמצא: קיבוץ כפילויות התייחס רק ל-`NFC` ולרווחים, עם תחום המקור כחלק מהמפתח. לכן הוא לא קשר נוסחים שקולים לאחר הסרת ניקוד/פיסוק או המרת Unicode.

נוסף patch-applier לענף WS2 שמייצר עותק מועמד נפרד:
`lab/sentence_learning/apply_stagec_normalized_grouping_patch.py`.

ב-Workflow `52832421833`:
- 8/8 בדיקות הבונה המקורי עברו.
- 10/10 בדיקות אב־הטיפוס עברו.
- 9/9 בדיקות עותק הבונה המתוקן עברו.

התיקון משאיר רשומות ומראי מקום נפרדים, מחבר קבוצות תוכן מנורמלות לפני חלוקה, ומשנה את המניפסט כך שיכלול בדיקת אפס חפיפות מנורמלות. לא בוצע build על קורפוס אמיתי; ארטיפקט הקורפוס ההיסטורי ומפתח התשובות לא נגעו.

דוח ממצא/תיקון: `STAGE_C_GLOBAL_NORMALIZED_GROUPING_PATCH_REVIEW_2026-12-30.md`.

**השלב הבא:** להעביר את התיקון לבעל Stage C להכרעת מדיניות רכיבי התחומים המעורבים. רק לאחר אישור ניתן להחיל על Stage C, להריץ build אמיתי ולבחון אפס חפיפות ומאזן חלוקה. הענף Stage C נשאר ללא שינוי.

שער Blind נשאר **8/20**; אין packet, מפתח תשובות, inference או אימון.


## עדכון חדש — תוכנית חלוקה נקייה למעבר שער Blind — 30 בדצמבר 2026

נבדקו מחדש הארטיפקטים ההיסטוריים בלבד: Train/Validation artifact 17934748913 ו-public questions artifact 17935556904. מפתח התשובות לא הורד ולא נפתח.

- שחזור החפיפות אישר את 18 ההתנגשויות הקודמות: 10 Train–Validation, 7 Train–Blind ו-1 Validation–Blind.
- כל 22 מקורות ההרשאה הוצלבו מול מרשם שימור המקור; 22/22 עברו אימות SHA-256. לא נמצאה חפיפת 24-gram בין המקורות המורשים לבין עצמם.
- בבדיקת המקורות מול שאלות ה-excerpt הציבוריות נמצאו שני מקורות עם חפיפה: Mishneh Torah, Sales 19:1 (שאלה אחת) ו-Appraisals and Devoted Property 4:28 (שש שאלות). שניהם נשארים מחוץ למכסת המקורות העצמאיים. 20 המקורות האחרים נקיים מול השאלות הציבוריות.
- בוצעה סימולציה read-only של חלוקה מחדש, תוך שמירת יחידות המקור ואיחוד רכיבים בעלי טקסט מנורמל זהה. 22 המקורות ושמונת ה-excerpts שהתנגשו נשמרים מחוץ ל-Train/Validation.
- התוצאה המתוכננת: Train 100,029 רשומות / 5,970 רכיבים; Validation 12,254 / 745 רכיבים; 1,736 רשומות ב-75 רכיבים שמורים. נותרו 0 חפיפות מנורמלות Train–Validation, 0 התאמות לשמונת ה-excerpts, ו-0 מטקסטי 22 המקורות ב-Train/Validation.
- 20/22 מקורות מאושרים קיימים יכולים להיספר כמקורות נקיים לאחר בניית הארטיפקט מחדש; אין צורך בהרשאות נוספות. שני המקורות עם החפיפה הציבורית לא ייכללו במדד עצמאי.
- דוח: `CLEAN_SPLIT_REPARTITION_CANDIDATE_2026-12-30.md`.

**הסתייגות קריטית:** זו עדיין סימולציית תכנון בלבד. לא נכתבו קובצי Train/Validation חדשים, לא נוצר packet, והמאמת טרם רץ מול מניפסט חדש. לכן `evaluation_gate_passed=false` עד להפקת הארטיפקט בפועל, audit בלתי תלוי והרצת validator שמחזירה 20/20.

לא נפתח מפתח תשובות; לא הורץ inference/scoring או אימון; לא שונו הרשאות, משקולות, main או production.


## עדכון נוסף — PR Stage C ושמירת holdout — 30 בדצמבר 2026

- PR 8 נשאר Draft/open ולא מוזג: https://github.com/kerenliron123-collab/GemachStationBuild/pull/8. ה-PR check עבר 9/9 בדיקות (run 52833263591); אין review ואין אישור merge.
- עיון ב-PR מצא שה-patch הגלובלי מונע פיצול של תוכן מנורמל זהה, אך עדיין אינו מיישם reserved_holdout למקורות ההערכה הפרטית. בנוסף, workflow ההכנה שמוחלף ב-PR מפיק גם Blind questions ו-answer-key artifact אוטומטית עם build מלא.
- לכן אין למזג את PR 8 ואין להריץ את ה-full-build workflow במצב הנוכחי. נדרשים reserved_holdout ל-20 המקורות הכשירים, plan-only ללא packet/answer key, והגנה שמונעת יצירת Blind artifacts עד שהשער 20/20 עבר ואושר.
- דוח פערי שילוב: WS2_STAGEC_HOLDOUT_RESERVATION_INTEGRATION_GAP_2026-12-30.md. תוכנית החלוקה הנקייה: CLEAN_SPLIT_REPARTITION_CANDIDATE_2026-12-30.md.
- שער בפועל נשאר חסום: המאמת האחרון עדיין 8/20; תוכנית ה-20/20 היא סימולציה בלבד. לא נפתח מפתח תשובות, לא נוצר packet, לא הופעל inference/scoring או אימון; main/Stage C/production ומשקולות לא שונו.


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


## עדכון תכנון חדש — 20 מקורות עצמאיים ותוכנית Rambam נפרדת — 30.12.2026

1. **Stage C**: run 52837729727 עבר על המקור המורשה. 20 מקורות מוגנים (13 בתחום Stage C ועוד 7 Rambam) נשמרו ב-1,157 רשומות / 41 רכיבים. אפס חפיפות מקוריות או מנורמלות לחלוקות Train/Validation/Test; אפס חפיפות בין שלוש החלוקות.
2. **Rambam נפרד**: run 52838730733 עבר על 84 קובצי משנה תורה העבריים במהדורת Wikisource Mishneh Torah, רישיון CC-BY-SA. כל תשעת קטעי המקור נמצאו; שבעה עצמאיים ושניים מוחרגים מחפיפה ציבורית. תוכנית השמירה מקצה 14 פרקים / 182 יחידות ל-reserved_holdout. החלוקה המוצעת לשאר: Train 11,902; Validation 1,481; Test 1,490. אפס התנגשויות טקסט מנורמל בין החלוקות הציבוריות.
3. שתי התוצאות הן plan-only; לא נוצרו קובצי קורפוס, שאלות Blind, answer key או packet. אין inference/scoring, אימון או שינוי משקולות.
4. **השלב הבא**: למזג את שתי מדיניות ה-holdout לתהליך בנייה אחד בענף מחקר בלבד, עם plan-only חובה, בדיקות 20/20 ו-9/9, ויצירת Blind artifacts כבויה כברירת מחדל. לאחר מכן להפיק snapshot חדש של Train/Validation/Test ולהריץ validator בלתי תלוי. PR #8 עדיין Draft ולא בטוח למיזוג כפי שהוא.

דוחות: \`STAGEC_REAL_SOURCE_HOLDOUT_PLAN_RESULT_2026-12-30.md\` ו-\`RAMBAM_SEPARATE_HOLDOUT_RESULT_2026-12-30.md\` (בענף Rambam).


## עדכון WS2 — בניית מועמד חלוקה נקייה על הארטיפקט ההיסטורי — 30 בדצמבר 2026

- נבנה snapshot מועמד בפועל מתוך Train/Validation artifact `17934748913` ו-public questions artifact `17935556904`, ללא הורדת/פתיחת מפתח התשובות.
- תוצאה: Train 100,029; Validation 12,254; 1,736 רשומות ב-75 רכיבים נשמרו מחוץ לשני הסטים. 40 קבוצות רכיב הועברו בין Train/Validation (40 שורות Train→Validation, 80 Validation→Train) לשמירת רכיבים עם טקסט מנורמל זהה.
- אימות: אפס התאמות טקסט מנורמל מלאות בין Train/Validation; אפס 24-gram matches ב-Train/Validation מול 22 המקורות הפרטיים המאושרים; אפס התאמות מלאות לשמונה שאלות ה-excerpt הישנות; כל יחידות המקור נשמרו שלמות. הרצה חוזרת הפיקה ZIP זהה byte-for-byte.
- Artifact מקומי מועמד: SHA-256 `6b583d7868f52ba82139c2a8227b9a6ee6d2619cf8091c2002d4f9ab857f6dab`; 43,406,210 bytes. ZIP מכיל רק Train, Validation, manifest ו-audit מזהים/hash ללא טקסט. הדוח: `WS2_CLEAN_TRAIN_VALIDATION_CANDIDATE_2026-12-30.md`.
- בדיקה נפרדת מול public excerpt prompts מצאה שני מקורות Rambam עם חפיפה של 24 תווים לפחות ל-7 שאלות ציבוריות (Sales 19:1 — שאלה אחת; Appraisals and Devoted Property 4:28 — שש). שבעת ה-ID האלה שונים משמונת ה-ID הישנים. הם טרם נוספו ל-sidecar; לכן רק 20/22 המקורות נקיים מול השאלות הציבוריות לאחר החרגות, ושני המקורות נשארים מחוץ למניין העצמאי.
- זו חלוקה מועמדת מקומית על ה-Train/Validation ההיסטורי בלבד; היא לא הועלתה כ-GitHub Actions artifact ולא הוזנה למאמת ההרשאות. מצב המאמת המחויב נשאר 8/20 ו-`evaluation_gate_passed=false` עד להטמעת snapshot/manifest קנוני והרצת validator.
- ההבחנה מול Stage C: התכנון האמיתי של Stage C ב-run `52836165039` הוא plan-only על קורפוס מלא, שמר 13 מקורות ו-8 excerpts ב-40 רכיבים/1,144 רשומות; הוא עדיין לא יצר Train/Validation/Test חדשים. שבעת מקורות Rambam נשארו מחוץ לתחום Stage C. PR #9 לנרמול גלובלי נשאר Draft/open ולא מוזג.
- לא שונו הרשאות, artifacts היסטוריים, `main` או production; לא נוצר packet, לא נפתח answer key, לא הורץ inference או אימון, ומשקולות לא השתנו.

### החלטת המשך
אין לקדם אף אחד משני ה-snapshots לבדו. יש לבחור pipeline קנוני אחד שמחבר: grouping גלובלי של טקסט מנורמל, reserved-holdout ל-13 מקורות Stage C ולמקורות Rambam הכשירים, והחרגה מפורשת של 7 public question IDs הנוספים. אחר כך נדרש build חדש, audit בלתי תלוי ו-validator של 20/20 לפני שניתן לשקול packet.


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


## Superseding integrated plan-only result — 20 protected sources and 15 public excerpt exclusions — 30 December 2026

### Successful workflow and independent artifact verification

- Stage C workflow run [52841322738](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841322738) completed **SUCCESS** on the WS2 research branch. The original builder tests, normalized-grouping patch tests, reserved-holdout synthetic tests, manifest preparation, real-source plan-only build, output contract and artifact upload all passed.
- Read-only manifest inspection run [52841322753](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841322753) completed **SUCCESS**.
- Artifact [18278421396](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841322738/artifacts/18278421396), `stagec-reserved-holdout-plan-only`, contains exactly one file: `reserved-holdout-plan.json`. ZIP SHA-256: `2f9aec04838ec8c14c7bf73cd5998040c5ebe8bc35809c15426eb981ea84b4b5`; size 2,523 bytes. The inner JSON SHA-256 is `b885077b5a18eac35c3e22c2d35e7e2fd1acd7095bfa5230012b128ea20cbc7c`.
- The downloaded artifact was opened independently. It contains no source text, questions, answer key, packet, or corpus split files.

### New plan counts

| Partition | Planned records |
|---|---:|
| Train | 100,931 |
| Validation | 12,254 |
| Test (counts only; no test questions created) | 11,959 |
| Reserved holdout | 1,201 |
| **Total** | **126,345** |

The reserved holdout now contains **44 whole connected components**. Its count increased from the previous 1,157 records / 41 components because the seven additional public excerpt questions were added to the reservation list.

### Protected source coverage and public excerpts

- 20 independent-metric-eligible private source passages are protected in the Stage C plan: 13 in-scope passages plus seven out-of-scope Rambam passages.
- All 13 in-scope sources matched. Twelve matched their approved raw SHA-256 and normalized 24-grams. Genesis 1:1 had a different raw hash in the Stage C edition but matched 11 normalized 24-grams across four source components; all four components were reserved. No source text or edition hash was altered.
- Of the seven out-of-scope Rambam sources, six were not present in the included Stage C corpus. One (Mishneh Torah, One Who Injures a Person or Property 3:11) matched three normalized 24-grams in one Stage C component; that component was also reserved. The separate Rambam full-corpus plan [run 52838730733](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52838730733) independently reserves whole connected chapters for all nine Rambam protected passages (seven independent-metric eligible plus two public-overlap exclusions): 14 chapters / 182 segments; zero protected chapters in its planned public splits.
- **15 public excerpt question IDs** are now reserved outside the Stage C public partitions and excluded from independent excerpt metrics: the original eight cross-split collision questions plus seven newly identified public excerpt/source overlaps. The exact fifteen IDs and normalized hashes are in `blind_public_question_collision_exclusions_2026-12-30.json`; the Stage C planner confirmed all fifteen IDs matched.

### Zero-leakage checks

- Protected-source raw hash leakage in Train/Validation/Test: 0.
- Protected-source connected-component leakage in Train/Validation/Test: 0.
- All 15 reserved public excerpt hashes leaking into Train/Validation/Test: 0.
- Normalized-content collisions: Train–Validation 0; Train–Test 0; Validation–Test 0.
- Workflow assertions validated the exact set of all fifteen QIDs, not merely the total count.

### Tests and safeguards

- Private blind security / permission CI [run 52841474633](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841474633) completed **SUCCESS**: Python/Node compilation, separate permission validator and all 40 tests passed. The validator output still records the historical committed split count; see the gate note below.
- All actions were performed on isolated research branches. The Stage C source branch and `main` were not modified or merged.
- `answer_key_opened=false`, `answer_key_downloaded=false`, `public_blind_questions_created=false`, `answer_key_created=false`, `packet_created=false`, `inference_run=false`, `scoring_run=false`, `training_started=false`, `model_weights_changed=false`.
- Runtime retrieval, rewrite, SFT/LoRA and weight-update permissions remain false.

### What this does — and does not — certify

This is now a successful **real-source hash-only plan** with 20 protected private source passages and 15 public excerpt exclusions. It is not a generated Train/Validation/Test dataset. The Stage C workflow intentionally emitted only a plan JSON; no data partitions or Blind questions were written.

The committed `blind_evaluation_split_isolation.json` still points to the historical Train/Validation snapshot, so the existing permission validator's operational source count remains **8/20** until a new authoritative split artifact is generated and independently checked against the new manifest. Do not report the overall evaluation gate as passed. The correct distinction is: **20 sources reserved in the plan; 8/20 on the older committed split snapshot; no final 20/20 validator result yet**.

The earlier local candidate `WS2_CLEAN_TRAIN_VALIDATION_CANDIDATE_2026-12-30.md` is superseded for canonical planning purposes. It is not the artifact to use for evaluation because it predates the final integrated 15-excerpt Stage C holdout plan.

### Exact next stage

Build a new Train/Validation-only data artifact from the pinned Stage C corpus with the verified normalized grouping and mandatory reserved-holdout manifest; keep test/Blind generation and answer-key output disabled. Separately keep the chapter-level Rambam reservation applied to any Rambam data snapshot. Then run independent hash, component and normalized overlap audits, update the committed split-isolation manifest to that exact artifact, and run the validator. Only a validated 20/20 split-clean and separately authorized result can reopen the evaluation-gate decision. No Blind packet or inference is authorized by this plan-only pass.


## New verified Train/Validation-only artifact — 30 December 2026

- Stage C workflow [run 52845194603](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52845194603) completed SUCCESS. The downloaded artifact [18278898258](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52845194603/artifacts/18278898258) is `stagec-train-validation-only-20sources-15excerpts`, 29,828,995 bytes, ZIP SHA-256 `da6d0f404315301cf47c8cd25268ff79257fcd9443d3e1feba82799190cf0f79`.
- Independent post-download verification passed: ZIP CRC OK; exactly four files; Train 100,931 records; Validation 12,254; withheld Test 11,959; reserved holdout 1,201 records / 44 connected components.
- All 15 public excerpt QIDs and all 20 protected source IDs are accounted for in the hash-only reservation audit. Stage C scope includes 13 private sources; seven additional Rambam sources remain outside this corpus and require their own Train/Validation artifact.
- Zero normalized Train/Validation overlap; zero private source raw-hash, protected component, or excerpt-hash leakage; every output `text_sha256` recomputed; no duplicate record IDs. Independent validation after artifact download also passed.
- ZIP includes only `train.jsonl.gz`, `validation.jsonl.gz`, `reserved_component_audit.json`, and `manifest.json`. No Test file, Blind questions, answer key, packet, inference, scoring, training, or weight changes were made.
- Detailed counts, per-file hashes and scope boundaries: `STAGEC_TRAIN_VALIDATION_ONLY_RESULT_2026-12-30.md`.

**Gate status:** Stage C Train/Validation data now exists and is independently verified. Do not raise the overall clean-source validator from 8/20 yet: the seven Rambam sources are a separate corpus and have not yet been materialized into a corresponding Train/Validation-only artifact. Evaluation gate remains false.

**Next:** build and independently verify Rambam Train/Validation-only output against the pinned 84-file corpus and chapter-level 9-passage holdout, then run combined 20-source split-isolation validation.


## Final cross-corpus split and source-permission closure — 30 December 2026

- Stage C + Rambam Train/Validation artifacts are both built and independently inspected after download. The combined totals are Train **112,785**, Validation **13,741**, Test withheld **13,449**, Reserved holdout withheld **1,425** (141,400 source records total).
- Cross-corpus normalized duplicate assignment is consistent: six duplicate hashes remain Train/Train and one remains Validation/Validation; no Train/Validation, Validation/Train, Train/Test/holdout or Validation/Test/holdout leakage was found.
- The active split-isolation manifest is now reconciled to 20 split-clean permissions and two public-overlap exclusions. The former 8/14 split classification is preserved as historical evidence.
- Validator CI [52848480148](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52848480148) passed: 20 clean permissioned sources, 2 blocked, 0 further approvals needed, 41 tests passed.
- **The full quality gate remains closed:** no paired blind review/scoring and no positive confidence interval have been completed. There are no Blind packets, answer keys, inference results, training runs or model-weight changes.

Detailed audit: `COMBINED_STAGEC_RAMBAM_SPLIT_ISOLATION_RESULT_2026-12-30.md`.  
Rambam details: `RAMBAM_TRAIN_VALIDATION_ONLY_RESULT_2026-12-30.md` on branch `torah-ws2-rambam-holdout-20261230`.


## Newly authorized single-source paired run — Genesis 1:1 — 30 December 2026

A research-only workflow [run 52849503119](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849503119) was started for the one exact-source pair named by `single_source_experiment_target.json`: Genesis 1:1, Miqra according to the Masorah. No earlier source pair is selected or rerun.

Pre-run gates completed successfully:
- exact approved source row and SHA-256 verified;
- separate read-only runtime-retrieval permission verified for the same approval ID and exact hash;
- runtime scope remains `read_only_exact_source_retrieval`;
- SFT, LoRA, model rewrite and weight-update flags are all false.

At the latest status check, the workflow is still building its local llama.cpp inference server. The model has not yet been downloaded/started and the paired baseline/memory calls have not yet run. Therefore there is **no experiment result yet**.

The workflow is designed to run exactly one paired baseline/memory experiment with strict source fidelity in both arms. All proposed outputs must remain `pending`; it explicitly fails if model weights change, human ratings are claimed, or an output-quality improvement claim is made. This one-source experiment does not satisfy the 20-source blind quality gate by itself.
