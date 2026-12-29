# Handoff למסלול האורכי — audit חפיפות חוזר — 29.12.2026

## עדכון מסלול המחקר
- ענף המחקר: torah-lab-repo-optimization
- ראש ענף המחקר בעת ההעברה: 85304a8c12f43de42311ada44b4a221c8168fd61
- קובץ הכלי: lab/repository_optimization/audit_split_content_collisions.py
- בדיקות: lab/repository_optimization/test_audit_split_content_collisions.py — 8/8 עברו מקומית.
- הוראות: SPLIT_COLLISION_AUDIT_TOOL_2026-12-29.md
- שחזור היסטורי: SPLIT_COLLISION_AUDIT_REPRODUCTION_2026-12-29.md
- דוח ניסויים: EXPERIMENT_RESULTS_2026-12-29.md
- רישום מלא: NORMALIZED_SPLIT_COLLISION_REGISTER_2026-12-29.md

## ממצאי audit ששוחזרו
על Artifacts של run 52008908088 (26.12.2026):
- train: 101,539.
- validation: 12,480.
- blind excerpt prompts מסוג reference_lookup_exact_excerpt: 12,326.
- train-validation: 10 חפיפות מנורמלות.
- train-blind: 7.
- validation-blind: 1.
- raw exact SHA-256: אפס בכל המעברים.
- 35 קבוצות כפילות מנורמלת בתוך train; אפס בתוך validation ו-blind.
- זמן ריצה בסביבת הבדיקה: 17.12 שניות; peak RSS כ־266 MB.

**תיקון ספירה חשוב:** 8 שאלות blind מסוג reference_lookup_exact_excerpt מושפעות. לכל רשומה יש גם prompt מסוג verbatim_retrieval_exact_reference, אבל הוא מציג מראה מקום בלבד ולא את הקטע החוזר. אין לספור 16 שאלות מושפעות; יש לסמן/להחריג 8 שאלות excerpt בלבד במדד איתור מראי המקום עד להכרעה.

הכלי קורא את train, validation ואת questions.jsonl בלבד; אינו פותח answer key או מפת מיפוי. הוא כלי audit ולא משנה Artifacts, workflows, הרשאות או משקולות. הכלי אינו מאמת מראי מקום או רישיונות.

## עדכון שנצפה במסלול האורכי בעת ההעברה
ענף torah-lab-stage-c נצפה כעת ב־364029acf4340e5e448ec3cf58a6d4bf0449629b.
מאז head הקודם שנבדק, נוספו בניית בקשות הרשאת שליפה נפרדת ו־CI:
- 19 בקשות שליפה נוספות נוצרו במצב pending_user_decision בלבד.
- מקור אחד בלבד מורשה כרגע לשליפה; 19 בקשות נוספות אינן הרשאות.
- 0 מקורות מורשים לאימון.
- project_training_run_authorized=false.
- blind_quality_gate_passed=false.
- gpu_training_ready=false.
- training_started=false; model_weights_changed=false.
- אחוז התקדמות כולל כפי שמופיע בדוח stage-c: 43%.
- ה-smoke הכבד נשאר כבוי. לא להסב pending permission requests להרשאות; נדרשת החלטה נפרדת.

## פעולות מומלצות למסלול האורכי
1. בכל build חדש להריץ את כלי ה־collision audit על פלט train/validation ועל blind questions בלבד, ולשמור JSON + Markdown כתוצרים של אותה ריצה.
2. לא להוסיף את הכלי כ־CI gate אוטומטי לפני החלטה איך לטפל בנוסחאות חוזרות, התאמות קצרות ופסוקים מקבילים. אפשר להפעיל ידנית/בשלב בדיקת איכות.
3. עד להכרעה, לסמן את 8 שאלות ה־excerpt החופפות ב־blind כ־pending או להוציאן ממדד reference lookup. לנהל בנפרד את 10 חזרות train-validation.
4. לא לשנות את ה־Artifacts הישנים. יצירת holdout חדש מחייבת build, manifest ו־SHA חדשים; אין לקרוא מפתח תשובות במסגרת audit הזה.
5. להמשיך להפריד בין הרשאת שליפה, הרשאת הערכה והרשאת אימון. במיוחד, Choshen Mishpat 388:3 נשאר pending לשימוש הערכה ואינו מאושר לאימון על בסיס הדוח הזה.

## תחום השינויים בענף המחקר
השינויים האחרונים בענף זה מוגבלים לששת הקבצים תחת lab/repository_optimization:
- כלי Python חדש.
- בדיקות יחידה חדשות.
- מדריך שימוש.
- דוח שחזור.
- תיקון רישום השאלות שנפגעו.
- עדכון דוח הניסויים.

לא בוצעו שינויים ב־torah-lab-stage-c, main, production, workflows, train/validation/test, secrets, checkpoints או weights. אין PR או merge.


## עדכון מצב מקביל בענף האורכי — 29.12.2026, snapshot מאוחר

נבדק ראש הענף `torah-lab-stage-c`: `4954b9f27ea9b2fabda579c789bef56451aab990`. מאז snapshot הקודם `364029acf4340e5e448ec3cf58a6d4bf0449629b` נוספו שני commits ששינו רק:
- `lab/sentence_learning/approved_runtime_source_memory_data.js`
- `lab/sentence_learning/runtime_memory_permissions.jsonl`

בדיקה ישירה של קובצי הרישום מצאה:
- 20 רשומות הרשאת שליפה, כולן `permission_status=approved` ו־`runtime_retrieval_allowed=true`.
- פילוח: תנ״ך 6, בבלי 4, ירושלמי 4, רמב״ם 4, שולחן ערוך 2.
- 19 הרשאות נוספות קיבלו תיעוד מפורש שאושרו לשימוש `read_only_exact_source_retrieval`; הרשאה אחת קיימת קודמת נשמרה ללא שינוי.
- בכל 20 הרשומות: `sft_eligible=false`, `lora_eligible=false`, `blind_evaluation_allowed=false`, `private_blind_holdout_eligible=false`.
- לכן יש כעת 20 מקורות לשליפה מדויקת בלבד, אך **אפס מקורות המורשים לאימון ואפס מקורות/זוגות המורשים להערכה עיוורת** לפי שדות ההרשאה. אין להתייחס ל־20 אלה כהשלמת שער 20 הזוגות.
- בדיקת commit status של GitHub החזירה רשימת statuses ריקה; לא מצאתי אישור CI לרישום החדש, ולכן נדרש אימות validator/CI בענף האורכי.

העדכון נצפה בלבד; מסמך זה עודכן בענף המחקר ולא נכתב דבר לענף `torah-lab-stage-c`. הרשאות השליפה אינן משנות את מסקנות ה־collision audit: 8 שאלות excerpt עיוורות חופפות היסטוריות, והכלי החדש אינו רשאי לפתוח מפתח תשובות. אין אימון, שינוי משקולות או שינוי ל־main/production.


## תיקון snapshot הרשאות stage-c — בדיקה מאוחרת יותר, 29.12.2026

הסעיף הקודם שתיאר 20 הרשאות שליפה מתייחס ל-snapshot קודם ומוחלף בממצאים העדכניים:

- כעת נמצאו 19 הרשאות `read_only_exact_source_retrieval` מאושרות, מול 19 רשומות JS תואמות ו-21 אישורי מקור. חלוקה: תנ״ך 6, בבלי 4, ירושלמי 4, רמב״ם 4, שולחן ערוך 1.
- התאמה של מזהי מקור/אישור וגיבוב Git של קובץ ה-JS תקינה. עדיין 0 הרשאות אימון ו-0 הרשאות הערכה עיוורת. נדרש מקור נוסף אחד כדי להגיע לסף 20 מקורות שליפה ל-smoke.
- חושן משפט שפ״ח:ג׳ הופיע ב-snapshot הקודם והוסר כעת מרישום runtime ומקובץ ההרשאות, אך נשאר ב-`human_approvals.jsonl`. סיבת ההסרה אינה מפורשת בקבצים שנבדקו; אין להסיק ביטול מפורש, ואין להחזירו ללא הבהרה והרשאה תקפה.
- נמצא שהוולידטור הקיים צפוי להיכשל: ברשומת אורח חיים קי״ז:ד׳ חסרים `permission_approval_scope`, `sft_training_excluded_by_user`, `public_test_overlap`; ב-18 הרשומות החדשות שדה ראיית האישור שונה בין JSONL ל-JS ולכן בדיקת השוויון המדויק נכשלת.
- דוחות stage-c עדיין מתארים 1 הרשאה ו-19 בקשות pending; הם אינם משקפים את הרישום החי.

הבדיקה היא סטטית מול תנאי הוולידטור והרשומות, לא הרצת Python או CI. פירוט, גיבובי הקבצים והצעדים המדויקים: [STAGE_C_RUNTIME_PERMISSION_AUDIT_2026-12-29.md](STAGE_C_RUNTIME_PERMISSION_AUDIT_2026-12-29.md).

הבדיקה נשמרה בענף המחקר בלבד. אין שינוי ב-stage-c, ב-main, בייצור, ב-workflows, בנתונים, בהרשאות או במשקולות.


## תיקון snapshot הרשאות — revalidation אחרי CI מוצלח — 29.12.2026

העדכון הזה מחליף את סעיף התיקון הקודם שהסתיים בטענה על שלושה שדות חסרים ו-18 אי-התאמות ראיית אישור. אותה אזהרה אינה תקלה פעילה ב-snapshot העדכני.

- ענף stage-c נבדק בראש 2e73748ad7f25fe70da45b4dad7d2bc32f59dc34.
- נמצאו 19 הרשאות שליפה פעילות, 19 רשומות JS תואמות ו-19 approval/source IDs ייחודיים. ה-Git blob SHA בכל ההרשאות תואם ל-JS registry הנוכחי.
- כל 19 ההרשאות מוגבלות ל-read_only_exact_source_retrieval; SFT/LoRA/שכתוב/עדכון משקולות/Blind/private holdout נשארים false.
- CI #52590287579 עבר על commit d77a2b5749a6e7faf223c53436861f1ea0faa277: permission validator success, Python 293/293, Node 95/95. מאז ועד ראש הענף הנוכחי השתנו רק HANDOFF, PROJECT_PROGRESS ו-RUNTIME_RETRIEVAL_PERMISSION_REVIEW_GUIDE; קובצי ההרשאות, ה-JS, הוולידטור והבדיקות לא השתנו.
- חושן משפט שפ״ח:ג׳ אינו בקשת הרשאה שאבדה ללא הסבר: קיים אישור שימור נוסח, אך שליפה חסומה ב-fail-closed exclusion בשל סתירת זכויות Sefaria PD מול NLI copyright_restricted_no_license והיעדר אימות scan/layer. אין להפעיל עד יישוב הסתירה. ברכות ב׳ ע״א/משנה נשאר לא שלם.
- פילוח 19 הפעילים: תנ״ך 6, בבלי 4, ירושלמי 4, רמב״ם 4, שו״ע 1. רישיונות: CC-BY 4, CC-BY-SA 14, PD 1.
- קובץ training_rights_decisions.jsonl מכיל 14 החלטות pending ו-0 הרשאות אימון.
- נקודת ייעול קריטית: הרשאת שליפה 20 לא תפתח את שער ה-Blind; כל 19 הרשאות השליפה אוסרות שימוש ב-holdout ובהערכה עיוורת. צריך מסלול הרשאה נפרד להערכה עיוורת ו-holdout פרטי, ומסלול נפרד לזכויות אימון.
- שערים נשארים: 19 runtime retrieval; 0 blind/private holdout; 0 training; project_training_run_authorized=false; blind_quality_gate_passed=false; gpu_training_ready=false; training_started=false; model_weights_changed=false. ההתקדמות בפרויקט 43%.
- דוח revalidation מלא: STAGE_C_RUNTIME_PERMISSION_AUDIT_2026-12-29.md. ניתוח פערי ההרשאה והמלצת ההמשך: NEXT_PERMISSION_GATE_ANALYSIS_2026-12-29.md.

העדכון נשמר בענף המחקר בלבד. אין שינוי ב-stage-c, main או production, ואין PR/merge.

## ממצא נוסף למסלול האורכי — אכיפת הרשאת Blind לפני יצירת packet

- בדיקה ישירה של run_multi_source_memory_experiment.py, prepare_blind_review.py ו-test_blind_review.py מצאה ששלב יצירת Blind מאמת paired reports ו-strict fidelity, אך אינו מאמת הרשאה נפרדת להערכה עיוורת/holdout לכל מקור.
- דוח multi-source שומר permission_id/approval_id/source_id ו-usage_scope, אך לא מעביר blind_evaluation_allowed או private_blind_holdout_eligible. בונה packet אינו מקבל קובץ הרשאות Blind ואינו משווה SHA מול הרשאה כזו.
- בדיקות blind-private-eval-tests.yml מכסות packet/הצפנה; לא נמצאו בהן בדיקות הרשאה. ה-workflow הכבד torah-dictalm-sentence-smoke.yml מושבת ב-if:false, ולכן לא זוהתה כרגע הרצה אוטומטית פעילה שיוצרת packet ללא הרשאה. זהו פער הגנתי לפני הפעלה ידנית או עתידית.
- כל 19 הרשאות השליפה הפעילות מסומנות blind_evaluation_allowed=false ו-private_blind_holdout_eligible=false. אין להשתמש בהן ל-Blind ללא אישור נפרד.
- הצעה מפורטת: BLIND_PERMISSION_ENFORCEMENT_PROPOSAL_2026-12-29.md. אין שינוי ב-stage-c; זו הצעה בלבד.



## Revalidation מעודכן של הרשאות stage-c ו-CI — 29.12.2026, snapshot מאוחר

נבדק ראש הענף `torah-lab-stage-c`: `aaf40a1e1ce40e0087e7822e391059228bd17e33`.

- **19 הרשאות שליפה פעילות** תואמות ל-19 רשומות JS; 21 אישורי מקור. כל 19 ההרשאות הן read_only_exact_source_retrieval בלבד, וכל שדות SFT/LoRA/שכתוב/משקולות/Blind/private holdout נשארו false.
- הוולידטור בפועל עבר ב-CI #52597432984: `status=validated`, 19 הרשאות, 19 רשומות JS. באותה ריצה עברו 301 בדיקות Python ו-95 בדיקות Node.
- CI פרטיות #52597432999 עבר 24/24; מאמת Blind דיווח 0 הרשאות הערכה פעילות, 0 מקורות מורשים לחבילה, ו-1 החרגה עקב הערכה עיוורת קודמת.
- 17 בקשות הרשאת Blind נשארו pending_user_decision; 0 holdout פרטי, 0 packet ו-0 דירוגים חדשים.
- 14 החלטות זכויות אימון עדיין ממתינות; 0 מקורות אימון מורשים. שער איכות עיוור ו-GPU נשארו סגורים; אימון לא התחיל, משקולות לא השתנו; ההתקדמות הכוללת 43%.
- שני אישורי מקור אינם משויכים להרשאת שליפה: חושן משפט שפ״ח:ג׳ חסום במפורש בשל סתירת זכויות Sefaria PD מול NLI copyright_restricted_no_license והיעדר אימות scan/layer; ברכות ב׳ ע״א/משנה נשאר לא שלם. אין להחזיר אף אחד מהם למרשם ללא סגירת החסם.
- ממצא קודם על שלושה שדות חסרים ו-18 אי-התאמות ראיית אישור אינו תקלה פעילה: ה-validator האמיתי עבר כעת על ה-snapshot, ואין לתקן מחדש את 19 הרשומות על בסיס הממצא הישן.
- דוח האימות המלא: [STAGE_C_PERMISSION_STATUS_REVALIDATION_2026-12-29.md](STAGE_C_PERMISSION_STATUS_REVALIDATION_2026-12-29.md).

הבדיקה הייתה לקריאה בלבד ב-stage-c; הדוח והעדכון נשמרו בענף המחקר הזה בלבד. לא שונו stage-c, main, production, workflows, נתונים, הרשאות או משקולות; אין PR או merge.



## סנכרון snapshot לאחר עדכון תיעוד נוסף ב-stage-c — 29.12.2026

- ראש ענף stage-c העדכני: `93ba13edba6a039c3237a57c8e6bff755f8381ee`.
- השוואה מול commit האימות `aaf40a1e1ce40e0087e7822e391059228bd17e33` מראה ששני הקבצים היחידים שהשתנו אחריו הם `lab/sentence_learning/HANDOFF_2026-12-29.md` ו-`lab/sentence_learning/PROJECT_PROGRESS_2026-12-29.md`. אין שינוי בקובצי הרשאות/מקורות/JS/validator/tests.
- לכן תוצאות CI #52597432984 (19/19 הרשאות מאומתות, 301 Python, 95 Node) ו-#52597432999 (24/24 בדיקות פרטיות, 0 הרשאות Blind) עדיין מכסות את קובצי הליבה הנוכחיים. לא נטען שריצת CI חדשה הופעלה על commit התיעוד.
- דוחות stage-c עצמם עודכנו ותואמים: 17 בקשות Blind pending, 0 הרשאות Blind, 0 holdout/packet, 14 החלטות אימון pending, 0 מקורות אימון מורשים; התקדמות הפרויקט 43%.

הדוח המלא עודכן עם סנכרון זה: [STAGE_C_PERMISSION_STATUS_REVALIDATION_2026-12-29.md](STAGE_C_PERMISSION_STATUS_REVALIDATION_2026-12-29.md).


## עדכון stage-c — 17 הרשאות Blind ואימות CI עדכני — 29.12.2026

- ראש ענף stage-c שנבדק: `9906590cf1b186fcc697dd92a137120cd074e81b`.
- מאגר הרשאות ההערכה העיוורת כולל **17 הרשאות מאושרות** בהיקף `private_blind_evaluation_only`; כולן מאפשרות Blind/private holdout בלבד. אין להן הרשאת runtime retrieval, SFT, LoRA או עדכון משקולות.
- תור ההחלטות כולל 17 רשומות `approved_by_user`. CI #52598347029 אישר 17 הרשאות, 17 מקורות המורשים להכנת packet, החרגה אחת בשל שימוש קודם ב-Blind ו-24/24 בדיקות.
- CI מעבדת הלמידה #52598347032 עבר: 301 בדיקות Python ו-95 בדיקות Node. באותו commit שני ה-workflows רצו בנפרד על אותו SHA.
- עדיין לא נוצר holdout או packet ולא נאספו דירוגים חדשים. 17 הרשאות אינן משלימות את רף האיכות של לפחות 20 מקורות מזווגים; נדרשים לפחות שלושה מקורות נוספים, ולאחר מכן דירוג והשגת שיפור מובהק לפי שער האיכות.
- 14 החלטות זכויות אימון pending; 0 הרשאות אימון; GPU false; אימון לא התחיל, המשקולות לא השתנו; התקדמות הפרויקט 43%.
- דוח revalidation מעודכן: [STAGE_C_PERMISSION_STATUS_REVALIDATION_2026-12-29.md](STAGE_C_PERMISSION_STATUS_REVALIDATION_2026-12-29.md).

## ממצא ייעול CI — כפילות 24 בדיקות וביטולי pushes

- באותו commit stage-c שני workflows הופעלו: הכללי [#52598347032](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52598347032) והייעודי Blind [#52598347029](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52598347029).
- הכללי הריץ 301 בדיקות Python; הייעודי הריץ 24 בדיקות מארבעה מודולים שכבר נכללים ב-`python -m unittest` הכללי. לכן 24 בדיקות בוצעו פעמיים על אותו SHA.
- במדגם 100 Actions runs אחרונות: 33 ריצות מעבדת למידה, 9 מהן cancelled (27.3%); concurrency מוגדר `cancel-in-progress: true`.
- המלצה למסלול האורכי: להשאיר ב-workflow הייעודי את validator, compile ו-OpenSSL, ולהריץ את 24 בדיקות ה-unittest שם רק ב-`workflow_dispatch`; על push הן כבר נכללות בחבילת 301 הבדיקות הכללית. לפני אימוץ יש לשמר כיסוי נתיבים מלא. בנוסף, לרכז שינויים קשורים ל-commit אחד לפני push, ולא לשנות concurrency policy.
- דוח audit: [CI_DUPLICATE_TESTS_AND_PUSH_CANCELLATION_AUDIT_2026-12-29.md](CI_DUPLICATE_TESTS_AND_PUSH_CANCELLATION_AUDIT_2026-12-29.md).

הבדיקה נשארה לקריאה בלבד ב-stage-c. במסלול המחקר נשמרו דוחות והמלצות בלבד; לא שונו workflows, הרשאות, נתוני ניסוי, main או production. אין PR או merge.


## עדכון חסם ההערכה העיוורת לאחר סנכרון דוחות stage-c — 29.12.2026

- ראש stage-c העדכני: `9797dc677cb7e8737eab448096234b94311b3bdb`. מאז commit האימות `9906590cf1b186fcc697dd92a137120cd074e81b` השתנו רק דוחות HANDOFF ו-PROJECT_PROGRESS; לכן CI #52598347029 ו-#52598347032 ממשיכים לכסות את קובצי הקוד/הרשאות, ולא נטען שרץ CI נוסף על commit התיעוד.
- דוחות stage-c אומרים במפורש שאין זוגות baseline/memory מוכנים עבור 17 המקורות המאושרים.
- הרשאת `private_blind_evaluation_only` אינה כוללת יצירת מועמדים חדשים או inference. אין להפעיל מודל כדי ליצור זוגות ללא הרשאה נפרדת ומפורשת.
- אפשרות ההמשך המאושרת כרגע היא לאתר דוחות זוגיים קיימים שהופקו כדין; אם אין כאלה, יצירת מועמדים תחייב אישור נוסף ומוגדר. עד אז 0 packet, 0 holdout, 0 דירוגים ו-gate איכות false.
- עדכון זה מחליף את ההנחה ששלוש הרשאות נוספות בלבד יספיקו: רף 20 הזוגות הוא תנאי הכרחי, אך החסם המיידי הוא היעדר זוגות השוואה תקפים.

דוח CI והכפילות עודכן עם הסנכרון: [CI_DUPLICATE_TESTS_AND_PUSH_CANCELLATION_AUDIT_2026-12-29.md](CI_DUPLICATE_TESTS_AND_PUSH_CANCELLATION_AUDIT_2026-12-29.md).


## הצעת מימוש לייעול CI — 29.12.2026

- הוכחה כפילות של 24 בדיקות Blind בין ה-workflow הייעודי לבין `python -m unittest` במעבדה הכללית כאשר שניהם מופעלים על אותו push.
- הוצעה חלוקת אחריות: המעבדה הכללית מריצה את כל 301 הבדיקות; ה-workflow הייעודי ממשיך להריץ validator/compile/OpenSSL ב-push, ומריץ את 24 בדיקות היחידה רק ב-`workflow_dispatch`.
- זוהו שלושה נתיבי תלות שחסרים ב-path filter של workflow Blind: `approved_runtime_source_memory_data.js`, `human_approvals.jsonl`, `validate_runtime_memory_permissions.py`. יש להוסיף אותם כדי ששינוי בנתוני המקור או parser יפעיל את המאמת.
- הוצע להוסיף את קובצי workflow Blind ו-DictaLM smoke ל-paths של המעבדה הכללית כדי ששינוי בתצורת pipeline יפעיל את בדיקות המעבדה המלאות.
- נדרש להוסיף Node 22 (ו-OpenSSL check) ל-job הכללי של Python: `test_private_blind_webcrypto.py` מפעיל Node מתוך Python, וכרגע הוא עושה skip אם Node חסר.
- דוח הצעה מלא עם YAML ו-9 בדיקות קבלה: [CI_BLIND_TEST_DEDUPLICATION_PROPOSAL_2026-12-29.md](CI_BLIND_TEST_DEDUPLICATION_PROPOSAL_2026-12-29.md).
- לא בוצעו שינויים ב-workflows או בענף stage-c. ההצעה ממתינה לאימוץ על ידי המסלול האורכי; לא נוצר PR ולא בוצע merge.


## ביקורת חזרה של Kaggle GPU — 29.12.2026

- במדגם 100 Actions runs האחרונות בענף stage-c נמצאו 29/29 ריצות כושלות של workflow Kaggle GPU preflight #472184493, בין 06:41 ל-07:25 UTC.
- Run #31 [52472679645](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52472679645) הגיש kernel בהצלחה, אך Kaggle החזיר ERROR. פלט ה-notebook: nvidia-smi לא נמצא, PyTorch 2.11.0+cpu, torch_cuda_build=null, cuda_available=false, gpu_device_count=0.
- Read-only session Run #6 [52472866255](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52472866255) הצליח באימות/קריאה; ה-metadata שהוחזר הציג enable_gpu=true, machine_shape=NvidiaTeslaT4, אך docker_image=gcr.io/kaggle-images/python@sha256:... (CPU image). 5/6 ריצות read-only status במדגם הצליחו.
- prepare_kaggle_probe.py מגדיר docker_image ו-docker_image_pinning_type, שאינם חלק מרשימת השדות המתועדת ב-Kaggle CLI; שדות enable_gpu ו-machine_shape וכן --accelerator NvidiaTeslaT4 כן מתועדים. הסיבה המדויקת ל-CPU image למרות accelerator T4 אינה מוכחת.
- ה-workflow מופעל על lab/kaggle/**, הכולל גם Markdown תיעודי. לכן שינוי מסמך בלבד עשוי להגיש שוב GPU kernel. הצעה: להפוך runtime GPU dispatch לידני בלבד, ליצור static-only validation אוטומטי לקוד/metadata, להפסיק retry אוטומטי לאחר חתימת CPU-image mismatch, ולהשאיר את בדיקות ה-quota/active-session/read-only credentials הקיימות.
- דוח מלא והצעת תיקון: [KAGGLE_GPU_PREFLIGHT_RETRY_AUDIT_2026-12-29.md](KAGGLE_GPU_PREFLIGHT_RETRY_AUDIT_2026-12-29.md).

אין לבצע ניסיון GPU נוסף עד לשינוי מאומת ב-runtime/accelerator metadata או לתיקון מאומת מצד Kaggle. בדיקה זו הייתה לקריאה בלבד; לא נשלח kernel, לא נצרכה quota, לא שונו workflows/branches אחרות, ולא הופעל אימון.


## Snapshot עדכני — split collision audit של 17 הרשאות Blind — 29.12.2026

- ראש stage-c: 9797dc677cb7e8737eab448096234b94311b3bdb.
- 17 הרשאות Blind אושרו והוולידטור עבר CI. ריצות #52598347029 ו-#52598347032 הצליחו; 24/24 בדיקות Blind, 301/301 Python ו-95/95 Node.
- בדיקה עצמאית מול train/validation מצאה 13/17 חפיפות תוכן: 12 התאמות SHA מדויקות ועוד בראשית א׳:א׳ עם התאמת מראה מקום ורצף עיצורים מלא. 12 מקורות ב-train ומקור אחד ב-validation.
- ארבעת המקורות היחידים ללא חפיפה שנמצאה: ארבעה קטעי רמב״ם — ערכין וחרמין ד׳:כ״ח; מעשר שני ונטע רבעי ז׳:ב׳; מכירה י״ט:א׳; חובל ומזיק ג׳:י״א.
- לא נמצאה התאמת תוכן ל-17 המקורות בתוך questions.jsonl של ה-Blind הציבורי. מפתח התשובות לא נפתח.
- המאמת ב-stage-c אינו משווה ל-train/validation; לכן private_blind_holdout_eligible=true אינו הוכחה לבידוד בפועל. מומלץ להוסיף split-isolation fail-closed ולסמן 13 כמוחרגי private holdout, בלי לפרש זאת כביטול הרשאת הערכה.
- אין זוגות baseline/memory זמינים עבור 17 המקורות; 0 packet ו-0 דירוגים. אין inference או יצירת מועמדים חדשים בהרשאת evaluation-only.
- זכויות אימון נותרו 14 pending;‏ training_authorized=0; GPU=false; training_started=false; weights unchanged; progress=43%.
- כלי מחקר: audit_blind_holdout_split_collisions.py ו-test_audit_blind_holdout_split_collisions.py; דוח מלא: BLIND_HOLDOUT_SPLIT_COLLISION_AUDIT_2026-12-29.md.

העדכון בענף המחקר בלבד. stage-c,‏ main ו-production לא שונו.

## הבהרה לגבי קובץ הכלי — סטטוס מסירה

קוד הכלי ובדיקות היחידה נוצרו ונבדקו בסביבת העבודה המקומית: 8/8 בדיקות עברו, והרצה חוזרת על קובצי ה-artifact האמיתיים נתנה 13 חפיפות ו-4 מקורות ללא חפיפה שנמצאה. **קובצי ה-Python עצמם אינם כרגע חלק מה-commit בענף GitHub**; בענף נשמרו הדוח, המסקנות והוראות ההמשך בלבד. קובצי העבודה המקומיים מצורפים לתשובת הצ'אט להורדה, ואין להניח שקיימים ב-checkout של GitHub עד להוספתם ב-commit נפרד.

## עדכון pair-artifact — ארבעה זוגות קיימים מתוך 20 — 29.12.2026

- נמצאה הרצה היסטורית מוצלחת #51652592224, artifact `17796591186`, המכילה 20/20 זוגות baseline/memory שהושלמו.
- מתוכה ארבעה זוגות רמב״ם תואמים בדיוק ל-source approval ID, ל-SHA-256 של המקור הנוכחי ולהרשאות Blind נפרדות שאושרו ב-29.12: מכירה י״ט:א׳; מעשר שני ונטע רבעי ז׳:ב׳; ערכין וחרמין ד׳:כ״ח; חובל ומזיק ג׳:י״א.
- אלה ארבעת המקורות היחידים מבין 17 ההרשאות הפעילות שלא נמצאה להם חפיפת train/validation/public blind; 13 האחרים אינם private holdout.
- בדיקת exact fidelity מכנית: Baseline 2/4 מקורות; Memory 4/4. אין human blind ratings, אין semantic review, כל outputs pending, אין quality claim, weights unchanged.
- ההרצה המקורית קדמה להרשאת Blind; הרשאות נפרדות הוענקו מאוחר יותר לאותם source IDs וטקסטים. השימוש המיועד הוא הערכה עיוורת של outputs קיימים — לא inference נוסף.
- נדרשים עוד לפחות 16 זוגות נקיים ומורשים. שלושת/ארבעת המקורות הנוספים בארטיפקט אינם בהכרח זכאים: Genesis 31:39 נבדק עיוור בעבר; Berakhot 2a incomplete; Choshen Mishpat 388:3 rights conflict; Genesis 1:3 public test overlap.
- דוח: `HISTORICAL_CLEAN_PAIR_ARTIFACT_AUDIT_2026-12-29.md`. לא נוצר packet, לא נפתח answer key. JSON מסכם ללא תוכן מקור: `existing_4_clean_pairs_audit.json` מקומי בלבד.

## עדכון מחקר — 16 מיקומי כתב־יד ליידן כצעד לאיסוף מקור מוגבל — 29.12.2026

- אינדקס ליידן: 1,341 קובצי סריקה, 39 תוויות מסכת, 0 קבצים שלא פוענחו; מטא־נתוני Commons מצביעים על Public Domain לכל קובץ.
- בסריקה של reference מובנים בלבד נמצאו 31 תוויות פרק ב-21 מסכתות בלי התאמת פרק ב-train/validation. 260 תוויות הוצאו עקב התאמת פרק ב-splits.
- מתוך 31 נבחרה רשימת גיוון של 16 מסכתות עם כיסוי סריקה גדול יחסית: קידושין, ברכות, מגילה, עבודה זרה, חלה, כלאיים, מעשרות, סוכה, יומא, ביצה, גיטין, נדרים, סנהדרין, שקלים, בבא בתרא ובבא קמא.
- במאגר השאלות הציבורי לא נמצאו מראי מקום מובנים של הירושלמי; זו אינה הוכחת היעדר חפיפת טקסט. כל 16 המיקומים הם קטלוגיים בלבד, exact_reference_verified=false ו-text_overlap_verified=false.
- אין אישור לשליפת טקסט, אין הרשאת Blind חדשה, אין inference/pairs חדשים, אין packet או דירוגים. נדרשת תחילה הרשאה מוגבלת לאימות מקור/טקסט, אחר כך הרשאת Blind נפרדת, והרשאה נפרדת ליצירת inference אם יהיה צורך.
- הכלי והבדיקות המקומיים: 8/8 עברו; הקוד אינו חלק מה-commit ב-GitHub כרגע. דוח: `LEIDEN_YERUSHALMI_METADATA_CANDIDATE_SHORTLIST_2026-12-29.md`.
- 4 זוגות הרמב״ם ההיסטוריים נשארים נפרדים; ה-16 מיקומי ליידן אינם זוגות ואינם מגדילים את 4/20 עד שיש אימות והרשאות.

הבדיקה הייתה read-only מול stage-c. לא שונו stage-c/main/production.

## עדכון משולב — split-isolation ושלב קידושין בליידן — 29.12.2026

נבדק stage-c עדכני: `5669ac3f2ab702b0ae9cc4d71d813e851db94a81`. שבעת ה-commits מאז `d545b47991b8dc1a7ed628943f2c3b99da3db747` שינו רק את דוחות ההרחבה, HANDOFF ו-PROJECT_PROGRESS; לא השתנו קוד, הרשאות או נתוני הקורפוס.

### שלושת מקורות ההרחבה החדשים
- שמות כ׳:א׳ (MAM): פעם אחת ב-train, 0 ב-validation; התאמת טקסט מנורמל מלאה, כולל סימון הפרשה `{ס}` לאחר הסרת תגיות HTML ו-entities.
- בבא מציעא כ״ז ע״א:א׳ (Wikisource): פעם אחת ב-train, 0 ב-validation; התאמת טקסט מנורמל מלאה ו-SHA-256 מקור זהה.
- ירושלמי מועד קטן א׳:ז׳:ג׳ (Guggenheimer): פעם אחת ב-train, 0 ב-validation; התאמת טקסט מנורמל מלאה באותה מהדורה. זכויות נשארות pending בשל Sefaria CC-BY מול אזהרת NLI copyright/no-license.
- ב-24,652 שאלות Blind ציבוריות לא נמצאה התאמת excerpt מלאה. בבבא מציעא נמצאה חפיפה חלקית בלבד לביטוי בן 24 תווים בשאלה `0e332a996f709be49c950d26`, לא לכל הקטע.
- כל שלושת המקורות חסומים ל-private holdout בחלוקה הנוכחית. 13/17 הרשאות Blind קודמות חופפות ל-train/validation; שלושת המועמדים מוסיפים עוד שלושה. ארבעת קטעי הרמב"ם נשארים היחידים ללא חפיפה שנמצאה בקבצים שנבדקו.

הכלי המקומי `verify_blind_split_isolation.py` והבדיקות `test_verify_blind_split_isolation.py` עברו 9/9. הרצה חוזרת על artifact אמיתי: 101,539 train,‏ 12,480 validation, שלושה חסומים, אפס עוברים. קובצי הקוד/בדיקות מקומיים בשלב זה; דוח מלא: `THREE_NEW_BLIND_CANDIDATE_TRAIN_COLLISION_AUDIT_2026-12-29.md`.

### ליידן — תיקון shortlist והתקדמות קידושין
- `MA'ASROT 01` אינו מועמד נקי: נמצאו 49 רשומות train של `Jerusalem Talmud Maasrot 1.*`; יש להחריגו מה-holdout הנוכחי.
- `QIDUSHIN 01` נבדק תחת אישור מוגבל לאימות מקור: מטא־נתוני Commons אומתו ל-20/20 קובצי סריקה, וכל 20 התמונות נפתחו ונצפו חזותית (b150–b159, שמאל/ימין).
- למרות הצפייה בכל התמונות, מיפוי למראי מקום מודרניים לא הושלם; לא נבדק תמלול מילה-במילה; `exact_transcription_verified=false`; `source_text_sha256=null`. תמלול העזר בוויקיטקסט מסומן "לא בדוק" ובו 89 מקומות XXX.
- PD-scan חל על תמונות בלבד. אין להסיק ממנו זכויות לתמלול, שליפה, Blind, inference או אימון. קידושין נשאר מקור סריקה מאומת, לא מקור טקסט ולא זוג.
- יתר מוקדי ליידן נשארים catalog-only; אין בהם עדיין מראה מקום מודרני, נוסח מדויק או בדיקת חפיפת תוכן.

### שערים
4 זוגות רמב"ם היסטוריים נקיים פוטנציאליים נשארים 4/20; נדרשים 16 נוספים. 17 הרשאות Blind קיימות ללא שינוי; 0 הרשאות חדשות; 0 packet/holdout חדש; 0 זוגות חדשים; 0 inference; 0 training; 0 שינוי משקולות; שער האיכות false. לא שונו stage-c, main, production, workflows, הרשאות או נתוני מקור. אין PR או merge.

## עדכון stage-c — אישור שימור מדויק של בבא מציעא ללא הרחבת הרשאות — 29.12.2026

נוסף ב-stage-c אישור משתמש לשימור העתק מדויק בלבד לקטע בבא מציעא כ״ז ע״א:א׳ (`Wikisource Talmud Bavli`, CC-BY-SA), לפי SHA-256 `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`. האישור הוא `exact_source_preservation_only`; אין ממנו הרשאת runtime retrieval, Blind, inference או אימון. לא נוספו מקורות למרשם runtime, ולא שונו 19 הרשאות השליפה או 17 הרשאות Blind הקיימות.

הקטע עדיין מופיע ב-train ונמצא בו גם ביטוי חלקי בשאלת Blind ציבורית; אין להשתמש בו כ-holdout בחלוקה הנוכחית. האישור הוא לשימור טקסט בלבד ואינו משנה את תוצאת ה-split isolation.

## ממצא מחקרי — מאגרי עיון אמינים למיפוי קידושין ליידן — 29.12.2026

נמצא מסלול עיון והצלבה טוב יותר למיפוי כתב־יד Leiden Or. 4720, קידושין פרק א׳:

- מאגר **מאגרים** של האקדמיה ללשון העברית מציג מראי מקום לפי פרק/משנה/דף, ובדוגמאות שנבדקו מציין את מסירת Leiden, Bibliotheek der Rijksuniversiteit, Scaliger 3. הוא עשוי לסייע למיפוי המודרני של עלי b150–b159.
- מהדורת מנחם כ״ץ (2016), בהוצאת יד יצחק בן־צבי ומכון שכטר, היא מהדורה ביקורתית המבוססת על כתב־יד ליידן ומשווה עדי נוסח ישירים ועקיפים; נספח הפרק הראשון זמין באתר המו״ל, אך נושא הודעת זכויות יוצרים.
- תנאי השימוש של האקדמיה קובעים זכויות שמורות; שימוש לעיון/לימוד/מחקר מותר לפי התנאים, אך שימוש מסחרי דורש היתר בכתב, וטקסטים שלמים מוצעים לרכישה למחקר/לימוד. לא נמצא היתר מפורש לשימוש במאגר האקדמיה כאימון מודל.
- תמלול העזר בוויקיטקסט עדיין מסומן „לא בדוק” ובעל 89 מקומות XXX; אין לקבלו כנוסח מדויק.

המשמעות: ניתן להשתמש במקורות האקדמיים כמסגרת עיון/מיפוי ובדיקת מראה מקום בלבד. אין להעתיק מהם טקסט למאגר, ל-runtime או לאימון בלי רישיון מתאים. קידושין נשאר pending מבחינת נוסח מדויק ו-SHA; אין Blind, inference או training permission חדשה.

דוח מפורט: `KIDDUSHIN_CRITICAL_REFERENCE_EDITION_AUDIT_2026-12-29.md`.

## עדכון קריטי — קידושין פרק א׳ נפסל גם עקב חפיפה ל-Blind הציבורי — 29.12.2026

בדוח stage-c העדכני `QIDUSHIN_LEIDEN_CH1_SOURCE_AUDIT_2026-12-29.md` נמצאו ארבע שאלות ציבוריות מסוג `reference_lookup_exact_excerpt` עם התאמות מחרוזת מנורמלות לפרק א׳: `9f76b3c3e07bfa386573636e`, `a7c4b8abfa344d9a45879fa7`, `281bfb598721ed1c21e088a1`, `5824ab7f7125eeb0ab869902`. answer-key לא נפתח. התמלול שעליו בוצעה ההשוואה מסומן „לא בדוק”; לכן זה אינו אימות נוסח, אך זו סיבה מספקת לפסול private holdout מול שאלות Blind ציבוריות נוכחיות.

ב-Train יש 184 רשומות ירושלמי קידושין, פרקים ב׳–ד׳ בלבד, ו-0 רשומות קידושין ב-Validation; אין reference לפרק א׳. עם זאת נמצאה נוסחת סיום קצרה ב-Bavli Kiddushin 41a.2. אין להסיק שהפרק כולו באימון.

נמצאו עוגני מיפוי במאגר „מאגרים” למסירת Leiden Scaliger 3: פרק א׳ משנה ד׳ — דף ס׳ עמ׳ ג׳; משנה ה׳ — דף ס׳ עמ׳ ד׳; משנה ז׳ — דף ס״א עמ׳ א׳–ב׳; משנה י׳ — דף ס״א עמ׳ ד׳. מהדורת מנחם כ״ץ מציינת תחילת פרק א׳ בדף נח ע״ב. אלה הפניות בלבד, לא מיפוי מוכח של קובצי b150–b159. b160 הוא דף גבול שיש להביא בחשבון.

הערה לגבי תמונות: דוח המחקר בענף זה מתעד צפייה ב-20/20 תמונות b150–b159; דוח stage-c לתיחום החפיפה תיעד צפייה ב-b150 right וב-b160 right בלבד. שני הדוחות אינם מתעדים תמלול מדויק או SHA של נוסח כתב־היד. אין להציג את קידושין כמקור טקסט מאומת.

## עדכון — כלי split-isolation הועלה לענף המחקר — 29.12.2026

הכלי והבדיקות נשמרו כעת ב-GitHub, בענף `torah-lab-repo-optimization` בלבד:
- `lab/repository_optimization/verify_blind_split_isolation.py`
- `lab/repository_optimization/test_verify_blind_split_isolation.py`

אימות לפני commit: **9/9 בדיקות יחידה עברו**. ריצה על ארטיפקט הקורפוס הנוכחי סרקה 101,539 שורות Train ו-12,480 Validation וחסמה 3/3 מועמדים בשל חפיפה; 0 עברו. הכלי קורא manifest/train/validation בלבד; הוא אינו קורא test split, Blind answer-key או ratings ואינו מפיק מודל/נתונים.

הכלי אינו מחובר ל-CI ואינו משולב ב-stage-c. בדיקת pass מכסה train/validation בלבד ואינה הרשאת מקור, זכויות, Blind, inference או training. אין שינוי ב-workflows או בהרשאות; אין PR/merge.

## אימות זהות snapshot של Rights Gate מול split audit — 29.12.2026

נמצא ש-Rights Gate run 52614563785 הוריד בפועל artifact 17927781503 מ-run 51988156675, בעוד בדיקת split-isolation השתמשה ב-artifact 17934748913 מ-run 52008908088. קובצי manifest.json, train.jsonl.gz ו-validation.jsonl.gz נמצאו זהים byte-for-byte (SHA-256 זהים בכל קובץ).

שני ה-artifacts מונים 101,539 Train, 12,480 Validation ו-12,326 Test. כלי split-isolation הורץ בנפרד על שני ה-artifacts: בשניהם 3/3 מועמדים נחסמו ו-0 עברו. Test split ו-answer-key לא נפתחו.

לכן אין פער תוכן בין ה-Rights Gate לבין split audit עבור Train/Validation. להמשך מומלץ לקשור workflows ל-artifact digest מפורש ולא להסתמך רק על Run ID. דוח: TRAIN_VALIDATION_ARTIFACT_SNAPSHOT_COMPARISON_2026-12-29.md; metadata: TRAIN_VALIDATION_ARTIFACT_SNAPSHOT_COMPARISON_2026-12-29.json.

