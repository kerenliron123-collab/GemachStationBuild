# DictaLM על Kaggle T4x2 — הכנת סביבת ריצה וטעינה בלבד
תאריך: 30 בדצמבר 2026  
ענף: `torah-ws3-gpu-runtime-20261230`

## החלטה תמציתית

- **PASS** לבדיקת טעינה לקריאה בלבד של משקולות DictaLM על שני כרטיסי T4 בזה אחר זה, ב־FP16. דוח מלא נמצא ב־`lab/sentence_learning/evidence/dictalm-t4x2-readonly-load-2026-12-30.json`.
- **NO-GO** לאימון LoRA. הצלחת טעינת הבסיס אינה פותחת אימון; שערי הנתונים, אישורי האימון וההערכה העיוורת נשארים נפרדים וסגורים.
- לא בוצע GPU preflight חוזר. העובדה ששני כרטיסי T4x2, CUDA 13.0 וזיכרון/חישוב עברו preflight נלקחה כנתון שסיפק המשתמש.

## מה אומת במאגר ובמקורות

1. הענף קיים. מסמך התיאום המבוקש `PARALLEL_WORKSTREAMS_2026-12-30.md` **אינו נמצא בענף**. המסמך הזמין הוא `PARALLEL_WORK_PLAN_2026-12-29.md`; הוא מחייב הפרדת ענפים, נתונים ושערי הרשאה, ואוסר הפעלת אימון לפני אישור ושער איכות.
2. תוכנית DictaLM הקיימת משתמשת במודל `dicta-il/DictaLM-3.0-1.7B-Instruct`, ב־revision הקבוע `5add44d6941d6ffb9eb6cc6b516f9fb4fd472494`, ב־Qwen3 ובטוקנייזר עם chat template. ה־chat-template SHA-256 המאומת הוא `00d3026f698ff7f844f9b489b1491b5423ed872b2e5bd7e68b0596c53f7ed784`.
3. מאגר Hugging Face מציג `model.safetensors` בגודל 3,441,185,576 bytes (כ־3.44GB עשרוני); כל מאגר המודל באותו revision תופס כ־3.45GB. יש לדרוש לפחות 8GiB פנויים במטמון לפני הורדת המודל כדי להשאיר מרווח לקבצי עזר ולפעולות זמניות.
4. ה־T4 מספק 16GB זיכרון והוא Compute Capability 7.5. הזיכרון של שני הכרטיסים אינו מאגר מאוחד: טעינה לכרטיס יחיד עדיין מוגבלת לזיכרון של אותו כרטיס.
5. המאמן הנוכחי טוען את הבסיס ואז קורא `model.to(cuda:<device_index>)`; הוא אינו מפעיל במפורש `device_map="auto"` או חלוקת משקולות. לכן שני הכרטיסים אינם מנוצלים אוטומטית כמאגר זיכרון יחיד.
6. ה־preflight הקודם מ־28 בדצמבר בדק Python 3.11, PyTorch CPU 2.16.0, ממשקי Transformers/PEFT/TRL ויצר SFTTrainer על GPT-2 זעיר. הוא בדק את ארכיטקטורת DictaLM על `meta device` בלבד. הוא **לא** הוריד או טען טנסורים של DictaLM.
7. קובץ הדרישות הישן הפנה להתקנת CUDA 13.2. לסביבת CUDA 13.0 נבחרה נעילה נפרדת: PyTorch 2.14.1 עם wheel רשמי cu130, וחבילת שאר הספריות לפי ה־freeze המדויק שנוצר בהרצת software preflight 52380499716. גרסאות HF stack שננעלו: Transformers 5.27.1, Datasets 5.2.0, PEFT 0.22.0, TRL 1.20.0, Accelerate 1.16.0, Safetensors 0.8.0, Hub 2.8.0, SentencePiece 0.2.1, Protobuf 6.33.6 ו־tokenizers 0.23.3.

## התאמת T4 ודיוק

- PyTorch 2.14.1 מספק wheel רשמי ל־CUDA 13.0.
- CUDA 13.x דורש דרייבר NVIDIA בגרסה 580 ומעלה. בדיקת Kaggle שסופקה עברה; סקריפט הטעינה יוודא ש־PyTorch רואה CUDA 13.0, אך לא יריץ מחדש את בדיקת ה־GPU הקודמת.
- T4 הוא Turing, CC 7.5, ללא BF16 טבעי. `torch.cuda.is_bf16_supported()` עשוי לדווח true בגלל emulation; לכן מדיניות הפרויקט משתמשת ב־BF16 רק מ־CC 8.0 ומעלה, וב־FP16 ב־T4.
- בדיקת הטעינה בפועל בחרה `torch.float16` בשני כרטיסי T4. PyTorch דיווח `bf16_emulation_reported=true`, אך `bf16_native_supported=false`; לא נעשה שימוש ב־BF16.
- בשני הכרטיסים נמדד peak VRAM של 3,441,689,600 bytes; לאחר הטעינה נשארו 12,074,156,032 bytes פנויים. המדידה היא של טעינת הבסיס בלבד, ואינה מוכיחה זיכרון מספיק לאימון LoRA.
- סף 8GiB פנויים הוא סף שמרני לבדיקת טעינה, לא הוכחה שמספיק לאימון LoRA ב־batch/sequence המוגדרים. אימון עדיין דורש מדידת peak memory אמיתית וריצה מורשית נפרדת.

## שחזור ההתקנה ב־Kaggle

ב־Notebook חדש או session נקי, לאחר בחירת GPU שכבר הוקצה, מהרצת שורש המאגר:

```bash
python --version
python -m pip install --no-cache-dir torch==2.14.1 --index-url https://download.pytorch.org/whl/cu130
python -m pip install --no-cache-dir -r lab/sentence_learning/dictalm_t4x2_runtime_lock.txt
python -m pip check
```

הנעילה מכילה את כל גרסאות חבילת התוכנה וה־transitive packages שנרשמו ב־CI הקודם, למעט PyTorch שהותקן בנפרד כמנוע cu130. חבילות CUDA הנלוות ל־wheel נפתרות לפי metadata של PyTorch; לכן לאחר ההתקנה יש לשמור את ה־freeze המלא של Kaggle:

```bash
python -m pip freeze --all > /kaggle/working/dictalm-t4x2-resolved-freeze.txt
```

## בדיקת טעינה בלבד — ללא נתונים וללא אימון

```bash
python lab/sentence_learning/dictalm_t4x2_load_smoke.py \
  --output-dir /kaggle/working/dictalm-t4x2-load-smoke \
  --min-free-vram-gb 8 \
  --min-free-disk-gb 8
```

הסקריפט:
- מאמת Python, גרסאות ספריות ו־CUDA 13.0.
- מוודא ששני הכרטיסים הם T4 ב־CC 7.5.
- טוען config וטוקנייזר מ־revision נעול, ובודק hash של chat template.
- בודק שיש לפחות 8GiB פנויים בכל כרטיס ו־8GiB פנויים בדיסק המטמון.
- טוען את משקולות DictaLM על GPU אחד בכל פעם, בהתאם לנתיב הטעינה של המאמן; בודק שאין missing/unexpected/mismatched keys, שכל הפרמטרים נמצאים על הכרטיס ושהם קפואים, מודד peak VRAM ומשחרר את המודל לפני בדיקת הכרטיס הבא.
- אינו מקבל נתיב dataset, אינו טוען train/validation/test, אינו טוען blind test, אינו יוצר Trainer/optimizer/adapter ואינו מבצע forward או train.
- דוח ה־PASS בפועל מאשר בשני הכרטיסים `checkpoint_keys_all_loaded=true`, אפס missing/unexpected/mismatched/error keys, וכל הפרמטרים frozen ועל ה־GPU המתאים.

תוצר:
`/kaggle/working/dictalm-t4x2-load-smoke/dictalm-t4x2-model-load-smoke.json`

## מה נחשב הצלחה

כל אלה נדרשים:
- `status=passed`
- שתי בדיקות GPU הושלמו בהצלחה (שני כרטיסי T4)
- revision ו־chat template תואמים
- כל משקולות הבסיס הועלו לכרטיס הבדיקה וקפואות
- נשמרים שדות VRAM לפני/אחרי ושיא הקצאה לכל כרטיס
- `datasets_loaded=false`, `blind_test_loaded=false`, `training_started=false`, `model_weights_changed=false`
- `pip check` ללא שגיאות

## Go/No-Go לניסוי הראשון

| רכיב | מצב |
|---|---|
| GPU preflight פיזי | PASS לפי פלט Kaggle שסופק; לא הורץ שוב |
| תוכנת HF stack / API | PASS בבדיקת CPU קודמת |
| Python minimum | תוקן מ־3.10 ל־3.11 |
| התאמת CUDA wheel ל־CUDA 13.0/T4 | GO לפי wheel רשמי וארכיטקטורת Turing |
| משקולות DictaLM בפועל על T4 | PASS — שני כרטיסי T4 נטענו ב־FP16; ראו JSON evidence |
| זיכרון שיא לכל כרטיס | PASS — 3,441,689,600 bytes; 12,074,156,032 bytes פנויים לאחר טעינה |
| אימון LoRA | NO-GO עד מעבר load smoke, אישורי אימון נפרדים, dataset מורשה ושער blind איכותי |
| blind test / נתוני אימון | לא נטענו ולא ייטענו בבדיקה זו |
| שינוי משקולות | לא בוצע |

## תוצאת ביצוע בפועל — 30 בדצמבר 2026

- דוח Kaggle: `status=passed`, נוצר ב־20:21:40 UTC, עבור commit `a95036c63b8c9b3ac5b99589231a515512184c47`.
- שני devices: `Tesla T4`, CC 7.5; precision: `torch.float16`; 1,720,574,976 פרמטרים בכל model.
- בכל device: אפס missing/unexpected/mismatched/error keys, כל הפרמטרים frozen ועל ה־GPU.
- peak allocated: 3,441,689,600 bytes; free VRAM after load: 12,074,156,032 bytes.
- read-only guards: train/validation/test/blind-test לא נטענו; Trainer/optimizer/adapter לא נוצרו; weights לא השתנו.
- תוכנת ה־virtualenv: `pip check` החזיר `No broken requirements found`. אזהרת `sitecustomize` על `wrapt` הופיעה אך לא חסמה טעינה או בדיקה.
- GitHub Actions run `52832050601` הסתיים `cancelled` בשלב הורדת הדוח/האימות, ולכן לא העלה ארטיפקט. הדוח המלא נשמר בענף ומאמת את הטעינה; אין צורך בהרצת GPU חוזרת.
- לא בוצע GPU preflight נוסף ולא התחיל אימון.


## עדכון איסוף ראיות — 31 בדצמבר 2026

- ריצת GitHub `52832050601` היא `cancelled`, לא `success`; שלב הורדת הדוח בוטל ולא נוצר ארטיפקט GitHub. תוצאת הטעינה נשארת PASS לפי קובץ ה־JSON המלא שנלכד מ־Kaggle והתחייב למאגר.
- נוסף מאמת סטטי לדוח, תשע בדיקות יחידה ו־workflow פעיל `.github/workflows/dictalm-t4x2-evidence-validation.yml`. הוא לא מתחבר ל־Kaggle ולא מפעיל GPU.
- עדיין לא נצפתה ריצת CI עבור ה־workflow החדש; אין לטעון שהוא עבר עד שתתקבל תוצאה מרוחקת.


## אימות CI נוסף — 31 בדצמבר 2026

- [Run 52958415946](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52958415946): הצלחה. המאמת הסטטי לדוח ה־JSON עבר קומפילציה, תשע בדיקות יחידה ואימות של הדוח השמור; ארטיפקט [18326769033](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52958415946/artifacts/18326769033) נשמר.
- [Run 52958567278](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52958567278): הצלחה בבדיקת סביבת התוכנה/API על CPU. בדיקה זו השתמשה במודל דמה קטן בלבד לצורך יצירת SFTTrainer; לא הורדו משקולות DictaLM האמיתיות, לא נטענו נתוני המקור ולא נקרא `trainer.train()`.
- ריצת האיסוף `52832050601` הסתיימה `cancelled` ולא העלתה ארטיפקט. תוצאת הטעינה עצמה נשענת על דוח Kaggle השמור, אשר אומת בנפרד ב־CI הסטטי.
- אין להסיק מכך מוכנות לאימון: הרשאות הפרויקט ושער האיכות העיוור נשארים תנאי NO-GO נפרדים.
