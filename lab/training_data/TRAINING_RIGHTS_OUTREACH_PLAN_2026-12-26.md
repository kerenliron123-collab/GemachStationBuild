# תכנית ממוקדת לקבלת הרשאות אימון — 26.12.2026

## מטרה ומצב

היעד הוא להשיג הרשאות מתועדות לשימוש ב-14 המקורות הפעילים לצורך אימון מודל, ובפרט supervised fine-tuning / LoRA ועדכון משקולות. אין להסתפק באישור לשמירת נוסח מדויק, להצגת טקסט או לשימוש בזיכרון חיצוני.

מצב מאומת בעת כתיבת המסמך:
- 14 מקורות פעילים, כולם בהתאמה מדויקת לקורפוס.
- 0 מתוך 14 בעלי הרשאת אימון נפרדת שנרשמה במערכת.
- הרשומות הקודמות הן `exact_source_preservation_only`, ואינן הרשאת אימון.
- לא נוצר dataset לאימון, לא התחיל fine-tuning ולא השתנו משקולות.
- שתי ההחרגות שהמשתמש ביקש — בראשית א׳:א׳ וחושן משפט 388:3 — נשארות מחוץ למחזור הנוכחי ואינן כלולות במסמך זה.

המסמך מרכז את מסלולי ההתקשרות, פרטי המקורות ונוסחי הבקשות. עצם קיומו אינו מהווה פנייה שנשלחה או אישור שהתקבל.

## הגדרת השימוש המבוקש בבקשות

יש לתאר לבעלי הזכויות במפורש:
1. קליטת קטעי המקור המדויקים למאגר נתונים ייעודי, לרבות יצירת עותקי עבודה הנדרשים לניקוי, חלוקה ואימון.
2. שימוש בקטעים כדוגמאות אימון בפיקוח (SFT), לרבות fine-tuning / LoRA ועדכון משקולות המודל.
3. בדיקות לאחר האימון של שליפה, נאמנות למקור ושחזור מילולי של הקטעים.
4. אין להציג את ההרשאה לשמירת נוסח או ל-RAG כהרשאה לאימון משקולות.
5. יש לבקש מבעל הזכויות לציין במפורש האם ההרשאה חלה על שימוש מחקרי פנימי בלבד, שימוש פנימי במסגרת מוצר, הפצה ציבורית של המודל/המשקולות, ושימוש מסחרי. היקף ההפצה והמסחור העתידי של המוצר טרם הוגדר כאן, ולכן אין להתחייב בשמו של המשתמש לאחד מהם.
6. יש לבקש פירוט תנאי ייחוס, הודעות רישיון, שיתוף-זהה (אם חל), מגבלות על שינון/הפקה חוזרת של הטקסט, ושמירת עותקי האימון.

## חלוקת 14 המקורות ונתוני זיהוי

### א. תנ״ך — 5 מקורות, מהדורת „מקרא על פי המסורה”

המהדורה מצהירה על רישיון CC BY-SA 4.0. דף המהדורה מציין ש-Dovi ייסד את הפרויקט וערך את נוסח התנ״ך; הוא מציין גם ייעוץ/הגהה מקצועיים של Nahum. יש לפנות תחילה ל-Dovi, ולבקש ממנו לאשר מי בעלי הזכויות הרלוונטיים לקטעים והאם הרישיון/הסכמה מכסים אימון משקולות במפורש.

| מראה מקום | מזהה רשומה | SHA-256 |
|---|---|---|
| בראשית ל״א:ל״ט | `human-source-preservation-source-preservation-tanakh-d898ea63697883bb` | `158c63c167d742e8d63b2cc7b94439c8e9c3a49e3d83e8853d7cbbc5eba5ec13` |
| יחזקאל כ״ז:י״א | `human-source-preservation-source-preservation-tanakh-75c8b23f534463c7` | `f4aef05aa831b516e1a651b4b26d05e32fec9dd881435fd0545167ee456d3dc7` |
| ישעיהו י״א:י״ד | `human-source-preservation-source-preservation-tanakh-f0dc58c811cecc5b` | `b45519fee705f43140925df329a145a33180332a8090991f124c8fb2c7d7ca5c` |
| ירמיהו ל״ח:י׳ | `human-source-preservation-source-preservation-tanakh-93f55d26fbecc1ba` | `0ed576fa8a922cf82f694dfe493862a5b020628a2b1cf1ac62523b3c4e114030` |
| בראשית א׳:ג׳ | `human-source-preservation-source-preservation-additional-tanakh-genesis-1-3-20261224` | `15da9f05ea03b1fbc8f4414eca91856d9951bd98efb5de14cc731fd2bab4a044` |

קישורים:
- [עמוד המהדורה והצהרת CC BY-SA](https://en.wikisource.org/wiki/User:Dovi/Miqra_according_to_the_Masorah)
- [עמוד המשתמש Dovi; ניתן לפתוח את לשונית „שיחה”](https://he.wikisource.org/wiki/משתמש:Dovi)
- [עמוד ההקדמה העברי לרישיון המהדורה](https://he.wikisource.org/wiki/ויקיטקסט:מבוא_למקרא_על_פי_המסורה/פרק_א)

**בקשה נדרשת:** אישור כתוב לשימוש בחמשת המראי-מקומות המדויקים באימון SFT/LoRA ועדכון משקולות; אישור מי מוסמך לתת אותו; והבהרה אם תנאי ShareAlike חלים לדעת בעלי הזכויות על מודל/משקולות או על פלטים במקרה של הפצה ציבורית. אין להניח שהסכמה של משתמש אחד מכסה תרומות של אחרים בלי אישור לכך.

### ב. תלמוד בבלי — 4 מקורות, מהדורת Wikisource Talmud Bavli

המקורות מסומנים ברישומי Sefaria כרישיון CC BY-SA, ומקורם בטקסט קהילתי של ויקיטקסט. ויקיטקסט מציין שהטקסטים נכתבים ונערכים בידי קוראיהם ושזכויות היוצרים נשארות של יוצרי הטקסט. לכן אין להציג את Wikimedia Foundation כבעלת זכויות הטקסט, ואין להניח שמנהל יחיד יכול לתת הרשאה בשם כל התורמים.

| מראה מקום | מזהה רשומה | SHA-256 |
|---|---|---|
| יומא ל״ח ע״א:ו׳ | `human-source-preservation-source-preservation-gemara_bavli-867f1ff2dafcfcdc` | `621118b6e7645447fd5288d86e276b45cad0dc4a99bb8bedd7909fc0622786f7` |
| ברכות ל״ו ע״ב:י״ז | `human-source-preservation-source-preservation-gemara_bavli-8c6b91ce92d51402` | `7adfb43ef9cc1ca63f4b9447643a1fc76b04c26c6ce8b3179400a653da9ab9ba` |
| סנהדרין ז׳ ע״א:ח׳ | `human-source-preservation-source-preservation-gemara_bavli-65c3bb2dddb2b693` | `175fed8cf05b0e8488008f930fb4f23bf27afe42301d1ef4c830ba7633c52cab` |
| חולין צ״ד ע״א:ז׳ | `human-source-preservation-source-preservation-gemara_bavli-c9ed9b3aae6acfa0` | `0786b2ab8d808ab1a224a62f33921804d160a7814ab96aecc5d54d732353999f` |

קישורים:
- [דף קבלת הפנים של ויקיטקסט והסבר זכויות היוצרים](https://he.wikisource.org/wiki/ויקיטקסט:ברוכים_הבאים)
- [דף קהילת ויקיטקסט](https://he.wikisource.org/wiki/ויקיטקסט:מזנון)
- [דוגמה לדף מסכת יומא וללשונית הגרסאות הקודמות](https://he.wikisource.org/wiki/בבלי_יומא)

**בקשה נדרשת:** לבקש בקהילה למפות את התורמים/העורכים של ארבעת הקטעים לפי היסטוריית הגרסאות, לקבל הבהרה אם רישיון CC BY-SA שהוצג לכל תוכן האתר חל על גרסאות הקטעים הללו במלואן, ולברר אם התורמים מוכנים לתת אישור מפורש נוסף לאימון SFT/LoRA. אם לא ניתן לאתר את בעלי התרומות או לקבל מהם אישור, אין לסמן הרשאה פרטנית נוספת כאילו התקבלה; יש להפריד בין שימוש מכוח הרישיון הציבורי לבין אישור מפורש נוסף.

### ג. תלמוד ירושלמי — 4 מקורות, מהדורת Heinrich W. Guggenheimer / De Gruyter

רישומי Sefaria מציגים את המהדורה כרישיון CC BY. באתר De Gruyter זוהו ארבעת הכרכים הרלוונטיים; שלושת הכרכים שלהלן מופיעים עם Open Access ו-Creative Commons BY 4.0, ובכרך תרומות ומעשרות הצהרת CC BY 4.0 נמצאה גם בעמודי הפתיחה של קובץ הספר.

| מראה מקום | כרך De Gruyter | DOI / ISBN אלקטרוני | SHA-256 |
|---|---|---|---|
| ירושלמי תרומות י״א:ד׳:ג׳ | *Tractates Terumot and Ma'serot* (2002) | [10.1515/9783110908466](https://doi.org/10.1515/9783110908466) / 9783110908466 | `98a9f5e65565272974af7c0e207229eb2d510550f96f5729df7816d9316b8dcc` |
| ירושלמי סוכה ב׳:ז׳:א׳ | *Tractates Šeqalim, Sukkah, Roš Haššanah, and Yom Tov* | [10.1515/9783110357486](https://doi.org/10.1515/9783110357486) / 9783110357486 | `2656a731302523c313a7c4c79f27fb990d10b6fd6f2c02954a0b85d3a23e0cb7` |
| ירושלמי פסחים ו׳:א׳:ט״ז | *Tractates Pesahim and Yoma* | [10.1515/9783110315981](https://doi.org/10.1515/9783110315981) / 9783110315981 | `220c1000e64eb8642365cd07cd3fc60d4b473a5c6f0a60f8ff2297130a90413f` |
| ירושלמי בבא קמא ה׳:ב׳:ב׳ | *Tractates Bava Qamma, Bava Mesi'a, and Bava Batra* | [10.1515/9783110217995](https://doi.org/10.1515/9783110217995) / 9783110217995 | `990933a17740326f99c0681f022f70d12fa068da5264153a1577e25a0dbfd0ae` |

קישורים:
- [רשימת כרכי הירושלמי של De Gruyter](https://cloud.newsletter.degruyter.com/jerusalemtalmud)
- [כרך תרומות ומעשרות — עמודי פתיחה, הצהרת CC BY 4.0](https://www.degruyterbrill.com/document/doi/10.1515/9783110908466.fm/pdf?licenseType=open-access#page=3)
- [עמוד זכויות והרשאות של De Gruyter](https://www.degruyterbrill.com/publishing/services/other-services/rights-and-permissions)
- איש קשר רשמי: **rights@degruyter.com**.

**בקשה נדרשת:** לפנות ל-De Gruyter בפנייה אחת עבור ארבעת הכרכים ולבקש אישור כתוב מפורש שרישיון CC BY 4.0 של מהדורת גוגנהיימר מכסה גם העתקה למאגר אימון, אימון SFT/LoRA ועדכון משקולות על בסיס הקטעים העבריים/ארמיים המדויקים. לבקש גם תנאי ייחוס, והבהרה לגבי הפצת מודל/משקולות ושימוש מסחרי. אם De Gruyter אינו בעל הזכויות המוסמך להיקף המבוקש, יש לבקש הפניה לבעל הזכויות הנכון.

**פניית אימות משלימה ל-Sefaria:** Sefaria מציינת את De Gruyter כמקור, את Sefaria כמבצעת הדיגיטציה ואת CC BY כרישיון של גרסת גוגנהיימר. יש לבקש מ-Sefaria לאשר שהרישום חל על הטקסט העברי/ארמי המדויק, כולל הניקוד והעריכה הדיגיטלית שבקובץ הייצוא, ולספק אסמכתה לרישיון או להפנות לגורם המוסמך. כתובת פנייה כללית שאומתה באתר Sefaria: **hello@sefaria.org**. Sefaria היא ערוץ לאימות מקור והרישיון המוצג, ולא מניחים שהיא בעלת זכויות היוצרים המקוריות.

### ד. שולחן ערוך — מקור פעיל אחד

| מראה מקום | מהדורה | מזהה רשומה | SHA-256 |
|---|---|---|---|
| שולחן ערוך, אורח חיים קי״ז:ד׳ | *Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893* | `human-source-preservation-source-preservation-shulchan_aruch-8b59fda9120fb9e9` | `30cb1126119e55ace3d01988c91cff3efa55bfbef7e833c170273330639a2513` |

מקור הייחוס: [רשומת הספרייה הלאומית NNL_ALEPH002084080](https://www.nli.org.il/he/books/NNL_ALEPH002084080/NLI).

רישום המקור בקורפוס מסומן Public Domain. עם זאת, יש להשלים בדיקה של סעיף „אפשרויות שימוש” ברשומה המסוימת ושל כל תנאי מפקיד/בעל אוסף. הספרייה הלאומית מצהירה שאינה בעלת זכויות היוצרים ביצירות שבאוספיה; אם הפריט מוגן, יש לפנות לבעל הזכויות או לבעל הפריט, ולא לבקש מהספרייה רישיון שאינה מוסמכת לתת.

**בקשה נדרשת:** להגיש לספרייה הלאומית טופס בירור זכויות עבור הרשומה המדויקת, ולבקש אישור בכתב שהפריט מסווג כנחלת הכלל בישראל, שאין מגבלת הסכם/מפקיד המונעת העתקה ואימון, ושאין צורך בפנייה לבעלים חיצוני. אם יש מגבלה, לבקש את פרטי בעל הזכויות/המפקיד ואת דרך הפנייה אליו.

קישורים:
- [שירות בירור זכויות יוצרים והרשאות של הספרייה הלאומית](https://www.nli.org.il/he/at-your-service/copyright-service)
- [הסבר הספרייה על אפשרויות שימוש בפריטים](https://www.nli.org.il/he/at-your-service/reference/online-access)
- [יצירת קשר עם הספרייה הלאומית](https://www.nli.org.il/he/at-your-service/reference/contact-us)

## נוסח פנייה ל-De Gruyter

**To:** rights@degruyter.com  
**Subject:** Written confirmation of CC BY 4.0 coverage for AI model training — Guggenheimer Jerusalem Talmud

Dear Rights & Licensing Team,

We are preparing a Hebrew/Aramaic Torah-text model and are reviewing the rights for four exact source passages from Heinrich W. Guggenheimer's *The Jerusalem Talmud* edition. Sefaria identifies the relevant source version as the De Gruyter/Guggenheimer edition under CC BY; the corresponding De Gruyter book pages also identify the volumes as open access / Creative Commons BY 4.0.

The four passages are:
- Jerusalem Talmud, Terumot 11:4:3 — DOI 10.1515/9783110908466, eISBN 9783110908466.
- Jerusalem Talmud, Sukkah 2:7:1 — DOI 10.1515/9783110357486, eISBN 9783110357486.
- Jerusalem Talmud, Pesachim 6:1:16 — DOI 10.1515/9783110315981, eISBN 9783110315981.
- Jerusalem Talmud, Bava Kamma 5:2:2 — DOI 10.1515/9783110217995, eISBN 9783110217995.

The intended technical use is to reproduce these exact Hebrew/Aramaic passages in a controlled training dataset and use them as supervised fine-tuning / LoRA examples that update model weights, followed by exact-source retrieval and fidelity evaluation. We are not requesting permission to use the English translation or commentary in this training set.

Could you please confirm in writing:
1. Whether the displayed CC BY 4.0 license for each of these four volumes covers the copying and processing required for AI training and supervised fine-tuning/LoRA, including model-weight updates.
2. Whether De Gruyter or the author/estate is the party authorized to confirm this scope.
3. The exact attribution and license-notice wording required for the training corpus and any associated software.
4. Whether any conditions apply to private/internal use, public release of model weights, or commercial deployment. Please specify separately where the answer differs.
5. Whether any additional restrictions apply to memorization or verbatim reproduction of the source passages by the model.

If any part of this use is not covered by the displayed license, please let us know whether an additional written permission can be granted and what information you need to process it.

Thank you.

## נוסח פנייה ל-Sefaria

**To:** hello@sefaria.org  
**Subject:** Verification of source-license scope — Guggenheimer Jerusalem Talmud data export

שלום,

במאגר Sefaria מופיעה המהדורה „The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999–2015” כמקור De Gruyter שעבר דיגיטציה ב-Sefaria וברישיון CC BY.

אנו בודקים שימוש בארבעה קטעים מדויקים: תרומות י״א:ד׳:ג׳, סוכה ב׳:ז׳:א׳, פסחים ו׳:א׳:ט״ז ובבא קמא ה׳:ב׳:ב׳. נבקש לאשר:
- האם רישיון CC BY שמוצג לגרסה חל על הטקסט העברי/ארמי המדויק בקובצי הייצוא, לרבות ניקוד/עריכה דיגיטלית ככל שהם חלק מהגרסה.
- מהו נוסח הייחוס הנדרש לכל קטע.
- האם ידוע ל-Sefaria אם ההרשאה שניתנה לגרסה מכסה גם העתקה לצורכי אימון SFT/LoRA ועדכון משקולות מודל, או שיש לקבל אישור נפרד מ-De Gruyter/בעל זכויות אחר.
- אם יש גורם מוסמך יותר בעניין, נשמח להפניה אליו או לקבלת אסמכתה לרישיון.

אין בפנייה זו הנחה ש-Sefaria היא בעלת זכויות היוצרים המקוריות; מטרתה לאמת את מקור הרישיון ואת היקפו.

תודה.

## נוסח פנייה ל-Dovi / מהדורת „מקרא על פי המסורה”

שלום,

אנו בוחנים שימוש בחמישה קטעים מדויקים מתוך מהדורת „מקרא על פי המסורה” במסגרת אימון מודל לשפה תורנית. בדף המהדורה מצוין שהמהדורה מופצת ברישיון CC BY-SA 4.0, ובדף הפרויקט מצוין שאתה ייסדת את המיזם וערכת את נוסח התנ״ך.

הקטעים המבוקשים: בראשית ל״א:ל״ט; בראשית א׳:ג׳; ישעיהו י״א:י״ד; ירמיהו ל״ח:י׳; יחזקאל כ״ז:י״א.

השימוש המבוקש אינו מסתכם בשמירת נוסח: אנו מבקשים לכלול את הקטעים בדוגמאות SFT/LoRA, לבצע fine-tuning ולעדכן את משקולות המודל, ולאחר מכן לבדוק נאמנות ושחזור מילולי של המקור.

נבקש אישור כתוב:
1. שהרישיון CC BY-SA 4.0 של המהדורה חל על חמשת הקטעים המדויקים ועל העתקתם/עיבודם לצורכי אימון מודל.
2. האם נדרש אישור נוסף מעבר לרישיון הציבורי לצורך אימון משקולות.
3. מהו נוסח הייחוס המדויק שיש לשמור במאגר האימון ובתיעוד התוכנה.
4. האם לדעתך תנאי ShareAlike עשויים לחול על המודל/המשקולות או על פלטים במקרה של פרסום או הפצה, ומה נדרש לצורך עמידה בתנאים.
5. האם יש צורך לקבל אישור נוסף ממי שהשתתף בייעוץ/הגהה של המהדורה או מבעל תרומה טקסטואלית אחרת.

אם אינך מוסמך לתת אישור לכל ההיבטים, נשמח לדעת מי בעל הזכויות או מי צריך להצטרף לאישור.

תודה רבה.

## נוסח פנייה לקהילת ויקיטקסט — ארבעת קטעי הבבלי

שלום לקהילת ויקיטקסט,

אנו מבקשים לברר את היקף הרישיון ואת מיפוי התורמים של ארבעה קטעים מתוך „Wikisource Talmud Bavli”: יומא ל״ח ע״א:ו׳, ברכות ל״ו ע״ב:י״ז, סנהדרין ז׳ ע״א:ח׳ וחולין צ״ד ע״א:ז׳.

המקורות מופיעים ב-Sefaria ברישיון CC BY-SA ומקורם בוויקיטקסט. השימוש המתוכנן הוא לכלול את הקטעים המדויקים בדוגמאות אימון SFT/LoRA ולעדכן משקולות של מודל שפה תורני.

נשמח לעזרה ב:
1. מיפוי התורמים הרלוונטיים של הגרסאות המדויקות באמצעות היסטוריית הגרסאות.
2. אישור שהרישיון CC BY-SA המופיע באתר חל על הקטעים והגרסאות המסוימות.
3. הבהרה אם התורמים מוכנים לתת אישור מפורש נוסף לאימון מודל, ומהם תנאי הייחוס/ShareAlike הנדרשים.
4. הפניה לתורמים או לבעלי זכויות נוספים, ככל שיש כאלה.

איננו מניחים שלקרן ויקימדיה יש זכויות יוצרים בטקסטים שנכתבו בידי תורמי האתר, ולכן פנייתנו היא לקהילה ולבעלי התרומות עצמם.

תודה.

## נוסח בירור לספרייה הלאומית — אורח חיים קי״ז:ד׳

שלום,

אבקש לברר את תנאי הזכויות של הפריט הקטלוגי NNL_ALEPH002084080, המהדורה *Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893*, שממנה נלקח הקטע אורח חיים קי״ז:ד׳.

במאגר המקור הקטע מסומן Public Domain. נבקש לאמת ביחס לרשומה המסוימת:
1. האם הפריט מסווג כנחלת הכלל בישראל.
2. האם חל עליו הסכם הפקדה, תנאי מפקיד או מגבלת שימוש נוספת.
3. האם מותר להעתיק את הקטע המדויק למאגר אימון ולבצע בו אימון SFT/LoRA ועדכון משקולות, לרבות שימוש מסחרי אם יהיה רלוונטי.
4. אם הפריט אינו חופשי לשימוש זה, מי בעל הזכויות/המפקיד שאליו יש לפנות לקבלת רשות.

ידוע לנו שהספרייה אינה בהכרח בעלת זכויות היוצרים, ולכן מטרת הפנייה היא לברר את המצב הקטלוגי ואת זהות הגורם המוסמך בלבד.

תודה.

## טבלת מעקב להמשך

| קבוצה | מספר מקורות | רישיון/מצב נוכחי | גורם לפנייה | סטטוס |
|---|---:|---|---|---|
| תנ״ך — מקרא על פי המסורה | 5 | CC BY-SA 4.0 | Dovi; בירור משתתפי המהדורה | ממתין לאישור מפורש/הבהרה |
| בבלי — ויקיטקסט | 4 | CC BY-SA | קהילת ויקיטקסט ותורמי הגרסאות | ממתין למיפוי תורמים ולהבהרה |
| ירושלמי — גוגנהיימר | 4 | CC BY 4.0 | De Gruyter; אימות משלים מול Sefaria | רישיון פתוח מאומת; ממתין לאישור כתוב מפורש לגבי אימון |
| שולחן ערוך — אורח חיים | 1 | Public Domain לפי רישום המקור; אימות פריט פרטני דרוש | שירות בירור זכויות של NLI / המפקיד אם יידרש | ממתין לאימות פריט |

## שער קליטה לאחר קבלת תשובה

אין לעדכן מקור ל-`training_authorized=true` על סמך תשובת שירות כללית, תיאור רישיון לא מדויק או אישור שימור נוסח. עבור כל מקור יש לשמור:
- את נוסח האישור המקורי, תאריך, זהות המאשר ותפקידו.
- הוכחה שהוא בעל הזכויות או מורשה לתת את האישור.
- זיהוי חד-משמעי של המהדורה, המראה-מקום וה-hash המאושר.
- היקף שימוש מפורש: העתקה למאגר אימון, SFT/LoRA, עדכון משקולות, שימוש פנימי/ציבורי/מסחרי, הפצת משקולות אם רלוונטי.
- תנאי ייחוס, ShareAlike, מגבלות פלט/שינון ותקופת ההרשאה.
- החלטה נפרדת שעברה את מאמת ההרשאות הקיים.

תשובה חלקית או עמומה נשארת `pending`. רק לאחר בדיקת האישור והטמעת התנאים ניתן לשנות סטטוס. אין לפתוח אימון עד שמאמת הזכויות מאשר את הרשומה והדוגמאות.

## מקורות רשמיים שנבדקו

- [Creative Commons — CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [Creative Commons — שימוש ביצירות CC לצורכי אימון AI](https://creativecommons.org/wp-content/uploads/2025/05/Using-CC-licensed-Works-for-AI-Training.pdf)
- [Creative Commons — סקירת רישיונות CC](https://creativecommons.org/cc-licenses/)
- [De Gruyter — Rights & Permissions](https://www.degruyterbrill.com/publishing/services/other-services/rights-and-permissions)
- [Sefaria — מידע על רישיונות ומידע על זכויות](https://help.sefaria.org/hc/en-us/articles/18490043237148-How-to-Find-and-Understand-Licensing-or-Copyright-Information)
- [ויקיטקסט — ברוכים הבאים, זכויות היוצרים של התורמים](https://he.wikisource.org/wiki/ויקיטקסט:ברוכים_הבאים)
- [מהדורת מקרא על פי המסורה — הצהרת הרישיון ורשימת המשתתפים](https://en.wikisource.org/wiki/User:Dovi/Miqra_according_to_the_Masorah)
- [הספרייה הלאומית — בירור זכויות יוצרים והרשאות](https://www.nli.org.il/he/at-your-service/copyright-service)

הערת זהירות: מסמך זה הוא תכנית עבודה ותיעוד מקורות, לא חוות דעת משפטית. Creative Commons עצמה מציינת שהחלת דיני זכויות יוצרים ורישיונות CC על אימון מודלים תלויה בנסיבות ובתחום השיפוט; לכן נדרש אישור כתוב מפורש היכן שניתן, ותיעוד נפרד של תנאי הרישיון גם כשהמקור פתוח.


## עדכון ביצוע פניות — 27 בדצמבר 2026

### פניות שנשלחו

1. **De Gruyter** — נשלחה פנייה אל `rights@degruyter.com` בבקשה לאישור כתוב שהרישיון החל על ארבעת כרכי גוגנהיימר מכסה העתקה למאגר אימון, SFT/LoRA ועדכון משקולות. הבקשה כוללת בירור נפרד לגבי ייחוס, הפצת משקולות ושימוש מסחרי. מועד שליחה: 2026-12-27 07:41:39 UTC. נכון לבדיקה זו טרם התקבלה תשובה.
2. **Sefaria** — נשלחה פנייה אל `hello@sefaria.org` לאימות היקף CC BY של הטקסט העברי/ארמי המדויק, תנאי הייחוס והצורך באישור נוסף. מועד שליחה: 2026-12-27 07:41:41 UTC. בשעה 07:41:44 UTC התקבל אישור קבלה אוטומטי בלבד; Sefaria כתבה שתשובה צפויה בתוך 1–2 ימי עסקים. אין לראות בכך תשובת זכויות.

### ערוצי קשר שאומתו והמצב שלהם

- **ויקיטקסט / ארבעת קטעי הבבלי:** דף `ויקיטקסט:OTRS` מציג את `info-he@wikimedia.org` לערוצים כלליים ו-`permissions-he@wikimedia.org` לפניות זכויות. אותו דף מדגיש שמענה המתנדבים אינו הצהרה רשמית של קרן ויקימדיה. נשמרה טיוטה אל `info-he@wikimedia.org` לבקשת הכוונה למיפוי התורמים והגרסאות; הטיוטה לא נשלחה ואינה בקשת רישיון בשם התורמים.
- **תנ״ך / Dovi:** דף המשתמש מציג דף שיחה בוויקיטקסט כערוץ קשר, אך זהו ערוץ ציבורי. לא פורסמה פנייה. יש לקבל אישור לפני פרסום הודעה ציבורית.
- **שולחן ערוך / NLI:** שירות בירור הזכויות הרשמי מחייב טופס נפרד לכל פריט. לא הוגש טופס עבור הרשומה `NNL_ALEPH002084080`. יש להשלים את בירור סעיף “Possible uses” ולהגיש פנייה לגבי הפריט המדויק. הספרייה מציינת שאינה בעלת זכויות היוצרים ביצירות שבאוספיה; היא מספקת מידע על הסטטוס ותנאי השימוש, ולא רישיון במקום בעל הזכויות.
- **חבילת בדיקת הזכויות:** GitHub Actions artifact `torah-training-rights-review-package` (ID `17937672116`) הורד ונבדק ב-27.12.2026; בדיקת תקינות ZIP עברה וכל 8 הקבצים בארכיון תקינים.

### מצב הרשאות

לא התקבל אישור אימון מאף גורם נכון לעדכון זה. כל 14 המקורות ממשיכים להיות `pending` לעניין אימון משקולות; לא נוצר SFT dataset, לא הופעל SFT/LoRA ולא שונו משקולות. אישורי שימור נוסח מדויק נשארים בעלי היקף מצומצם בלבד.
