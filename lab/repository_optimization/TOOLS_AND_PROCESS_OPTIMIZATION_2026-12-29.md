# ייעול תהליכי נתונים, פיתוח והערכה — 2026-12-29

**מאגר הפרויקט:** kerenliron123-collab/GemachStationBuild  
**ענף:** torah-lab-repo-optimization  
**תאריך:** 29 בדצמבר 2026  
**תחום:** המלצות מחקריות בלבד. לא נערכו שינויים בקוד אימון, workflows, splits, secrets, checkpoints או weights; לא הופעל אימון.

## ממצאי מצב קיים

### מה כבר קיים

1. יש בפרויקט צינור קורפוס טקסט קנוני מבוסס Sefaria-Export עם הפרדת train/validation/blind test, provenance, מהדורה ורישוי. לפיכך מקורות OCR חיצוניים אינם תחליף לקורפוס הקנוני.
2. במסמך CI_SPEED_OPTIMIZATION_2026-12-26.md מתועדת חלוקה של בדיקות Python ו־Node לעבודות מקבילות, path filters, concurrency עם cancel-in-progress והסרת הרצת ASR compile כפולה. תועד קיצור workflow של בדיקות למידה מכ־30 שניות לכ־19 שניות (כ־37%). המדידה מבוססת על שתי ריצות סמוכות בלבד ולכן היא ראשונית, אך כבר מוכיחה שאין טעם לשכפל את אותו שינוי ללא bottleneck חדש.
3. public-gemara-audio-probe.yml כבר משתמש ב־setup-python עם cache: pip. Workflows אחרים מתקינים תלויות מחדש.
4. torah-canonical-source-corpus.yml מריץ בדיקות ובניית קורפוס עם workers=4 ומוודא attribution, provenance ו־Sefaria refs. בקטע ה־workflow שנבדק אין cache למקור/תלויות.
5. prepare-torah-training-test-corpora.yml מפריד train/validation, blind test questions ו־answer key ל־Artifacts נפרדים. עם זאת, workflow מכיל ברירת מחדל סטטית ל־source_run_id: 51358867399. יש לוודא בכל הרצה שמזהה הריצה מצביע במפורש לארטיפקט המקור שאושר ולא לריצה ישנה.
6. real-gemara-asr-benchmark.yml מוריד בכל ריצה חבילת GigaAM גדולה מ־GitHub Release, מאמת SHA-256 ואז מחלץ. SHA אימות קיים; cache לפי hash עשוי לחסוך הורדה חוזרת.
7. יש כבר בדיקות unittest ו־fixtures. אין הצדקה להוסיף pytest-xdist אוטומטית: יש לבדוק קודם תאימות ל־unittest, isolation של קבצים ותיקיות ועלות overhead.

## חמש המלצות מדורגות

### 1. Manifest בלתי־משתנה לכל מקור + cache לפי SHA

**הבעיה:** הורדות חוזרות של אותו מקור מבזבזות זמן ורשת, ומקשות להוכיח שריצות שונות משתמשות באותם bytes. Cache לפי שם המאגר בלבד עלול להחזיר גרסה ישנה או להסתיר שינוי.

**השינוי המוצע:** manifest source לכל מקור עם:
- repository/URL ו־revision מלא;
- source/work/edition ומזהי API;
- license, rights basis, attribution, permission status;
- SHA-256 של הקבצים, ה־shards וה־manifest;
- גודל, מספר שורות/עמודים, תאריך בדיקה ו־split;
- approval_id נפרד לאישור שמירת מקור ולאישור אימון.

Cache key יהיה hash של source revision + SHA + builder version + output schema. אם ה־SHA זהה — שימוש חוזר; אם השתנה — בנייה מחדש ושמירת diff. אין לדרוס manifest היסטורי.

**תועלת צפויה:** פחות הורדות כפולות, reproducibility, ויכולת להסביר במדויק איזה מקור/מהדורה נכנס לכל פלט.

**מדד הצלחה:** cache hit rate; זמן ריצה שנייה לעומת ראשונה; bytes שהורדו; אחוז records עם SHA/rights/edition מלאים.

**ניסוי קטן:** לבחור מקור שכבר אושר להורדה, להריץ fetch/validation פעמיים ולבדוק ששני הפלטים זהים ב־SHA ושבריצה השנייה לא יורדים שוב כל ה־bytes.

**עלות/מאמץ:** נמוך–בינוני; cache מקומי או GitHub Actions cache; אין GPU ואין ספק חדש.

**סיכון/תלות:** cache עלול להסתיר עדכון רישוי/מקור. לכן יש לוודא revision ו־rights manifest בכל ריצה ולבצע בדיקת metadata חוזרת. approval לשימור נוסח אינו approval לאימון.

**Rollback:** ניקוי cache ובנייה מחדש; manifests והקבצים הנעולים נשארים immutable.

**האם מעכב אימון ראשון:** לא, אם מופעל תחילה על מקור שכבר מאושר ובתהליך צדדי בלבד.

### 2. DuckDB לניתוח Parquet ממוקד

**הבעיה:** מאגרי שורות OCR חדשים מגיעים בקובצי Parquet של 9–16 GB. טעינה מלאה ל־Pandas או Dataset עלולה לצרוך RAM וזמן, אף שבדיקת provenance דורשת רק מספר עמודות.

**השינוי המוצע:** להוסיף כלי audit read-only המשתמש ב־DuckDB כדי לקרוא רק עמודות נחוצות, לסנן לפי source/config/edition/licence/variant ולייצא דוח קטן. להשתמש ב־projection/predicate pushdown ובסריקה מקבילית. לא לכתוב חזרה ל־Parquet המקורי.

**דוחות אפשריים:** ספירה לפי source/work_edition/licence/variant; איתור nulls בשדות provenance; השוואת SHA מדויק; בדיקת כפילויות לפי variant וטקסט מנורמל.

**תועלת צפויה:** שימוש RAM קטן יותר, פחות I/O ויכולת לעבור על מאגר גדול בלי להוריד/לטעון הכול לזיכרון.

**מדד הצלחה:** wall time, peak RAM, bytes read, מספר שורות בפלט ושוויון ספירות/SHA מול שיטת הבסיס.

**ניסוי קטן:** subset חוקי של 100,000 רשומות metadata; להשוות טעינה מלאה מול DuckDB על 6–8 עמודות. הצלחה: אותן ספירות ו־hashes ופחות RAM או זמן.

**עלות/מאמץ:** נמוך; הרצה מקומית, CPU ודיסק זמני, ללא GPU או שירות בתשלום.

**סיכון/תלות:** schema משתנה בין configurations; יש לקבע columns/config/revision. אין לקרוא blind answer keys או לערבב אותם ב־cache.

**Rollback:** הסרת כלי audit; הקבצים המקוריים לא משתנים.

**האם מעכב אימון ראשון:** לא.

### 3. דה־דופליקציה בשתי שכבות תוך שימור הבדלי מהדורה

**הבעיה:** כפילויות בין Sefaria, Wikisource, HeOCR, מהדורות שונות וחתכי שורה עשויות לנפח מאגר או לזהם splits. נרמול אגרסיבי עשוי למחוק הבדלי נוסח, ניקוד, כתיב או ייחוס.

**השינוי המוצע:**
1. Exact duplicate על SHA-256 של הטקסט המקורי ועל SHA-256 של התמונה בנפרד.
2. יצירת מועמדים דומים בלבד בעזרת RapidFuzz או MinHash/text-dedup.
3. grouping לפי תחום, מקור, מהדורה, שפה, variant (plain/niqqud/OCR/transcription) ורמת פסוק/שורה.
4. שמירת כל זוג מועמדים עם המקור, המהדורה, הרישיון, ציון הדמיון וסטטוס pending.
5. אין למזג אוטומטית או לדרוס טקסט מקורי; normalization נשמר כשדה נגזר להשוואה בלבד.

**תועלת צפויה:** גילוי כפילויות מוקדם, הפחתת זליגת טקסט בין splits, ופחות זמן בדיקה ידנית.

**מדד הצלחה:** exact duplicates; fuzzy candidate count; precision של מועמדים במדגם ידני; זמן סקירה; חפיפות בין train/test.

**ניסוי קטן:** 10,000 שורות ממקור מאושר; הפקת זוגות hash מדויקים ומועמדים fuzzy. סקירה ידנית של 100 זוגות וחישוב false-positive rate, תוך בדיקת וריאנטים עם ניקוד ומהדורות שונות.

**עלות/מאמץ:** נמוך; RapidFuzz ו־text-dedup רצים מקומית; אין GPU.

**סיכון/תלות:** similarity אינו זהות נוסח, מהדורה או רישיון. האלגוריתם מציע מועמדים בלבד. אין למחוק/למזג אוטומטית וריאנטים.

**Rollback:** הפלט הוא דוח זוגות בלבד; מוחקים את הדוח ללא שינוי במקור.

**האם מעכב אימון ראשון:** לא, כל עוד לא מכניסים אוטומטית החלטות לקורפוס המאושר.

### 4. Benchmark OCR מקומי לפני פיתוח או אימוץ מודל

**הבעיה:** דפוס ישן, רש״י, ניקוד, עמודים דו־טוריים וכתב־יד דורשים segmentation ומודלי recognition שונים. שילוב כלים בלי benchmark פנימי יוצר עלות תחזוקה ולא מבטיח שיפור.

**השינוי המוצע:** השוואת הסקה מקומית בלבד:
- Tesseract עם engine ו־traineddata נעולים;
- HeOCR 0.4.28 או heocr-reader-print ONNX;
- Kraken/eScriptorium רק אם segmentation או כתב־יד הם צוואר בקבוק ממשי.

**ראיית איכות:** HeOCR מפרסם benchmark של מערכת מלאה, ולא של כל קובץ משקולות בנפרד. בכרטיס heocr-reader-print אין תוצאת held-out עצמאית למשקל עצמו. במודל pointed יש מגבלות על טעמי מקרא ו־meteg. יש להימנע מהצגת תוצאה חיצונית כהוכחת שיפור אצלנו.

**תועלת צפויה:** החלטה מבוססת מספרים אם מודל OCR קיים עדיף על Tesseract בסוג מסמך מוגדר, לפני בניית כלי או אימון חדש.

**מדד הצלחה:** CER לפי סוג דפוס; שגיאות ניקוד בנפרד; line precision/recall/F1; שגיאות split/merge/missed lines; reading order; זמן לעמוד ו־peak RAM.

**ניסוי קטן:** 50 שורות/עמודים ציבוריים ומאושרים, שאינם ב־train של HeOCR ואינם ב־blind-test של הפרויקט. להריץ Tesseract ו־HeOCR; לבצע בדיקה ידנית של 10 דוגמאות קשות. לא לשלוח סריקות לשירות ענן.

**עלות/מאמץ:** נמוך; CPU מקומי; מודל print כ־16.6 MB. eScriptorium דורש Docker ושרת ולכן אינו מומלץ לניסוי הראשון.

**סיכון/תלות:** זכויות סריקות/נתוני אימון של המודל, חוסר התאמה לרש״י או לעברית מנוקדת, והבדל בין סדר חזותי לסדר הקריאה. Apache על משקולות אינו מבטל תנאים של מקורות האימון.

**Rollback:** סביבה מקומית נפרדת בלבד; אין שינוי במשקולות או בקוד המוצר.

**האם מעכב אימון ראשון:** לא.

### 5. CI cache, Artifact provenance ו־parallelism ממוקד

**הבעיה:** כבר קיים שיפור מקביליות שמדווח על קיצור של כ־37%, אך חלק מה־workflows עדיין מתקינים תלויות או מורידים חבילות גדולות מחדש. source_run_id סטטי עלול למשוך Artifact ישן אם לא הוגדר במפורש.

**השינוי המוצע:**
- להוסיף pip cache רק ל־workflows חוזרים שבהם הוא חסר, עם cache key לפי OS, Python version ו־hash של lockfile/requirements.
- Cache לחבילת מודל רק לפי SHA-256 מאומת. אין לשמור tokens, secrets או answer keys של blind test ב־cache משותף.
- להפוך source_run_id לקלט מפורש בכל הרצת הכנת corpora; לשמור ב־GITHUB_STEP_SUMMARY את source run id, dataset manifest SHA, builder SHA ו־artifact SHA.
- לשמר path filters ו־concurrency שכבר קיימים.
- לא להוסיף pytest-xdist לפני מדידה, משום שחלק מהבדיקות הן unittest ועלולות לשתף קבצים/תיקיות. אם תתגלה suite כבדה ועצמאית, למדוד parallel jobs/matrix לפני שינוי framework.
- לא לשכפל את החלוקה שכבר יושמה; למדוד רק את השלב שעוד מבזבז זמן.

**תועלת צפויה:** פחות התקנות והורדות חוזרות, פחות שימוש ב־Artifact שגוי, ושיפור cold/warm runs בלי לשנות תוכן בדיקה.

**מדד הצלחה:** cold/warm duration, cache hit, bytes downloaded, install time, provenance completeness, failed/cancelled stale runs.

**ניסוי קטן:** workflow צדדי יחיד שאינו קשור לאימון; 5 ריצות cold cache ו־5 warm cache. הצלחה: פלט זהה ב־SHA, קיצור warm של לפחות 20%, ואין שימוש ב־Artifact שמזהה הריצה שלו לא תואם ל־manifest.

**עלות/מאמץ:** נמוך; GitHub Actions cache כפוף למכסות ולמדיניות retention של GitHub. אין GPU או שירות חדש.

**סיכון/תלות:** cache key לא נכון עלול להסתיר תלויות/מקור מעודכנים. יש להשתמש ב־lockfiles וב־SHA מלא. cancel-in-progress מתאים רק לריצות שאפשר לבטל בלי לאבד Artifact. אין לשמור secrets או blind answer keys במטמון.

**Rollback:** להסיר את שלב ה־cache או לשנות key; ה־Artifacts והמקור אינם משתנים.

**האם מעכב אימון ראשון:** לא, כל עוד הניסוי נעשה ב־workflow צדדי ולא נוגע ב־training pipeline.

## סדר ניסויים מוצע

| סדר | ניסוי | היקף | תנאי פתיחה | פלט |
|---:|---|---|---|---|
| 1 | יישור bcv clauses מול Tanakh הקיים | 200 מקטעים | revision נעול וייחוס CC BY | דוח match/mismatch |
| 2 | Tesseract מול HeOCR OCR | 50 עמודים/שורות | מקורות מאושרים שאינם blind/Train של הספק | CER, reading order וזמן |
| 3 | דגימת htext-cc0 | 100 שורות | SHA וזכויות לכל מקור | דוח מהדורה/ניקוד/provenance |
| 4 | prototype דה־דופליקציה | 10,000 שורות | עותק read-only של מקור מאושר | זוגות כפילות ו־false-positive rate |
| 5 | CI cache pilot | workflow אחד | Artifact source run מפורש | cold/warm timing ו־SHA |

## מה לא לעשות בשלב הזה

- לא להתחיל fine-tuning או אימון משקולות ממקור חדש.
- לא לייבא מקור CC BY-SA, gated או other בלי אישור.
- לא לערבב שורות OCR בקורפוס השפה בלי להגדיר purpose ו־dataset_type.
- לא להריץ מחדש Portal או FLEURS ללא שינוי מוגדר; קודם לבדוק דוחות וריצות קיימות.
- לא להוסיף DVC, MLflow או eScriptorium כפרויקט תשתית לפני שיש bottleneck מדוד.
- לא להחליף נוסח, מהדורה, ניקוד או ייחוס על סמך fuzzy matching.
- לא לשמור blind test answer keys או tokens ב־cache.

## מקורות תהליך

- [GitHub Actions dependency caching](https://docs.github.com/en/actions/concepts/workflows-and-actions/dependency-caching)
- [DuckDB Parquet querying](https://duckdb.org/docs/current/guides/file_formats/query_parquet)
- [RapidFuzz](https://rapidfuzz.github.io/RapidFuzz/)
- [text-dedup](https://github.com/ChenghaoMou/text-dedup)
- [pytest-xdist](https://pytest-xdist.readthedocs.io/en/stable/)
- [DVC remote storage](https://s.dvc.org/user-guide/data-management/remote-storage)
- [MLflow dataset tracking](https://mlflow.org/docs/latest/ml/dataset/)
- [eScriptorium](https://escriptorium.eu/about/)
- [Kraken OCR](https://github.com/mittagessen/kraken)
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)
- [HeOCR benchmarks](https://heocr.org/en/benchmarks.html)
- [HeOCR datasets and rights](https://heocr.org/en/datasets.html)

## מסירה למסלול האורכי — שלוש המלצות מעשיות

1. **ניסוי יישור ראשון:** bcv-commons מול 200 מקטעים מהקורפוס הקנוני; זול, ממוקד, אינו דורש מודל או אימון.
2. **ניסוי OCR ראשון:** Tesseract לעומת HeOCR reader-print על 50 דפים/שורות ציבוריים נקיים מ־train/test של הספק ומה־blind test שלנו. הסקה בלבד.
3. **שיפור תהליך ראשון:** manifest immutable עם revision+SHA+rights metadata ו־cache לפי hash; לתקן בהמשך את provenance של source_run_id כדי שלא ייעשה שימוש ב־Artifact ישן.

**גבול אחריות:** מסמך זה מוסר המלצות מחקריות בלבד. המסלול האורכי מחליט אם ומתי לבצע ניסוי, ובאיזה שערי הרשאה. אין להעתיק נתונים, לשנות splits או לעקוף אישור אימון על סמך דוח זה.


## תוספת חשובה — Kaggle GPU runtime retries (29.12.2026)

בביקורת היסטוריית GitHub Actions נמצאו 29/29 כישלונות GPU preflight במדגם האחרון. אחד הדוחות החזיר מצב CUDA מפורש של CPU-only (torch 2.11.0+cpu, אין nvidia-smi, אין CUDA device), ו-read-only Kaggle metadata לאחר ההגשה החזיר enable_gpu=true + machine_shape=NvidiaTeslaT4 אך image של CPU. תיעוד Kaggle CLI מתעד enable_gpu, machine_shape ו---accelerator, אך לא את docker_image / docker_image_pinning_type שמופיעים בסקריפט ההכנה. הסיבה המדויקת ל-image mismatch אינה מוכחת.

**המלצת עדיפות גבוהה:** להפוך runtime GPU probe לידני בלבד (workflow_dispatch), לא להפעיל אותו משינוי תיעוד תחת lab/kaggle/**, ולהפעיל ב-push בדיקת static-only שאינה שולחת kernel. להוסיף circuit-breaker שמונע retries חוזרים אחרי CPU-image mismatch, תוך שמירה על status/quota/active-session guards. אין להגיש שוב עד לשינוי/תיקון runtime מאומת.

הדוח המלא: [KAGGLE_GPU_PREFLIGHT_RETRY_AUDIT_2026-12-29.md](KAGGLE_GPU_PREFLIGHT_RETRY_AUDIT_2026-12-29.md). לא שונו workflows או stage-c.
