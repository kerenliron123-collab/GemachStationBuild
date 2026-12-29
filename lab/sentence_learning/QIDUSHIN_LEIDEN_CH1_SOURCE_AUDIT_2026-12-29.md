# בדיקת מקור — ירושלמי קידושין פרק א׳, כתב יד ליידן — 29.12.2026

## החלטה תמציתית

המקור זוהה במטא־נתוני כתב היד ובדפי הסריקה, ונמצאה ראיה ברורה לחפיפת תוכן עם מבחן ה־Blind הציבורי. לכן **אין להשתמש בקידושין פרק א׳ מכתב יד ליידן כ־private blind holdout בחלוקת הנתונים הנוכחית**.

אימות הטקסט המלא אינו סגור: דף התמלול הזמין מסומן "לא בדוק", קובצי הסריקה המקוריים לא הורדו לבדיקת bytes, ולא חושב SHA-256 של כל נוסח הפרק. המסקנה בדבר אי־כשירות ל־holdout נשענת על התאמות טקסט ממוקדות לשאלות Blind גלויות, לא על טענה שהפרק כולו הועתק או אומת.

## 1. זיהוי כתב היד והסריקות

- כתב יד: Leiden University Libraries Or. 4720 = Scaliger 3.
- תאריך ומקום העתקה לפי דפי Commons: רומא, 1289.
- סופר לפי דפי Commons: יחיאל בן יקותיאל בן בנימין הרופא.
- אינדקס המקור: `lab/training_data/leiden_yerushalmi_scan_locator_index_2026-12-27.json`, Git blob SHA `17a7ca2a5efbf5e10a01d5b34d1a7e03633fed95`.
- רשומת המועמד: `leiden-yerushalmi-qidushin-ch01`, מתוך `LEIDEN_YERUSHALMI_CANDIDATE_SCAN_LOCATORS_2026-12-29.jsonl`, Git blob SHA `c5c82d5c0acbed1b8ae613581d7dbaf6dd31e1ad`.
- התווית הקטלוגית `QIDUSHIN 01` כוללת 10 עלים, b150–b159, כלומר 20 תמונות צד שמאל/ימין.
- דפי b160 מסומנים בקבצים `QIDUSHIN 02`, אך בדפי Commons:
  - b160 right מופיע בשימוש בדף ויקיטקסט של פרק ראשון.
  - b160 left מופיע גם בדף פרק ראשון וגם בדף פרק שני.
  לכן b160 הוא דף גבול שיש להביא בחשבון במיפוי הפרק; אין להסתפק ב־20 קובצי b150–b159 כאילו הוכח שהם מכסים את כל גבול הפרק.
- בדיקה חזותית נקודתית נעשתה ב־b150 right וב־b160 right. לא נבדקו חזותית כל 22 תמונות הגבול/הפרק, ולא בוצע OCR.

קישורי ראיות:
- [b150 right — פתיחת קידושין בכתב היד](https://commons.wikimedia.org/wiki/File:Jerusalem_Talmud,_Leiden_Or._4720_-_YL_b150_QIDUSHIN_01_-_right_page.jpg)
- [b160 right — דף גבול המסומן QIDUSHIN 02](https://commons.wikimedia.org/wiki/File:Jerusalem_Talmud,_Leiden_Or._4720_-_YL_b160_QIDUSHIN_02_-_right_page.jpg)
- [b160 left — דף גבול שמקושר גם לפרק ראשון וגם לפרק שני](https://commons.wikimedia.org/wiki/File:Jerusalem_Talmud,_Leiden_Or._4720_-_YL_b160_QIDUSHIN_02_-_left_page.jpg)

## 2. זכויות ורישוי

דפי Commons עבור b150 right, b160 right ו־b160 left מציגים Public Domain / Public Domain Mark 1.0 / PD-scan, ומתארים אותם כסריקות מכניות של כתב היד הציבורי. דפי Commons מציינים במפורש שהתג PD-scan חל על סריקות וצילומים בלבד.

מכאן:
- סטטוס זכויות של קובצי הסריקה: מסומן Public Domain בדפי Commons.
- אין להסיק מכך אוטומטית רישיון נפרד לתמלול מודרני, להקלטה/עיבוד, לשליפה בזמן ריצה או לאימון מודל.
- דף התמלול בוויקיטקסט `ירושלמי מאיר — מסכת קידושין, פרק ראשון — הדפסה עם נוסח כתב יד ליידן` מסומן במפורש "לא בדוק" / "הדף הזה לא נבדק". לכן הוא שימושי לאיתור קטעים ולבדיקת חפיפה, אך אינו ground truth מאומת של כתב היד.
- לא הוגשה ולא נוצרה הרשאת אימון או הרשאת Blind.

קישורי ראיות:
- [דף התמלול בוויקיטקסט — מצב לא בדוק](https://he.wikisource.org/wiki/ביאור:ירושלמי_מאיר/מסכת_קידושין/הדפסה_עם_ליידן_(פרק_ראשון))
- [מידע Commons ורישוי b150 right](https://commons.wikimedia.org/wiki/File:Jerusalem_Talmud,_Leiden_Or._4720_-_YL_b150_QIDUSHIN_01_-_right_page.jpg)
- [מידע Commons ורישוי b160 right](https://commons.wikimedia.org/wiki/File:Jerusalem_Talmud,_Leiden_Or._4720_-_YL_b160_QIDUSHIN_02_-_right_page.jpg)

## 3. בדיקת Train ו־Validation

נבדקו הקבצים `train.jsonl.gz` ו־`validation.jsonl.gz` מתוך artifact של run `52008908088`:
- Train: 101,539 רשומות.
- Validation: 12,480 רשומות.
- נמצאו 184 רשומות שמראה המקום שלהן מתחיל בירושלמי קידושין.
- פילוח פרקים ב־Train: פרק ב׳ — 54; פרק ג׳ — 71; פרק ד׳ — 59.
- לא נמצאה רשומה עם reference של קידושין פרק א׳.
- ב־Validation לא נמצאה רשומת קידושין.
- כל 184 רשומות Train של קידושין משתמשות בגרסת Guggenheimer 1999–2015.

עם זאת, נמצאה התאמה טקסטואלית קצרה ב־Train:
- `reference=Kiddushin 41a.2`
- `work=Kiddushin`
- `version_title=Wikisource Talmud Bavli`
- `record_id=08bf41d8accd1896455309261e5ee9d28b12308b67a8c9da67da5c406878ef21`
- הטקסט ברשומה: `הדרן עלך האשה נקנית`.

זו התאמת נוסחת סיום קצרה, לא הוכחה שכל פרק א׳ נמצא ב־Train. לכן מראי המקום של פרק א׳ אינם נוכחים בחלוקת Train/Validation שנבדקה, אך אין בידוד טקסטואלי מלא.

## 4. בדיקה מול שאלות Blind ציבוריות

נבדקו 12,326 שאלות `reference_lookup_exact_excerpt` מתוך קובץ `questions.jsonl` בלבד. לא נפתח, לא נותח ולא הורד קובץ answer-key.

בארבע שאלות ציבוריות נמצאו התאמות מחרוזת מנורמלות לקטעים בדף התמלול הלא־בדוק של פרק א׳:

| question_id | מה נמצא |
|---|---|
| `9f76b3c3e07bfa386573636e` | צירוף שתי שורות מתוך פתיחת הפרק: "או בכסף או בשטר או בביאה" וכן "לא סוף דבר בשלשתן אלא אפילו באחד מהן". |
| `a7c4b8abfa344d9a45879fa7` | הביטוי "או בכסף או בשטר או בביאה" בתוך קטע ארוך יותר. |
| `281bfb598721ed1c21e088a1` | קטע ארוך שמתחיל "בכסף מניין כי יקח מגיד שנקנית בכסף" וממשיך בדיון באפשרויות הקניין. |
| `5824ab7f7125eeb0ab869902` | קטע מסיום הפרק, ובו "פדעהו בייסורין מצאתי כופר" והמשך הדיון. |

ההתאמות הן של קטעי טקסט גלויים לאחר נרמול Unicode, הסרת סימני ניקוד/טעמים ופיסוק, ואיחוד רווחים. הן אינן מוכיחות שכל הפרק נמצא ב־Blind, ואינן תחליף לאימות נוסח מלא מול תמונות כתב היד. עם זאת, ארבע התאמות נפרדות בפרקי הפתיחה, האמצע והסיום מספיקות כדי לפסול את הפרק כמקור holdout נקי מול ה־Blind הציבורי הנוכחי.

גיבובי SHA-256 חושבו למחרוזות הבדיקה המנורמלות בלבד, לא לנוסח כתב היד:
- פתיחה `או בכסף או בשטר או בביאה`: `6b0e5341dc06b854e2d6a06b866f3a941a006cf19b28b581563960e63d76ae81`.
- `לא סוף דבר בשלשתן אלא אפילו באחד מהן`: `58c988de25955afe3ed8058d40b793554e3304375ca0baeafe7e9c5c74cc573a`.
- `בכסף מניין כי יקח מגיד שנקנית בכסף`: `509d7abe41990e23948457ca8a17fbd304c37e0275e5ae98fb82ddcef98fbb1d`.
- `פדעהו בייסורין מצאתי כופר`: `74b9c592fbabb5d6fe93983b5f6af577da0bf89a57a39a1103c613f0de96b090`.

## 5. מגבלות האימות

- לא הורדו bytes של קובצי JPEG המקוריים אל סביבת העבודה; הוצגו ונבדקו חזותית שתי תמונות בלבד.
- לא חושב SHA-256 לכל אחת מתמונות הסריקה או לנוסח כתב היד.
- לא בוצע OCR או תמלול עצמאי.
- התמלול המקושר אינו בדוק ולכן מחרוזות ההשוואה נחשבות ראיית חפיפה ראשונית, לא אישור העתק מדויק של כל מהדורת כתב היד.
- לא נבדק כל קובץ סריקה בעמוד-אחר-עמוד ולא הוכח שהאינדקס `QIDUSHIN 01` לבדו מכסה את גבול הפרק; b160 הוא דף גבול שמופיע גם תחת התווית `QIDUSHIN 02`.

## 6. החלטה ושערים

```
manuscript_identity_metadata_verified = true
scan_file_rights_label_verified = true
transcription_reviewed = false
all_scan_pages_inspected = false
source_text_sha256_computed = false
scan_image_sha256_computed = false
train_reference_match_for_perek_1 = false
validation_reference_match_for_kiddushin = false
public_blind_text_overlap = true
private_blind_holdout_eligible_for_current_split = false
new_blind_permissions = 0
new_packets = 0
new_inference = 0
training_authorized = false
training_started = false
model_weights_changed = false
```

**הכרעה:** לשמור את קידושין פרק א׳ כמועמד מקור עם מטא־נתונים של כתב היד, אך לסמן אותו כלא כשיר ל־private blind holdout בחלוקה הנוכחית בגלל חפיפת טקסט בארבע שאלות Blind ציבוריות. לא להוסיף אותו למניין הזוגות הנקיים ולא לפתוח עבורו בקשת Blind לאותה חלוקה.

לא שונו הרשאות, datasets, answer keys, workflows, secrets, checkpoints או weights. לא הופעל inference, לא נוצר packet, לא בוצע אימון ולא שונה main/production.
