# בדיקת חפיפת שלושת מועמדי Blind החדשים מול נתוני האימון — 29.12.2026

## מסקנה

**כל שלושת המועמדים חופפים ל־train, ולכן אינם יכולים לשמש מקורות holdout פרטיים חדשים.** החפיפה אומתה מול חלוקת האימון והאימות הנעולה: 101,539 שורות train ו־12,480 שורות validation. כל שלושת המקורות נמצאו ב־train; לא נדרשה פתיחת test כדי לחסום אותם.

הבדיקה אינה מבטלת הרשאות מקור/שליפה שהוענקו למטרות אחרות, ואינה משנה הרשאות קיימות. היא קובעת רק שהמקורות האלה אינם נקיים מהאימון ולכן אינם תקינים כהרחבה חדשה של הערכה עיוורת פרטית.

## המועמדים ותוצאות ההתאמה

| מזהה | מראה מקום ומהדורה | שורה ב־train | קבוצת חלוקה | ממצאי ההתאמה |
|---|---|---:|---|---|
| `CAND-EXODUS-20-1` | שמות כ׳:א׳ — Miqra according to the Masorah (רישיון גרסה Sefaria: CC-BY-SA) | 84,717 | `Torah\|Exodus\|19` | מראה מקום מדויק + התאמה מלאה של הטקסט המנורמל לאחר הסרת תגיות HTML ושמירת סימון הפרשה `{ס}`. ה-SHA של קטע המקור הראשוני שונה כי אותו snapshot חושב ללא סימון הפרשה; אין להסיק מכך הבדל בנוסח. |
| `CAND-BM-27A-1` | בבא מציעא כ״ז ע״א:א׳ — Wikisource Talmud Bavli (רישיון גרסה Sefaria: CC-BY-SA) | 9,897 | `Gemara\|Bava Metzia\|52` | מראה מקום מדויק + SHA-256 זהה + טקסט מנורמל ורצף עיצורים זהים. |
| `CAND-YER-MK-1-7-3` | ירושלמי מועד קטן א׳:ז׳:ג׳ — מהדורת Heinrich W. Guggenheimer, De Gruyter 1999–2015 (רישיון גרסה Sefaria: CC-BY, אך קיימת סתירת זכויות מול רשומת NLI; ראו להלן) | 30,552 | `Gemara\|Jerusalem Talmud Moed Katan\|0` | מראה מקום ומהדורה מדויקים + התאמה מלאה של הטקסט המנורמל באותה מהדורה. SHA גולמי שונה עקב שכבות ניקוד/טעמים/עיצוב, אך ההכרעה מבוססת על הטקסט המנורמל המלא. |

SHA-256 של המקורות שנבדקו בדוח אימות המקור:

- שמות כ׳:א׳ — `f22d04e1662fff71db660d028eb7121ffb234be980da2403009edb7fc3982ae5`.
- בבא מציעא כ״ז ע״א:א׳ — `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`.
- ירושלמי מועד קטן א׳:ז׳:ג׳ — `3b3d03160305edc73f469d104ed6c7ca239ba9442cb8246e18312e762a75937a`.

SHA של רשומות ה־train מול SHA של מקטע המקור:

| מקור | SHA של רשומת train | SHA של מקטע המקור המאומת | תוצאה |
|---|---|---|---|
| שמות כ׳:א׳ | `2885a5c440ebb3e559aa9594d5c104b4533a8474d36d9da0aff025e4a683984d` | `f22d04e1662fff71db660d028eb7121ffb234be980da2403009edb7fc3982ae5` (snapshot ללא `{ס}`) | SHA זה מתייחס לקטע ללא סימון הפרשה; ה-SHA המנורמל בקובץ המקור הכולל `{ס}` הוא `ed099667a52239f7656e84fac3830e9b44d86d54effd34982d1cd12618733dd9`, והוא תואם ל-Train לאחר הסרת תגיות HTML ו-entities. |
| בבא מציעא כ״ז ע״א:א׳ | `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766` | `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766` | זהה במלואו |
| ירושלמי מועד קטן א׳:ז׳:ג׳ | `6f4534eb73a7c0201239aa70fa57572207c4549e4a0f922d9730b35ab041fab7` | `3b3d03160305edc73f469d104ed6c7ca239ba9442cb8246e18312e762a75937a` | ה-SHA הגולמי שונה בין גרסאות הניקוד/עיצוב; SHA הטקסט המנורמל הוא `7817243cee392eedc79a93beb0708f152a94fb261701ef81b041552715b72683` והוא תואם במלואו ל-Train. |

שלושת ה-SHA-ים של קטעי המקור אומתו מחדש ב־stage-c מול revision נעול של `Sefaria/database_export`: `bcae86630cee5a81feb9126d7e60142468188465`. זהו ה־revision המתוקן שמחליף snapshot קודם `956177e19a38350a6f1ae95b5d283b180d8b9147`.

לכן שלושת המועמדים מסומנים `blocked_train_validation_overlap` בכלי הבדיקה. זו אינה התאמה משוערת בלבד: לכל אחד יש התאמת מראה מקום בתוך `train`; בנוסף אומתו התאמות תוכן כפי שמפורט בטבלאות.

## היקף ושיטת הבדיקה

- ארטיפקט המקור: GitHub Actions artifact של `torah-training-validation.zip`.
- גרסת manifest: `torah-source-corpus-split-v1`.
- נסרקו כל 101,539 רשומות train וכל 12,480 רשומות validation.
- נבדקו מראה מקום מנורמל, SHA-256 של מקור/טקסט, טקסט מנורמל ורצף אותיות עבריות לאחר הסרת ניקוד, טעמים, פיסוק ורווחים. בהשוואה המעודכנת לשמות כ׳:א׳ נשמר סימון הפרשה `{ס}` והושוו תגיות HTML ו-entities בלבד; בשלושת המקורות התקבלה התאמת טקסט מנורמל מלאה.
- ה־test split מכיל 12,326 רשומות לפי ה־manifest, אך **תוכן ה־test לא נפתח**.
- קובץ מפתח התשובות של Blind **לא נפתח ולא נותח**.
- לא בוצעו inference, יצירת פלטי מודל, אימון, שימוש ב־GPU או שינוי משקולות.

## בדיקה משלימה של שימושים היסטוריים

בוצעה סריקה read-only של ארטיפקט `dicta-two-round-memory-smoke.zip`:

- 78 קובצי SQLite.
- 86 רשומות `source_groups`.
- 97 רשומות `sentence_variants`.
- 42 קובצי JSON שנבחרו לפי שמות/נתיבי דוח (`report`,‏ `audit`,‏ `result`), בלי קובצי מפתח/מיפוי.
- לא נמצאו התאמות למועמדים לפי מראה מקום, source SHA-256, טקסט מנורמל או רצף עיצורים.

בנוסף, תשעה קובצי רישום/דוח ב־stage-c נבדקו למראי מקום ול־SHA של שלושת המקורות: `initial_test_sources.jsonl`,‏ `expanded_test_sources.jsonl`,‏ `blind_evaluation_source_permissions.json`,‏ `blind_evaluation_source_exclusions.json`,‏ `approved_runtime_source_memory_data.js`,‏ `APPROVED_MEMORY_EXPERIMENT_RESULTS.md`,‏ `BLIND_REVIEW_RESULTS_2026-12-23.md`,‏ `source_audits/multi-source-exact-fidelity-audit-2026-12-24.json`,‏ `source_audits/run72-complete-exact-fidelity-audit-2026-12-24.json`. לא נמצאה התאמה. ב-24,652 שאלות Blind ציבוריות לא נמצאה התאמת excerpt מלאה לאף אחד משלושת המקורות. בבבא מציעא נמצאה חפיפה חלקית בלבד: שאלה `0e332a996f709be49c950d26` מכילה את הביטוי המדויק „לא שנו אלא בלוקח מן התגר” (24 תווים לאחר נרמול) בתוך קטע ארוך אחר. אין זו התאמה של כל הקטע או הוכחה שהשאלה כולה מאותו מראה מקום. לא נמצאה התאמה מלאה לשמות או לירושלמי.

המשמעות: לא נמצאה ראיה לשימוש היסטורי של שלושת המקורות בניסויים/ב־Blind בקבצים שנסרקו. **הגורם החוסם המאומת הוא ההופעה הקיימת ב־train**, לא שימוש קודם ב־Blind.

### הסתייגות זכויות מעודכנת — ירושלמי מועד קטן

ה־Sefaria export מציג לגרסת Guggenheimer רישיון CC-BY, אך בעדכון האחרון ב־stage-c נמצא שרשומת NLI המקושרת ל־`versionSource` מציינת זכויות יוצרים וללא רישיון שימוש. לכן, מעבר לחפיפת ה־train שכבר חוסמת את המקור מ־Blind, **הירושלמי נשאר גם pending מבחינת זכויות** עד ליישוב הסתירה. אין להסתמך על תווית CC-BY היחידה ב־Sefaria כהוכחת זכויות מלאה. שמות כ׳:א׳ ובבא מציעא הוצגו ב־Sefaria ברישיונות CC-BY-SA; חפיפת train עדיין מונעת את השימוש בהם כ־holdout חדש.

## פער אכיפה בקוד וב־CI

הקוד הנוכחי ב־stage-c:

- `validate_blind_evaluation_permissions.py` מאמת אישור Blind נפרד, scope, זכויות, source registry, התאמת SHA ו־`public_test_overlap=false`, אך אינו בודק אם המקור כבר קיים ב־train או ב־validation.
- `prepare_blind_review.py` בודק אישור ומזהה מקור/טקסט, אך אינו מקבל artifact או manifest של train/validation ולכן אינו יכול לאכוף split isolation.
- `.github/workflows/blind-private-eval-tests.yml` מריץ את בדיקות ההרשאות/packet, אך אינו טוען את artifact של train/validation ואינו מריץ split-isolation audit.

מכאן ש־CI ירוק של מסלול ההרשאות אינו מוכיח בידוד holdout מהאימון. זהו פער הגנתי ממשי לפני יצירת packet חדש.

## המלצת תיקון למסלול האורכי

1. להוסיף בדיקת split-isolation fail-closed שמחייבת את ה־manifest ואת קובצי train ו־validation לפני סימון מקור כ־`private_blind_holdout_eligible=true` ולפני packet.
2. בדיקה חיובית תדרוש אפס התאמות לפי מראה מקום, SHA-256, טקסט מנורמל ורצף עיצורים. חוסר בארטיפקט, schema לא מוכר או נתון חסר חייב להיכשל סגור.
3. להוסיף מקרי unit test ל־reference match, exact SHA, normalized text, consonantal match, חסר split artifact, חסר manifest ו־public-test overlap.
4. להפריד בין תוצאת split audit לבין הרשאה: מעבר הבדיקה אינו מעניק Blind permission, source permission או inference/generation permission.
5. לא לבטל או לשנות אוטומטית הרשאות של 17 המקורות הקיימים. להגדיר בנפרד את השימושים המותרים בהם, ולהוציא מה־private holdout כל מקור שכבר חופף ל־train/validation.
6. להמשיך לחפש מקורות חדשים שאינם חופפים; ארבעת זוגות הרמב״ם ההיסטוריים נשארים כרגע 4/20 בלבד. שלושת המועמדים בדוח זה אינם מצמצמים את הפער.

## קבצי שחזור

- `verify_blind_split_isolation.py` — כלי audit קריאה בלבד. קורא manifest, train ו־validation בלבד; אינו קורא test, answer key או דוחות דירוג.
- `test_verify_blind_split_isolation.py` — 9 בדיקות יחידה.
- `three_candidate_source_manifest_public.json` — מזהי מועמדים, references, מהדורות, רישיונות ו־SHA; ללא העתקת טקסטי המקור.
- הוראות הרצה:

```bash
python verify_blind_split_isolation.py \
  --corpus-artifact <github-actions-artifact-zip> \
  --candidates three_candidate_source_manifest_public.json \
  --output split_isolation_audit.json

python -m unittest -v test_verify_blind_split_isolation.py
```

## תוצאות אימות הכלי

- קובץ הכלי ובדיקות היחידה נשמרו כקובצי עבודה מקומיים לצירוף למסירת המחקר; הם לא נטענו עדיין לענף GitHub.
- בדיקות יחידה: **9/9 עברו** בסביבת העבודה המקומית.
- ריצה על הארטיפקט האמיתי: 101,539 train + 12,480 validation; 3 מועמדים; **3 חסומים**, 0 עברו בדיקת train/validation.
- `test_split_content_opened=false`.
- `blind_answer_key_opened=false`.

## סנכרון עם עדכון ליידן קידושין פרק א׳ — 29.12.2026

במקביל, בענף המחקר נבדק כתב־יד ליידן Or. 4720, קידושין פרק א׳, בהיקף אישור מוגבל של אימות מטא־נתונים/מקור:
- מטא־נתוני Commons אומתו עבור 20/20 קובצי הסריקה; לאחר מכן נפתחו ונצפו חזותית כל 20 התמונות של העלים b150–b159, שמאל וימין.
- הצפייה מאשרת קיום וסדר של תמונות סריקה עם כתב יד עברי; היא אינה תמלול מדויק, אינה אימות מילה־במילה ואינה מיפוי למראי מקום מודרניים.
- תמלול העזר בוויקיטקסט מסומן „לא בדוק” וכולל 89 מקומות שסומנו XXX; הוא לא אומץ כנוסח מקור.
- `modern_reference_mapping=pending`, `exact_transcription_verified=false`, `source_text_sha256=null`.
- Public Domain / PD-scan מתייחס לסריקות בלבד ואינו מעניק זכויות לתמלול, שליפה, Blind, inference או אימון.

קידושין פרק א׳ הוא מוקד סריקה שנבדק חזותית במלואו, אך **עדיין אינו מקור טקסט מאומת ואינו זוג Blind**. ראו `KIDDUSHIN_CH1_SOURCE_VERIFICATION_2026-12-29.md` ו-`KIDDUSHIN_CH1_SCAN_PAGE_MANIFEST_2026-12-29.jsonl` בענף המחקר.

## סנכרון עם עדכון ליידן קידושין פרק א׳ — 29.12.2026

במקביל, בענף המחקר נבדק כתב־יד ליידן Or. 4720, קידושין פרק א׳, בהיקף אישור מוגבל של אימות מטא־נתונים/מקור:
- מטא־נתוני Commons אומתו עבור 20/20 קובצי הסריקה; לאחר מכן נפתחו ונצפו חזותית כל 20 התמונות של העלים b150–b159, שמאל וימין.
- הצפייה מאשרת קיום וסדר של תמונות סריקה עם כתב יד עברי; היא אינה תמלול מדויק, אינה אימות מילה־במילה ואינה מיפוי למראי מקום מודרניים.
- תמלול העזר בוויקיטקסט מסומן „לא בדוק” וכולל 89 מקומות שסומנו XXX; הוא לא אומץ כנוסח מקור.
- `modern_reference_mapping=pending`, `exact_transcription_verified=false`, `source_text_sha256=null`.
- Public Domain / PD-scan מתייחס לסריקות בלבד ואינו מעניק זכויות לתמלול, שליפה, Blind, inference או אימון.

קידושין פרק א׳ הוא מוקד סריקה שנבדק חזותית במלואו, אך **עדיין אינו מקור טקסט מאומת ואינו זוג Blind**. ראו `KIDDUSHIN_CH1_SOURCE_VERIFICATION_2026-12-29.md` ו-`KIDDUSHIN_CH1_SCAN_PAGE_MANIFEST_2026-12-29.jsonl` בענף המחקר.

## גבולות והרשאות

- אימות טקסט/מהדורה/ייחוס/רישיון משלושת המועמדים בוצע בהיקף חד־פעמי, כמפורט בדוח `BLIND_EVALUATION_EXPANSION_AUDIT_2026-12-29.md` ב־stage-c. לאחר מכן עודכן בו ה־export revision ל־`bcae86630cee5a81feb9126d7e60142468188465`, ונוספה הסתייגות זכויות עבור הירושלמי עקב סתירה מול רשומת NLI.
- לא נוצרו הרשאות Blind חדשות; לא נוצרו זוגות או packet; לא בוצע inference; לא נוצרה הרשאת אימון.
- 17 הרשאות Blind הקיימות לא שונו. שלושת המועמדים אינם private holdout חדש בגלל train overlap.
- כל העבודה הנוכחית היא מחקר read-only ותיעוד בענף `torah-lab-repo-optimization` בלבד. לא שונו `torah-lab-stage-c`,‏ `main` או production; לא שונו workflows, קובצי הרשאות, נתונים, secrets, checkpoints או weights. אין PR או merge.

## עדכון נפרד — אישור שימור העתק מדויק של בבא מציעא — 29.12.2026

ב-stage-c נוסף אישור משתמש לשימור העתק מדויק בלבד עבור בבא מציעא כ״ז ע״א:א׳:
- `approval_id=human-source-preservation-source-preservation-gemara_bavli-86c745d083600e77`
- source: Wikisource Talmud Bavli; רישיון מוצהר CC-BY-SA.
- export revision: `bcae86630cee5a81feb9126d7e60142468188465`; file OID `ee2c197abc0eb0168c20e0b8b07d59db354d3baa`; segment `text[52][0]`.
- SHA-256 מדויק: `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`; הכתיבה החוזרת אומתה: `source_text=approved_text`.
- Scope: `exact_source_preservation_only`. זה אינו הרשאת runtime retrieval, Blind, inference או training.

המגבלות אינן משתנות: הקטע חופף ל-train (שורה/record_id מתועדים לעיל) ויש בו חפיפה חלקית לביטוי בשאלת Blind הציבורית. לכן אין להשתמש בו כ-holdout בחלוקה הנוכחית, ולא נוצרה הרשאת Blind או runtime חדשה. אישור שימור הנוסח אינו מסיר את חסם ה-split isolation.

