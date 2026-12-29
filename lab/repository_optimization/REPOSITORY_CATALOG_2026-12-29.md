# קטלוג מאגרים תורניים ועבריים — 2026-12-29

**מאגר הפרויקט:** kerenliron123-collab/GemachStationBuild  
**ענף:** torah-lab-repo-optimization  
**תיקייה:** lab/repository_optimization/  
**תאריך בדיקה:** 29 בדצמבר 2026  
**מצב:** מחקר metadata, כרטיסי מאגר, מבנה נתונים ורישיונות. לא הורדו קורפוסים מלאים, לא בוצע אימון, לא שונו משקולות, splits או workflows.

## תקציר מנהלים

נבדקו מאגרי טקסט, OCR/HTR, אודיו ויישור תנ״ך. הממצאים החשובים ביותר:

1. **HeOCR/htext-cc0** הוא מאגר טקסט עצום של 72.16 מיליון שורות עברית ומעט ארמית, המיועד במפורש להכנת דפי OCR סינתטיים. הוא אינו תחליף לקורפוס הטקסט הקנוני של העורך.
2. **HeOCR/hebrew-line-pairs-cc0** הוא מועמד מעשי לניסוי OCR קטן: תמונות שורה מול תמלול, metadata של מקור/מהדורה וראיות זכויות; קיימת תת־קבוצה של 2,214 שורות מתצלומי תנ״ך מנוקד.
3. **HeOCR/hebrew-print-line-pairs** כולל מאות אלפי שורות דפוס היסטורי, וילנא ורש״י, אך CC BY-SA 4.0 מחייב החלטת רישוי מפורשת בפרויקט.
4. **bcv-commons/tanakh-hebrew-clauses** ו־**NuBerea/macula-hebrew** עשויים לשפר בדיקת יישור בין פסוק, מילה, מקטע וניתוח תחבירי. הם שכבות עזר המבוססות על WLC/MACULA, לא מהדורות עצמאיות.
5. נמצאו כלים מקומיים ל־OCR/HTR: Tesseract, Kraken, eScriptorium, וכן מודלי ONNX עבריים של HeOCR. אפשר לבדוק אותם בהסקה בלבד, בלי אימון משקולות.
6. מאגר Portal לקריאת גמרא קיים עם CC BY 4.0, אך הוא gated וממילא יש בפרויקט workflows קיימים לבדיקת Portal. קודם יש לאתר חפיפה מול הנתונים שכבר נבדקו.
7. נמצאו הזדמנויות ייעול מדודות: manifest מקור נעול עם SHA, cache לפי hash, שאילתות Parquet ממוקדות, דה־דופליקציה בשתי שכבות, ותיקון provenance של source run ב־workflow.

**המלצה מעשית:** להתחיל בבדיקת יישור של 200 מקטעי תנ״ך מול bcv-commons, ובניסוי OCR הסקתי של 50 שורות מול Tesseract ו־HeOCR. להשאיר מקורות חדשים מחוץ לקורפוס ולאשר כל שימוש באימון בנפרד.

## שיטת הדירוג

הדירוג מתחשב בהתאמה לפרויקט, איכות metadata, נגישות, היקף, רישוי, סיכון חפיפה ועלות ניסוי. נתוני גודל, מספר שורות וגרסאות הם כפי שנצפו ב־Hugging Face Dataset Viewer ובכרטיסי המאגר בתאריך הבדיקה. במספר מאגרים קיימות כמה configurations או גרסאות; אין לסכום אותן כאילו היו פריטים ייחודיים בלי בדיקת חפיפה.

חשוב להבחין בין:
- רישיון המאגר/האוסף;
- זכויות התמונה, הטקסט, ההקלטה או המהדורה המקוריים;
- אישור השימוש של הפרויקט עצמו;
- אישור ייעודי לאימון משקולות.

אף מקור במסמך זה **אינו מאושר לאימון בפרויקט**. גם מקור שרישיונו מאפשר אימון עדיין דורש רישום, הצלבת מהדורה, בדיקת חפיפה ואישור נפרד לפי שערי הפרויקט.

## עשרת המאגרים המדורגים

### 1. HeOCR — htext-cc0

**קישור:** [מאגר הנתונים](https://huggingface.co/datasets/HeOCR/htext-cc0/tree/c75af2a34f83fbc40c8bd15cfbe8b53a1b51ab17) · [קוד htext](https://github.com/HeOCR/htext)

**גרסה שנבדקה:** c75af2a34f83fbc40c8bd15cfbe8b53a1b51ab17; עדכון אחרון 23.12.2026.

**תכולה:** 72,159,261 שורות טקסט עברי ומעט ארמית, כ־1.22 GB לפי נתוני האחסון. שדות חשובים: שפה, סוג וריאנט (plain, niqqud, OCR או transcription), מקור, מהדורה, גרסת מקור ורישיון מקור.

**תנ״ך:** רכיב Tanakh מבוסס Westminster Leningrad Codex כולל 115,320 שורות (57,637 ללא ניקוד ו־57,683 עם ניקוד). זהו טקסט שחתוך לשורות עבור OCR, לא קורפוס פסוקים רציף.

**רישיון:** CC0 1.0 לפי גרסת המאגר שנבדקה; קוד htext תחת MIT. כרטיס המאגר מפריד בין רישיון האוסף לבין זכויות המקורות ומספק metadata וקרדיט ברמת שורה/רכיב.

**איכות וראיות:** הגרסה הנוכחית היא v1.3. בהכנתה הוסרו 2,148,941 שורות מ־522 מהדורות Sefaria לאחר בדיקת זכויות מחודשת: בין היתר מקורות NC, תנאים לא ברורים, טקסטים עם עבודת עורכים מודרניים ותוכן CC BY-SA. זהו סימן חיובי לתהליך בקרת זכויות, אך אינו מבטל בדיקה של source/revision לפני ייבוא.

**התאמה לפרויקט:** גבוהה ליצירת טקסטי שורות ל־OCR סינתטי, בדיקות ניקוד, עברית/ארמית, ופיתוח fixtures. נמוכה כתחליף לקורפוס הלימוד הקנוני או כקורפוס אימון כללי למודל שפה: שורות OCR אינן מבטיחות רצף, מהדורה או ייחוס ברמת פסקה.

**עלות:** המאגר הציבורי אינו כרוך בתשלום גישה; הורדה מלאה כ־1.22 GB, ולכן יש עלות תעבורה/אחסון מקומית. דגימת metadata אינה דורשת GPU.

**סיכון וסטטוס:** חפיפה אפשרית מול Sefaria והקורפוס הקיים; אין לייבא הכול. יש לשמור revision מלא ולבצע exact dedupe מול מקור/מהדורה קיימים. סטטוס: מועמד לניסוי OCR בלבד; שימוש אימוני נשאר pending עד אישור נפרד.

**ניסוי קטן:** 100 שורות מתת־המקור Tanakh, חצי plain וחצי niqqud. להשוות מול WLC ולתעד work/edition, source, SHA ורישיון. להשתמש ביצירת דפי OCR סינתטיים או בניתוח בלבד.

### 2. HeOCR — Hebrew Line Pairs CC0

**קישור:** [מאגר הנתונים](https://huggingface.co/datasets/HeOCR/hebrew-line-pairs-cc0/tree/3dc2c75054b1f3c5bf94aac9606ca109f702f456) · [עמוד זכויות HeOCR](https://heocr.org/rights.html)

**גרסה שנבדקה:** 3dc2c75054b1f3c5bf94aac9606ca109f702f456; עדכון אחרון 26.12.2026.

**תכולה:** תמונות שורות עבריות בצירוף תמלול. Dataset Viewer מציג 389,020 שורות בסכום ה־configurations; חלק מה־configurations עשויות לשקף קבוצות חופפות. באתר HeOCR מופיעה ספירה שונה לגרסה אחרת. אין להתייחס למספר המצטבר כמספר ייחודי לפני ספירה לפי revision ו־SHA. נפח אחסון לפי metadata כ־9.72 GB.

**תת־קבוצה שימושית:** lines100_tanakh_photos כוללת 2,214 שורות מתצלומי תנ״ך מודפס ומנוקד. יש גם קבוצות Vilna, Project Ben-Yehuda, דפוס ישן ומקורות אחרים.

**רישיון:** CC0 1.0 הוא רישיון תרומת HeOCR/האוסף, אך זכויות המקור חלות על כל שורה בנפרד. יש לבדוק rights_evidence, source, work_or_edition, source_url, scan_page והקרדיט. אין להסיק שכל תמונה מקבלת CC0 רק מפני שכרטיס המאגר מציג CC0.

**איכות וראיות:** חלק מה־configs כוללים text_plain ו־text_pointed, מקור התמלול, עמוד סריקה, SHA לתמונה/תווית/פיקסלים, וראיית זכויות. בחלקן קיים TRAIN בלבד; אין להניח שמדובר בסט הערכה חיצוני.

**התאמה לפרויקט:** גבוהה מאוד לניסוי OCR קצר, במיוחד שורות תנ״ך מנוקד ודפוס. שימושי לבדיקת preprocessing, כיווניות ויישור תמונה–טקסט.

**עלות:** כ־9.72 GB למאגר המלא; ניסוי של 50–100 שורות קטן בהרבה ואינו דורש GPU.

**סיכון וסטטוס:** אי־התאמה בספירות בין אתר HeOCR ל־Viewer; רישיון האוסף אינו מחליף בדיקת זכויות מקור. סטטוס: מתאים לדגימת הסקה בלבד לאחר בדיקת שורות.

**ניסוי קטן:** 50 שורות מתוך lines100_tanakh_photos; למדוד CER, שימור ניקוד, RTL ודיוק מול מקור WLC. לשמור SHA לכל crop ולכל תווית.

### 3. HeOCR — Hebrew Print Line Pairs

**קישור:** [מאגר הנתונים](https://huggingface.co/datasets/HeOCR/hebrew-print-line-pairs/tree/e3ffbe140b918547edc18fd355a4363830aad7b7) · [קטלוג מאגרים](https://heocr.org/en/datasets.html)

**גרסה שנבדקה:** e3ffbe140b918547edc18fd355a4363830aad7b7; עדכון אחרון 23.12.2026.

**תכולה:** מאגר גדול של שורות דפוס עברי–תמונה, כולל דפוס וילנא, רש״י, ספרים היסטוריים, טקסט מנוקד ולא מנוקד. HF Viewer מציג 631,832 שורות על פני configurations; נפח אחסון כ־15.97 GB.

**רישיון:** CC BY-SA 4.0. יש לשמור ייחוס ותנאי ShareAlike כאשר הרישיון חל. התמונות והטקסטים אינם בהכרח בעלי אותו בסיס זכויות; יש לבדוק לכל שורה את image_licence_basis, text_licence, מקור ומהדורה.

**איכות וראיות:** קיימים מזהי SHA, manifests, מקור סריקה, עמוד, מזהי תמלול, תגיות איכות, reservations לבדיקות eval והסרת חפיפות מסוימות. בגרסת v2-p7.3 הוסרו שורות חופפות לבדיקת benchmark חיצונית ונשמרו סימוני reservation. כרטיס המאגר מזהיר שחלק מהניקוד בתמלילי בן־יהודה אינו מאומת סימן־מול־סימן מול הסריקה.

**התאמה לפרויקט:** גבוהה ל־OCR של דפוס ישן, וילנא ורש״י. אינו תחליף למאגר טקסט קנוני.

**עלות:** כ־15.97 GB, הורדה ואחסון משמעותיים; אין צורך בשירות GPU לדגימת metadata.

**סיכון וסטטוס:** CC BY-SA 4.0, קרדיט, ShareAlike, שונות מהדורות ואימות ניקוד חלקי. יש לקבל אישור רישוי ייעודי לפני אימון. סטטוס: pending.

**ניסוי קטן:** רק לאחר החלטת רישוי, להשוות 25 שורות וילנא ו־25 שורות רש״י מול Tesseract ו־HeOCR. לא להכניס ל־train ולא לשנות את מאגרי blind evaluation.

### 4. bcv-commons — Tanakh Hebrew Clauses

**קישור:** [מאגר הנתונים](https://huggingface.co/datasets/bcv-commons/tanakh-hebrew-clauses/tree/67da6e0661e67b4e00dd7665a66a021bab856240)

**גרסה שנבדקה:** 67da6e0661e67b4e00dd7665a66a021bab856240; נבנתה 10.11.2026.

**תכולה:** 929 פרקים, 89,940 מקטעים, 305,517 מילים; קובץ JSON לכל פרק. כולל עברית מקראית וארמית. המקטעים מקושרים לפי ספר/פרק/פסוק ומזהי מילה.

**רישיון:** CC BY 4.0. הכרטיס מפרט ייחוס ל־Hebrew Bible Clause Layout ול־MACULA Hebrew. לפי תיעוד המאגר, חלקי CC BY-SA ממאגר המקור אינם כלולים.

**איכות וראיות:** סדר המקטעים, מזהי clause, מזהי מילים ו־SHA256 לכל קובץ; בנוי מגרסאות מקור נעולות. המבנה שימושי לבדיקת קישור בין מילים, פסוקים ומקטעים.

**התאמה לפרויקט:** גבוהה לבדיקת יישור פסוק–מקטע–מילה, איתור מקטעים חסרים/כפולים ולבדיקת מבנה. לא מקור נוסח עצמאי ולא תחליף ל־WLC או למהדורה קנונית מאושרת.

**עלות:** קבצי JSON קטנים יחסית; אין צורך ב־GPU; נדרש קרדיט CC BY.

**סיכון וסטטוס:** מבוסס WLC/MACULA ויכול לחפוף לנתונים הקיימים. יש להשתמש בו כשכבת validation בלבד. סטטוס: מועמד טוב לניסוי יישור.

**ניסוי קטן:** לדגום 200 מקטעים, לחבר למאגר תנ״ך הקיים לפי מזהי ספר/פרק/פסוק/מילה, ולחשב exact match, מילים חסרות, כפילויות וסדר שגוי.

### 5. NuBerea — MACULA Hebrew

**קישור:** [מאגר הנתונים](https://huggingface.co/datasets/NuBerea/macula-hebrew/tree/c05b36bc319d1f2299f3b355624fe569e89053f6) · [מקור MACULA](https://github.com/Clear-Bible/macula-hebrew)

**גרסה שנבדקה:** c05b36bc319d1f2299f3b355624fe569e89053f6; עדכון אחרון 23.12.2026.

**תכולה:** 475,911 מורפמות, 23,213 משפטים, כ־340 אלף קבוצות מילים וכ־1.47 מיליון nodes; שבע טבלאות Parquet וגרף Text-Fabric. קישור לפי ספר, פרק, פסוק, מילה, מורפמה וניתוח תחבירי.

**רישיון:** CC BY 4.0 לפי כרטיס המאגר. גישה gated מסוג manual; נדרש אישור גישה וקבלת תנאים ב־Hugging Face.

**איכות וראיות:** המקור הוא MACULA Hebrew/WLC. הכרטיס מתעד commit מקור, שדות מורפולוגיים ותחביריים, בדיקות התאמה בין טבלאות lowfat ו־nodes, ומפתחות join. התיוגים הם שכבת אנוטציה, לא נוסח מקור חלופי.

**התאמה לפרויקט:** גבוהה לבדיקת tokenization, יישור מורפמות, lemma, POS, תחביר ושימור מבנה בפסוקים. לא משמש מקור קנוני לטקסט עצמו.

**עלות:** כ־273 MB לפי metadata; יש לקבל אישור גישה; נדרש קרדיט CC BY.

**סיכון וסטטוס:** gated manual; שדות האנוטציה אינם מקור ראשון לנוסח. סטטוס: pending עד קבלת גישה ואישור השימוש.

**ניסוי קטן:** אחרי אישור, לבדוק 100 פסוקים מול WLC והקורפוס הקיים; למדוד התאמת מזהי מילים/מורפמות ו־lemma בלבד. בלי אימון.

### 6. moshe-kraft — Historical Hebrew Print OCR

**קישור:** [מאגר הנתונים](https://huggingface.co/datasets/moshe-kraft/historical-hebrew-print-ocr/tree/1881d0a88f649fdb4f3e47ebc29dbc8210a934de) · [קוד ו־leaderboard](https://github.com/moshe-kraft/historical-hebrew-print-ocr)

**גרסה שנבדקה:** 1881d0a88f649fdb4f3e47ebc29dbc8210a934de; עדכון אחרון 27.12.2026.

**תכולה:** 31 עמודים מתוך 16 ספרים רבניים שהודפסו בין 1794 ל־1935; 16 עמודים ברש״י ו־15 בדפוס מרובע; 16 עמודים דו־טוריים. כולל ground truth מוגה ופלטי OCR/VLM של 29 מודלים. כ־90 MB.

**רישיון:** כרטיס המאגר מציג other. הטקסט, metadata והציונים תחת CC BY-SA 4.0. הסריקות אינן כפופות לרישיון אחיד: רוב דפי NLI מוגדרים public domain non-commercial, שלושה public domain free use, והפריט שאינו מאוסף NLI דורש בדיקה נפרדת. יש לשמר scan_terms ו־scan_credit.

**איכות וראיות:** benchmark קטן וממוקד לדפוס רבני ישן, כולל רש״י, דפוס מרובע ושני טורים. יש טקסט ייחוס שעבר הגהה ופלטים להשוואה.

**התאמה לפרויקט:** גבוהה להערכת OCR בלבד. כרטיס המאגר אומר במפורש: Please do not train on this data. כל ה־configs הם test.

**עלות:** כ־90 MB; ללא GPU. מגבלות שימוש בסריקות עלולות לחול.

**סיכון וסטטוס:** איסור אימון מפורש; scan rights שונים; test חיצוני שעלול להיות מזוהם אם יועתק ל־blind test של הפרויקט. סטטוס: evaluation-only.

**ניסוי קטן:** אם תנאי הסריקות מתירים, להשוות פלט OCR על דפים אלה לצורכי מחקר בלבד. לא לאמן, לא להעתיק למאגרי train, ולא להוסיף ל־blind set שלנו.

### 7. Portal Daf Yomi — Whisper Talmud Reading

**קישור:** [מאגר הנתונים](https://huggingface.co/datasets/portal-daf-yomi/daf-yomi-whisper-talmud-reading-1/tree/c2471a089ab8035a33201dfa607a88c6e36e7214)

**גרסה שנבדקה:** c2471a089ab8035a33201dfa607a88c6e36e7214; עדכון אחרון 11.08.2025.

**תכולה:** 8,723 קטעים: 8,286 train ו־437 eval; אודיו MP3 בקצב 16 kHz, תמלול, metadata עם מקור, מזהה entry, משך, quality score, מספר segments ו־golden segments. נפח לפי Viewer כ־792 MB.

**רישיון:** CC BY 4.0 בכרטיס המאגר; גישה gated מסוג auto, ולכן נדרשת קבלת תנאים/הרשאה לפני הורדה.

**איכות וראיות:** תמלול עשוי לכלול סמני זמן בפורמט Whisper; metadata מאפשר סינון איכות ומעקב אחר מקור וקטע. יש לאמת מהדורה, תמלול מדויק, חלוקת קטעים וניקוד.

**התאמה לפרויקט:** גבוהה מבחינת תחום השמע — קריאת גמרא. עם זאת, קיימים כבר workflows לבדיקת Portal וקיימת סביבת Portal evaluation בפרויקט.

**עלות:** כ־0.8 GB; אין תשלום גישה רגיל למאגר ציבורי, אך הוא gated ודורש אחסון מקומי.

**סיכון וסטטוס:** סכנת כפילות מול Portal audio datasets שכבר בפרויקט. קודם להשוות entry_id, source, duration ו־transcript לדוחות הקיימים. סטטוס: pending עד בדיקת חפיפה ואישור גישה.

**ניסוי קטן:** metadata-only comparison מול ריצות Portal הקיימות. רק אם אין חפיפה — לדגום חמישה קטעים לאחר אישור גישה, ללא אימון.

### 8. Hebrish — Jewish Religious Terminology Sentences

**קישור:** [מאגר הנתונים](https://huggingface.co/datasets/Hebrish/Jewish-Religious-Terminology-Sentences/tree/22f97d14f0643716014414cfbfbf4f57f25e8f27) · [מאגר־אב](https://huggingface.co/datasets/danielrosehill/English-Hebrew-Codeswitching-Sentences)

**גרסה שנבדקה:** 22f97d14f0643716014414cfbfbf4f57f25e8f27; עדכון אחרון 16.12.2026.

**תכולה:** הקלטות של דובר יחיד הקורא משפטים באנגלית עם מונחים יהודיים בתעתיק לטיני. קיימים שדות text_he, hebrew_pronunciation, variant_groups ו־variant_spelling. אודיו חדש ב־48 kHz; הקלטות מוקדמות ב־16 kHz. test split term-disjoint. נפח כ־4.3 GB.

**רישיון:** CC BY 4.0 לפי הכרטיס, gated auto. טקסטי המשפטים דורשים ייחוס לפי prompt_source.

**כפילויות:** זהו split-out מתוך מאגר־אב; ההקלטות מצויות גם במאגר־האב. אין לייבא את שניהם בנפרד.

**איכות והתאמה:** שימושי לבדיקת מונחים יהודיים, וריאציות הגייה ותעתיק, אך אינו מייצג קריאת גמרא או שיעור תורה בעברית רציפה. דובר יחיד מגביל הכללה.

**עלות:** כ־4.3 GB לפי metadata; גישה gated; ללא צורך ב־GPU לניתוח metadata.

**סיכון וסטטוס:** חפיפה בין המאגר ותת־המאגר; דובר יחיד; תעתיק לטיני ולא עברי בחלק מהטקסט; gated. סטטוס: עדיפות נמוכה ו־pending.

**ניסוי קטן:** אם יהיה צורך בבדיקת זיהוי מונחים, לנתח 20 הקלטות ולמדוד זיהוי מונח לפי קבוצת הגייה. לא להוסיף את מאגר האב ואת תת־המאגר יחד.

### 9. HeOCR — Hebrew Handwriting Lines v1

**קישור:** [מאגר הנתונים](https://huggingface.co/datasets/HeOCR/hebrew-handwriting-lines-v1/tree/031ab4274547ff3c1bb16f10b5e4ac3742f16523)

**גרסה שנבדקה:** 031ab4274547ff3c1bb16f10b5e4ac3742f16523; עדכון אחרון 27.12.2026.

**תכולה:** HF Viewer מציג 837 רשומות; הכרטיס מתאר 594 שורות פיזיות, 505 טקסטים, 39 עמודים ו־12 כותבים. נפח כ־61.7 MB. יש גם metadata של writer_id, page_id, physical_line, איכות תמונה, ספקות בקריאה ו־text_also_in_dev.

**רישיון:** CC0 1.0 לפי כרטיס המאגר. הטקסטים מתוארים כטקסטים שחוברו לצורך כתיבה או טקסטים בנחלת הכלל.

**איכות וראיות:** כתב־יד אמיתי, אך המאגר קטן. יש לשמר את הקבוצות writer/page/physical_line ולמנוע פיזור אותו טקסט בין train ו־test. באתר HeOCR מופיעה ספירה שונה עבור גרסה אחרת, ולכן יש להצמיד revision.

**התאמה לפרויקט:** בינונית ל־HTR, בעיקר לבדיקת preprocessing, חיתוך שורה ושונות כתב־יד. אינו מאגר תורני ייעודי.

**עלות:** כ־62 MB, ציבורי, אינו דורש GPU לניסוי קטן.

**סיכון וסטטוס:** פיצול שגוי לפי שורה עלול ליצור leakage בין כותבים/דפים. סטטוס: מועמד לניסוי HTR בלבד.

**ניסוי קטן:** 50 שורות, בדיקת line detection ו־CER; לשמור כל writer ו־page באותה קבוצה ולא לפצל אקראית שורות.

### 10. HeOCR — HASH: Hebrew Archive of Scanned Handwriting

**קישור:** [מאגר HASH](https://github.com/HeOCR/hash) · [מדיניות רישוי](https://github.com/HeOCR/hash/blob/main/LICENSE.md)

**גרסה ומצב:** README שנקרא ב־29.12.2026. סטטוס המאגר מציג 426 סריקות מ־118 מקורות מאומתים, כ־413.97 MiB; 14 leads בבדיקה ו־47 מקורות שנדחו ונשמרו לצורכי provenance.

**תכולה:** ארכיון סריקות של כתיבה עברית בכתב־יד, כגון מסמכים, מכתבים, מחברות ופתקים; גם מסמכים ביידיש בכתב העברי. אין תמלול מלא לכל סריקה.

**רישיון:** metadata שנוצר במאגר תחת CC0. כל סריקה בעלת רישום זכויות נפרד. יש לבדוק לכל entry את commercial_use_allowed, derivatives_allowed, scan_redistribution_allowed ו־attribution_required. המאגר מוציא מחבילות remix-friendly פריטים עם NC, ND, research-only, permission required או rights unknown.

**איכות וראיות:** JSONL ברמת מקור וברמת סריקה, JSON Schema, SHA לקבצים, קשרי מקור/סריקה ו־CI לבדיקת שלמות ורפרנסים. מספרי רישוי שונים מופיעים בסטטוס המאגר; חובה לעיין ברשומת הפריט עצמה.

**התאמה לפרויקט:** טובה לאיתור מקורות סרוקים ל־HTR ולמחקר כתב־יד, אך לא מקור תורני ייעודי ולא dataset מוכן לאימון בגלל היעדר תמלול שורות מלא.

**עלות:** כ־414 MiB לפי ה־README; ייתכן צורך בהפקת תמלולים ובבדיקת הרשאות לפני שימוש.

**סיכון וסטטוס:** שימוש נגזר, מסחרי והפצה אינם מובטחים לכל סריקה. יש גם לבדוק פרטיות ומידע מזהה לפני כל עיבוד/פרסום. סטטוס: מאגר לאיתור מקורות בלבד.

**ניסוי קטן:** לבחור 10 רשומות שהרשאותיהן מפורשות ומתאימות לשימוש הנדרש; לבדוק איכות סריקה, metadata ויכולת תמלול. אין לשכפל או להפיץ סריקות ללא הרשאה.

## ספריות וכלים מומלצים

### OCR/HTR והכנת עמודים

1. **Tesseract** — [GitHub](https://github.com/tesseract-ocr/tesseract), Apache 2.0. מנוע OCR מקומי המשמש baseline. יש לנעול גרסת מנוע ו־traineddata ולרשום SHA של כל קובץ שפה; רישיון המנוע אינו רישיון אוטומטי למודלי שפה חיצוניים.
2. **Kraken** — [GitHub](https://github.com/mittagessen/kraken), Apache 2.0. OCR/HTR עם layout, קווי בסיס, PAGE/ALTO ותמיכה בכתבי־יד ודפוס. דורש annotations איכותיים, segmentation ומדידת ביצועים.
3. **eScriptorium** — [אתר](https://escriptorium.eu/about/) · [GitLab](https://gitlab.com/scripta/escriptorium), MIT. ממשק אנושי לתיחום עמודים ושורות, OCR/HTR, תיקון ידני ויצוא PAGE/ALTO; תומך בעברית. מתאים לפרויקט סריקות/כתבי־יד גדול, אך דורש Docker/שרת ותפעול.
4. **HeOCR heocr-reader-print** — [מודל ONNX](https://huggingface.co/HeOCR/heocr-reader-print/tree/0670b7c5d5b5a9feb6c5b0cb877e0af62f2890be), Apache 2.0. מודל INT8 כ־16.6 MB, 15.3M פרמטרים, קריאת שורת דפוס עברי ישן, כולל רש״י וניקוד, ב־CPU. מגבלות: דפוס דהוי, נקודות ליד טקסט קטן, בלבול אותיות בדפוס שחוק. בכרטיס אין תוצאת held-out עצמאית למשקל עצמו. נתוני האימון כוללים מקורות CC BY-SA ומקורות סריקה בעלי תנאים שונים; רישיון Apache של המשקולות אינו מוחק provenance של נתוני האימון. שימוש הסקתי בלבד עד בירור.
5. **HeOCR heocr-reader-pointed** — [מודל ONNX](https://huggingface.co/HeOCR/heocr-reader-pointed/tree/b99dfddcf22816d9bbdd36ebac5519787ac2864e), Apache 2.0. מודל כ־18.3 MB לקריאת שורת עברית מנוקדת ב־CPU. אינו מתמלל טעמי מקרא או meteg, ואינו מבחין בין קמץ קטן לקמץ. תוצאות הכרטיס הן development ולא held-out; נדרשת בדיקת provenance של מודל הבסיס.
6. **HeOCR heocr-seg-handwriting** — [מודל](https://huggingface.co/HeOCR/heocr-seg-handwriting), Apache 2.0/Kraken. baseline לסגמנטציה של שורות בכתב־יד. תוצאת validation שפורסמה נמדדה על 111 עמודים מתוך מקורות האימון, ורק שני עמודים עבריים; לכן אינה מוכיחה איכות כללית לכתב־יד עברי.
7. **UVDoc** — [מודל ONNX](https://huggingface.co/HeOCR/heocr-flatten-uvdoc), MIT. יישור עיוות של מסמכים מצולמים; כ־8 MB. שימושי רק אם עמודים מעוקלים או מצולמים פוגעים בביצועי OCR.
8. **HeOCR engine** — [GitHub](https://github.com/HeOCR/heocr-engine), MIT. CLI מקומי ל־Tesseract/Kraken, עם prediction contract ו־SHA של executable/model. ה־baseline דורש Python 3.11 וסביבת POSIX; Windows אינו נתמך ב־baseline הנוכחי. הוא מוסיף provenance, לא מבטיח דיוק OCR.

### טקסט, נרמול ודה־דופליקציה

- **RapidFuzz** — [תיעוד](https://rapidfuzz.github.io/RapidFuzz/), MIT. התאמה מהירה של מחרוזות ויצירת מועמדים לכפילויות/הבדלי כתיב. לא למיזוג אוטומטי של נוסחים.
- **text-dedup** — [GitHub](https://github.com/ChenghaoMou/text-dedup), Apache 2.0. MinHash/SimHash לצמצום כפילויות בקורפוסים. נדרש grouping לפי מקור/מהדורה/שפה/ניקוד כדי לא למחוק וריאנטים תקינים.
- **Stanza Hebrew** — [מודל](https://huggingface.co/stanfordnlp/stanza-he), Apache 2.0. ניתוח עברית מודרנית; גודל המודל כ־2.74 GB לפי דף המודל. מתאים לניתוח עזר בלבד; אינו מתאים להכתבת נרמול בטקסט מקראי/ארמי/רש״י.
- **YAP** — [GitHub](https://github.com/OnlpLab/yap), Apache 2.0. ניתוח מורפו־תחבירי לעברית מודרנית; הפרויקט מציין שאינו נמצא עוד בפיתוח פעיל. לא להוסיף כתלות חדשה ללא ניסוי התאמה.

### ניהול נתונים והערכה

- **DuckDB** — [שאילתות Parquet](https://duckdb.org/docs/current/guides/file_formats/query_parquet). קריאה ישירה של Parquet, סינון וטעינת עמודות נבחרות, וביצוע מקבילי. מתאים לניתוח metadata של מאגרים בני 10–15 GB בלי טעינה מלאה ל־Pandas.
- **htext / hocrsyngen / hocrgen** — [htext](https://github.com/HeOCR/htext), [hocrsyngen](https://github.com/HeOCR/hocrsyngen), [hocrgen](https://github.com/HeOCR/hocrgen), MIT. בניית קורפוס טקסט עם provenance, יצירת דפי OCR סינתטיים דטרמיניסטיים, manifest, review ו־governance. baseline של hocrsyngen אינו תלוי ב־GPU/LLM/רשת; פלט candidate אינו מאגר מאושר עד בדיקת downstream.
- **GitHub Actions cache** — [מדריך רשמי](https://docs.github.com/en/actions/concepts/workflows-and-actions/dependency-caching). cache לפי OS/Python ו־hash של lockfile/requirements. אין לשים tokens, secrets או answer keys של blind test ב־cache.
- **DVC** — [Remote storage](https://s.dvc.org/user-guide/data-management/remote-storage). אפשרות לניהול נתונים גדולים מול storage חיצוני; יש עלויות ספק/אחסון ותוספת תפעול. אינו נחוץ לפני שמוכח ש־Artifacts אינם מספיקים.
- **MLflow** — [Dataset tracking](https://mlflow.org/docs/latest/ml/dataset/). תיעוד provenance ו־lineage של datasets וניסויים. מוסיף תשתית; לא מומלץ בשלב זה.
- **pytest-xdist** — [תיעוד](https://pytest-xdist.readthedocs.io/en/stable/). הרצת pytest במקביל. מאחר שחלק מהבדיקות בפרויקט הן unittest ומשתפות קבצים/תיקיות, אין להוסיף לפני הוכחת isolation ו־benchmark.

## מקורות ומועמדים שנבדקו אך לא הומלצו לייבוא כעת

- **ivrit-ai Knesset plenums** — datasets גדולים, gated ו־license: other; אינם מקור תורני מובהק. גם נפחם מאות GB. להותיר pending עד בדיקת זכויות וגישה.
- **FLEURS Hebrew** — כבר מופיע ב־ASR workflow של הפרויקט; אין לראות בו מקור חדש או להריץ שוב ללא שינוי מוגדר.
- **Portal evaluation** — קיים workflow נוסף ל־Portal; להשוות תחילה מול הדוחות הקיימים.
- **Open Siddur** — תוכן ותנאים ברמת פריט/יוצר, לרבות CC BY-SA; לא נבחר לניסוי הראשון.
- **Mechon Mamre** — תנאי השימוש שנבדקו בפרויקט מצמצמים שימוש לשימוש אישי/לימודי ללא רשות מתאימה; לא עוקפים תנאים אלה.
- **Sefaria** — כבר משמש מקור עיקרי בקורפוס הקיים. תוספת דרך מאגר אחר מחייבת בדיקת edition/source identity כדי למנוע כפילות או שינוי רישיון.

## החלטות מומלצות

1. להתחיל ב־bcv-commons על 200 מקטעים לבדיקת יישור, משום שזה ניסוי קטן, ממוקד וזול.
2. לבצע השוואת OCR מקומית של Tesseract מול HeOCR reader-print על 50 דפים/שורות מאושרים שאינם חלק מ־train או blind-test של הספק ושל הפרויקט.
3. להשתמש ב־htext-cc0 וב־hebrew-line-pairs-cc0 כנתוני OCR/סינתזה בלבד, ורק לאחר שמירת per-source provenance ו־SHA.
4. להשאיר את Hebrew Print Line Pairs, Portal gated audio ו־MACULA manual-gated במצב pending עד השלמת שערי רישוי/גישה/חפיפה.
5. לא לשנות את הקורפוס הקנוני, משקולות, splits או workflow בעקבות המסמך בלבד.

## מקורות מסגרת לרישוי

- [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)
- [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- [HeOCR rights policy](https://heocr.org/rights.html)
- [HeOCR datasets catalog](https://heocr.org/en/datasets.html)
- [HeOCR benchmarks](https://heocr.org/en/benchmarks.html)

**הבהרת רישוי:** זהו מיפוי ראשוני של כרטיסי מאגר ומסמכי מקור, לא חוות דעת משפטית. רישיון המאגר אינו מוכיח לבדו זכויות בכל סריקה, טקסט, הקלטה או מהדורה. אישור מקור לשימור נוסח ואישור אימון הם שני שערים שונים.
