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


## עדכון מסלול אורכי — מצב מאומת לאחר ריצות Kaggle #14–#25 — 29 בדצמבר 2026

### תמונת מצב עדכנית
- ההתקדמות הכוללת נשארת **43%**. הושלמו תיקון האימות, בניית מאגר Tanach.us, בדיקות תוכנה ומדידת baseline טכנית; אך GPU/CUDA/VRAM עדיין לא אומתו, שער ההערכה העיוורת סגור, והרשאת הפרויקט להרצת אימון אינה קיימת.
- **Kaggle authentication אומת בפועל**: בריצות #14 ואילך פקודת read-only `kaggle kernels list --mine --page-size 1 --csv` הסתיימה בהצלחה. מקור הכשל המקורי בריצות #6/#7 היה קדימות של משתנה `KAGGLE_API_TOKEN` שהכיל מסמך JSON, במקום שימוש ב-`kaggle.json`. ה-workflow תוקן כך שה-JSON נשאר בקובץ זמני בהרשאות מצומצמות, אין הדפסת סודות, והקובץ נמחק ב-cleanup.
- יתרת Kaggle GPU אומתה: **30.00 שעות זמינות**, שימוש 0.00h בעת הבדיקה, רענון מכסה 2 בינואר 2027. זו מכסה מדווחת בלבד, לא הוכחה להקצאת GPU.
- בריצה #18 Kaggle אישר במטא-נתונים `enable_gpu=true` ו-`machine_shape=NvidiaTeslaT4`, אך סביבת המחברת סיפקה `torch 2.11.0+cpu`, ללא CUDA וללא GPU device. הריצה נכשלה לפני דוח חומרה.
- בריצה #21 שמירה חדשה ב-`--no-run` נכשלה עם 409 עקב אי-התאמה בין ה-slug לכותרת. הכותרת תוקנה ל-`Torah Lab GPU Preflight Fresh`.
- בריצה #23 שמירת kernel פרטי חדש הצליחה. משיכת הקבצים החזירה בפועל `torah-lab-gpu-preflight-fresh.ipynb` ואת `kernel-metadata.json`; אומתו `enable_gpu=true`, `NvidiaTeslaT4`, `is_private=true`, ללא `docker_image` וללא `dockerImageVersionId`. Kaggle לא החזיר שדה `docker_image_pinning_type`; תנאי האימות עודכן כך שהיעדר שדה זה מתקבל רק כאשר לא קיים שום pin מפורש. הריצה עצרה לפני הקצאת GPU.
- ריצה #25 נוצרה על commit `ae45285b0670548e0dcdd46d8dc8c73ef7c6866b`; יש לבדוק את תוצאתה. היא אמורה לבצע שמירה, אימות מטא-נתונים, ורק אחר כך להפעיל את probe הקצר. אין להסיק הצלחת GPU לפני קבלת דוח `gpu-preflight.json` שמוכיח CUDA, שם GPU, מספר התקנים ו-VRAM.

### הישגים מאומתים במסלול SFT/LoRA
- מאגר Tanach.us UXLC 2.6 build 27.7 נבנה מחדש ואומת בריצה #13: **46,426 דוגמאות** — 37,190 train, 4,774 validation, 4,462 test. החלוקה נעשתה לפי קבוצות מקור ויעדי XML כדי למנוע זליגה בין מחיצות.
- ארטיפקט מסירה חדש כולל **train + validation בלבד**, ולא מכיל את טקסט test: [Artifact 18123181426](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52469696135/artifacts/18123181426). גודל 3,737,694 בתים; digest: `sha256:6e879d33d3f08733972132637d85d5a2917af2174a10f8dd5d449c753ddbc577`.
- ה-preflight של המאמן הסתיים ב-`sft_training_preflight_passed`; גיבובי הקבצים, provenance, הייחוס, הרשאת המפרסם והפרדת test אומתו. פלט ה-CI מאשר `test_split_read_for_training=false`, `project_training_run_authorized=false`, `training_started=false`, `model_weights_changed=false`.
- בדיקות DictaLM software/model metadata preflight בריצה #6 הצליחו: הותקנו התלויות הנעולות, נבדקו חוזי API של TRL/PEFT ונבדקו metadata של DictaLM בלבד; לא נטענו משקולות ולא התחיל אימון.
- נוסף למאמן `train_dictalm_lora.py` baseline של validation loss **לפני** צעד optimizer ראשון, באותה מחיצת validation ובאותו מודל/adapter zero-delta מאומת. לאחר האימון, אם יאושר בעתיד, יישמרו trained validation loss, delta והאם ה-loss השתפר; הדוח מסמן במפורש שמדובר במדד טכני ולא במדד איכות עיוור/אנושי.
- ריצת בדיקות המעבדה #420 עברה לאחר השינוי: **263 בדיקות Python עברו**. ריצת בניית המאגר/preflight #13 עברה אף היא.

### זכויות מקור — הפרדה מחייבת בין סוגי אישור
- Tanach.us Inc. העניק הרשאת מפרסם מפורשת למקורות התנ"ך המדויקים במאגר UXLC 2.6 build 27.7, בכפוף להיקף ולייחוס המוגדרים. רישום המקור מאמת 39 קובצי ספר, 929 פרקים ו-23,213 פסוקים. הרשאת המפרסם כוללת שימוש SFT/LoRA ועדכון משקולות בהיקף המפורט, אך **אינה הרשאת הפרויקט להתחיל ריצה**.
- קיימת הרשאת משתמש להכנת מאגר Tanach.us; אין להסיק ממנה אישור לביצוע אימון.
- ביומן `human_approvals.jsonl` קיימות 21 החלטות לשימור נוסח מדויק בלבד; **אפס מהן כוללות הרשאת אימון משקולות**. אין להסב `exact_source_preservation_only` להרשאת אימון או לזכות שליפה.
- בתור זכויות SFT הפעיל נותרו 14 מועמדים עם התאמות מקור מדויקות ל-train/validation; **14/14 ממתינים להחלטה נפרדת ומגובה-אסמכתה, 0 כשירים כרגע**. שתי רשומות מוחרגות נשארות מחוץ למסלול הפעיל.
- בקובץ מקורות הזיכרון קיים מקור אחד עם היתר שליפה מוגבל, אך `sft_eligible=false`, `lora_eligible=false` ו-`model_weights_update_allowed=false`. הוא אינו פותח את שער האימון.
- מצב שערי זכויות: `project_training_run_authorized=false`; אין אישור להרצת אימון לכלל המאגר ואין אישור אוטומטי ממקור אחד לכל מקור אחר.

### הערכה עיוורת והפרדת test
- התוצאה האנושית הקודמת כוללת 2 מקורות מזווגים בלבד, 4 דירוגים ומעריך יחיד. במדגם זה ציון האיכות של memory היה נמוך מה-baseline ב-0.6667; רווח סמך bootstrap 95% להפרש היה `[-1.3333, 0]`. סטטוס: `insufficient_paired_sources`; אין אות חיובי מוכח.
- שער האיכות מחייב לפחות 20 מקורות מזווגים, שיפור חיובי, וגבול תחתון של רווח סמך 95% מעל אפס. השער לא עבר.
- אין להשתמש ב-test הקיים כהערכה עיוורת סודית: טקסט המקור וה-builder פומביים. התוכן הוסר מארטיפקט ציבורי, והארטיפקט המוקדם נמחק, אך זה אינו הופך את התוכן לסודי. לפני הערכת איכות סופית יש ליצור holdout חדש ומוגן/מוצפן ולהפריד את מפתחו.
- כלי ההצפנה לדף מעריך פרטי כבר קיים בענף, אך אינו מייצר מקורות מותרים חדשים ואינו מחליף דירוגים אנושיים.

### שערים מחייבים — נכון לעדכון זה
- `project_training_run_authorized=false`
- `blind_quality_gate_passed=false`
- `gpu_training_ready=false` — ממתין לדוח חומרה עם CUDA ו-VRAM אמיתיים.
- `training_started=false`
- `model_weights_changed=false`
- אין לקרוא מחיצת test או מפתח תשובות במהלך preflight/אימון.
- לא נערך שינוי ב-main או בייצור; לא מוזג PR; לא הורצו מחדש run72/run74.

### צעדים הבאים
1. לבדוק את ריצה #25 ואת הדוח בפועל. אם CUDA עדיין חסר לאחר אימות המטא-נתונים הנקיים, לעצור ניסיונות Kaggle נוספים ולתעד חסם provisioning/סביבת הריצה במקום לבצע ניסיונות עיוורים.
2. לפתוח החלטות זכויות נפרדות לכל אחד מ-14 מקורות ההכשרה; אישור חייב לציין scope, מהדורה, hash ובסיס זכות.
3. לאסוף לפחות 20 זוגות הערכה ממקורות שמותר להשתמש בהם, להכין holdout פרטי חדש ולהפעיל דירוג עיוור; אין לטעון שיפור בלי CI תחתון חיובי.
4. לשמור את `project_training_run_authorized=false` עד אישור מפורש נפרד. רק לאחר מעבר GPU, איכות, זכויות ואישור פרויקט, ניתן יהיה לבצע SFT/LoRA ולמדוד לפני/אחרי.

קישורים: [Kaggle run #18](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52468803769), [Kaggle run #23](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52469680401), [Kaggle run #25](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52469910629), [מעבדת בדיקות #420](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52469696126), [בניית מאגר ו-preflight #13](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52469696135).


### תיקון מצב לאחר ריצות Kaggle #25–#26 — 29 בדצמבר 2026
- ריצה #25 [52469910629](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52469910629) עברה: read-only auth, בדיקת מכסה, שמירת Kernel פרטי חדש ללא הרצה ואימות חוזר של המטא-נתונים. המטא-נתונים אישרו `enable_gpu=true`, ‏`NvidiaTeslaT4`, ‏`is_private=true`, ללא `docker_image` וללא `dockerImageVersionId`. שלב ההרצה נדחה על ידי Kaggle עם `Maximum batch CPU session count of 1 reached`. לא הופק דוח CUDA/VRAM.
- ריצה #26 [52470146924](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52470146924) הוסיפה בדיקת סשנים בבעלות החשבון, בקריאה בלבד. נמצאו 2 kernels לבדיקה, אחד מהם — ה-Kernel החדש `torah-lab-gpu-preflight-fresh` — סומן פעיל/בתור. לכן שלב GPU push דולג. אין כרגע ראיה שהוקצה GPU; יש להימנע מהרצת סשן נוסף עד שהמצב יתנקה.
- מסקנה מעודכנת: Kaggle authentication מאומת; מכסה מדווחת 30.00h; הגדרת מאיץ נשמרת נכון; **ביצוע GPU בפועל עדיין חסום על ידי סשן פעיל/מגבלת batch CPU session**. אין לסמן `gpu_training_ready=true`.
- נוצר רישום פרטני חדש: [TRAINING_RIGHTS_PER_SOURCE_STATUS_2026-12-29.md](../training_data/TRAINING_RIGHTS_PER_SOURCE_STATUS_2026-12-29.md). הוא מפרט את 14 מקורות ה-SFT הפעילים, מזהה, מראה מקום, מהדורה, רישיון, SHA-256 והחלטת האימון החסרה לכל אחד.
- פילוח הרשומות הפעילות: 5 תנ״ך CC-BY-SA, 4 בבלי CC-BY-SA, 4 ירושלמי CC-BY, 1 שולחן ערוך אורח חיים Public Domain. בכל 14 הרשומות קיים רק scope של שימור נוסח מדויק; **0/14 קיבלו הרשאת אימון**. ארבע רשומות רמב״ם אינן בתחום המחזור הנוכחי; שתי רשומות הוחרגו לפי בקשת המשתמש; רשומת ברכות ב׳ ע״א אינה שלמה דיה להיכלל בתור.
- תור 44 מועמדי ה-Public Domain נפרד מתור 14 הרשומות. גם בו 0 הרשאות אימון; חושן משפט למברג 1898 חסום בשל סתירת זכויות, ואורח חיים/יורה דעה עדיין ממתינים לאימות סריקה/מהדורה/שכבות.
- ריצת מעבדת הבדיקות #420 נשארת הצלחה: 263 בדיקות Python עברו. בניית מאגר Tanach.us ו-preflight #13 נשארו הצלחה. אף אחת מהריצות הללו לא פתחה את שער האימון.
- שערים: `project_training_run_authorized=false`, `blind_quality_gate_passed=false`, `gpu_training_ready=false`, `training_started=false`, `model_weights_changed=false`.
- הצעד הבא: לבצע בדיקת סטטוס read-only של ה-Kernel הקיים בלבד; אין לשלוח GPU push כל עוד הוא מסומן פעיל/בתור. במקביל, יש להשלים החלטות זכויות נפרדות לכל אחת מ-14 הרשומות ולהכין holdout עיוור פרטי חדש. אין להשתמש במבחן הציבורי הקיים כהוכחה עיוורת.


### עדכון סופי למסלול האורכי — ריצות Kaggle #28–#31, קריאת metadata וזכויות — 29 בדצמבר 2026

#### Kaggle: האימות נפתר; הקצאת GPU עדיין נכשלת
- read-only authentication אומת בהצלחה שוב ושוב, לרבות בריצה #36 של בדיקת זכויות ובהרצות Kaggle #28–#31. אין עוד חסם authentication.
- מכסת GPU נמדדה ב-API כ-30.00h זמינות; זהו נתון מכסה מדווח ולא הוכחה להקצאה פיזית.
- בריצה #28 `52471209621`, ההרצה התקדמה מ-QUEUED ל-RUNNING ואז ERROR. דוח הלוג: `torch 2.11.0+cpu`, `torch_cuda_build=null`, `cuda_available=false`, `gpu_device_count=0`, `nvidia_smi_output=FileNotFoundError`; סביבת הריצה הייתה `gcr.io/kaggle-images/python@sha256:7de5e1496c568335455c8bb1f86f5c36f0591e87e92e9aa9f0eefcd07f227c66` (תמונת CPU).
- בריצה #30 `52472167588` הוסר שלב `--no-run` ונוצר slug פרטי חדש שהוגש ישירות עם `--accelerator NvidiaTeslaT4`. גם אז השרת שמר `docker_image` של CPU. בדיקת read-only ריצה #5 `52472542234` החזירה: `enable_gpu=true`, `machine_shape=NvidiaTeslaT4`, אך `docker_image=gcr.io/kaggle-images/python@sha256:7de5...`; שדות notebook accelerator לא הוחזרו.
- בריצה #31 `52472679645` נבדקה גם תמונת GPU המוצהרת של Kaggle, `gcr.io/kaggle-gpu-images/python`, כ-`docker_image` מפורש. בקשת ההרצה נשלחה בהצלחה אך ההרצה שוב קיבלה תמונת CPU זהה, `torch 2.11.0+cpu`, ללא CUDA וללא התקן NVIDIA.
- בדיקת read-only ריצה #6 `52472866255` אישרה שהשרת שמר עבור ה-slug `torah-lab-gpu-preflight-gpu-image` את `docker_image=gcr.io/kaggle-images/python@sha256:7de5...`, למרות שבקשת היצירה כללה את תמונת ה-GPU. היא גם אישרה ששני Kernels קודמים נמצאים במצב ERROR ולא נותרו סשנים פעילים/בתור.
- קוד ה-CLI של Kaggle נבדק: `kaggle kernels push --accelerator NvidiaTeslaT4` ממפה את המאיץ ל-`machine_shape`; בנוסף הוא מעביר `enable_gpu` מהמטא-נתונים ואת `docker_image` שסופק. שלושת הערכים נשלחו כמצופה, אך השרת החזיר/הריץ תמונת CPU. תמונת ה-GPU הרשמית אכן קיימת לפי Kaggle Docker README, אך השרת לא השאיר אותה בגרסה שנוצרה.
- **החלטה תפעולית:** לא להריץ עוד ניסיונות GPU אוטומטיים או להחליף תמונות בניחוש. חסם האימות והסשנים נפתר; חסם ה-provisioning/בחירת סביבת GPU הוא כעת בצד Kaggle או בהגדרה/זכאות החשבון. נדרשת בדיקה ידנית ב-Kaggle Notebook UI של Accelerator/Environment preferences או בירור עם Kaggle לפני ניסיון נוסף. עד אז `gpu_training_ready=false`.
- אין דוח `gpu-preflight.json`; לא אומתו CUDA, דגם GPU בפועל או VRAM.

קישורים: [GPU preflight #28](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52471209621), [GPU preflight #30](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52472167588), [GPU preflight #31](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52472679645), [metadata read-only #6](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52472866255).

#### זכויות אימון: החלטות פרטניות נוצרו ואומתו ב-CI
- נוצר `lab/training_data/training_rights_decisions.jsonl` עם 14 רשומות החלטה, כל אחת מקושרת ל-source_id, מראה מקום, מהדורה, רישיון ו-SHA-256 המדויק; לכל 14 הערך `decision=pending`, `training_authorized=false`, וה-scope הנוכחי נשאר `exact_source_preservation_only`.
- מסמך המקביל `lab/training_data/TRAINING_RIGHTS_PER_SOURCE_STATUS_2026-12-29.md` מפרט את אותן 14 הרשומות: 5 תנ״ך, 4 בבלי, 4 ירושלמי, 1 שולחן ערוך.
- CI ריצה #36 `52471405678` עברה: `rights_review_submissions_validated`, ‏14 pending, ‏0 training-authorized. Preflight המאמן מצא 14 התאמות מקור, 14 ממתינות לזכויות אימון, 0 קבוצות מקור ייחודיות זכאיות; לכן `dataset_prepared=false`, `training_started=false`, `model_weights_changed=false`. לא נקראה מחיצת test ולא נוצר dataset חלקי.
- Artifact חבילת בדיקת זכויות: [18124201784](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52471405678/artifacts/18124201784); artifact אבחון SFT: [18123947372](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52471405678/artifacts/18123947372).
- אין להסב אף אישור שימור נוסח להרשאת אימון. נדרשת החלטה נפרדת לכל מקור, עם בסיס זכות, רישיון/גרסה, היקף שימוש, מזהה מקור ו-hash.

#### מה נותר נכון
- Tanach.us UXLC: 46,426 דוגמאות (37,190 train; 4,774 validation; 4,462 test); ארטיפקט train+validation בלבד, digest מתועד; preflight עבר אך אישור הפרויקט להרצת אימון נשאר false.
- ה-baseline הטכני של validation loss נוסף למאמן לפני optimizer step; 263 בדיקות Python עברו ב-run #420 `52469696126`.
- שער blind quality עדיין נכשל: רק 2 זוגות קודמים, 4 דירוגים, מעריך יחיד, delta ‏-0.6667 ו-CI 95% ‏[-1.3333, 0]. דרושים לפחות 20 זוגות וגבול תחתון חיובי. נדרש holdout פרטי חדש; המבחן הציבורי הקיים אינו סודי.
- אין אימון, אין טעינת משקולות לאימון, אין שינוי משקולות, אין קריאת test או מפתח תשובות, אין שינוי main/ייצור ואין מיזוג PR. לא להריץ run72/run74.

#### שערים
```
training_authorized_sources       = 0
project_training_run_authorized   = false
blind_quality_gate_passed         = false
gpu_training_ready                = false
training_started                  = false
model_weights_changed             = false
```

הצעד הבא אינו GPU push נוסף: בדיקת Accelerator ו-Environment Preferences בממשק Kaggle / בירור עם Kaggle לגבי העובדה שהשרת מחליף גם בקשת תמונת GPU לתמונת CPU. במקביל אפשר להמשיך רק בהשלמת החלטות הזכויות הנפרדות ובהכנת סביבת blind evaluation בלי לפתוח test או להשתמש במקור שטרם אושר להערכה.


## עדכון המשך — הפרדת הרשאת שליפה, אבטחת Blind והשהיית Smoke — 29 בדצמבר 2026

### תיקון מהותי בגבולות ההרשאה
- התגלה שהמריץ הרב־מקורי הישן בחר את כל 21 אישורי `exact_source_preservation` כאילו הם גם הרשאות להזרקת מקור לזיכרון. זה ערבב בין אישור שימור נוסח לבין היתר שליפה בזמן ריצה.
- התיקון הושלם ב-`run_approved_memory_experiment.py`, ב-`run_repeated_approved_memory_experiment.py` וב-`run_multi_source_memory_experiment.py`: מריץ זיכרון מחייב כעת קובץ הרשאות נפרד `runtime_memory_permissions.jsonl`, ובודק התאמה מלאה של approval_id, source_id, SHA-256, היקף `read_only_exact_source_retrieval`, ומצב מפורש של `sft_eligible=false`, `lora_eligible=false`, `model_rewrite_allowed=false`, `model_weights_update_allowed=false`.
- קיים כרגע **מקור אחד בלבד** ברישום השליפה: שולחן ערוך, אורח חיים קי״ז:ד׳, מהדורת Maginei Eretz, למברג 1893, Public Domain לפי הרישום המדויק. הרשאתו מוגבלת לשליפה מדויקת לקריאה בלבד. אין ממנה הרשאת פרפרזה, SFT, LoRA או עדכון משקולות.
- הרשומה מקושרת ל-`approved_pd_source_memory_data.js` באמצעות Git blob SHA מאומת `ce0f55b05176881fdbaf9043779c99ab72849491`; ה-CI של ה-smoke העתידי בודק שהגיבוב והמקור עדיין תואמים.
- הוספתי לכל דו״ח ניסוי רב־מקורי רשימת `runtime_retrieval_permissions` עם מזהה ההרשאה, המקור וההיקף, בלי לכלול את טקסט ההרשאה או תוכן נוסף שלא נדרש.

### השלכה על שער ההערכה העיוורת
- שער איכות כללי עדיין מחייב לפחות 20 זוגות מקורות מזווגים וגבול תחתון חיובי ברווח סמך 95%.
- כרגע יש **מקור אחד בלבד** שמורשה לשליפה לזיכרון בזמן ריצה. לכן אי אפשר עדיין להפיק 20 זוגות תקינים; נדרשות הרשאות שליפה נפרדות למקורות נוספים, ורק לאחר אימותן ניתן לצרף אותם לניסוי.
- 21 אישורי שימור הנוסח אינם נספרים כמקורות מורשים לזיכרון. 14 החלטות זכויות SFT נשארו בנפרד: 14 pending, 0 הרשאות אימון. אין להסיק מהרשאת שליפה על היתר אימון.

### בדיקות תוכנה ואבטחה — תוצאות מאומתות
- בדיקת המעבדה #423 [52513059202](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52513059202) עברה: **274 בדיקות Python** וכן בדיקות Node/source-bridge.
- בדיקת אבטחת Blind #30 [52513524308](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52513524308) עברה: **16 בדיקות**. ביניהן הצפנת דף, אימות HMAC, פענוח WebCrypto, הצפנת מפתח מיפוי עם הקשר נפרד, דחיית סיסמה שגויה ודחיית שינוי ciphertext.
- דף המעריך ומפתח המיפוי מועלים, כאשר ה-smoke יופעל בעתיד, כארטיפקטים נפרדים ומוצפנים. אין עוד שלב שמעלה HTML גלוי או מפתח מיפוי גלוי.
- נדרשים שני GitHub Actions secrets נפרדים: `TORAH_BLIND_REVIEWER_PASSPHRASE` ו-`TORAH_BLIND_MAPPING_PASSPHRASE`. ה-workflow בודק ששניהם קיימים ושונים; ללא שניהם הוא מוחק את קובצי ה-plaintext ולא מעלה דבר. עדיין לא אומת שה-secrets הוגדרו בפועל במאגר.

### הגנה על הרצת Smoke קיימת
- ה-workflow `torah-dictalm-sentence-smoke.yml` כובה זמנית עם `if: false` ברמת ה-job והוגדר `cancel-in-progress: true`. הסיבה: הגרסה הישנה יכלה להעלות עמוד מעריך גלוי לפני שההצפנה הושלמה.
- ריצה #79 [52512395093](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52512395093) בוטלה לפני שלב יצירת חבילת Blind והעלאתה. ריצות ההמשך #80–#83 סומנו `skipped`; לא התחיל Smoke חדש.
- הארטיפקט היחיד של #79 הוא `dicta-two-round-memory-smoke` [18141147555](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52512395093). נבדק מבנה ה-ZIP בלבד: יומן שרת, קובץ console JSON ריק ו-SQLite. ב-SQLite נמצאו 3 רשומות source_groups ו-0 sentence_variants; לא נפתחו ערכי טקסט ולא נפתחו test או מפתח תשובות. לא נמצא בארטיפקט דף Blind או מפתח מיפוי. הארטיפקט אינו holdout פרטי ואינו הוכחת איכות.
- ה-SMOKE יישאר כבוי עד שיש 20 מקורות עם הרשאת שליפה נפרדת, עדכוני workflow מוצפנים, ובדיקת סודות התהליך. הוספת encryption workflow הושלמה בקוד; ההפעלה המעשית עדיין אינה מאושרת.

### שערים נוכחיים
```
runtime_retrieval_authorized_sources = 1
training_authorized_sources          = 0
project_training_run_authorized      = false
blind_quality_gate_passed            = false
gpu_training_ready                   = false
training_started                     = false
model_weights_changed                = false
```

### הצעד הבא
1. להשלים הרשאות שליפה נפרדות ומדויקות למקורות נוספים; אין להסב אישורי שימור נוסח להיתרי שליפה.
2. להגיע לפחות ל-20 מקורות מזווגים שמותרים לשליפה ולבדוק holdout פרטי חדש, כשהמיפוי נשאר מוצפן ונפרד.
3. לבדוק ידנית ב-Kaggle את Accelerator/Environment Preferences לפני ניסיון GPU נוסף; אין לבצע push נוסף עד לפתרון החלפת תמונת GPU לתמונת CPU.
4. להמשיך לקבל החלטות אימון נפרדות לכל מקור; כרגע 0 מתוך 14 זכאים. אין אימון או שינוי משקולות.


## עדכון בדיקת שרשרת הרשאות שליפה ו-CI מהיר — 29 בדצמבר 2026

### מה נוסף ואומת
- נוסף `validate_runtime_memory_permissions.py`: בדיקה מקומית ומהירה של הקשר בין `human_approvals.jsonl`, `runtime_memory_permissions.jsonl` ו-`approved_pd_source_memory_data.js`.
- הבדיקה דורשת אישור מקור מפורש בהיקף `exact_source_preservation_only`, התאמה של מזהה המקור והאישור, העתק מדויק, SHA-256 זהה, בדיקות מקור מלאות, והסכמה מפורשת בהיקף המדויק.
- נבדק גם שהרשאת השליפה מוגבלת ל-`read_only_exact_source_retrieval`, שכל דגלי SFT/LoRA/שכתוב/עדכון משקולות נשארים false, שקובץ ה-JS מכיל בדיוק את אותם אישורים, וש-Git blob SHA שמור ברשומה תואם לבייטים בפועל של קובץ ה-JS.
- נוספו 7 בדיקות ממוקדות: שרשרת תקינה, חסימת דגלי אימון/שכתוב, SHA ישן, SHA מקור שגוי, אי-התאמת טקסט ב-JS, הרשאה כפולה, ובדיקת רישום המאגר בפועל.
- ה-workflow המהיר `torah-sentence-learning-lab.yml` מפעיל כעת את הבדיקה המעשית לפני חבילת בדיקות Python. לא נוספה תלות במודל, ב-GPU, ברשת או ב-holdout.

### תוצאת CI מאומתת
- ריצת [Torah sentence learning lab validation #52583076648](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52583076648) עברה בהצלחה על commit `79447f1a62cadf7f39b59dd98599bb3820ba57f1`.
- שלב בדיקת שרשרת ההרשאות עבר: `status=validated`, מקור אחד מורשה לשליפה, ו-`training_authorized_sources_from_this_registry=0`.
- בדיקות Python עברו: **283/283** ב-13.116 שניות. בדיקות Node/source-bridge עברו גם הן.
- אין כאן אישור חדש, הרחבת הרשאה או הפעלת מודל. הבדיקה רק מוודאת שהרשומות והקבצים המחוברים אליהן עקביים.

### שערים — ללא שינוי
```
runtime_retrieval_authorized_sources = 1
training_authorized_sources          = 0
project_training_run_authorized      = false
blind_quality_gate_passed            = false
gpu_training_ready                   = false
training_started                     = false
model_weights_changed                = false
```
- ה-smoke הכבד נשאר כבוי. לא הופעל inference, לא נקראו test/holdout או מפתח תשובות, לא בוצע אימון ולא השתנו משקולות.
- אחוז ההתקדמות הכולל נשאר **43%**; בדיקת CI ותיקוף הרשאות משפרים אמינות ובטיחות, אך אינם פותרים את חסמי 20 המקורות, blind quality או GPU.
- כל השינויים בענף `torah-lab-stage-c` בלבד; אין שינוי ב-`main` או בייצור ואין מיזוג.


## עדכון: חבילת בקשות להרשאת שליפה נפרדת — 29 בדצמבר 2026

### תוצאה מאומתת
- נוסף `build_runtime_retrieval_permission_requests.py`, שמייצר בקשות נפרדות לשליפה לקריאה בלבד מתוך אישורי שימור נוסח קיימים — רק כאשר גיבוב המקור, העתק מדויק, הסכמה קיימת, חמש בדיקות המקור, אסמכתאות מהדורה/רישיון/ייחוס וכתובות המקור מלאים ותואמים.
- נוסף `test_build_runtime_retrieval_permission_requests.py`: בדיקת בקשות pending, שמירת גבולות SFT, זיהוי חפיפה למבחן ציבורי לפי SHA-256 של הטקסט, מניעת שכפול הרשאה קיימת, חסימת SHA שגוי/הסכמה חסרה ודחיית approval_id כפול.
- נוצר מסמך הסבר [RUNTIME_RETRIEVAL_PERMISSION_REVIEW_GUIDE_2026-12-29.md](./RUNTIME_RETRIEVAL_PERMISSION_REVIEW_GUIDE_2026-12-29.md).
- ה-workflow המהיר מפיק ומעלה ארטיפקט `torah-runtime-retrieval-permission-request-packet` ובודק שכל בקשה נשארת pending, ללא הרשאת שליפה/אימון או שינוי משקולות.
- ריצת [CI #52584395171](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52584395171) עברה: **290 בדיקות Python** ב-9.171 שניות ובדיקות Node/source-bridge תקינות.
- ארטיפקט הבקשות: [18169993784](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52584395171). הוא כולל JSONL ותקציר בלבד, ללא טקסט המקורות המלא.

### תוצאת מיון 21 אישורי המקור
- **19 בקשות נוספות** נוצרו, כולן `pending_user_decision` ו-`runtime_retrieval_allowed=false`.
- חלוקה: תנ״ך 6, בבלי 4, ירושלמי 4, רמב״ם 4, שולחן ערוך 1.
- הרשאת השליפה הקיימת (שו״ע אורח חיים קי״ז:ד׳) לא שוכפלה.
- רשומת ברכות ב׳ ע״א, משנה, נשארה בחוץ משום שחסרים בה נתוני גיבוב/הסכמה/ראיות מלאים.
- שתי ההחרגות הקיימות (בראשית א׳:א׳ וחושן משפט שפ״ח:ג׳) מוגדרות במפורש כהחרגות SFT בלבד. הן נשארות מוחרגות מאימון; הן נכללו בבקשות השליפה בלבד, ללא היתר בפועל.
- בראשית א׳:ג׳ זוהתה לפי SHA-256 כחופפת למבחן ציבורי. הבקשה נשארת ממתינה, אך המקור מסומן `public_test_overlap=true` ואינו יכול להיחשב holdout פרטי. כל 19 הבקשות מסומנות `private_blind_holdout_eligible=false`.

### משמעות לשערים
- החבילה אינה יוצרת הרשאת שליפה. נדרשת החלטה מפורשת ונפרדת לכל `approval_id` לפני הוספת הרשאה ל-`runtime_memory_permissions.jsonl`.
- כעת יש 1 מקור מורשה לשליפה ועוד 19 בקשות ממתינות; אין עדיין 20 מקורות מורשים.
- לא נוצר holdout פרטי חדש ולא נאספו דירוגי Blind. לא ניתן להשתמש בבקשות אלה כתחליף ל-holdout נפרד.
- מצב הפרויקט נשאר: 0 מקורות מורשים לאימון; הרשאת ריצת אימון false; שער איכות Blind false; GPU false; אימון לא התחיל; משקולות לא השתנו. אחוז ההתקדמות הכולל נשאר **43%**.
- ה-smoke הכבד נשאר כבוי. לא בוצע inference, לא נפתח test/answer key, לא בוצע אימון ולא השתנו משקולות.
- השינויים נשמרו בענף `torah-lab-stage-c` בלבד. אין שינוי ב-main או בייצור ואין מיזוג.


## עדכון קובע — אישור שליפה והפעלת 18 מקורות, עם חסם זכויות אחד — 29 בדצמבר 2026

### החלטת המשתמש והיקפה
- המשתמש אישר במפורש את 19 הבקשות שנוצרו להרשאת `read_only_exact_source_retrieval`, ביום 29.12.2026.
- האישור מוגבל לשליפת **הטקסט המדויק בלבד** כקלט לקריאה בלבד. הוא אינו כולל פרפרזה, שכתוב, אישור תוכן שנוצר, SFT, LoRA, אימון, עדכון משקולות או שימוש כ-holdout פרטי.
- לאחר בדיקת זכויות פרטנית, **18 מתוך 19 הבקשות הופעלו**. בקשת חושן משפט שפ״ח:ג׳ נשארה חסומה עקב סתירת זכויות מהותית, ולא הועברה למאגר השליפה.

### מצב המאגר הפעיל
- יש כעת **19 הרשאות שליפה פעילות בסך הכול**: הרשאה אחת קודמת לשולחן ערוך אורח חיים קי״ז:ד׳ ועוד 18 מקורות חדשים.
- חלוקה לפי תחום: תנ״ך 6, בבלי 4, ירושלמי 4, רמב״ם 4, שולחן ערוך 1.
- חלוקה לפי רישיון: CC-BY 4, CC-BY-SA 14, Public Domain 1.
- נוספה רשומה כללית `approved_runtime_source_memory_data.js`, המבדילה בין סוגי הרישיונות ושומרת לכל מקור את מראה המקום, המהדורה, הרישיון, הייחוס, ה-SHA-256, בדיקות המקור והראיות.
- `runtime_memory_permissions.jsonl` מכיל 19 רשומות פעילות, וכולן קשורות ל-Git blob SHA של קובץ המאגר. בדיקת ה-CI מאמתת התאמה מלאה בין ההרשאה, אישור שימור המקור, גיבוב המקור ורשומת ה-JavaScript.
- בכל 19 הרשומות: `sft_eligible=false`, `lora_eligible=false`, `model_rewrite_allowed=false`, `model_weights_update_allowed=false`, `private_blind_holdout_eligible=false`, `blind_evaluation_allowed=false`.

### חסם זכויות — חושן משפט שפ״ח:ג׳
- המקור המדויק: *Shulhan Arukh, Hoshen ha-Mishpat, Lemberg, 1898*, סעיף 388:3.
- נתוני גרסה מדויקים של Sefaria מציגים Public Domain, אבל רשומת הספרייה הלאומית המדויקת מתייחסת ל-`NNL_ALEPH990020977730205171` ומסומנת `copyright_restricted_no_license` / כפוף לזכויות יוצרים ללא רישיון שימוש.
- הרשומה מתארת כרך מורכב הכולל חומר נוסף/ביאורים; סריקה מדויקת, שכבת גוף הטקסט והפרדת שכבות הביאור לא אומתו.
- לכן המקור לא מופעל לשליפה. נוספה רשומת חסימה ב-`runtime_retrieval_permission_exclusions.jsonl` עם גיבוב המקור, נימוק וקישורי אסמכתאות. חסימה זו נפרדת מהחרגת המשתמש מ-SFT, אך שתי ההגבלות נשמרות.
- הסטטוס ישתנה רק לאחר בירור זכויות מתאים; אין להסיק מתווית Public Domain של גרסה אחת על כל רשומת ספר/מהדורה.

### מגבלות הערכה ושימור החרגות
- בראשית א׳:ג׳ קיבל הרשאת שליפה, אך חופף למבחן ציבורי קיים. הוא מסומן `public_test_overlap=true` ואינו מורשה כ-holdout פרטי או להערכה עיוורת. ה-CI סופר כעת גם חפיפות בקרב מקורות פעילים, ולא רק בקשות pending.
- בראשית א׳:א׳ נשאר מוחרג מאימון SFT לפי בקשת המשתמש, אף שאושר לשליפה לקריאה בלבד.
- ברכות ב׳ ע״א/משנה נשארה מחוץ למאגר הפעיל בשל רשומת אישור לא שלמה (גיבוב/הסכמה/אסמכתאות לא מלאים).
- כל 19 הרשאות השליפה אינן מעניקות הרשאה לערוך מבחן עיוור. לא נוצר holdout פרטי חדש ולא נאספו דירוגי Blind חדשים.

### תוצאות בדיקה מאומתות
- CI מהיר [#52590287579](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52590287579) עבר על commit `d77a2b5749a6e7faf223c53436861f1ea0faa277`:
  - בדיקת שרשרת הרשאות: `validated`, 19 הרשאות ו-19 רשומות מאגר.
  - בדיקות Python: **293/293**.
  - בדיקות Node: **95/95**.
  - תור ההרשאות: 19 קיימות ולא שוכפלו, 0 בקשות חדשות, חסם זכויות אחד, רשומת מקור אחת לא שלמה, וחפיפה פעילה אחת למבחן ציבורי.
- בדיקת חבילת הדפדפן והרצת Chromium [#52589503045](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52589503045) עברו: מקור Public Domain ומקור CC-BY-SA נשלפו; 19 רשומות במאגר; lookup עברי ואנגלי מדויק; העתקה מדויקת; העורך לא השתנה; אין ממשק עריכה נוסף; לא נוצר dataset ולא הופעל אימון.
- ארטיפקט חבילת הדפדפן: [18174455507](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52589503045/artifacts/18174455507).

### שערים נוכחיים
```
runtime_retrieval_authorized_sources = 19
runtime_retrieval_blocked_rights_sources = 1
runtime_retrieval_requests_pending = 0
incomplete_source_approvals = 1
training_authorized_sources          = 0
project_training_run_authorized      = false
blind_quality_gate_passed            = false
private_blind_holdout_created        = false
gpu_training_ready                   = false
training_started                     = false
model_weights_changed                = false
```
- ה-smoke הכבד של DictaLM נשאר כבוי. לא בוצעו inference, אימון, שינוי משקולות או קריאה לתוכן test/מפתח תשובות.
- ההתקדמות הכוללת נשארת **43%**; שליפת מקורות היא תשתית למנגנון זיכרון ולא הוכחת שיפור איכות.
- כל העדכונים בענף `torah-lab-stage-c` בלבד. אין שינוי ב-`main` או בייצור ואין מיזוג.


### מסלול הערכה עיוורת — הקמת הרשאות נפרדות ותור בקשות — 29 בדצמבר 2026
- נבנתה הפרדה קשיחה בין הרשאות שליפה מדויקת לבין הרשאות הערכה עיוורת. 19 הרשאות השליפה הקיימות אינן מועתקות ואינן משמשות להרשאת Blind.
- נוצר מאגר חדש blind_evaluation_source_permissions.json ובו permissions: []. אפס מקורות מורשים כעת להערכה עיוורת.
- נבנה תור נפרד blind_evaluation_source_permission_requests.jsonl הכולל 18 בקשות ממתינות בלבד להיקף private_blind_evaluation_only. כל בקשה כוללת source approval ID, מזהה מקור, מראה מקום, מהדורה, רישיון, SHA-256, קישורי מקור וייחוס ובדיקות מקור. אין בו טקסט מקור.
- פילוח 18 המועמדים: תנ״ך 5, בבלי 4, ירושלמי 4, רמב״ם 4, שולחן ערוך 1; רישיונות: CC-BY 4, CC-BY-SA 13, Public Domain 1.
- בראשית א׳:ג׳ הוחרג עקב חפיפה למבחן ציבורי. חושן משפט שפ״ח:ג׳ נותר חסום בשל סתירת זכויות; ברכות ב׳ ע״א/משנה נותרה מחוץ לתור בשל נתוני אישור חסרים.
- validate_blind_evaluation_permissions.py מאמת אישור משתמש נפרד, מזהה אישור נפרד מאישור שימור המקור, היקף מדויק, רישיון/מהדורה/ייחוס, SHA-256, חמש בדיקות מקור, והיעדר חפיפה ל-test ציבורי. הוא כופה runtime_retrieval_allowed=false, sft_eligible=false, lora_eligible=false, model_rewrite_allowed=false, model_weights_update_allowed=false.
- prepare_blind_review.py שונה כך שחבילת Blind לא תיווצר ללא רשומת אישור הערכה פרטנית לכל מקור. אישור שליפה בלבד נדחה. פרטי האישור נשמרים במפתח המיפוי הפרטי, ולא בדף המעריך.
- בדיקות אבטחה [#31](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52596605842) עברו: 23/23 בדיקות; מאמת ההרשאות אישר 0 מקורות מורשים ו-0 מקורות שניתן להכניס לחבילה.
- CI מעבדה [#447](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52596605880) עבר: 300/300 Python, 95/95 Node, וכן בדיקת שרשרת הרשאות ובניית תור הבקשות הקיים.
- Commit תיקון סופי: 3f5e5b238fac40aa7045732fd90d246260ae1ab9 בענף torah-lab-stage-c.
- לא נוצר holdout פרטי, לא הופקה חבילת A/B, לא נאספו דירוגים, לא הורץ inference, לא נקראו test/מפתח תשובות, ולא הופעל אימון או שינוי משקולות.

### מצב שערי הערכה מעודכן
runtime_retrieval_authorized_sources = 19
blind_evaluation_permission_requests_pending = 18
blind_evaluation_authorized_sources = 0
private_blind_holdout_created = false
blind_packet_created = false
blind_quality_gate_passed = false
training_authorized_sources = 0
project_training_run_authorized = false
gpu_training_ready = false
training_started = false
model_weights_changed = false

- ההתקדמות הכוללת נשארת 43%. הושלמה תשתית ההרשאות וה-gate, לא הוכח שיפור איכות.
- הצעד הבא: החלטה מפורשת ונפרדת של המשתמש לגבי בקשות ההערכה. רק מקורות שיקבלו אישור חדש יוכלו להשתתף ביצירת החבילה העיוורת.


### תיקון מלאי למניעת זיהום holdout — 29 בדצמבר 2026
- בבדיקה חוזרת של BLIND_REVIEW_RESULTS_2026-12-23.md נמצא שבראשית ל״א:ל״ט כבר שימש באחת מההשוואות העיוורות הקודמות. לכן הוא אינו נחשב מקור חדש ובלתי-חשוף ל-holdout.
- תור בקשות ההערכה עודכן מ-18 ל-17; בראשית ל״א:ל״ט הוסר ממנו.
- נוסף manifest חסימה blind_evaluation_source_exclusions.json ומאמת ההרשאות/בונה החבילה עודכנו לדחות מקור ששימש בעבר בהערכה עיוורת, גם אם תירשם עבורו הרשאה חדשה.
- הפילוח המתוקן: תנ״ך 4, בבלי 4, ירושלמי 4, רמב״ם 4, שולחן ערוך 1; CC-BY 4, CC-BY-SA 12, Public Domain 1.
- החרגות מ-holdout: בראשית א׳:ג׳ (חפיפה למבחן ציבורי) ובראשית ל״א:ל״ט (הערכה קודמת). חושן משפט שפ״ח:ג׳ חסום בזכויות וברכות ב׳ ע״א/משנה לא שלמה.
- מצב מתוקן: 17 בקשות ממתינות, 0 הרשאות Blind פעילות; 0 holdout, 0 packet, 0 דירוגים חדשים. אין inference, אימון או שינוי משקולות.


### אימות סופי לאחר החרגת מקור שנבדק בעבר — 29 בדצמבר 2026
- תור הבקשות אומת מחדש: **17** בקשות, כולן pending_user_decision וכל דגלי ההרשאה/אימון/שכתוב נשארו false.
- מאגר הרשאות הערכה: 0 רשומות פעילות. ההחרגות האוטומטיות כוללות בראשית ל״א:ל״ט (הערכה קודמת); בראשית א׳:ג׳ נשארת מוחרגת עקב חפיפה ל-test ציבורי.
- בדיקות פרטיות [52597432999](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52597432999): **24/24** עברו; המאמת דיווח 0 מקורות מורשים לחבילת Blind.
- CI מעבדה [52597432984](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52597432984): **301/301 Python**, **95/95 Node** עברו.
- שערים נשארו: 0 הרשאות Blind, 0 holdout, 0 packet, 0 דירוגים חדשים, 0 inference/אימון/שינוי משקולות. ההתקדמות הכוללת נשארת **43%**.


### אישור מפורש והפעלת 17 הרשאות הערכה עיוורת — 29 בדצמבר 2026
- המשתמש אישר במפורש את כל 17 הבקשות הנפרדות בהיקף private_blind_evaluation_only בלבד.
- 17 הרשאות נרשמו במאגר blind_evaluation_source_permissions.json, לכל אחת מזהה הרשאה ייחודי, מזהה אישור Blind נפרד, source approval ID, מקור, מהדורה, רישיון, SHA-256, קישורי מקור וייחוס וראיות בדיקות המקור.
- תור הבקשות עודכן ל-approved_by_user; ההחלטה מתועדת לכל מקור.
- דגלי runtime_retrieval_allowed, model_rewrite_allowed, sft_eligible, lora_eligible ו-model_weights_update_allowed נשארו false בכל 17 הרשומות.
- שתי ההחרגות נשמרו: Genesis 1:3 עקב חפיפה למבחן ציבורי; Genesis 31:39 עקב שימוש בהערכה עיוורת קודמת.
- אין בכך אישור לייצור נוסח חדש או להרצת inference. ההרשאה היא לשימוש במקורות ובמועמדים קיימים לצורך הערכה עיוורת פרטית בלבד.
- הצעד הבא: לאתר דוחות השוואה קיימים שנוצרו כדין עבור המקורות המאושרים. אין ליצור מועמדים חדשים באמצעות מודל ללא אישור נפרד.
- לא נוצר holdout ולא הופקה חבילת A/B; לא נאספו דירוגים חדשים. שער האיכות לא עבר. אימון ומשקולות ללא שינוי.


### עדכון קובע — 17 הרשאות הערכה עיוורת הופעלו ואומתו — 29 בדצמבר 2026
- המשתמש אישר את כל 17 הבקשות. נוצרו 17 רשומות הרשאה נפרדות במאגר blind_evaluation_source_permissions.json, עם מזהה הרשאה ומזהה אישור Blind נפרד לכל מקור.
- תור הבקשות עודכן ל-approved_by_user; אין בקשות ממתינות.
- ב-CI הפרטי [#52598347029](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52598347029), המאמת החזיר status=validated, 17 מקורות מורשים, 17 מקורות המותרים להיכנס לחבילת Blind, והחרגת מקור קודם אחת. בדיקות אבטחה: 24/24.
- CI מעבדה [#52598347032](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52598347032): 301/301 בדיקות Python ו-95/95 בדיקות Node עברו.
- תחום ההרשאה מוגבל ל-private_blind_evaluation_only. בכל הרשומות runtime_retrieval_allowed=false, model_rewrite_allowed=false, sft_eligible=false, lora_eligible=false, model_weights_update_allowed=false.
- Genesis 1:3 נשאר מוחרג עקב חפיפה ל-test ציבורי; Genesis 31:39 נשאר מוחרג עקב שימוש בהערכה עיוורת קודמת.
- בדיקת דוחות התוצאות הקיימים לא מצאה זוגות baseline/memory מוכנים עבור 17 המקורות המאושרים. לכן לא הופקה חבילת Blind ולא נאספו דירוגים.
- לא הורץ inference ולא נוצרו מועמדים חדשים: יצירת פלטי מודל/נוסח אינה כלולה בהרשאת evaluation-only ואסורה בדגלי ההרשאה הקיימים. נדרשת הרשאה מפורשת נפרדת ליצירת מועמדים, או דוחות זוגיים קיימים שהופקו כדין.
- מצב: 17 הרשאות Blind פעילות; 0 בקשות ממתינות; 0 חבילות; 0 דירוגים; שער איכות false; 0 מקורות אימון מורשים; GPU false; אימון לא התחיל; משקולות לא השתנו.
- ציון ההתקדמות הכולל נשאר **43%**; זכויות ההערכה הושלמו, אך טרם הושגה תוצאת איכות.


### בדיקת הרחבה לקבוצת Blind — 29 בדצמבר 2026
- נסרק תור המקורות הקיים: אין בו שלושה מקורות נוספים שניתן להפעיל מיד בלי בדיקות/אישור מקור נוספים. חושן משפט 312:14 ו-34:34 נשארו pending בשל פערי התאמה ורישוי; חושן משפט 388:3 נשאר חסום בשל סתירת רישוי.
- זוהו שלושה מועמדים ראשוניים ממקורות Sefaria: שמות כ׳:א׳ (MAM, CC-BY-SA), בבא מציעא כ״ז ע״א (Wikisource Talmud Bavli, CC-BY-SA), וירושלמי מועד קטן א׳:ז׳:ג׳ (Guggenheimer, CC-BY). אלה מועמדים בלבד; נדרש אימות טקסט/מהדורה/ייחוס מדויק לכל אחד.
- המועמדים אינם נמצאים בקובצי initial_test_sources ו-expanded_test_sources שנבדקו. בדיקת חפיפה מלאה מול כל מאגרי הניסוי והדוחות עדיין נדרשת לפני שימוש ב-holdout.
- לא נשלף טקסט מלא, לא חושב SHA חדש, ולא נוצרו אישורים או הרשאות. אין שינוי ב-17 הרשאות ה-Blind הקיימות.
- נדרש אישור מצומצם לשליפת טקסט ומטא-נתונים של שלושת המיקומים לצורך אימות מקור בלבד. גם לאחר מכן תידרש הרשאת Blind נפרדת לכל מקור, והרשאה נפרדת ליצירת זוגות/פלטי מודל.
- שערי איכות, GPU ואימון לא השתנו; ציון ההתקדמות הכולל נשאר 43%.
- דו״ח הבדיקה: [BLIND_EVALUATION_EXPANSION_AUDIT_2026-12-29.md](./BLIND_EVALUATION_EXPANSION_AUDIT_2026-12-29.md).


### השלמת אימות מדויק לשלושת מועמדי הרחבת המקורות — 29 בדצמבר 2026
- לאחר אישור משתמש מוגבל, נשלפו במלואם שלושת קובצי המקור מ-Sefaria database export דרך Hugging Face, ב-revision נעול bcae86630cee5a81feb9126d7e60142468188465.
- אומתו מראה המקום, המהדורה, source/versionSource והרישיון מתוך מטא-נתוני גרסת המקור. הטקסט המדויק חולץ בנתיבים: שמות כ׳:א׳ — text[19][0]; בבא מציעא כ״ז ע״א:א׳ — text[52][0]; ירושלמי מועד קטן א׳:ז׳:ג׳ — text[0][6][2].
- חושבו SHA-256: שמות כ׳:א׳ MAM — f22d04e1662fff71db660d028eb7121ffb234be980da2403009edb7fc3982ae5; בבא מציעא כ״ז ע״א — 86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766; ירושלמי מועד קטן א׳:ז׳:ג׳ — 3b3d03160305edc73f469d104ed6c7ca239ba9442cb8246e18312e762a75937a.
- שיטת הנרמול נבדקה מול SHA ידוע של בראשית א׳:א׳ בגרסת MAM, והפיקה את אותו ערך קיים. פרטי קובצי המקור, ה-OID, הטקסט המנורמל ושיטת החישוב מתועדים ב-[BLIND_EVALUATION_EXPANSION_AUDIT_2026-12-29.md](./BLIND_EVALUATION_EXPANSION_AUDIT_2026-12-29.md).
- סטטוס המקורות: אימות exact-text/metadata הושלם; עדיין לא ניתנה הרשאת Blind או הרשאת אימון. 17 הרשאות Blind פעילות ללא שינוי; 0 הרשאות Blind חדשות; 0 מקורות אימון מורשים.
- ממצא זה תיעד בדיקת registries ודוחות בלבד, ללא בדיקת Train/Validation בפועל. הוא הוחלף בבדיקת split-level המאוחרת המתועדת בסוף הדוח: שלושת המועמדים נמצאו ב-Train ולכן אינם holdout נקי בחלוקה הנוכחית. אזהרת הזכויות ברשומת NLI של Guggenheimer נותרת pending בנוסף לחפיפת Train.
- לא נוספו רשומות לקובצי הרשאות, לא הופקו זוגות, לא בוצע inference או אימון, לא הופעל GPU ולא השתנו משקולות. לא שונו main/production ולא בוצע merge.
- ההתקדמות הכוללת נשארת **43%**; שער האיכות נשאר false.


### עדכון חפיפה ורישוי לאחר אימות שלושת המקורות — 29 בדצמבר 2026
- ה-revision הנעול של Sefaria/database_export תוקן ואומת מול היסטוריית HF: `bcae86630cee5a81feb9126d7e60142468188465` (Update export #8). גיבובי שלושת הקטעים חושבו מחדש ישירות מתוך הקבצים ונשארו תואמים לדוח ההרחבה.
- החפיפה הממוקדת לעיל התייחסה ל-registry, לתורי אישור ולדוחות; היא לא בדקה את תוכן Train/Validation עצמו. בדיקת ה-split המלאה המאוחרת מצאה את שלושת המועמדים ב-Train. אין להסיק מהיעדרם בקובצי initial/expanded או ממרשמי ההרשאות שהם נקיים מחפיפת אימון.
- שמות כ׳:א׳ מופיע ב-Train בפועל במהדורת MAM, record_id `5048fb238af85e124cb6dc76326f0e3f3048f25d8c941ec931904ec00cf40c85`; התאמת התוכן המנורמל כוללת את סימון הפרשה `{ס}`. לכן הוא אינו holdout נקי.
- בבא מציעא כ״ז ע״א:א׳ מופיע ב-Train בפועל במהדורת Wikisource Talmud Bavli, record_id `df9f78bb20270d2afdb92457eca5f85ff596bdd077543a6b6af71a9733f264dc`, עם התאמת source_text_sha256 מלאה; בנוסף נמצאה חפיפה חלקית לביטוי קצר אחד בשאלת Blind ציבורית. אינו holdout נקי.
- ירושלמי מועד קטן א׳:ז׳:ג׳ מופיע ב-Train בפועל במהדורת Guggenheimer, record_id `2283dcd22ef4b823a5d4823a1c4eb7eda1f51d8720dfa2f8342306111677ff9e`, עם התאמת טקסט מנורמל מלאה. בנפרד, אזהרת הזכויות ברשומת NLI המקושרת עדיין דורשת הבהרה; המקור אינו holdout נקי וגם נשאר pending בזכויות.
- אין הרשאות Blind חדשות (17 פעילות קיימות); אין packet/holdout, אין זוגות, inference, אימון, GPU או שינוי משקולות. שער האיכות נשאר false; ציון ההתקדמות נשאר **43%**.

### תוצאת בדיקת חפיפה מלאה לשלושת מועמדי הרחבת המקורות — 29 בדצמבר 2026
- נבדקו בפועל ה-Train/Validation artifacts של run 52008908088 (101,539 שורות Train; 12,480 Validation), וכן 24,652 שאלות Blind ציבוריות — קריאה של questions.jsonl בלבד, בלי פתיחת answer-key.
- כל שלושת המועמדים נמצאו פעם אחת ב-Train ובאפס שורות Validation, באותה מהדורה שאומתה בשלב שליפת המקור:
  - שמות כ׳:א׳, MAM: record_id 5048fb238af85e124cb6dc76326f0e3f3048f25d8c941ec931904ec00cf40c85. התאמת טקסט מנורמל לאחר הסרת תגיות HTML ושמירת סימון הפרשה {ס}; source_text_sha256 של רשומת Train: 2885a5c440ebb3e559aa9594d5c104b4533a8474d36d9da0aff025e4a683984d.
  - בבא מציעא כ״ז ע״א:א׳, Wikisource Talmud Bavli: record_id df9f78bb20270d2afdb92457eca5f85ff596bdd077543a6b6af71a9733f264dc. התאמת טקסט מנורמל מלאה וגם source_text_sha256 זהה: 86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766.
  - ירושלמי מועד קטן א׳:ז׳:ג׳, Guggenheimer: record_id 2283dcd22ef4b823a5d4823a1c4eb7eda1f51d8720dfa2f8342306111677ff9e. התאמת טקסט מנורמל מלאה; source_text_sha256 של רשומת Train: 6f4534eb73a7c0201239aa70fa57572207c4549e4a0f922d9730b35ab041fab7.
- בשאלות Blind הציבוריות לא נמצאה התאמה שלמה לאף אחד משלושת הקטעים. נמצאה חפיפה חלקית בבבא מציעא: שאלה 0e332a996f709be49c950d26 מכילה את הביטוי "לא שנו אלא בלוקח מן התגר" בלבד, לא את כל הקטע. תיקון זה מחליף ניסוח קודם שהיה רחב מדי.
- נסרקו גם 57 קובצי JSON/LOG בארטיפקט ההשוואה ההיסטורי run 51652592224; לא נמצאו בהם מראי מקום או נוסחים של שלושת המועמדים. קובצי SQLite לא נפתחו.
- בקובצי initial/expanded test, במרשם הרשאות Blind, בתור בקשות/החרגות ובדוחות הניסוי המרכזיים שנבדקו לא נמצאו המועמדים. ממצאי ההשוואה ההיסטורית מראים ש-13/17 מקורות Blind קיימים חופפים ל-Train/Validation; שלושת המועמדים מוסיפים שלושה חופפים. מתוך 20 המקורות שנבדקו יחד, 16 נמצאו חופפים; ארבעת קטעי הרמב״ם הם היחידים שלא נמצאה עבורם חפיפה בקבצים שנבדקו.
- החלטה: שלושת המועמדים אינם כשירים ל-private blind holdout מול חלוקת Train/Validation הנוכחית. אין לבקש הרשאת Blind עבורם לאותו holdout ואין להכניסם למבחן הזה. יש לחפש מקורות חלופיים נקיים.
- 17 הרשאות Blind פעילות נשארו ללא שינוי; 0 הרשאות חדשות. לא נוצרו holdout/packet או זוגות; לא בוצע inference חדש, אימון, GPU או שינוי משקולות.
- דו״ח מלא: [BLIND_EVALUATION_EXPANSION_AUDIT_2026-12-29.md](./BLIND_EVALUATION_EXPANSION_AUDIT_2026-12-29.md). ההתקדמות הכוללת נשארת **43%**; שער האיכות נשאר false.


### שילוב מחקר מאגרי ליידן — סינון מטא־נתוני נוסף — 29 בדצמבר 2026
- נבחנה רשימת 16 מוקדי הסריקה בענף המחקר הנפרד `torah-lab-repo-optimization`, בקובץ `LEIDEN_YERUSHALMI_METADATA_CANDIDATE_SHORTLIST_2026-12-29.md`. הרשימה כוללת 96 קובצי סריקה ב-16 מסכתות, אך היא מטא־נתונית בלבד: אין בה מראי מקום מודרניים מאומתים, תמלול או SHA של טקסט.
- בהשוואה חוזרת של פרק הקטלוג מול שדות `reference` של Train/Validation נמצא פער ברשימת המועמדים: מעשרות פרק א׳ מופיע כבר ב-Train ב-49 רשומות `Jerusalem Talmud Maasrot 1.*` (אפס ב-Validation). לכן יש להסיר את מועמד `MA'ASROT 01` מרשימת המועמדים הנקיים ולסמן אותו כחופף ברמת מראה מקום.
- קידושין פרק א׳ (`QIDUSHIN 01`) הוא מוקד עדיפות לבדיקה: 10 עלים ו-20 קובצי סריקה; לא נמצאה התאמת פרק 1 בשדות `reference` של Train או Validation. עם זאת, קיימות 184 רשומות Train של ירושלמי קידושין בפרקים אחרים. אין להסיק מכך שהטקסט נקי מחפיפה; נדרש מיפוי מודרני מדויק והשוואת תוכן.
- גם 14 המוקדים האחרים (למעט מעשרות) לא הראו התאמת פרק לפי בדיקת השדה המובנה שבוצעה, אך כולם נשארים metadata-only. אין להכניס אף אחד מהם ל-holdout בלי שליפת טקסט מדויקת, אימות מראה מקום, והשוואת טקסט מלאה מול Train/Validation ושאלות Blind.
- אין הרשאה קיימת לשליפת תמונות/טקסט של כתב־היד או ליצירת inference/זוגות. לא נשלפו תמונות ולא בוצע OCR. נדרש אישור מוגבל ונפרד לפני שליפה מדויקת של קידושין פרק א׳. פרטי 16 המיקומים בענף המחקר נשארים מקור מידע בלבד; לא בוצע merge או שינוי בענף המחקר.
- דוח האימות של שלושת המועמדים הקודמים נשאר מכריע: שמות, בבא מציעא וירושלמי מועד קטן נמצאו ב-Train ואינם holdout בחלוקה הנוכחית.


### אישור שימור מקור מדויק נוסף — בבא מציעא כ״ז ע״א:א׳ — 29 בדצמבר 2026

- רשומת שימור מדויק בלבד נוספה ל-`human_approvals.jsonl`, מזהה `human-source-preservation-source-preservation-gemara_bavli-86c745d083600e77`; מספר הרשומות בקובץ עלה מ-21 ל-22.
- נוסח המקור נשלף מחדש מהקובץ הנעול של Sefaria export, revision `bcae86630cee5a81feb9126d7e60142468188465`, path `text[52][0]`, version `Wikisource Talmud Bavli`, license `CC-BY-SA`. SHA-256: `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`. התאמת `source_text` ו-`approved_text` אומתה לאחר הכתיבה.
- המקור כבר מצוי ב-Train של run `52008908088` וגם יש חפיפת ביטוי קצרה לשאלה ציבורית; לכן אינו כשיר ל-holdout הנוכחי. לא נוצרה בקשת Blind.
- היקף ההסכמה הוא `exact_source_preservation_only`: לא הוענקה הרשאת שליפה בזמן ריצה, Blind, inference, יצירת פלטים, SFT, LoRA או אימון. מאגר 19 הרשאות השליפה ו-17 הרשאות Blind נשארו ללא שינוי.
- לא נוצרו זוגות/packet/holdout, לא הופעל GPU, לא השתנו משקולות, ולא שונו main/production או בוצע merge.
- ציון ההתקדמות הכולל נשאר **43%**; שער האיכות נשאר false.


### גבול נוסף — בקשת שליפה ממתינה בלבד, ללא הפעלה — 29 בדצמבר 2026

- בעקבות רשומת השימור, בנה ה-CI חבילת בקשה נפרדת אחת עבור `read_only_exact_source_retrieval`, הקשורה לאותו source_id ולגיבוב המדויק של בבא מציעא כ״ז ע״א:א׳.
- סטטוס הבקשה: `pending_user_decision`; `permission_status=not_approved`; `runtime_retrieval_allowed=false`; `approval_required_from_user=true`; `private_blind_holdout_eligible=false`. זו חבילת בקשה בלבד, לא הרשאת שליפה פעילה, והיא אינה מתווספת לקובץ ההרשאות הקבוע.
- אין בכך שינוי בהיקף האישור הנוכחי: האישור היחיד שניתן הוא `exact_source_preservation_only`. לא התקבל אישור לשליפה בזמן ריצה או להערכה עיוורת.
- בדיקות CI:
  - Training-rights gate run `52614563785`: success. נמצאו 15 מקורות בתור בדיקת זכויות נפרדת; 15 התאמות מדויקות לקורפוס; 15 ממתינים לזכויות אימון; 0 דוגמאות זכאיות לאימון; לא הופעל אימון ולא השתנו משקולות.
  - הבקשה החדשה נשארת בקובץ ארטיפקט של CI בלבד. אין להעתיק אותה למאגר ההרשאות הפעילות או לראות בה הסכמה.


### אימות CI סופי לאחר עדכון המונים והגייטים — 29 בדצמבר 2026

- `Torah sentence learning lab validation`, run `52614755749`: **success**. עברו 301 בדיקות Python ו-95 בדיקות Node. בדיקת שרשרת הרשאות השליפה אישרה 19 הרשאות קיימות; בקשת השליפה החדשה היחידה נשארה pending בלבד, ללא הרשאה.
- `Torah training-rights gate validation`, run `52614563785`: **success**. 15 רשומות בתור בדיקת זכויות; 15 התאמות מדויקות לקורפוס; 15 ממתינות לזכויות אימון נפרדות; 0 דוגמאות זכאיות לאימון. לא הוכן dataset, לא התחיל אימון ולא השתנו משקולות.
- ספירות שאומתו מחדש אחרי העדכון: 22 רשומות שימור מקור; 19 הרשאות שליפה פעילות; 17 הרשאות Blind פעילות; 17 בקשות Blind קיימות. המקור החדש של בבא מציעא אינו מופיע בהרשאות הפעילות או במאגר Blind.
- ה-CI לא שינה את היקף ההרשאות: בקשת השליפה של בבא מציעא נשארת `pending_user_decision`; אין אישור runtime, אין אישור Blind ואין אישור אימון.


### בדיקת מקור נוספת — ירושלמי קידושין פרק א׳, כתב יד ליידן — 29 בדצמבר 2026
- לאחר אישור מוגבל לשליפת מקור/מטא־נתונים/בדיקת חפיפה, אומת זיהוי כתב היד Leiden Or. 4720 = Scaliger 3; לפי Commons הועתק ברומא בשנת 1289 בידי יחיאל בן יקותיאל בן בנימין הרופא. קובצי b150–b159 כוללים 20 תמונות צד; b160 הוא דף גבול שמקושר גם לתמלול פרק ראשון וגם לפרק שני. אין להניח שרשומת QIDUSHIN 01 לבדה כוללת את כל גבול הפרק.
- דפי Commons של b150 right, b160 left ו-b160 right מסמנים את קובצי הסריקה Public Domain / PDM / PD-scan. ההצהרה מתייחסת לסריקות בלבד; אינה מעניקה כשלעצמה רישיון לתמלול מודרני או לאימון. דף התמלול המקושר בוויקיטקסט מסומן 'לא בדוק'.
- Train/Validation: 184 רשומות ירושלמי קידושין ב-Train, כולן בפרקים ב׳–ד׳ (54/71/59); אין רשומה עם reference של פרק א׳; אין רשומת קידושין ב-Validation. עם זאת, ביטוי הסיום 'הדרן עלך האשה נקנית' מופיע ברשומת Train Kiddushin 41a.2 (Wikisource Talmud Bavli).
- נבדקו רק 12,326 שאלות Blind ציבוריות מסוג reference_lookup_exact_excerpt מתוך questions.jsonl. נמצאו ארבע שאלות עם התאמות מחרוזת לפרקי הפתיחה, האמצע והסיום בדף התמלול הלא־בדוק: 9f76b3c3e07bfa386573636e, a7c4b8abfa344d9a45879fa7, 281bfb598721ed1c21e088a1, 5824ab7f7125eeb0ab869902. מפתח התשובות לא נפתח.
- החלטה: קידושין פרק א׳ אינו holdout נקי ואינו מתאים ל-private blind evaluation בחלוקה הנוכחית, למרות היעדר reference לפרק א׳ בקובצי Train/Validation. לא להוסיף אותו למניין הזוגות הנקיים.
- מגבלת אימות: לא הורדו bytes של תמונות הסריקה; נבדקו חזותית שתי תמונות בלבד. דף התמלול אינו בדוק. לא חושב SHA של נוסח כתב היד או של תמונות המקור; חושבו רק גיבובי מחרוזות החיפוש המנורמלות. אין לטעון לאימות נוסח מלא.
- הרשאות Blind פעילות נותרו 17 ללא שינוי; הרשאות חדשות 0; אין packet, holdout, inference, אימון, GPU או שינוי משקולות. ההתקדמות הכוללת נשארת 43%; שער האיכות false.
- דוח מלא: [QIDUSHIN_LEIDEN_CH1_SOURCE_AUDIT_2026-12-29.md](./QIDUSHIN_LEIDEN_CH1_SOURCE_AUDIT_2026-12-29.md).


## אישור והפעלת שליפה מדויקת לקריאה בלבד — בבא מציעא כ״ז ע״א:א׳ — 29 בדצמבר 2026

- המשתמש הורה במפורש "תתעדכן ובצע" בתגובה לבקשת השליפה הממתינה. ההוראה נרשמה כהסכמה נפרדת להיקף `read_only_exact_source_retrieval` עבור המקור הזה בלבד.
- הופעלה רשומת הרשאה `runtime-retrieval-gemara-bavli-86c745d083600e77` ב-`runtime_memory_permissions.jsonl`; המרשם מכיל כעת **20** הרשאות פעילות.
- נוסף אותו מקור למרשם `approved_runtime_source_memory_data.js`, עם alias עברי למראה המקום:
  - מקור: Bava Metzia 27a:1 — Wikisource Talmud Bavli, CC-BY-SA.
  - source_id: `gemara_bavli-86c745d083600e77c26b`.
  - SHA-256: `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`.
  - Git blob של מרשם ה-JS: `d413e7ddacb3e4e8ae17d3cc0569ac12a8b1c7fc`; כל 20 הרשאות השליפה מקושרות לאותו blob.
- הרשאת השימוש מוגבלת לקריאה בלבד ולהצגת/העתקת הנוסח המאושר ללא שינוי. היא אינה כוללת Blind, holdout, inference או יצירת מועמדי מודל, פרפרזה, שכתוב, SFT, LoRA, אימון או שינוי משקולות.
- בשל חפיפה ל-Train וביטוי חופף קצר בשאלת Blind ציבורית, `public_test_overlap=true`; `private_blind_holdout_eligible=false` ו-`blind_evaluation_allowed=false`. אין להכניס מקור זה ל-holdout הנוכחי.
- מאגרי Blind לא השתנו: **17** הרשאות פעילות ו-17 בקשות; אין הרשאת Blind חדשה לבבא מציעא. אין הרשאת אימון חדשה.
- CI:
  - Torah sentence learning lab run `52617707352`: **success** — 301 בדיקות Python ו-95 בדיקות Node עברו; שרשרת ההרשאות אומתה, ותור בקשות שליפה חדשות נשאר ריק (20 מקורות כבר מורשים).
  - Approved source browser extension run `52617630087`: **success** — Chromium smoke test אישר `bavaMetziaReadOnlySourceWorks=true`, `blindAndTrainingRemainDisabled=true`, ומרשם של 20 מקורות.
  - שער זכויות האימון האחרון run `52614563785`: **success** — 15 מקורות ממתינים לאישור זכויות אימון נפרד, 0 דוגמאות זכאיות לאימון.
- ספירות מאומתות אחרי העדכון: 22 רשומות שימור מקור; 20 הרשאות שליפה; 17 הרשאות Blind; 17 בקשות Blind. אימון לא התחיל; GPU לא הופעל; משקולות לא השתנו.
- ציון הפרויקט נשאר **43%**; שער האיכות עדיין false. אין שינוי ב-main/production ואין merge.


## תיאום ושילוב שלושת מסלולי העבודה — 30 בדצמבר 2026

### שילוב שבוצע בענף המחקר
- PR #6 [Integrate training-rights audit](https://github.com/kerenliron123-collab/GemachStationBuild/pull/6) מוזג ב-squash ל-`torah-lab-stage-c`; commit שילוב: `4c7023466ce4722c3619f34edb15d3c27f4802ba`.
- PR #7 [Add strict blind split-isolation gates](https://github.com/kerenliron123-collab/GemachStationBuild/pull/7) מוזג ב-squash ל-`torah-lab-stage-c`; commit שילוב: `98b904f403527e74001827ebc6b72b8f45e47e61`.
- שני המיזוגים נשארו בתוך ענף המחקר. `main` לא השתנה; ראשו נשאר `bfb7827401f5cbdcad1e8818e56100ff68855a87`. ראש `torah-lab-stage-c` לאחר המיזוגים: `98b904f403527e74001827ebc6b72b8f45e47e61`.

### בדיקות לאחר המיזוג
- Torah training-rights gate validation, run `52624484716`: success. בדיקות הזכויות ובניית התור עברו; 15 מקורות פעילים, 15 החלטות pending תואמות, 0 הרשאות אימון, לא הופעל אימון ולא השתנו משקולות.
- Torah sentence learning lab validation, run `52624541503`: success. 308 בדיקות Python עברו; בדיקות Node של source bridge עברו; בדיקת שרשרת הרשאות השליפה עברה.
- Private blind evaluation security tests, run `52624541569`: success. מאמת ההרשאות וה-manifest עברו; 31 בדיקות עברו. אין בכך פתיחת שער האיכות.

### מצב שלושת המסלולים לאחר תיאום
1. **הרשאות אימון:** תור 15 מקורות; 15/15 החלטות מתועדות; 0 מאושרים לאימון; 15 pending. המיזוג הוסיף audit/ledger בלבד. אין SFT/LoRA, אימון או שינוי משקולות.
2. **הערכה עיוורת:** 17 הרשאות קיימות; 3 מקורות נקיים ומורשים; 14 חסומים עקב חפיפה ל-Train/Validation/שאלות ציבוריות. 18 חלופות נקיות ברמת הפיצול בלבד, אך הנוסח/המהדורה טרם אומתו והן ממתינות להרשאה נפרדת. נדרשים לפחות 17 מקורות חדשים מאומתים ומורשים כדי להגיע לסף 20. לא נוצר packet ולא נפתח מפתח התשובות.
3. **GPU:** נשאר בענף נפרד `torah-gpu-readiness`, ולא מוזג. הריצה `52623627679` קיבלה ב-Kaggle QUEUED/RUNNING אך נכשלה בחומרה: אין NVIDIA device, אין CUDA, אין VRAM allocation ואין חישוב GPU. יתרת מכסה של 30 שעות אינה הוכחת הקצאה. יש לעצור ניסיונות חוזרים עד בירור סיבת סביבת ה-CPU.

### שערים ואחוז התקדמות
- `project_training_run_authorized=false`
- `blind_quality_gate_passed=false`
- `gpu_training_ready=false`
- `training_started=false`
- `model_weights_changed=false`
- ההתקדמות הכוללת נשארת **43%**. שני מיזוגים ו-CI ירוק מאשרים תשתית, הפרדת נתונים וכיסוי החלטות; הם אינם הוכחה לשיפור איכות, אינם משלימים 20 זוגות blind ואינם מאשרים GPU/אימון. לכן אין בסיס מקצועי להעלות את המדד ל-50%.

### המשך ממוקד
- Blind: להשלים אימות מקור/מהדורה עצמאי עבור 18 המועמדים, ולאחר מכן לקבל הרשאה נפרדת לכל מקור. אסור להחליש את שער החפיפה או להכניס את 14 המקורות החסומים.
- GPU: לברר מדוע ה-Kaggle T4 request מפעיל סביבת CPU למרות metadata שהתקבל; לא לבצע עוד push/ריצות עד לבירור.
- Training rights: להמשיך פניות זכויות והכרעות נפרדות; אין לשנות `pending` ללא ראיות והרשאה מפורשת.
- אין שינוי ב-main/production, אין אימון ואין שינוי משקולות.


## תיאום ענפי העבודה — אימות מועמדי Blind, חפיפות בין חלוקות וזכויות — 30 בדצמבר 2026

### אימות 18 מועמדי הרמב״ם — עדכון מדויק
- בענף torah-blind-evaluation ננעלו ארבעה קובצי Wikisource/Sefaria ב-revision bcae86630cee5a81feb9126d7e60142468188465, עם מראי מקום יציבים (oldid), שכבת הדפוס דפוס, וציון הדפוס דפוס וורשא-ווילנא.
- כל 18/18 המועמדים עברו התאמת אורך ו-SHA-256 מול המקטע המדויק בייצוא הדיגיטלי הנעול. תיקון גיבוב אחד נעשה עבור משנה תורה, עבדים א׳:ו׳: מ-898732... ל-b2054f29d22df405d26209f31d2a52c061467168870989a0cb045e614893e01f; הטקסט לא שונה.
- ההבחנה החשובה: לכל 18 יש כעת source_text_checked=true במובן של התאמת העתק דיגיטלי/גיבוב למקור הנעול. 0/18 דפי המקור עברו ביקורת עצמאית: כל דפי Wikisource המקושרים מסומנים unreviewed, ולכן source_authority_review_status=pending_unreviewed_source_page.
- כל 18 הבקשות נשארות pending_user_decision. לא נוצרו הרשאות Blind פעילות, לא ניתנה הרשאת Runtime, ואין זכאות SFT/LoRA/שכתוב/עדכון משקולות. שער האיכות נשאר 3/20 מקורות נקיים ומורשים.
- התיקון והמטא-נתונים החדשים מסונכרנים כעת לענף המרכזי יחד עם validator ובדיקות; CI בענף Stage נדרש לאשר את הסנכרון.

### audit חפיפות מנורמלות בין Train / Validation / Blind
- נוספו ב-Stage מסמך audit ו-sidecar: CROSS_SPLIT_NORMALIZED_COLLISION_AUDIT_2026-12-30.md ו-blind_public_question_collision_exclusions_2026-12-30.json.
- אותם Artifacts מאומתים שעליהם נשען ה-split manifest נבדקו בנרמול NFKC, פענוח HTML entities, lowercase, הסרת ניקוד/טעמים, המרת פיסוק לרווחים ואיחוד רווחים.
- נמצאו 18 זוגות חפיפה מנורמלת: 10 Train↔Validation, 7 Train↔Blind, 1 Validation↔Blind. נמצאו 0 התאמות SHA-256 של טקסט גולמי בין החלוקות.
- 8 שאלות excerpt ציבוריות מושפעות מהחפיפה. ה-sidecar מסמן אותן pending_metric_exclusion_review; אין עדיין מנגנון מדדים שמחריג אותן אוטומטית. אין לטעון שכל השאלות העיוורות עצמאיות עד השלמת ההחרגה או בניית split חדש.
- מפתח התשובות לא הורד ולא נפתח. Artifacts היסטוריים לא שונו.

### זכויות אימון — ארבעת קטעי הירושלמי
- בענף torah-training-rights הושלמה השוואת ארבעה קטעים מול עמודי De Gruyter המודפסים; נמצאו הבדלים בכל ארבעת הקטעים (תרומות י״א:ד׳:ג׳; סוכה ב׳:ז׳:א׳; פסחים ו׳:א׳:ט״ז; בבא קמא ה׳:ב׳:ב׳).
- לכן 0/4 הוכחו כהעתק מילולי זהה לעמודי המו״ל. יש לברר מול Sefaria/De Gruyter אם הייצוא משקף שכבת טקסט ערוכה או וריאנט אחר. כל 15 רשומות תור הזכויות נשארו pending; 0 הרשאות אימון.
- CI בענף הזכויות: run 52698777708 — success; 15 החלטות, 15 pending, 0 invalid, 0 training-authorized. אין dataset, SFT/LoRA או שינוי משקולות.

### מחקר OCR ועמוד אורח חיים
- ענף המחקר הרוחבי אימת סריקת Commons של כרך אורח חיים: PDF של 115,817,770 bytes, SHA1 8a44ff43bfcc1b2b3e3bcc1f07e099bf91fd58fd, 325 עמודים; עמוד 51 הופק כארטיפקט 18184830429. לא בוצעו OCR או השוואת נוסח לעמוד זה.
- ניסוי Tesseract נפרד על 3 חיתוכי תמונה ישנים עבר טכנית 3/3; אין תמליל ייחוס מתוקן, ולכן אין CER/WER ואין טענת דיוק. בדיקות BM25 עד כה היו 100 שאילתות סינתטיות שנלקחו מן הקורפוס, ולכן אינן הוכחת איכות לשאלות משתמש אמיתיות.

### GPU והמשך
- בענף torah-gpu-readiness תוקן workflow ידני שדרש שתי הסכמות אך הגדיר פעמיים את מפתח inputs; כעת שתי התיבות נבדקות יחד. זהו תיקון סטטי בלבד.
- ריצת Kaggle האחרונה שהגישה Kernel בפועל (52624749481) הסתיימה בסביבת CPU: torch 2.11.0+cpu, ללא NVIDIA/CUDA/VRAM/compute. ריצת push מאוחרת 52698664222 לא יצרה Jobs ולכן לא הגישה Kernel. טיוטת התמיכה ל-Kaggle לא נשלחה; אין לבצע ניסיונות GPU נוספים לפני בירור.
- ההתקדמות הכוללת נשארת 43%. שער Blind עדיין false; הרשאות אימון 0; GPU readiness false; training_started=false; model_weights_changed=false. אין שינוי ב-main/production.


## עדכון תיאום מאומת — 30 בדצמבר 2026, לאחר סנכרון ענף Blind

### שילוב ובדיקות Stage
- ענף `torah-blind-evaluation` התקדם fast-forward בלבד אל `torah-lab-stage-c`; אין merge ל-main. ראש Stage כעת `a760c13b5e1f2b19f0fdb1550169361590714f01`.
- ריצת מעבדת המשפטים [52796360884](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52796360884) — success: מאמת שרשרת הרשאות השליפה, קומפילציה ומבחני Python, בניית תור בקשות הרשאה (ללא הענקת הרשאות) ו-Node source bridge.
- ריצת אבטחת Blind [52796360885](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52796360885) — success: קומפילציה, מאמת הרשאות Blind נפרדות ומבחני packet/permissions/private-page.
- בדיקת ענף Blind על commit `4805575c5355fa6ed732e4fce1e7905942e971b4`, run [52796018666](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52796018666), גם היא success.

### Blind — ממצאים חדשים והבחנות מחייבות
- 17 הרשאות Blind קיימות: 3 מקורות נקיים ומורשים; 14 חסומים בגלל חפיפות בין Train/Validation/Blind. נדרשים לפחות 17 מקורות נוספים כדי להגיע לסף 20.
- מתוך 18 מועמדי הרמב"ם הנקיים ברמת הפיצול: 18/18 תואמים לאורך ול-SHA-256 לייצוא Sefaria הנעול; 13/18 הושוו גם לעדות סריקת דפוס — 9 התאמות ישירות ו-4 עם וריאנטים/קיצורי כתיב מתועדים; 5 עדיין ממתינים לאימות סריקה.
- אין לבלבל התאמת hash לייצוא דיגיטלי עם אימות סמכות/מהדורה מלא. כל 18 בקשות ההערכה נותרו `pending_user_decision`; אין הרשאות Blind חדשות, Runtime חדש או הרשאות אימון חדשות.
- audit החפיפות המנורמלות מצא 18 זוגות (10 Train↔Validation, 7 Train↔Blind, 1 Validation↔Blind), ללא SHA גולמי זהה בין החלוקות. שמונה שאלות excerpt ציבוריות מסומנות ב-sidecar וב-manifest כ-excluded from independent excerpt metrics. הארטיפקטים המקוריים לא שונו; מפתח התשובות לא נפתח ולא הורד.
- **הסתייגות מדידה חשובה:** ההחרגה מתועדת ונבדקת במניפסט/sidecar; לא בוצעו scoring או inference, ולא חושב מחדש ציון מודל. `learning_scorecard.py` נשאר scorecard לזוגות דירוג אנושי baseline/memory ואינו קורא את sidecar של שאלות הציבור. אין לטעון שנוצרה תוצאת scorecard חדשה או שההרחקה כבר יושמה בפונקציית ניקוד אחרת.
- בהתאם לכך `independent_public_question_metric_gate_passed=true` מתייחס להכרעת ההחרגה המתועדת בלבד; שער האיכות הכללי נשאר חסום: `evaluation_gate_passed=false`, ‏3/20 מקורות נקיים ומורשים, ואין טענת שיפור איכות.

### הרשאות אימון — תיקון ממצאי השוואת הדפוס
- ענף נפרד `torah-training-rights` נמצא ב-`685be2d077bd401803ea97a1b659456ab8e481d6`, והוא divergent מול Stage (15 ahead / 8 behind); לא מוזג כולו.
- בדיקת ארבעת מקטעי הירושלמי מול עמודי De Gruyter תוקנה: סוכה ובבא קמא תואמים ברצף העיקרי (הטענות הקודמות על הבדלי „לוכל/לאכול”, „לילי/בלילי” ו„הזיק/הוזק” בוטלו); בתרומות ובפסחים נותרו הבדלי כתיב/תעתיק אפשריים. עדיין אין snapshot/רוויזיה שמקשר בוודאות את שכבת הייצוא לעדות הדפוס.
- הפניות הבירור ל-Sefaria נשלחו; התקבל אישור אוטומטי בלבד, אין תשובה אנושית מ-Sefaria או תשובה מהותית מ-De Gruyter נכון לעדכון.
- 15/15 החלטות זכויות האימון נותרו pending; 0 הרשאות אימון. CI בענף הזכויות [52741118414](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52741118414) עבר על החלטות/מאמת הזכויות; העדכון התיעודי המאוחר אינו מרחיב הרשאה. לא נוצר dataset ולא הופעל SFT/LoRA/אימון.

### GPU — מסקנת מחקר חלופות
- ענף `torah-gpu-readiness` נמצא ב-`ee89838c8f42ded741f2c0622eb1d1b80edfb4b1`, divergent מול Stage (49 ahead / 8 behind); לא למזג את הענף כולו.
- Kaggle נשאר NOT READY: הריצה האחרונה שבאמת הגישה Kernel הייתה CPU-only, ללא CUDA/NVIDIA/VRAM/compute. ה-push המאוחר לא יצר Jobs ולא צרך מכסה. workflow נשאר manual-only; אין ניסיונות GPU נוספים לפני בירור ספק.
- מחקר החלופות מציע תחילה בדיקת הרשמה בלבד ל-Modal Starter; RunPod Secure Cloud עם RTX A5000 יחיד 24GB כחלופה מעשית, ו-Hugging Face Jobs עם L4 כגיבוי מנוהל. אלה ממצאי תיעוד/מחיר, לא בדיקת חשבון או GPU בפועל. לא נפתח חשבון, לא נרכש קרדיט, לא נפרס GPU ולא הועלו נתוני פרויקט. טיוטת התמיכה ל-Kaggle טרם נשלחה.

### שערים ומצב סביבתי
```
existing_blind_permissions             = 17
split_clean_authorized_blind_sources   = 3
blocked_existing_blind_sources         = 14
additional_blind_candidates            = 18
candidate_print_scan_compared           = 13
candidate_print_scan_pending            = 5
new_blind_permissions_granted           = 0
training_rights_decisions_pending       = 15
training_authorized_sources             = 0
blind_quality_gate_passed               = false
project_training_run_authorized         = false
gpu_training_ready                      = false
training_started                        = false
model_weights_changed                   = false
overall_progress                        = 43%
```

- `main` נשאר `bfb7827401f5cbdcad1e8818e56100ff68855a87`; PR #1 נשאר פתוח ולא מוזג. אין שינוי בייצור.
- מסמך זה גובר על פסקאות היסטוריות במסמך זה שסותרות את ספירת 13/18 סריקות הדפוס או את סטטוס החרגת 8 השאלות.
