# HANDOFF — DictaLM GPU runtime / Kaggle T4x2
תאריך: 2026-12-30  
מאגר: `kerenliron123-collab/GemachStationBuild`  
ענף: `torah-ws3-gpu-runtime-20261230`

## תוצאה — שער טעינת המודל

**PASS מאומת בדוח Kaggle לקריאה בלבד**, נוצר ב־2026-12-30 בשעה 20:21:40 UTC. הדוח נשמר ב־`lab/sentence_learning/evidence/dictalm-t4x2-readonly-load-2026-12-30.json`.

- שני כרטיסי `Tesla T4`, כל אחד Compute Capability 7.5, נבדקו בזה אחר זה.
- בשני הכרטיסים כל 1,720,574,976 הפרמטרים נטענו ב־`torch.float16`. `bf16_native_supported=false`; PyTorch דיווח על BF16 emulation, ולכן לא נעשה בו שימוש.
- בשני הכרטיסים: `checkpoint_keys_all_loaded=true`; `missing_keys=0`, `unexpected_keys=0`, `mismatched_keys=0`, `error_msgs=0`.
- שיא הקצאת VRAM לכל כרטיס: 3,441,689,600 bytes (כ־3.20 GiB). זיכרון פנוי לפני טעינה: 15,526,068,224 bytes; לאחר טעינה: 12,074,156,032 bytes (כ־11.25 GiB).
- Revision ו־chat-template SHA-256 תואמים לערכים הנעולים. PyTorch: `2.14.1+cu130`; CUDA build: `13.0`.
- `pip check` בסביבת ה־virtualenv לא מצא דרישות חבילה שבורות. הודעת `sitecustomize / wrapt` הופיעה כאזהרה לא חוסמת; הטעינה והדוח הסתיימו בהצלחה.

ה־smoke בוצע ללא train/validation/test או blind-test, ללא Trainer/optimizer/adapter, ללא forward וללא שינוי משקולות. כל שדות `read_only_guards` בדוח הם `false`.

ההרצה המתוזמרת הראשית `52832050601` הסתיימה ב־`cancelled` בשלב הורדת ואימות הדוח, ולכן לא נוצר לה ארטיפקט GitHub. דוח Kaggle המלא כבר נשמר בענף ואימת את טעינת הבסיס. אין להריץ שוב GPU רק כדי לשחזר את שלב האיסוף.

## קבצים שנוספו

- `lab/sentence_learning/dictalm_t4x2_runtime_lock.txt` — נעילת חבילות Python לפי freeze של CI מוצלח, למעט PyTorch שמותקן בנפרד מ־cu130.
- `lab/sentence_learning/dictalm_t4x2_load_smoke.py` — טעינת base checkpoint בלבד; בודק כל T4 בנפרד, התאמת checkpoint keys, ומפיק JSON עם VRAM.
- `lab/sentence_learning/DICTALM_KAGGLE_T4X2_RUNTIME_2026-12-30.md` — ממצאים, פקודות שחזור, שערי הצלחה ו־Go/No-Go.
- `lab/sentence_learning/dictalm_environment_preflight.py` — עדכון דרישת Python ל־3.11 כדי להתאים ל־Transformers 5.27.1 ול־HF stack.
- `lab/sentence_learning/test_dictalm_environment_preflight.py` — בדיקה שמוודאת ש־Python 3.10 נחסם.
- `lab/sentence_learning/dictalm_precision.py` ו־`test_dictalm_precision.py` — מדיניות BF16 טבעי לפי Compute Capability; T4/7.5 משתמש ב־FP16. שלושת מבחני המדיניות עברו ב־CI.
- `lab/sentence_learning/evidence/dictalm-t4x2-readonly-load-2026-12-30.json` — דוח הטעינה המלא שעבר.
- `lab/kaggle/dictalm_t4x2_load_smoke.ipynb` — מחברת Kaggle אוטומטית המושכת את ראש ענף המחקר ומריצה טעינה מבודדת.
- מסמך זה.

## עובדות נעולות

- DictaLM: `dicta-il/DictaLM-3.0-1.7B-Instruct`
- Revision: `5add44d6941d6ffb9eb6cc6b516f9fb4fd472494`
- Architecture: Qwen3 / Qwen3ForCausalLM
- Chat template SHA-256: `00d3026f698ff7f844f9b489b1491b5423ed872b2e5bd7e68b0596c53f7ed784`
- PyTorch: `2.14.1` עם CUDA wheel `cu130`
- Stack: Transformers 5.27.1, Datasets 5.2.0, PEFT 0.22.0, TRL 1.20.0, Accelerate 1.16.0, Safetensors 0.8.0, Hugging Face Hub 2.8.0, SentencePiece 0.2.1, Protobuf 6.33.6, tokenizers 0.23.3.
- Model checkpoint file: 3,441,185,576 bytes. דרישת דיסק לבדיקה: 8GiB פנויים.
- דרישת טעינה: לפחות 8GiB VRAM פנויים בכל GPU בנפרד. שני T4 אינם מאחדים את הזיכרון ל־32GB.
- CUDA 13.x דורש דרייבר NVIDIA בגרסה 580 ומעלה; בדיקת ה־GPU שסופקה כבר עברה ואינה מורצת מחדש.
- המאמן הקיים משתמש בכרטיס פעיל יחיד; אינו מגדיר במפורש חלוקה של checkpoint בין GPUs.

## סטטוס עדכני

- GPU preflight: PASS לפי הפלט הקודם; לא הורץ מחדש.
- HF stack / APIs: PASS בבדיקת software preflight.
- מדיניות precision: PASS; שלושת מבחני היחידה עברו ב־CI (`52830921536`).
- טעינת checkpoint בפועל על שני T4 ב־FP16: **PASS** לפי דוח JSON מלא.
- אימון LoRA: **NO-GO / NOT STARTED** עד השלמת שערי המקורות, אישורי האימון הספציפיים, מערך SFT מופרד ו־blind quality gate.
- train/validation/test/blind-test: NOT LOADED.
- Trainer/optimizer/adapter: NOT CREATED.
- Base/adapter weights changed: FALSE.

## הצעד הבא

לסיים בדיקת CI סטטית של דוח ה־JSON השמור בלבד (ללא Kaggle וללא GPU), ואז להתמקד בסגירת הרשאות המקורות ובשער האיכות העיוור. אין לפתוח אימון לפני מעבר השערים הללו.

## גבולות

לא שונו `main`, קוד ייצור או משקולות. לא הורץ GPU preflight, לא הופעל אימון, ולא נטענו train/validation/test או blind test.


## תיקון מצב — 31 בדצמבר 2026

- ריצת GitHub המתוזמרת `52832050601` הסתיימה `cancelled` בשלב הורדת/אימות הדוח, ולא העלתה ארטיפקט. אין להציג אותה כהצלחה. טעינת המודל עצמה מאומתת בדוח Kaggle השמור: `status=passed` עבור שני כרטיסי T4.
- נוסף מאמת סטטי `validate_dictalm_t4x2_readonly_evidence.py`, תשע בדיקות יחידה ו־workflow `.github/workflows/dictalm-t4x2-evidence-validation.yml`. workflow זה בודק את ה־JSON הקיים בלבד, ללא Kaggle וללא GPU.
- workflow הוגדר כ־active, אך עדיין לא נצפתה ריצת Actions תואמת. תוצאת ה־CI הסטטית ממתינה ואינה מסומנת PASS.
- אין צורך בהרצת GPU חוזרת. אימון נשאר NO-GO; לא שונו משקולות ולא בוצעה פעולה ב־main.


## אימות סטטי הושלם — 31 בדצמבר 2026

- [CI 52958415946](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52958415946) הסתיים SUCCESS: קומפילציה, תשע בדיקות יחידה ואימות עצמאי של דוח Kaggle השמור עברו. לא הופעל GPU ולא ניגשנו ל־Kaggle בהרצה זו.
- ארטיפקט סיכום: [18326769033](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52958415946/artifacts/18326769033), SHA-256 `ca1ffae357bb869ce24ff958d8d2ea9dfc4fb11c974a7e26b57606ab30ea04c7`.
- [בדיקת תוכנה/API 52958567278](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52958567278) הסתיימה SUCCESS. זו בדיקת CPU בלבד: חבילות, API ומודל דמה זעיר בזיכרון; לא הורדו משקולות DictaLM האמיתיות ולא נקרא `trainer.train()`.
- ריצת האיסוף המקורית `52832050601` הסתיימה `cancelled` בשלב הורדת הדוח. היא לא יצרה ארטיפקט; הצלחת הטעינה עצמה מבוססת על דוח Kaggle שנשמר ונבדק.
- המצב נשאר: GPU/read-only load PASS, software/API PASS, אימון NO-GO עד השלמת שער המקורות ושער האיכות העיוור. לא שונו משקולות או main.
