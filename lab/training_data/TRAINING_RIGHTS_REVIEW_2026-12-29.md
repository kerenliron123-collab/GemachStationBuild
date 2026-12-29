# דו״ח סגירת הרשאות אימון — 29 בדצמבר 2026

**מאגר:** `kerenliron123-collab/GemachStationBuild`  
**ענף בסיס:** `torah-lab-stage-c`  
**ענף עבודה:** `torah-training-rights`  
**Commit בסיס:** `1fabcfad056058cccf3d2219d74f1be2ad487608`  
**תחום:** בדיקת הרשאות בלבד. לא בוצעו אימון, SFT, LoRA, עדכון משקולות או שינוי ב-`main`/ייצור.

## תוצאה

| מדד | תוצאה |
|---|---:|
| מקורות פעילים בתור | **15** |
| הרשאות אימון שאושרו בפועל | **0** |
| מקורות שנותרו `pending` | **15** |
| החלטות זכויות נפרדות ביומן לאחר תיקון הכיסוי | **15** |
| מקורות שהוחרגו לפי בחירת המשתמש | **2** |
| רשומת legacy מחוץ לתור | **1** |
| אימון שהתחיל | **לא** |
| שינוי משקולות | **לא** |
| גישה למחיצת המבחן העיוור / למפתח התשובות | **לא** |

**החלטה:** לא נמצא בסיס ראייתי מספיק לפתוח הרשאת אימון לאף אחד מ-15 המקורות. כל האישורים המקוריים הם `exact_source_preservation_only`; אין להמירם לאישור SFT/LoRA או לעדכון משקולות.

## תיקון כיסוי תור ההחלטות

בענף הבסיס נמצאו 15 רשומות פעילות לאחר יישום שתי ההחרגות, אך `training_rights_decisions.jsonl` הכיל 14 החלטות בלבד. הרשומה החסרה היא:

- בבא מציעא כ״ז ע״א:א׳ — `gemara_bavli-86c745d083600e77c26b`
- מהדורה: `Wikisource Talmud Bavli`
- רישיון הרשום: `CC-BY-SA`
- SHA-256: `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`

נוספה עבורה החלטת `pending` בלבד, עם `training_authorized=false` ועם ציון מפורש שההסכמה הקיימת היא לשימור מדויק בלבד. כך יומן ההחלטות מכסה 15/15 מזהים ייחודיים, ללא החלטה כפולה וללא אישור משתמע.

## רשימת 15 המקורות שנבדקו

הטבלה משקפת את המזהים, מראי המקום, שמות המהדורות, תוויות הרישיון והגיבובים בקובצי המקור. הגיבוב הוא מזהה של נוסח הרשומה ואמצעי לבדיקת שלמות פנימית; הוא אינו כשלעצמו הוכחה שהנוסח זהה לעותק חיצוני חי.

| # | משפחת מקור | מראה מקום | source_id | מהדורה | רישיון הרשום | SHA-256 של נוסח הרשומה |
|---:|---|---|---|---|---|---|
| 1 | תנ״ך / MAM | Ezekiel 27:11 | `tanakh-75c8b23f534463c7b0c9` | Miqra according to the Masorah | CC-BY-SA | `f4aef05aa831b516e1a651b4b26d05e32fec9dd881435fd0545167ee456d3dc7` |
| 2 | תנ״ך / MAM | Genesis 31:39 | `tanakh-d898ea63697883bb01a8` | Miqra according to the Masorah | CC-BY-SA | `158c63c167d742e8d63b2cc7b94439c8e9c3a49e3d83e8853d7cbbc5eba5ec13` |
| 3 | תנ״ך / MAM | Isaiah 11:14 | `tanakh-f0dc58c811cecc5be9c1` | Miqra according to the Masorah | CC-BY-SA | `b45519fee705f43140925df329a145a33180332a8090991f124c8fb2c7d7ca5c` |
| 4 | תנ״ך / MAM | Jeremiah 38:10 | `tanakh-93f55d26fbecc1ba3654` | Miqra according to the Masorah | CC-BY-SA | `0ed576fa8a922cf82f694dfe493862a5b020628a2b1cf1ac62523b3c4e114030` |
| 5 | תנ״ך / MAM | Genesis 1:3 | `tanakh-genesis-1-3-additional-20261224` | Miqra according to the Masorah | CC-BY-SA | `15da9f05ea03b1fbc8f4414eca91856d9951bd98efb5de14cc731fd2bab4a044` |
| 6 | בבלי / Wikisource Talmud Bavli | Bava Metzia 27a:1 | `gemara_bavli-86c745d083600e77c26b` | Wikisource Talmud Bavli | CC-BY-SA | `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766` |
| 7 | בבלי / Wikisource Talmud Bavli | Berakhot 36b:17 | `gemara_bavli-8c6b91ce92d51402d086` | Wikisource Talmud Bavli | CC-BY-SA | `7adfb43ef9cc1ca63f4b9447643a1fc76b04c26c6ce8b3179400a653da9ab9ba` |
| 8 | בבלי / Wikisource Talmud Bavli | Chullin 94a:7 | `gemara_bavli-c9ed9b3aae6acfa0a814` | Wikisource Talmud Bavli | CC-BY-SA | `0786b2ab8d808ab1a224a62f33921804d160a7814ab96aecc5d54d732353999f` |
| 9 | בבלי / Wikisource Talmud Bavli | Sanhedrin 7a:8 | `gemara_bavli-65c3bb2dddb2b69356ff` | Wikisource Talmud Bavli | CC-BY-SA | `175fed8cf05b0e8488008f930fb4f23bf27afe42301d1ef4c830ba7633c52cab` |
| 10 | בבלי / Wikisource Talmud Bavli | Yoma 38a:6 | `gemara_bavli-867f1ff2dafcfcdc9b58` | Wikisource Talmud Bavli | CC-BY-SA | `621118b6e7645447fd5288d86e276b45cad0dc4a99bb8bedd7909fc0622786f7` |
| 11 | ירושלמי / Guggenheimer | Jerusalem Talmud Bava Kamma 5:2:2 | `gemara_yerushalmi-0cea43ba30caedb73342` | The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015 | CC-BY | `990933a17740326f99c0681f022f70d12fa068da5264153a1577e25a0dbfd0ae` |
| 12 | ירושלמי / Guggenheimer | Jerusalem Talmud Pesachim 6:1:16 | `gemara_yerushalmi-96b8fa495c67294126ae` | The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015 | CC-BY | `220c1000e64eb8642365cd07cd3fc60d4b473a5c6f0a60f8ff2297130a90413f` |
| 13 | ירושלמי / Guggenheimer | Jerusalem Talmud Sukkah 2:7:1 | `gemara_yerushalmi-6999f28370d328260dc0` | The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015 | CC-BY | `2656a731302523c313a7c4c79f27fb990d10b6fd6f2c02954a0b85d3a23e0cb7` |
| 14 | ירושלמי / Guggenheimer | Jerusalem Talmud Terumot 11:4:3 | `gemara_yerushalmi-2722de7dd33de4e4859a` | The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015 | CC-BY | `98a9f5e65565272974af7c0e207229eb2d510550f96f5729df7816d9316b8dcc` |
| 15 | שולחן ערוך / Maginei Eretz | Shulchan Arukh, Orach Chayim 117:4 | `shulchan_aruch-8b59fda9120fb9e9f49d` | Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893 | Public Domain | `30cb1126119e55ace3d01988c91cff3efa55bfbef7e833c170273330639a2513` |

## ממצאי אימות לפי משפחת מקור

### 1. תנ״ך — 5 מקורות, „מקרא על פי המסורה” (MAM)

- דף המהדורה של MAM מתאר מהדורה דיגיטלית המבוססת על כתר ארם צובא וכתבי יד נוספים, ומצהיר על רישיון CC-BY-SA שחל גם על התיעוד ועל עיצוב הטקסט. Sefaria מציגה את MAM כמקור עברי שמקורו בוויקיטקסט וברישיון CC-BY-SA.
- **מה אומת ברמת המהדורה:** שם המהדורה, משפחת המקור, תיאור שיטת העריכה ותווית הרישיון המוצגת.
- **מה לא הוכח ברמת כל קטע:** מספר גרסת הרישיון החל על כל גרסת דף/תרומה, שרשרת התורמים והייחוס עבור כל חמשת מראי המקום, וכן התאמה חיצונית עצמאית של כל מחרוזת טקסט לייצוא המקורי שנשמר בעת יצירת הרשומה.
- **חסם אימון:** אין בהחלטות הזכויות אסמכתה חתומה/מאומתת לבעל הזכויות או למורשי המהדורה המאשרת את היקף SFT/LoRA ועדכון המשקולות; אין תכנית ShareAlike מאושרת ביחס להפצת מודל/משקולות ולשימוש מסחרי.
- **פעולה חסרה:** לקבל תשובה מהגורם המוסמך בפרויקט MAM לגבי הגרסה המדויקת, תרומות של צדדים נוספים, נוסח הייחוס והיקף ההרשאה לאימון משקולות.

### 2. תלמוד בבלי — 5 מקורות, „Wikisource Talmud Bavli”

- דפי Sefaria מציגים את גרסת Wikisource Talmud Bavli כמקור מוויקיטקסט וברישיון CC-BY-SA. בתיאור הגרסה מצוין שהטקסט מבוסס על ש״ס וילנא, אך החלוקה/הפיסוק נעשו לפי מהדורת הגמרא של קורן, באדיבות Koren Publishers.
- **מה אומת ברמת הגרסה:** זיהוי גרסת Wikisource והצגת CC-BY-SA; קיימת גם תשובת מתנדב בדואר לגבי ארבעת המקורות המקוריים, אך ההודעה עצמה מסייגת שאינה הצהרה רשמית של קרן ויקימדיה ואינה מכסה במפורש SFT/LoRA או עדכון משקולות.
- **מה לא הוכח ברמת כל קטע:** היסטוריית העריכות והתורמים של כל אחד מחמשת הקטעים, גרסת הרישיון המדויקת לכל תרומה, היקף הזכויות בשכבת החלוקה/הפיסוק של קורן, והאם התורמים/בעלי הזכויות אישרו את השימוש האימוני המבוקש. בבא מציעא כ״ז ע״א:א׳ נוסף רק כעת ליומן ההחלטות; הוא לא נכלל בפנייה הקודמת לארבעת קטעי הבבלי.
- **חסם אימון:** תשובת המתנדב אינה אישור רשמי או הרשאת אימון; אין מיפוי תורמים/ראיות לכל הגרסאות ואין החלטת זכויות עצמאית ל-5/5.
- **פעולה חסרה:** לשמר revision IDs ותורמים לכל דף, לבדוק אם זכויות Koren חלות על שכבת החלוקה/הפיסוק, ולבקש אישור מהגורם המוסמך או לתעד בסיס רישיון מלא ועמידה בתנאיו עבור היקף השימוש המדויק.

### 3. תלמוד ירושלמי — 4 מקורות, מהדורת Heinrich W. Guggenheimer / De Gruyter

- Sefaria מזהה את מהדורת גוגנהיימר כמקור NLI ומציגה CC-BY לגרסה העברית. בתכנית ההתקשרות במאגר נרשמו כרכי De Gruyter וה-DOI הרלוונטיים: Terumot/Ma'serot — `10.1515/9783110908466`; Sukkah — `10.1515/9783110357486`; Pesahim/Yoma — `10.1515/9783110315981`; Bava Qamma/Mesi'a/Batra — `10.1515/9783110217995`.
- בעמודי De Gruyter שנבדקו יש פרטי כרך/זכויות; בפרט, בעמודי הפתיחה של כרך Terumot/Ma'serot מצוין CC BY 4.0. עם זאת, אין להשליך אוטומטית מעמוד כרך אחד לכל ארבעת הכרכים בלי לשמר ראיה ישירה לכל כרך ולוודא שהטקסט העברי/ארמי בייצוא הוא אותה שכבה.
- **מה אומת ברמת המהדורה:** שם המהדורה, המו״ל, השנים 1999–2015 ותווית CC-BY ב-Sefaria; קיימים מראי DOI לכרכים בתכנית המקור.
- **מה לא הוכח:** תשובה מהותית של De Gruyter המאשרת את היקף אימון המשקולות, תנאי הפצה ושימוש מסחרי, נוסח ייחוס מלא לכל קטע, והצלבה פרטנית של כל קובץ יצוא/נוסח מול מהדורת הכרך. Sefaria השיבה תשובה כללית שלפיה יש לבדוק את הרישיון של כל גרסה ולפנות לבעל הזכויות; זו אינה הרשאה לאימון. De Gruyter שלח אישור קבלה/הודעה אוטומטית בלבד לפי רישום ההתכתבות האחרון.
- **חסם אימון:** אין תשובה מהותית של בעל הזכויות/גורם מוסמך לגבי SFT/LoRA ועדכון משקולות; אין חבילת ראיות פרטנית מלאה לארבעת הכרכים.
- **פעולה חסרה:** לקבל De Gruyter אישור כתוב או הפניה לבעל הזכויות, ולשמור לכל כרך את frontmatter/הצהרת CC BY 4.0, DOI, נוסח הייחוס והגיבוב של מקור הייצוא.

### 4. שולחן ערוך — מקור אחד, אורח חיים קי״ז:ד׳

- Sefaria מציגה את הגרסה `Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893`, מקור NLI, וברישיון Public Domain. רשומת NLI המדויקת `NNL_ALEPH990020840800205171` מציגה „נחלת הכלל – שימוש חופשי” ומציינת שימוש לכל מטרה, לרבות מסחרי.
- **מה אומת:** תווית הזכויות המדויקת של רשומת הקטלוג שנפתחה, כותר הפריט, העובדה שהרשומה מציינת 25 מפרשים, וזיהוי מהדורת Maginei Eretz 1893 ברשומת הגרסה של Sefaria.
- **מה לא הוכח:** הקישור החד-חד-ערכי בין אובייקט הסריקה של NLI `NNL_ALEPH001157672`, מזהה המקור בייצוא `NNL_ALEPH002084080` ורשומת הזכויות הקנונית `NNL_ALEPH990020840800205171`; הורדת PDF מלא; השוואת גוף העמודים לנוסח הדיגיטלי; והפרדת גוף השו״ע והגהות הרמ״א מ-25 שכבות המפרשים.
- **חסם אימון:** תווית PD לבדה לא מוכיחה שהטקסט הספציפי שנשמר הוא שכבת גוף המהדורה הנכונה. נדרשת התאמת סריקה/מהדורה/שכבות לפני שילוב. NLI עצמה מציינת שהיא אינה בעלת זכויות היוצרים בכל הפריטים ושיש לבדוק מגבלות נוספות או תנאי הפקדה.
- **פעולה חסרה:** לקבל או להפיק התאמת סריקה ישירה לרשומה המסוימת, לאמת את גוף הטקסט ולהפריד את המפרשים; לתעד את מסלול הייחוס ואת בסיס ה-PD של הפריט המדויק.

## בדיקת נוסח, גיבובים ומגבלותיה

ב-15 רשומות האישור מתקיימים תנאי המבנה הפנימיים: `source_text` זהה ל-`approved_text`, קיים SHA-256, ובדיקות המקור הרשומות מסומנות כ-`true`. בונה התור מחשב גיבוב מחדש לנוסח שמגיע מתור האישורים, וולידטור ההחלטות בודק התאמת גיבוב/מראה מקום/רישיון בין החלטת הזכויות לתור.

**הבחנה חשובה:** בדיקות אלה מוכיחות שלמות פנימית והיעדר שינוי לא מורשה בנוסח הרשום; הן אינן משוות בעצמן את כל 15 המחרוזות לעותק חי/סריקה של המהדורה. בבדיקה הנוכחית לא נשמרה מחדש אסמכתת מקור חיצונית וגיבוב של יצוא מקור עצמאי לכל אחד מ-15 הקטעים. לכן אין לדווח על 15/15 התאמות חיצוניות מלאות; זו נותרת דרישת השלמה נפרדת לפני אישור.

## מניעת כפילויות, החרגות ובידוד

- תור ההרשאות נבנה רק מהמקורות שאושרו לשימור מדויק, ובדיקת הבונה מוודאת שגיבוב הנוסח תואם להסכמה המקורית.
- שתי ההחרגות של המשתמש נשמרות מחוץ לתור SFT: בראשית א׳:א׳ וחושן משפט שפ״ח:ג׳. הן אינן מוחזרות לתור הפעיל.
- רשומת ברכות ב׳ ע״א (משנה) נשארת מחוץ לתור: חסרים בה היקף הסכמה מלא, גיבוב, URL מקור/ייחוס ובדיקות מקור.
- בדיקת CI בענף זה בוחנת התאמה חד-חד-ערכית בין 15 המקורות ל-15 החלטות, מונעת מזהים כפולים, ומוודאת שכל ההחלטות נשארות `pending`.
- workflow החדש אינו מוריד קורפוס, אינו קורא למחיצת המבחן העיוור או למפתח התשובות, אינו מכין dataset ואינו מפעיל אימון או שינוי משקולות.
- הקבצים `main` וסביבת הייצור לא שונו; כל השינויים מוגבלים לענף `torah-training-rights`.

## מה חוסם את תחילת האימון

1. **הרשאת שימוש נפרדת:** אין 15/15 החלטות זכויות המאשרות במפורש שימוש במקורות לצורכי SFT/LoRA ועדכון משקולות.
2. **גרסאות ושרשרת זכויות:** חסרים פרטי גרסת רישיון/תורמים/ייחוס לכל תרומה, או ראיות בעל זכויות מוסמך; בבבלי קיימת גם שכבת חלוקה/פיסוק הקשורה לקורן.
3. **התאמת מקור חיצונית:** נדרשת השוואת טקסט לכל קטע מול יצוא/סריקה של המהדורה המדויקת ושמירת גיבוב מקור חיצוני.
4. **שולחן ערוך:** נדרשת התאמת סריקה, הפרדת שכבות וראיית מהדורה מדויקת.
5. **שער איכות נפרד:** גם לאחר סגירת זכויות, שער האיכות עדיין דורש את התנאים הקיימים בפרויקט — לפחות 20 מקורות מזווגים, בדיקה עיוורת נפרדת ושיפור מדיד עם גבול תחתון חיובי ברווח סמך 95%. דוח זה אינו פותח שער איכות זה.

## קישורי ראיות מרכזיים

- [Miqra according to the Masorah — תיאור המהדורה והרישיון](https://en.wikisource.org/wiki/User:Dovi/Miqra_according_to_the_Masorah)
- [מדיניות זכויות יוצרים של Wikisource](https://en.wikisource.org/wiki/Wikisource:Copyright_policy)
- [שימוש חוזר בתוכן Wikisource והסתייגות לגבי דיוק תוויות/תחומי שיפוט](https://en.wikisource.org/wiki/Wikisource:Reusing_Wikisource_content)
- [דוגמת Sefaria לגרסת Wikisource Talmud Bavli, כולל ציון Koren segmentation ו-CC-BY-SA](https://www.sefaria.org/Chullin.94a.5/?lang=he&with=About)
- [Sefaria — גרסת Guggenheimer בירושלמי סוכה, מקור NLI ורישיון CC-BY](https://www.sefaria.org/Jerusalem_Talmud_Sukkah?tab=versions)
- [De Gruyter — כרך Terumot/Ma'serot, DOI 10.1515/9783110908466](https://www.degruyterbrill.com/document/doi/10.1515/9783110908466.fm/html)
- [NLI — רשומת Maginei Eretz Orach Chaim, תנאי שימוש Public Domain](https://www.nli.org.il/he/books/NNL_ALEPH990020840800205171/NLI)
- [Sefaria — גרסת Maginei Eretz Orach Chaim 1893, מקור NLI ו-Public Domain](https://www.sefaria.org/Shulchan_Arukh%2C_Orach_Chayim.8.6?lang=bi&with=About)
- [NLI — שירות בירור זכויות והבהרת תפקיד הספרייה מול בעלי הזכויות](https://www.nli.org.il/en/at-your-service/copyright-service)
- [Creative Commons — CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [Creative Commons — CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)

## קובצי מימוש ובדיקה

- `lab/training_data/training_rights_decisions.jsonl` — עודכן ל-15 החלטות, כולן pending.
- `lab/training_data/TRAINING_RIGHTS_REVIEW_2026-12-29.md` — דוח ביקורת זה.
- `.github/workflows/torah-training-rights-branch-ci.yml` — בדיקות CI עצמאיות לענף זה, ללא אימון וללא גישה למחיצת המבחן.
- `lab/training_data/TRAINING_RIGHTS_PER_SOURCE_STATUS_2026-12-29.md` — מסמך snapshot קודם של 14 רשומות; סומן כמסמך היסטורי שהוחלף בדוח זה.

**סטטוס סופי בסיום הביקורת:** `active_sources=15`, `training_authorized=0`, `pending=15`, `training_started=false`, `model_weights_changed=false`.
