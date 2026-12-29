# Audit ניסיונות Kaggle GPU חוזרים והפער ב-image — 29 בדצמבר 2026

## תקציר מנהלים

נבדקו ה-workflow של Kaggle GPU, קובצי ההכנה/ה-notebook, לוגי ההרצות, ריצות ה-status לקריאה בלבד, והחזרה הרשמית של metadata מה-Kaggle API.

**ממצאים:**
- כל **29 מתוך 29** הריצות של workflow ה-GPU שהוחזרו במדגם האחרון הסתיימו ב-failure. הן התרחשו בין 29.12.2026 06:41:45Z ל-07:25:46Z — חלון של כ-44 דקות.
- ב-run #31, ה-kernel הוגש בהצלחה ל-Kaggle, אך עבר ל-`KernelWorkerStatus.ERROR`. דוח ה-notebook הראה `nvidia-smi=FileNotFoundError`, `torch=2.11.0+cpu`, `cuda_available=false`, `gpu_device_count=0`.
- ב-read-only session check #6 האימות מול Kaggle הצליח, וה-stored kernel metadata הוחזר עם `enable_gpu=true` ו-`machine_shape=NvidiaTeslaT4`, אך גם עם Docker image מסוג CPU: `gcr.io/kaggle-images/python@sha256:...`.
- חמש מתוך שש ריצות ה-read-only status במדגם הצליחו. הדבר תומך בכך שהגישה ל-Kaggle CLI ולקריאת metadata פעלה ברוב הניסיונות; אין להסיק מכך שה-GPU עצמו הוקצה.
- ה-workflow מופעל על כל שינוי תחת `lab/kaggle/**`, כולל מסמך Markdown תיעודי. שינוי תיעוד בלבד עלול אפוא להפעיל שוב בדיקת GPU חיצונית.
- `prepare_kaggle_probe.py` מוסיף שדות `docker_image` ו-`docker_image_pinning_type`, שאינם ברשימת שדות המטא-נתונים הנתמכים בתיעוד הרשמי הנוכחי של Kaggle. השדות הנתמכים הרלוונטיים הם `enable_gpu` ו-`machine_shape`; ה-CLI תומך גם ב-`--accelerator NvidiaTeslaT4`.

**מסקנה:** החסם כרגע הוא אי-התאמה בין תצורת GPU שהוגשה לבין סביבת Docker/Runtime שהוקצתה בפועל. סיבת השורש המדויקת בצד Kaggle אינה מוכחת. אין טעם לשכפל את אותה הגשה עוד ועוד בלי שינוי מאומת ב-runtime, במטא-נתונים הנתמכים או בצד השירות.

## Snapshot ונתונים

- ענף שנבדק: `torah-lab-stage-c`
- HEAD בזמן הבדיקה: `9797dc677cb7e8737eab448096234b94311b3bdb`
- Workflow ID: `472184493`
- Workflow: `.github/workflows/kaggle-free-gpu-preflight.yml`
- Read-only workflow ID: `472623763`
- Read-only workflow: `.github/workflows/kaggle-session-status-readonly.yml`
- קובצי `lab/kaggle/` בפועל: `KAGGLE_FREE_GPU_BRIDGE_2026-12-29.md`, `prepare_kaggle_probe.py`, `gpu_preflight.ipynb`.

### כל 29 כישלונות ה-GPU שנראו במדגם האחרון

| Run # | Run ID | שעה UTC |
|---:|---:|---|
| 31 | 52472679645 | 07:25:46 |
| 30 | 52472167588 | 07:22:15 |
| 29 | 52472036312 | 07:21:20 |
| 28 | 52471209621 | 07:15:36 |
| 27 | 52470947650 | 07:13:48 |
| 26 | 52470146924 | 07:08:13 |
| 25 | 52469910629 | 07:06:32 |
| 24 | 52469816083 | 07:05:52 |
| 23 | 52469680401 | 07:04:59 |
| 21 | 52469291923 | 07:02:14 |
| 20 | 52469242018 | 07:01:53 |
| 19 | 52469223308 | 07:01:45 |
| 18 | 52468803769 | 06:58:51 |
| 17 | 52468599041 | 06:57:18 |
| 16 | 52468304262 | 06:55:05 |
| 15 | 52467944581 | 06:52:28 |
| 14 | 52467939470 | 06:52:26 |
| 13 | 52467865747 | 06:51:54 |
| 12 | 52467861368 | 06:51:52 |
| 11 | 52467854824 | 06:51:50 |
| 9 | 52467782894 | 06:51:19 |
| 8 | 52467771848 | 06:51:14 |
| 7 | 52466734677 | 06:43:48 |
| 6 | 52466716403 | 06:43:40 |
| 5 | 52466451886 | 06:41:45 |
| 4 | 52399346620 | 28.12, 22:29:16 |
| 3 | 52399120100 | 28.12, 22:27:47 |
| 2 | 52398881625 | 28.12, 22:26:15 |
| 1 | 52398834361 | 28.12, 22:25:58 |

כל הריצות בטבלה הסתיימו ב-`failure`. בחלק מההרצות הן נעצרו בשערים מוקדמים (metadata/quota/session guard); באחרות הוגש kernel והוא נכשל ב-runtime. לכן אין לטעון שכל 29 ההרצות הקצו GPU בפועל או צרכו אותה כמות quota.

### דוגמאות מפורטות מהלוגים

**Run #31 — 52472679645**
- שלב ההגשה דיווח: `Kernel version 1 successfully pushed`.
- Kaggle status: `QUEUED` ואז `RUNNING`, ולאחר מכן `ERROR`.
- notebook report:
  - `nvidia_smi_exit_code=null`
  - `nvidia_smi_output=FileNotFoundError`
  - `torch_version=2.11.0+cpu`
  - `torch_cuda_build=null`
  - `cuda_available=false`
  - `gpu_device_count=0`
  - `training_started=false`

**Run #28 — 52471209621**
- ה-workflow שמר קודם גרסת metadata בלבד, הוריד אותה בחזרה ואימת `enable_gpu=true` ו-`machine_shape=NvidiaTeslaT4`.
- למרות זאת, שלב ה-GPU preflight נכשל לאחר ההפעלה. לכן round-trip של metadata לבדו אינו מוכיח שהשרת הקצה image עם CUDA.

**Run #27 — 52470947650**
- שער ה-status מצא kernel קודם ב-`QUEUED/RUNNING` ועצר כדי לא להגיש session נוסף. זו התנהגות הגנה נכונה; אין להסיר אותה.

**Read-only session Run #6 — 52472866255**
- Kaggle authentication: success.
- שתי קריאות `kernels status` החזירו exit code 0, כאשר ה-kernels עצמם היו `ERROR`.
- metadata שנמשך מהשרת עבור ה-kernel:
  - `enable_gpu=true`
  - `machine_shape=NvidiaTeslaT4`
  - `docker_image=gcr.io/kaggle-images/python@sha256:...`
  - `docker_image_pinning_type=null`
- כלומר, metadata ביקש T4, אך ה-image שהוחזר הוא ה-CPU image לפי המינוח הרשמי של Kaggle.

## הצלבה מול תיעוד Kaggle הרשמי

1. [Kaggle CLI — kernel metadata schema](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels_metadata.md): רשימת השדות הנתמכים כוללת `enable_gpu` ו-`machine_shape`, ומתארת את `machine_shape` כשם המאיץ כגון `NvidiaTeslaT4`. לא מופיעים בה `docker_image` או `docker_image_pinning_type`.
2. [Kaggle CLI — kernels push](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md): `kaggle kernels push` מקבל את `--accelerator`; התיעוד מפרט את `NvidiaTeslaT4` כ-T4×2. `--no-run` שומר גרסה בלי להריץ תאים.
3. [Kaggle docker-python](https://github.com/Kaggle/docker-python): הפרויקט הרשמי מפריד בין `gcr.io/kaggle-images/python` (CPU-only) לבין `gcr.io/kaggle-gpu-images/python` (GPU).

הבדיקה מאמתת שה-workflow כבר שולח `--accelerator NvidiaTeslaT4`, וקובץ metadata שנמשך מהשרת מציג `enable_gpu=true` ו-`machine_shape=NvidiaTeslaT4`. לכן אין בסיס לקביעה פשוטה שהשמטת `--accelerator` היא הפתרון. שדות ה-Docker הנוספים אינם חלק מה-schema המתועד ואין להסתמך עליהם, אך גם הסרתם לבדה אינה מוכחת כפתרון לבעיה בצד ה-runtime.

## ממצאי ייעול — חמש המלצות מדורגות

### 1. לעצור הפעלה אוטומטית של GPU probe בכל שינוי תיעוד

**מצב נוכחי:** `on.push.paths` כולל את `.github/workflows/kaggle-free-gpu-preflight.yml` ואת `lab/kaggle/**`. התיקייה כוללת גם קובץ Markdown תיעודי. שינוי מסמך בלבד יכול להגיש שוב kernel חיצוני.

**הצעה:** להפוך GPU runtime probe ל-`workflow_dispatch` בלבד, לאחר שהסביבה נחשבת לא יציבה. אם נדרשת בדיקה אוטומטית על שינויי קוד, ליצור בדיקת static-only נפרדת שאינה מבצעת `kaggle kernels push` ואינה צורכת GPU quota.

**מדד:** אפס הגשות GPU על שינויי Markdown; מספר הגשות חיצוניות רק כאשר הופעלה בדיקה ידנית.

**Rollback:** להחזיר את push trigger לאחר שיש ראיית תיקון לבעיה.

### 2. להשתמש רק ב-schema המתועד ל-kernel metadata

**מצב נוכחי:** `prepare_kaggle_probe.py` כותב `docker_image` ו-`docker_image_pinning_type`, שאינם מופיעים בשדות הנתמכים בתיעוד הרשמי שנבדק.

**הצעה:** להסיר תלות בשדות אלו, להשתמש בשדות המתועדים (`enable_gpu`, `machine_shape`) וב-`--accelerator NvidiaTeslaT4`, ולהשוות את metadata שהוחזר מהשרת ל-metadata שהוגש. אין להוסיף image pin חדש בלי תיעוד רשמי או תשובת Kaggle.

**מדד:** שוויון בין ערכי ההגשה ל-readback; image runtime שנפתר ל-GPU; `torch.version.cuda` שאינו null ו-`cuda_available=true`.

**סיכון:** הסרת השדות הלא מתועדים עשויה שלא לפתור את התקלה אם הבעיה בצד הקצאת ה-runtime. לכן אין לבצע עוד push רק על סמך שינוי זה.

**Rollback:** לשמור את JSON המקורי ב-diff/commit ולחזור אליו אם Kaggle מפרסם schema תומך אחר.

### 3. להוסיף circuit-breaker לתקלת CPU-image חוזרת

**מצב נוכחי:** 29 כישלונות חוזרים ב-workflow אחד; לפחות ה-run האחרון מוכיח שהסביבה בפועל הייתה CPU-only.

**הצעה:** אחרי תוצאת `nvidia-smi=FileNotFoundError` יחד עם `torch.version.cuda=null` ו-`gpu_device_count=0`, לסווג את התוצאה `runtime_image_mismatch` ולחסום ניסיונות GPU אוטומטיים נוספים עד לשינוי חיצוני/תצורה מתועד. להשאיר read-only status זמין.

**מדד:** מספר ניסיונות חוזרים לאחר אותה חתימת תקלה = 0.

**Rollback:** הסרת circuit-breaker לאחר שמאמת סטטי או שינוי runtime מאומתים.

### 4. לשמר את שערי ההגנה הקיימים

**מצב נוכחי:** ה-workflow בודק quota, מזהה sessions פעילים, מסרב להגיש kernel אם יש session קודם, ומסיר credentials בסיום. אלה הגנות מועילות.

**הצעה:** להשאיר את ה-read-only status check, ה-quota check, ה-active-session guard ו-cleanup של credentials. אין לשנותם כחלק מהייעול.

**מדד:** אין sessions כפולים; כל status לא פתור ממשיך לחסום submission; אין credential artifacts.

### 5. להפריד בין בדיקת קוד לבין בדיקת חומרה

**מצב נוכחי:** שינוי בקובצי Kaggle יכול להפעיל workflow שמתקין CLI, מאמת credentials, בודק quota, מנהל kernels ושולח notebook לשרת.

**הצעה:** ליצור בדיקת static-only מהירה שמאמתת JSON schema, notebook structure, generated metadata, flags, ושה-notebook אינו טוען מודל או dataset. רק dispatch ידני יבדוק את סביבת Kaggle עצמה.

**מדד:** זמן static CI לעומת GPU run; אפס API submissions בריצת static; אותם תנאי בטיחות נשמרים.

**Rollback:** אפשר להסיר את workflow ה-static בלי להשפיע על GPU preflight.

## Gate לפני ניסיון GPU עתידי אחד

אין להגיש עוד kernel עד שמתקיים שינוי אחד לפחות:
- Kaggle מאשר שה-runtime provisioning תוקן;
- שינוי בגרסת Kaggle CLI או בפרמטר accelerator נתמך נבדק;
- שינוי metadata/תצורה מתועד גורם ל-readback להציג GPU runtime ולא CPU image.

לאחר מכן:
1. בדיקת authentication ו-status לקריאה בלבד.
2. אימות שאין kernel פעיל ושקיימת quota.
3. submission יחיד בלבד עם `NvidiaTeslaT4`.
4. בדיקת `nvidia-smi`, `torch.version.cuda`, `torch.cuda.is_available()` וספירת devices.
5. אם אחד מהם מצביע על CPU-only, לעצור — בלי retry אוטומטי.

## גבולות ותוצאה

- זהו audit לקריאה בלבד של GitHub Actions, Kaggle metadata ו-docs ציבוריים.
- לא הופעל workflow, לא נשלח kernel, ולא נצרכה quota במהלך הבדיקה.
- לא שונו stage-c, main, production, workflows, secrets, נתוני train/validation/test, checkpoints או weights.
- לא הורדו/נטענו DictaLM weights ולא הופעל אימון.
- אין PR או merge.

**הצעה למסלול האורכי:** לאמץ תחילה את ההפרדה בין static validation ל-GPU runtime probe ידני; אין לתזמן ניסיון GPU נוסף לפני פתרון ה-image mismatch.
