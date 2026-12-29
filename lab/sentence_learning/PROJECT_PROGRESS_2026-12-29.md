# דוח התקדמות — העורך התורני
## עדכון 29 בדצמבר 2026 — מסלול GPU חינמי באמצעות Kaggle

### תמונת מצב
- התקדמות כוללת נשארת **43%**. לא חל שינוי באחוז הכולל, משום שטרם אומת GPU בפועל, טרם הושלמה הערכה עיוורת, ולא בוצע אימון או שינוי משקולות.
- המשתמש דיווח שהגדיר ב-GitHub Secret בשם `KAGGLE_API_TOKEN` את פרטי הגישה ל-Kaggle. עצם קיום ה-secret אומת על ידי GitHub Actions, אך ערכו אינו נגיש לבדיקה דרך החיבור ואסור להדפיסו.
- **אימות Kaggle עדיין נכשל לפני יצירת Kernel:** ריצה #4, ‏[52399346620](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52399346620), זיהתה שה-secret מכיל מסמך JSON בתבנית `kaggle.json` ולא מחרוזת token בפורמט `KGAT_...`. אין עדיין הוכחה שהפרטים שבתוך JSON תקינים, משום ששלב האבחון נכשל לפני שהציג הודעת CLI שימושית.
- לא נוצר Kernel פרטי, לא הוקצה GPU, לא נצרכה מכסת GPU, לא הורדו משקולות DictaLM ולא הופעל אימון.
- הוכן בענף המחקר גשר Kaggle: מחברת פרטית בשם `torah-lab-gpu-preflight`, עם בדיקת CUDA, מספר/דגם GPU, זיכרון VRAM וחישוב מטריצה קטן. הבדיקה מוגבלת ל-600 שניות ואינה טוענת מודל או נתוני תורה.
- המסלול נבחר כדי להימנע ממנוי ChatGPT נוסף, מחיבור MCP מותאם ומ-Hugging Face Jobs בתשלום. GitHub Actions משמש להפעלה ותיאום בלבד; GPU אמור לפעול במסגרת מכסת Kaggle החינמית.

### תיקון טכני נדרש
1. להתאים את workflow לקריאת JSON credentials הקיים **רק בתוך runner**, לכתוב זמנית את `~/.kaggle/kaggle.json` בהרשאות `600`, ולהשתמש במנגנון האימות הנתמך של Kaggle CLI.
2. לתקן את here-document ואת משתני `RUNNER_TEMP` בשלב האבחון.
3. לבצע תחילה בדיקת קריאה בלבד `kaggle kernels list`. אין ליצור Kernel או להקצות GPU לפני שהאימות הזה מצליח.
4. לאחר אימות, ליצור/להריץ את מחברת preflight הפרטית ולשמור רק דוח חומרה לא רגיש כ-artifact.
5. אין להתחיל SFT/LoRA או לשנות משקולות עד ששער האיכות העיוור ואישור הפרויקט הנפרד יעברו.

### שערים מחייבים
- `project_training_run_authorized=false`
- `blind_quality_gate_passed=false`
- `gpu_training_ready=false`
- `training_started=false`
- `model_weights_changed=false`

### שמירת גבולות
- כל העבודה בענף המחקר `torah-lab-stage-c` בלבד.
- אין שינוי ב-`main`, אין שינוי בייצור ואין מיזוג PR ללא אישור מפורש.
- אין לשמור token או פרטי סוד בקוד, במסמך, ב-artifact או בפלט workflow.
- ה-secret אינו מאומת עד שהפקודה לקריאת רשימת Kernels מצליחה.

### קישורים
- [תיעוד גשר Kaggle](./kaggle/KAGGLE_FREE_GPU_BRIDGE_2026-12-29.md)
- [בדיקת Kaggle run #4](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52399346620)
- [ענף המחקר](https://github.com/kerenliron123-collab/GemachStationBuild/tree/torah-lab-stage-c)


### תיקון גשר Kaggle — 29 בדצמבר, המשך
- נבדק קובץ ה-workflow עצמו ונמצאו בו שתי בעיות נוספות: טיפול לא נכון במפתח JSON מסוג kaggle.json, ושגיאות escaping במשתני shell ובתו newline.
- תוקן workflow כך שיזהה JSON credentials או token גולמי, ייצור קובץ kaggle.json זמני בהרשאות 600 בתוך runner בלבד, יבצע קודם פקודת read-only `kaggle kernels list`, ויסיר את הקובץ הזמני ב-cleanup.
- התיקון נשמר בענף המחקר בשני commits: `2c66ef7` ו-`98f5b65`. ריצה חדשה על commit `98f5b65` נוצרה וממתינה/בתהליך: [Kaggle preflight run](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52466734677).
- בשלב הדיווח הזה עדיין אין תוצאה של אימות Kaggle, אין אישור GPU ואין אימון. יש להמתין לתוצאת הריצה האחרונה; אין להסתמך על הריצה הישנה שהשתמשה ב-workflow הפגום.


### תיקון סטטוס לאחר בדיקת Actions — 29 בדצמבר 2026
- נבדקו מחדש ריצות #6 [52466716403](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52466716403) ו-#7 [52466734677](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52466734677). שתיהן הסתיימו ב-failure בשלב `Configure Kaggle CLI credentials securely`; שלבי יצירת Kernel והרצת GPU דולגו.
- ביומן ריצה #7 אושר שקריאת ה-secret כ-JSON ויצירת `kaggle.json` הזמני הצליחו; לאחר מכן `kaggle kernels list --mine --page-size 1 --csv` החזירה exit code 1. לא הופיעה הודעת שגיאה מספקת כדי לאשר אם מדובר באישורים לא תקפים או בהגדרת CLI.
- בבדיקת קובץ ה-workflow נמצא חשד קונקרטי נוסף: תנאי Bash שנועד לזהות JSON ולבצע `unset KAGGLE_API_TOKEN` כתוב עם escaping שגוי (`\\{*`), ולכן כנראה אינו מזהה ערך JSON שמתחיל ב-`{`. זהו גורם אפשרי לכשל, אך טרם הוכח שהוא הסיבה היחידה.
- אבטחת הקובץ הזמני נשמרה: הוא נוצר בתוך runner בהרשאות `600` ונמחק בשלב cleanup. תוכן ה-secret לא הודפס.
- נכון לעדכון זה: אין אימות API מוצלח, אין Kernel שנוצר, אין GPU שהוקצה ואין דוח חומרה. לא התחיל אימון ולא השתנו משקולות.
- הצעד הבא: לתקן את זיהוי JSON בסביבת Bash ולהוסיף לכידת stderr לא רגישה של פקודת האימות; להריץ מחדש רק את בדיקת read-only. לא להפעיל GPU לפני שהאימות עובר.


### חלוקת עבודה לשני צ'אטים במקביל — 29 בדצמבר 2026
- הוגדרו שני מסלולים מופרדים כדי להרחיב מחקר במקביל להתקדמות מעשית:
  - מסלול רוחבי: ענף `torah-lab-horizontal-research`, תיקייה `lab/research_horizontal/`; מחקר ממוקד של מאגרים/רישיונות, שיטות למידה, חלופות ארכיטקטורה, GPU והערכה. אינו משנה קוד אימון, workflow, נתונים או דוחות התקדמות מרכזיים.
  - מסלול אורכי: ענף `torah-lab-stage-c`; בעלות על תיקון Kaggle authentication, GPU preflight, הרשאות אימון, שער איכות עיוור והכנת אימון מורשה. הוא בלבד מעדכן את PROJECT_PROGRESS ואת HANDOFF.
- נוצר מסמך תיאום: [PARALLEL_WORK_PLAN_2026-12-29.md](./PARALLEL_WORK_PLAN_2026-12-29.md).
- נוצר מסמך משימה לצ'אט הרוחבי: [HORIZONTAL_RESEARCH_MANDATE_2026-12-29.md](../research_horizontal/HORIZONTAL_RESEARCH_MANDATE_2026-12-29.md) בענף `torah-lab-horizontal-research`.
- אין מיזוג אוטומטי בין הענפים. צ'אט האורכי יבחן ממצאים ורק אז יחליט מה לאמץ. אין שינוי ב-main או בייצור.


### הוספת מסלול שלישי — מאגרים וייעול תהליכים — 29 בדצמבר 2026
- נוספה חלוקה לשלושה צ'אטים בעלי תחומי אחריות נפרדים:
  - צ'אט א' רוחבי: שיטות למידה, מודלים/ארכיטקטורות, GPU והערכה; אינו אחראי על קטלוג מאגרים או ניתוח אופטימיזציה של תהליכי GitHub.
  - צ'אט ג' מאגרים וייעול: ענף `torah-lab-repo-optimization`, תיקייה `lab/repository_optimization/`; מאתר מאגרי תורה/עברית/שמע, ספריות קוד וכלי עבודה, בודק איכות/מהדורות/ייחוס/רישוי, ומציע ייעול מדיד לתהליכי עבודה.
  - צ'אט ב' אורכי: ממשיך ב-`torah-lab-stage-c`, והוא היחיד שמעדכן את דוח ההתקדמות וה-HANDOFF המרכזיים ומחליט אם לאמץ הצעות.
- נוצר מסמך תיאום מעודכן: [PARALLEL_WORK_PLAN_2026-12-29.md](./PARALLEL_WORK_PLAN_2026-12-29.md).
- נוצר כתב משימה לצ'אט ג': [REPOSITORY_OPTIMIZATION_MANDATE_2026-12-29.md](../repository_optimization/REPOSITORY_OPTIMIZATION_MANDATE_2026-12-29.md) בענף השלישי.
- לא בוצע שינוי בקוד אימון, ב-workflows או ב-main; לא בוצע merge.
