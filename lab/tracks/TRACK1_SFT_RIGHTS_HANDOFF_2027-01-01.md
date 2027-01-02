# מסלול 1 — מקורות SFT והרשאות | פתיחת מסלול חדש
תאריך: 1 בינואר 2027  
ענף חדש: \`torah-track1-sft-rights-20270101\`  
ענף מקור: \`torah-ws1-sft-format-20261231\`  
נקודת פתיחה: \`fb9702e548653167a3ba99a4f09fbb6fd13d34bc\`

## מצב פתיחה מאומת
- חבילת Tanach.us הקנונית נשארת: 33,144 Train, 6,630 Validation, 5,300 Test ציבורי ולא עיוור. אין לבנות אותה מחדש.
- ברשימת 15 המקורות הקודמת: 0 מאושרים, 15 pending.
- בנוסף, אושרה בנפרד רשומת NLI אחת: \`nli-slavuta-bava-metzia-27a1-1808-1813\`, פריט NLI \`NNL_ALEPH990012632140205171\`, עמוד Canvas \`FL128443865\`, דפוס סלאוויטא 1808–1813.
- הטקסט בן 125 התווים הועתק חזותית מתמונת העמוד ברזולוציה מלאה, והושווה למהדורת Wikisource המדויקת ב-Sefaria. לאחר נרמול סימן הגרשיים בלבד, הרצף המילולי תואם. SHA תמונה: \`8b0d97d557950ebd124ef0e184cbf1948b72d6f3c73f4b9f2286e836a2f5dc2d\`; SHA נוסח הסריקה: \`0031c9654057152989fe4da037c0060111e86653daa9c0f0374f022e7a050bdfb\`.
- ההרשאה הפרויקטלית למקור NLI זה מוגבלת לפריט, Canvas ומקטע זה בלבד, עם ייחוס "מאוסף הספרייה הלאומית". אינה חלה על שאר בבלי/סלאוויטא.
- נבנה מאגר משולב Tanach.us + מקטע NLI אחד: Run \`53130275781\`, Artifact \`18398241759\`; Train 33,145, Validation 6,630, Test ציבורי 5,300. גיבובי Validation/Test נשארו זהים; תוכן Test לא נקרא.
- Preflight של המאגר המשולב הצליח ב-Run \`53130707722\`, אך המאמן הקיים עדיין דוחה את המאגר המעורב תחת הרשאת ההרצה Tanach.us-only. זהו פער חוזה/אינטגרציה, לא הרשאת ביצוע.
- שער איכות עיוור נשאר false; \`training_execution_eligible_now=false\`. לא הופעל SFT/LoRA ולא שונו משקולות.

## משימות המסלול
1. לבנות/לאמת חוזה מאמן מעורב שמכיר במפורש בשני מקורות וב-provenance הנפרד שלהם, בלי לשכתב בדיעבד את הרשאת Tanach.us המקורית.
2. להבטיח שהרשאת NLI חלה רק על רשומת 125 התווים וה־Canvas המדויקים, עם ייחוס נדרש, ולא פותחת מקורות נוספים.
3. לבצע בדיקות fail-closed לכל גבולות Train/Validation/Test ולוודא שאף Blind לא נכלל או נפתח.
4. להמשיך ביקורת זכויות של 15 הרשומות הישנות, אך לא לקדם רשומה בלי ראיה פרטנית.
5. להשאיר את אפשרות האימון כבויה עד מעבר שער האיכות וקבלת הרשאת ביצוע מפורשת.

## איסורים
אין להריץ SFT/LoRA, אין Trainer/optimizer/adapter, אין שינוי משקולות, אין שימוש ב-Blind, אין עדכון main/production ואין merge.

## עדכון מצב מאומת — 1 בינואר 2027, 12:01 UTC

### תוצאת מסלול המעורב בענף זה
- HEAD נוכחי בעת העדכון: `0bf5f7a6a5b41f181bc7172a134e7dc02aee8ce9`.
- ה-Workflow `.github/workflows/nli-slavuta-mixed-trainer-preflight.yml` עודכן לעבוד על ה-commit המדויק בענף `torah-track1-sft-rights-20270101`, ולא לבצע checkout לענף המקור.
- ריצת CI בענף הנוכחי: [53135458239 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53135458239), commit `b3bae9b67e11b3a4aa739d4eb4c7417552af8254`.
- אומת שהארטיפקט שהורד הוא Artifact `18398241759` ושה-SHA-256 שלו הוא `9cd7123ddb13632066eb1e5bca434a25a16e1e8946da2f4e23060a8351b8ceab`.
- פקודת המאמן הופעלה במצב Preflight בלבד, ללא `--execute`, ללא pin של מודל וללא טעינת GPU/מודל. דוח הריצה החזיר `sft_training_preflight_passed`.
- מוני הפיצולים: Train 33,145; Validation 6,630; Test ציבורי ולא עיוור 5,300. דוגמת NLI אחת בלבד נמצאת ב-Train; Validation ו-Test נשארו זהים לקנוני. תוכן Test לא נותח; ה-Blind הפרטי לא נפתח.
- כל שלבי Workflow עברו: checkout, קומפילציה ובדיקות, אימות רישום הארטיפקט, הורדה, Preflight, ואסרטים של מקור/ייחוס/גיבובים/שערים.
- ריצת ה-Workflow הקודמת בענף זה, `53135364457`, נכשלה עקב מציין מקום לא מוחלף בנתיב הורדת הארטיפקט; תוקן ולא נחשב כשל של המקור או המאגר.

### ההבחנה הקריטית: אימות מאגר לעומת יכולת אימון
- `validate_dataset_bundle()` מאמת את מצב המאגר המעורב ואת ה-provenance הנפרד של Tanach.us ושל NLI.
- בדיקת היחידה `test_nli_mixed_dataset_is_not_authorized_by_tanach_execution_pin` מאשרת שהרשאת Tanach.us הקנונית לבדה אינה מתירה ביצוע על המאגר המעורב.
- `run_lora_training()` עדיין דוחה בפירוש מצב שאינו `tanakh_only_publisher_authorized`; חוזה `validate_project_training_authorization()` וההרשאה הפרויקטלית עדיין קשורים לענף המקור `torah-ws1-sft-format-20261231` ולארטיפקט Tanach.us הקנוני.
- לכן: **Preflight למאגר המעורב — מאומת בענף הנוכחי; חוזה ביצוע SFT/LoRA למאגר המעורב — עדיין לא נתמך; מוכנות לביצוע — חסומה.**
- השדה `project_training_run_authorized=true` בדוח Preflight הוא תיאור של הרשאת הפרויקט ההיסטורית בענף המקור; אין לראות בו הרשאת ביצוע בענף הנוכחי או אישור לאימון. חסימות המאגר ושער ה-Blind נשארו פעילות.

### זכויות מקורות
- מקור Tanach.us המאושר: UXLC 2.6 build 27.7, רק 39 קובצי XML הקנוניים הלא מסומנים, עם הייחוס שנקבע באישור המפרסם.
- מקור נוסף שאושר בנפרד ברשומת המקור: NLI Slavuta, בבא מציעא כ״ז ע״א, פריט `NNL_ALEPH990012632140205171`, Canvas `FL128443865`, ורק המקטע שאורכו 125 תווים. תמונה SHA-256 `8b0d97d557950ebd124ef0e184cbf1948b72d6f3c73f4b9f2286e836a2f5dc2d`; תמליל SHA-256 `0031c9654057152989fe4da037c0060111e86653daa9c0f0374f022e7a050bdfb`; ייחוס `מאוסף הספרייה הלאומית`. רשומת ההרשאה הפרויקטלית עצמה עדיין מקובעת לענף המבודד המקורי `torah-ws1-sft-format-20261231`; קיומה בענף מסלול 1 והצלחת Preflight אינם מרחיבים הרשאת ביצוע לענף זה.
- ההרשאה הנפרדת של NLI אינה משחררת את רשומת Wikisource/Sefaria המקבילה, ואינה חלה על שום דף/עמוד/מקטע אחר.
- רשימת 15 המקורות הישנה נשארת 15 pending, 0 approved, 0 rejected. פירוט החוסרים והצלבת הראיות עודכן ב-`lab/training_data/SFT_SOURCE_RIGHTS_AUDIT_2027-01-01.md`.

### שערים ומצב ביצוע
- `blind_quality_gate_passed=false`; נדרשים לפחות 20 מקורות זוגיים שנמדדו בבדיקה עיוורת, שיפור חיובי וגבול תחתון חיובי של רווח סמך 95%, וכן אימות עצמאי של תהליך ההערכה.
- `training_execution_eligible_now=false`; אין הרשאת ביצוע למאגר המעורב.
- `training_started=false`; `model_weights_changed=false`.
- לא נקרא Blind, לא נוצר Adapter/משקולות, ולא בוצעו שינויים ב-`main`, בייצור או merge.

### המשך נדרש
1. להגדיר הרשאת פרויקט/ביצוע נפרדת לענף מסלול 1, כשהיא מקבעת את מזהה המאגר המעורב, כל גיבובי הקבצים, וכל היקף המקורות — אך משאירה את `execution_eligible_now=false` עד שער האיכות.
2. להרחיב את חוזה הביצוע רק לאחר בדיקות fail-closed ייעודיות: אימות שני מקורות בנפרד, דחיית כל מקור/מקטע נוסף, ובלימת ביצוע לפני טעינת מודל כל עוד שער האיכות או אישור הענף לא תקפים.
3. להמשיך בסגירת 15 הרשומות לפי ראיות מקור/מהדורה/גרסה/ייחוס/רישיון. אין לקדם רשומה על סמך רישיון כללי או דמיון למקור אחר.

## עדכון המשך מאומת — 1 בינואר 2027, 12:24 UTC

### 1. הרשאת Track 1 נפרדת
נוסף קובץ:
`lab/training_data/TRACK1_MIXED_SFT_PREPARATION_AUTHORIZATION_2027-01-01.json`

Authorization ID: `track1-mixed-sft-preflight-authorization-20270101`.

הרשומה מאשרת בענף `torah-track1-sft-rights-20270101` רק:
- הכנת/אימות המאגר המעורב.
- בדיקות מאמן ו-Preflight.
- שימוש ב-Tanach.us UXLC 2.6 build 27.7 במסגרת המקור המאושרת הקיימת.
- שימוש במקור NLI Slavuta היחיד ובדיוק בפריט/Canvas/מקטע שאושרו.

היא מקבעת את Artifact `18398241759`, SHA-256 `9cd7123ddb13632066eb1e5bca434a25a16e1e8946da2f4e23060a8351b8ceab`, Manifest SHA-256 `4d4ac55ad7ea6659e5f6494cb4d53ff600916f1f10b835555d59a0166aeaf46f`, גיבובי הקבצים, מוני הפיצולים ושני היקפי המקורות הנפרדים.

**הרשאת ביצוע נשארת כבויה:** `sft_execution_authorized=false`, `lora_execution_authorized=false`, `model_weight_updates_authorized=false`, `training_execution_authorized=false`, `blind_quality_gate_passed=false`, `execution_eligible_now=false`. הרשומה גם משאירה main, production ו-merge כ-false.

### 2. חוזה המאמן המעורב
- `validate_dataset_bundle()` מאמת את המאגר המעורב מול הרשאת Track 1 הנפרדת, כולל מקור/עמוד/125 תווים, provenance, ייחוס, גיבובים וגבולות הפיצולים.
- `validate_project_training_authorization()` ו-`run_lora_training()` קיבלו חוזה נפרד למצב המעורב.
- מסלול ביצוע מעורב דורש בעתיד: אישור משתמש מפורש ונפרד לביצוע על הענף והארטיפקט המדויקים; הרשאת SFT/LoRA/עדכון משקולות בענף זה; שער Blind שעבר; אימות עצמאי של שלמות הבדיקה העיוורת ו-SHA-256 לדוח; סף של לפחות 20 זוגות, שיפור חיובי וגבול תחתון חיובי של רווח סמך 95%.
- כל עוד תנאים אלה חסרים, ניסיון ביצוע נדחה לפני בדיקת GPU ולפני טעינת מודל.
- חוזה Tanach.us-only הקודם נשאר בנפרד ואינו משמש כהיתר למאגר המעורב.

### 3. בדיקות מאומתות
ריצת [53138037739 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53138037739), על commit `603bf990b925611786cedddf0439f934642064d1):
- קומפילציית Python עברה.
- **27/27 בדיקות מאמן עברו.**
- בדיקות חדשות מאמתות: Preflight מאושר אך execution חסום; branch שגוי נדחה; גיבוב ארטיפקט שגוי נדחה; הרחבת מקורות NLI נדחית; ניסיון ישיר ל-`run_lora_training` נחסם לפני GPU.
- Artifact `18398241759` הורד ואומת מול ה-SHA-256 הקבוע.
- Preflight הסתיים ב-`sft_training_preflight_passed`.
- הדוח הציג `project_preflight_authorized=true`, אך `project_training_run_authorized=false`.
- חסימות dataset-execution, project-approval ו-blind-quality נשארו true.
- Train 33,145; Validation 6,630; Test ציבורי 5,300. Test לא נותח ו-Blind פרטי לא נפתח.

### 4. סטטוס ביצוע וזכויות
- אימות מאגר מעורב: עבר בענף Track 1.
- חוזה מאמן מעורב: קיים ומחובר; נתיב הביצוע מוגן ונשאר חסום.
- הרשאת ביצוע: לא קיימת כרגע בענף זה.
- מקורות: Tanach.us במגבלות המקור; NLI Slavuta במגבלות הפריט/Canvas/125 תווים בלבד.
- 15 הרשומות הישנות: 15 pending, 0 approved, 0 rejected.
- `training_started=false`; `model_weights_changed=false`; לא נוצר Adapter/optimizer/משקולות.
- לא שונו main/production ולא בוצע merge.

### 5. הצעד הבא
להמשיך לסגור את 15 המקורות בעזרת ראיות פרטניות, ולסיים את שער האיכות העיוור. לאחר מכן, ורק לאחר אישור משתמש מפורש נפרד, ניתן יהיה ליצור רשומת ביצוע חדשה ומקובעת לענף ולארטיפקט. עד אז אין להפעיל `--execute` או לשנות את שערי הביצוע ל-true.

## המשך מסלול 1 — בדיקת גרסאות Sefaria וגיבובי טקסט (1 בינואר 2027, 12:31 UTC)

### ממצאי מקור מדויקים
נוסף probe לקריאה בלבד על כל 15 הרשומות הממתינות:
- 15/15 בקשות Versions API חזרו HTTP 200.
- 15/15 כותרות הגרסה המבוקשות נמצאו בדיוק.
- 15/15 רישיונות ה-API תואמים לערך שכבר נרשם עבור הגרסה.
- 15/15 בקשות Texts v3 לגרסה העברית המדויקת חזרו בהצלחה.
- גיבוב הטקסט שהוחזר תאם לגיבוב `source_text_sha256` הקיים ב-12/15 רשומות; 3/15 לא תואמות.

### מיפוי גרסאות ורישיונות
- 5 רשומות Tanakh: `Miqra according to the Masorah`, רישיון CC-BY-SA, מקור Wikisource.
- 5 רשומות Bavli: `Wikisource Talmud Bavli`, רישיון CC-BY-SA, מקור Wikisource.
- 4 רשומות Yerushalmi: `The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015`, רישיון CC-BY, כולן מפנות לפריט NLI `NNL_ALEPH001901012`.
- רשומת Shulchan Aruch: `Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893`, רישיון Public Domain, פריט NLI `NNL_ALEPH002084080`.

### התאמת גיבובים
**12 התאמות:** כל חמש רשומות Tanakh, כל חמש רשומות Bavli, ירושלמי תרומות וירושלמי פסחים.

**3 אי-התאמות:** ירושלמי סוכה, ירושלמי בבא קמא, שולחן ערוך אורח חיים קי״ז:ד׳. יש לברר גבולות מקטע/גרסה/שכבת פירוש/נרמול לפני קידום כלשהו. הגיבובים הרשומים והגיבובים שחזרו מה-API מתועדים זה לצד זה בקובץ הראיות.

### ארטיפקטים ו-CI
- Workflow: [53138701584 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53138701584), שני ה-Jobs עברו.
- 27/27 בדיקות מאמן עברו.
- Preflight של המאגר המעורב עבר, עם כל שערי הביצוע סגורים.
- Sefaria probe: 15/15 metadata success; 15/15 exact-text HTTP success; 12 exact hash matches; 0 request errors.
- Artifact ID `18401715271`; name `pending-sefaria-version-metadata-20270101`; SHA-256 `952b44ad2dd598e27ab61575ffba4037b59d787439aa58b890885272eb1da027`.
- דו״ח קבוע במאגר: `lab/training_data/SEFARIA_PENDING_VERSION_METADATA_EVIDENCE_2027-01-01.json`.

### פירוש והחלטות
התאמת גרסה/רישיון וגיבוב מול הייצוא הדיגיטלי סוגרים חלק מזיהוי המקור עבור 12 רשומות. הם אינם מוכיחים התאמה לעמוד מודפס, שרשרת תורמים או היקף חובות הרישיון לגבי הפצת משקולות. בפרט:
- CC-BY-SA של Tanakh/Bavli עדיין דורש סגירת ייחוס, שרשרת תרומות וניתוח ShareAlike.
- ירושלמי עדיין דורש התאמת עמודים והכרעה בקונפליקט זכויות Terumot; שתי אי-התאמות גיבוב נותרו.
- Shulchan Aruch מקושר כעת למטא-נתוני פריט NLI מתאים, אך גיבוב הטקסט לא תואם ועדיין נדרש בידוד לשון המחבר/הרמ״א משכבות פירוש.

**אין שינוי בהחלטות:** 15 pending, 0 approved, 0 rejected. לא הוכנסה רשומה נוספת למאגר. אין הרשאת אימון.

### המשך
1. לפתור קודם את שלוש אי-התאמות הגיבוב באמצעות בדיקת גבולות ההפניה, חלוקת הטקסט לשכבות, נרמול והגרסה המדויקת — בלי לכתוב מחדש את הרשומה עד שהסיבה מוכחת.
2. לבדוק את פריט NLI `NNL_ALEPH001901012` עבור מהדורת Guggenheimer וליישב את הודעת זכויות הדפוס מול CC-BY של גרסת Sefaria.
3. להשלים היסטוריית גרסאות/תורמים ל-Wikisource Tanakh ו-Bavli ואת ניתוח CC-BY-SA.
4. להשלים סריקת עמוד וזיהוי שכבות עבור Shulchan Aruch.
5. להשאיר את כל 15 ההחלטות pending עד לסגירת ראיות פרטניות. שער Blind ויכולת ביצוע נשארים חסומים; אין להפעיל אימון או ליצור משקולות.

## תיקון תוצאת Sefaria — השוואה קנונית (1 בינואר 2027, 12:39 UTC)

העדכון הקודם בסעיף "בדיקת גיבובים" שתיאר 3 אי-התאמות גולמיות כפערי נוסח אינו המסקנה הסופית. בדיקת ה-Texts v3 הראשונית הושמטה משני פרמטרים מחייבים שהמאמת הקיים בפרויקט משתמש בהם: `return_format=text_only` ו-`fill_in_missing_segments=0`. בנוסף, ההשוואה הראשונית לא דרשה עלה טקסט יחיד.

ה-probe תוקן להשתמש באותה בקשה ובאותה נרמול כמו `lab/sentence_learning/verify_source_reference_candidates.py`:
- `return_format=text_only`
- `fill_in_missing_segments=0`
- עלה טקסט יחיד בלבד
- Unicode NFC ואיחוד רווחים בלבד; סימני ניקוד/טעמים נשמרים.

### תוצאת ריצה
[Workflow 53139643789 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53139643789), commit `ddba04b5b8c9ed466943bc5bcd3fa0b16e5f5098`.
- 15/15 בקשות מטא-נתונים וגרסאות; 15/15 רישיונות תואמים לרשומה.
- 15/15 בקשות טקסט מדויק; 15/15 החזירו עלה טקסט יחיד.
- 12/15 התאמות גיבוב גולמי, אך **15/15 התאמות לאחר הנרמול הקנוני**.
- 0 שגיאות API.
- Artifact `18402005487`, SHA-256 `785e49cbe193c8f85f912a199f92875a6790248a46be9b5b75b71bc9c90497b5`.
- המאמן עבר Preflight באותה ריצה; לא הופעל אימון, לא נפתח Blind ולא נטענו GPU/מודל.

### שלושת פערי הגיבוב הגולמי — נסגרו כנרמול רווחים בלבד
- ירושלמי סוכה ב׳:ז׳:א׳: 468 לעומת 467 תווים; normalized SHA `1bfdc00a8a03d2a0958f368ad082e80494ef1cc64729b548bc688f18c7713bcb`.
- ירושלמי בבא קמא ה׳:ב׳:ב׳: 257 לעומת 256; normalized SHA `66e0d3b606f7ce70b7b4f55aae2e5723f45de3b81c530818c0931d7f9d0586d8`.
- שולחן ערוך אורח חיים קי״ז:ד׳: 95 לעומת 92; normalized SHA `b3b318d99cab385171f0b36487b6c1164ebc5a162a53c76d400648a84e228112`.

המשמעות היא התאמת טקסט דיגיטלי לפי נרמול המאמת הקיים, לא התאמת סריקה/עמוד ולא הכרעת זכויות. לא מועבר שום היתר בין המקור המקורי לחלופת NLI.

דוח הראיות הקבוע `lab/training_data/SEFARIA_PENDING_VERSION_METADATA_EVIDENCE_2027-01-01.json` עודכן תחת `canonical_recheck_20270101`; ביקורת הזכויות עודכנה בסעיף 10 ומסבירה במפורש שהמסקנה הקודמת מתוקנת.

### מה עדיין ממתין
15 הרשומות הישנות נשארות `pending`, 0 approved, 0 rejected. נותר לסגור:
- Tanakh/Bavli: שרשרת תורמים, ייחוס וניתוח CC-BY-SA להפצת משקולות.
- Yerushalmi: קישור סריקה/עמוד לרשומת NLI ומהדורת Guggenheimer; קונפליקט הזכויות הישן עבור Terumot.
- Shulchan Aruch: קישור חד-ערכי בין זכויות NLI לסריקה/עמוד, והפרדת גוף המחבר/רמ״א מ-25 שכבות פירוש.

שער Blind עדיין false; הרשאת ביצוע נשארת false; לא הופעל SFT/LoRA, לא נוצר Adapter/משקולות, ולא שונו main/production או merge.



## עדכון מסלול זכויות NLI — 1 בינואר 2027

### מה נוסף ואומת
- NLI alias `NNL_ALEPH001901012` של מהדורת גוגנהיימר מפנה לרשומה הקנונית `NNL_ALEPH990019010120205171`. רשומת NLI מציינת `כפוף לזכויות יוצרים – אין רישיון שימוש`, בשעה שמטא־נתוני Sefaria לגרסה הדיגיטלית מציגים `CC-BY`. זהו פער מהותי בין שכבות/רשומות שטרם יושב; אין להסיק ממנו הכרעת זכויות. 4 מקורות הירושלמי נשארים pending.
- NLI alias `NNL_ALEPH002084080` של שולחן ערוך מפנה לרשומה הקנונית `NNL_ALEPH990020840800205171`, שכותרתה `זה שולחן הטהור` והיא מסומנת בנחלת הכלל – שימוש חופשי. הכותרת מתארת את מגיני ארץ עם 25 מפרשים. זוהי ראיית PD חיובית ברמת הרשומה, אך עדיין אין קישור מוכח לסריקה `NNL_ALEPH001157672`, לעמוד של אורח חיים קי״ז:ד׳ או לבידוד שכבות הטקסט.
- דו"ח מלא: `lab/training_data/NLI_CATALOG_RIGHTS_RECONCILIATION_2027-01-01.md`.
- מסמכי NLI מתארים Manifest/Canvas למיפוי דפים; בפועל לא התקבל manifest יציב למועמדים הנוכחיים. נדרש להשיג RecordId/manifest, rights metadata, Canvas, page mapping והצלבת דף.

### החלטות ושערים
- 15 pending, 0 approved, 0 rejected.
- אין יבוא מקור, הרחבת רישיון, SFT/LoRA, עדכון משקולות, יצירת Adapter/optimizer או טעינת GPU.
- Blind נשאר סגור; main/production/merge לא שונו.
- הצעד הבא: לסגור תחילה את הראיות ברמת הסריקה והעמוד; לגבי גוגנהיימר — ליישב את פער NLI מול Sefaria; לגבי שולחן ערוך — להוכיח זהות הסריקה ולהפריד את גוף הטקסט מ-25 שכבות הפירוש.


## עדכון IIIF של NLI — 1 בינואר 2027

- הוסף Workflow ייעודי ל-Track 1: [53146404303](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53146404303). כל חמשת מזהי NLI שנבדקו החזירו HTTP 403; כל חמשת ה-Jobs עברו ובכל ארטיפקט נשמר רק status ומטא-נתוני manifest (לא התקבל manifest).
- כל חמשת הדוחות מראים `manifest_bytes_downloaded=false` ו-`page_images_downloaded=false`. הקוד כעת תומך במפת Canvas מלאה לעמודים כאשר מניפסט תקין יתקבל.
- דף המפתחים הרשמי של NLI מציג הודעה שהתשתיות בשדרוג וכל השירותים/התוכן באתר המפתחים אינם זמינים כעת. לכן אין לסווג את ה-403 כחסימת זכויות ספציפית או כראיה שאין סריקה; זהו חסם API כללי.
- דו"ח מעודכן: `lab/training_data/NLI_CATALOG_RIGHTS_RECONCILIATION_2027-01-01.md`.
- הצעד הבא: לשוב ל-IIIF אחרי הודעת NLI על חידוש השירות, או לקבל מהספרייה RecordId/Manifest ישירות. עד אז, מיפוי סריקה/עמוד נשאר pending.

אין שינוי בהרשאות: 15 pending, 0 approved, 0 rejected; SFT/LoRA/עדכון משקולות חסומים; Blind סגור; main/production/merge לא שונו.


## עדכון Wikisource — היסטוריית עשרת דפי המקור (1 בינואר 2027)

- Workflow [53147493542 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53147493542): 10/10 דפים, 162 גרסאות, 0 שגיאות/דפים חסרים/היסטוריות חתוכות. המטא־נתונים בלבד; לא הורד תוכן או תמונות.
- חמשת דפי MAM `/טעמים` התחילו ב-10.05.2011 תחת `Erel Import Bot`; יש בהם עריכות נוסח/ניקוד/געיות/כתיב-וקרִי עד 2026. יחזקאל כז/טעמים עודכן ב-14.12.2026.
- חמשת דפי הבבלי התחילו תחת `Testbot` בספטמבר 2008; מיזם ויקיטקסט מתאר תמלול בסיס לפי וילנא והעלאה אוטומטית, ורוב הדפים אינם מוגהים ידנית. נרשמו גם שינויי קישורים, תבניות, הערות ותרומות משתמשים. כל חמשת הדפים מסומנים `לא נבדק`.
- דף ברכות לו ב: הרחבה של 165 בתים מ-16.04.2024 שוחזרה ב-18.04.2024. בבא מציעא כז א: הערת עריכה מ-2017 על אות בעין משפט.
- קובצי תיעוד: `WIKISOURCE_CONTRIBUTOR_PROVENANCE_2027-01-01.md` ו-`WIKISOURCE_REVISION_LINEAGE_EVIDENCE_2027-01-01.json`.
- כל ה-10 נשארים pending: עדיין לא הוכח הקישור בין revision של Wikisource לבין snapshot Sefaria, לא בוצעה השוואת טקסט/שכבות מדויקת, וחובות ייחוס/CC-BY-SA לא הוכרעו.

אין שינוי בהרשאות: 15 pending, 0 approved, 0 rejected; SFT/LoRA/עדכון משקולות חסומים; Blind סגור; main/production/merge לא שונו.


## עדכון MAM — רישיון וגרסת ייצוא (1 בינואר 2027)

- חמש רשומות MAM ב-`training_rights_decisions.jsonl` כוללות כעת CC-BY-SA 4.0, הפרדה מ-GPL-3.0 של הקוד, נוסח הייחוס בעברית ובשפות אחרות, תפקידי המשתתפים, pipeline וקישור ל-snapshot.
- מקור הנתונים: Hebrew Wikisource -> MAM-parsed/plus -> MAM-simple -> MAM-for-Sefaria.
- נמצא tag `mam-for-sefaria-2026-12-14`: tag object `21df13d1ad423f5342a15f0d652b88e4a189b0e6`, commit `f883a439325ababfbb2b5d7d5eaba317b8f0cecb`, עם הורדת המקור לייצוא ב-2026-12-07.
- אין receipt מתוארך שמוכיח שה-Sefaria live payload תואם לתג. צריך להשוות את חמשת שורות ה-CSV מהתג לחמשת קטעי Sefaria ולנעול revision IDs של דפי Wikisource במועד 7 בדצמבר. תחולת CC-BY-SA על אימון ומשקולות גם היא pending.
- דו"ח מלא: `MAM_PROJECT_ATTRIBUTION_AND_SEFARIA_RELEASE_LINEAGE_2027-01-01.md`.

אין שינוי בהחלטות: 15 pending, 0 approved, 0 rejected; אין הרשאת SFT/LoRA/weights; Blind סגור; main/production/merge לא שונו.


## השלמת נעילת גרסת המקור MAM — 1 בינואר 2027

נמצא manifest רשמי בקובץ `in/mam-ws-revisions.json` ב-commit `ca74c042e72c1af7d81b09a4f624bbae7fd34296` (2026-12-07T22:30:14Z), שהודעתו היא `Refresh MAM from Wikisource`. manifest blob SHA: `a043a0a8c51fd9b00863f9a170848c6ceb86e911`.

גרסאות Wikisource שנמשכו לתג השחרור:
- Genesis 31:39 — rev 2987618, page 236060.
- Genesis 1:3 — rev 2987209, page 235906.
- Isaiah 11:14 — rev 2987929, page 237320.
- Jeremiah 38:10 — rev 2988022, page 237718.
- Ezekiel 27:11 — rev 3007130, page 237882.

כל חמשת revision IDs וה-SHA-256 המתאימים נרשמו ב-`training_rights_decisions.jsonl`. יחזקאל משתמש ב-revision מוקדם יותר 3007130, כי זהו ה-revision שהיה ב-snapshot ההורדה ב-7 בדצמבר; revision 3108306 הוא עדכון מאוחר יותר ולא חלק מ-snapshot זה.

נשאר להשלים השוואת חמש שורות MAM CSV מה-tag מול Sefaria API החי. מקור MAM עדיין pending עד התאמה וסקירת CC-BY-SA לתרחיש האימון/משקולות.



## תוצאת MAM CSV ↔ Sefaria — 1 בינואר 2027

- Workflow [53149628542 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53149628542); artifact `18406160468`; ZIP SHA-256 `5e0db0968cff923dae6da8d7379ed78e3c882e6ea6af2c9e000671f4ad87645f`.
- **5/5 התאמות מדויקות:** קובצי CSV בתג MAM, Sefaria API החי והטקסט המשומר בפרויקט. בכל פריט גרסה יחידה בשם המדויק; רישיון CC-BY-SA ו-source תואמים ל-CSV. HTTP 200 בכל הבקשות.
- SHA-256 גולמי של המקטע זהה בשלושת המקורות; הוסרו רק מעטפות HTML בקובץ CSV, והנרמול NFC + whitespace בלבד. לא נשמר תוכן פסוקים בדוח.
- מקור הייצוא נעול גם לגרסאות Wikisource שנמשכו ב-7.12.2026 (כולל חריג יחזקאל revision 3007130).
- דו"חות: `MAM_TAG_LIVE_SEFARIA_COMPARISON_2027-01-01.md` ו-`MAM_TAG_LIVE_SEFARIA_COMPARISON_EVIDENCE_2027-01-01.json`.
- עדיין לא הוכח אירוע הטעינה הידני עצמו או טעינת כל 39 קובצי ה-CSV; וחוות דעת נפרדת על CC-BY-SA 4.0 לשימוש במודל/weights עדיין פתוחה.

כל חמשת מקורות MAM נשארים pending. מאגר מלא: 15 pending, 0 approved, 0 rejected. אין הרשאת SFT/LoRA/weights; Blind סגור; main/production/merge לא שונו.


## שער משפטי CC BY-SA למקורות MAM — 1 בינואר 2027

דו"ח נוסף: `MAM_CC_BY_SA_AI_TRAINING_RIGHTS_REVIEW_2027-01-01.md`.
- Creative Commons מסבירה שרישיונותיה פועלים כאשר נדרשת הרשאה בזכויות יוצרים; מדריך AI מציע גישת זהירות לייחוס ול-ShareAlike, אך אינו קובע שכל משקולות מודל הן עיבוד של היצירה.
- חוות דעת משרד המשפטים בישראל מ-18.12.2022 תומכת במקרים רבים באימון ML מכוח שימוש הוגן/שימוש אגבי, אך היא אינה פסק דין, כוללת חריגים, ולא חלה על פלטים. אין בה היתר גורף לפרויקט.
- נדרש לקבל הרשאה מפורשת מבעלי הזכויות או חוות דעת משפטית ייעודית שתכלול תחומי שיפוט של איסוף/אימון/הפצה, שימוש ב-Adapters/weights ושיתוף ציבורי.
- חמשת מקורות MAM נשארים pending; אין SFT/LoRA/weights עד סגירת שער זה.



---

## אימות מצב עדכני — 2 בינואר 2027, 19:50 (Asia/Jerusalem)

### ממצאים שנבדקו מחדש ב-GitHub
- HEAD לפני עדכון זה: `0840d0bfc5ba7f56e46edb21e8690f21f74557e2` (1 בינואר, 14:15:47 UTC).
- ריצת בדיקת הענף האחרונה שנמצאה: `53150391195`, הסתיימה SUCCESS על commit `86cb0bc690df1018dfb1ee101069f47acb801f8b`. שני commits מאוחרים יותר ב-HEAD הוסיפו/עדכנו תיעוד משפטי ו-HANDOFF; לא נמצאה ריצת בדיקות המקושרת ל-HEAD הנוכחי.
- אומתה תוצאת MAM CSV ↔ Sefaria: **5/5 מקטעים תואמים במדויק** בין תג הייצוא הנעול, Sefaria API החי והטקסט המשומר; הושוו גם חמש גרסאות Wikisource שנכנסו ל-snapshot של 7.12.2026.
- חמשת מקורות MAM עדיין `pending`: התאמה טקסטואלית ומקורית אינה אישור משפטי לשימוש באימון או להפצת weights. נדרשת הרשאה מפורשת מבעלי הזכויות או חוות דעת משפטית קונקרטית לתרחיש הפרויקט.
- ב-IIIF של NLI התקבל HTTP 403 בכל חמשת ניסיונות המניפסט; דף המפתחים הודיע על השבתת שירותים/שדרוג. לא התקבל Manifest, לא הורדו תמונות ולא הוכח מיפוי סריקה/עמוד. אין להסיק שה-403 הוא חסימת זכויות ספציפית.
- היסטוריית Wikisource של 10 דפים ו-162 גרסאות נמשכה בהצלחה כמטא-נתונים בלבד. דפי המקור מסומנים "לא נבדק"; אין בכך הגהת נוסח או אישור זכויות.

### שערים ומצב ביצוע
- Tanach.us הקנוני נשאר 33,144 Train / 6,630 Validation / 5,300 Public Test.
- מקטע NLI Slavuta היחיד שאושר נותר מוגבל למקטע 125 התווים, Canvas והייחוס המדויקים שלו; אין הרחבת הרשאה לשום קטע אחר.
- מאגר מעורב עבר Preflight, אך `execution_eligible_now=false`; הרשאת ההכנה/Preflight אינה הרשאת אימון.
- רשימת 15 המקורות הישנה נשארת 15 pending, 0 approved, 0 rejected. חמשת מקטעי MAM מתועדים בנפרד כ-pending legal gate.
- אין Blind פתוח, אין SFT/LoRA, אין Adapter/optimizer, אין שינוי weights, ואין שינוי main/production או merge.

### הצעד הבא למסלול
להמשיך רק בסגירת זכויות פרטנית: לקבל הרשאה מפורשת/חוות דעת ייעודית ל-MAM CC BY-SA 4.0; לחדש NLI IIIF רק לאחר שהשירות זמין או לקבל Manifest ישירות; ולפתור כל רשומת מקור בנפרד. אין להפעיל אימון או להרחיב מקור לפני סגירת ההרשאות ושער האיכות.
