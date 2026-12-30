# GPU readiness — branch report

Date: 29 December 2026

## Scope and safety

This branch is isolated from `main` and `torah-lab-stage-c`. The work here is limited to checking external accelerator access and a hardware-only smoke test. No model, model weights, Torah training corpus, blind-evaluation set, SFT job, or LoRA job is used or started.

## Base

- Base branch: `torah-lab-stage-c`
- Base commit at branch creation: `1fabcfad056058cccf3d2219d74f1be2ad487608`
- Work branch: `torah-gpu-readiness`

## Original blocker confirmed from GitHub Actions logs

Prior run: [Kaggle GPU preflight run 4](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52399346620), 28 December 2026.

The run failed before preparing or submitting a Kaggle kernel. The log establishes:

1. The GitHub secret `KAGGLE_API_TOKEN` was present.
2. Its value was JSON credentials content, not a raw `KGAT_` personal access token.
3. The old workflow tried to authenticate by treating that JSON as a token.
4. The diagnostic step had a malformed here-document and literal escaped `${RUNNER_TEMP}` path expressions; it therefore failed to capture the underlying Kaggle CLI diagnostic.

No Kaggle kernel was created, no GPU was allocated, and no GPU quota was consumed in that run. This was an authentication/runner configuration failure, not evidence of GPU scarcity or a Kaggle queue shortage.

## Corrections made on this branch

- The workflow now parses a JSON credential object only inside the ephemeral GitHub runner, writes it to a temporary `KAGGLE_CONFIG_DIR/kaggle.json` with mode `0600`, and suppresses credential values. A raw `KGAT_` token remains supported.
- The workflow confirms authentication with a read-only `kaggle kernels list` request before attempting any kernel creation.
- The queue guard now inspects only existing project GPU-preflight kernels. It no longer invents a status lookup for a kernel that has never been created, and unrelated notebooks owned by the same account do not block this probe.
- The notebook now records actual CUDA allocation and reservation in addition to the device name, CUDA availability, VRAM, and a small CUDA matrix multiplication result.
- The runner checks quota before submission, uses a private Kaggle notebook with `NvidiaTeslaT4` / GPU T4 ×2, has a 600-second kernel timeout, and uploads only the hardware report.

## Current verification status

- Kaggle API authentication using the existing JSON credential secret: passed.
- Local GPU metadata validation: passed.
- Kaggle GPU quota query: passed, but a quota row is not proof of account eligibility or an allocation.
- Project GPU request submission: accepted by Kaggle.
- Actual NVIDIA GPU allocation: failed to materialize in four inspected runs; all produced the standard CPU image.
- CUDA detection, VRAM allocation, and GPU compute smoke test: failed; no device detected.
- The notebook confirmed no model weights, no datasets, and no training were used.

Do not describe GPU readiness as passed until a report shows `gpu_preflight_passed`, a CUDA-capable NVIDIA device is detected, actual VRAM is allocated, and the matrix operation succeeds.

## What remains before controlled model training

1. Complete this hardware-only preflight and preserve its report.
2. Complete the separate DictaLM software/API environment preflight.
3. Keep source/training permissions and the blind-quality gate independent; GPU access does not approve any source, unlock the blind set, or authorize training.
4. Only after all independent gates are passed may a separately authorized controlled training run be considered.

## Changes

- Notebook memory allocation report and assertions: commit `754fa0da9e01ec6ee38eba1f927b663573d0b674`.
- Authentication path, queue guard, and GPU-branch workflow trigger: commit `40c94ff0eb46874da50257e767615dc904d19812`.


## Actual runtime result — first corrected credential run (29 Dec 2026)

GitHub Actions run [52620380603](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52620380603) authenticated with Kaggle, passed the local metadata check, read-only quota check, and project-kernel queue check, and successfully submitted a private kernel with `--accelerator NvidiaTeslaT4`. Kaggle reported the kernel transitioning through `QUEUED` and `RUNNING`, then `ERROR`.

The hardware report captured by the log was:

- Runtime image: `gcr.io/kaggle-images/python@sha256:7de5e1496c568335455c8bb1f86f5c36f0591e87e92e9aa9f0eefcd07f227c66` (CPU image, not the GPU image).
- PyTorch: `2.11.0+cpu`; `torch.version.cuda` was `null`.
- `/dev/nvidia*`: no device nodes.
- `nvidia-smi`: not found.
- CUDA availability: false; devices: 0; GPU memory allocation and compute: false.
- No model weights, datasets, or training were loaded or started.

This proves the first authenticated Kaggle run did execute a kernel but was silently assigned the standard CPU runtime despite the requested T4 accelerator. It does not prove whether the remaining issue is Kaggle's backend/account allocation or image metadata selection.

A second attempt on the original image-pinned configuration, [run 52620430616](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52620430616), submitted another kernel version and produced the identical CPU-only report: the same standard CPU image, `torch 2.11.0+cpu`, no CUDA, no NVIDIA nodes, and zero devices.

## Follow-up correction and second run

Kaggle CLI issue [#1197](https://github.com/Kaggle/kaggle-cli/issues/1197) documents a related case where a pinned CPU/GPU Docker image caused a requested accelerator workload to execute on the standard CPU image. The documented workaround is to remove the `docker_image` pin and retain `docker_image_pinning_type: latest`, while ensuring the notebook does not carry a `dockerImageVersionId`.

On 29 December 2026 commit `d0b94321ccc73c6fed7150fb06f7c7cd913d116a`:
- Removed the explicit `docker_image` field from the generated Kaggle kernel metadata.
- Kept `machine_shape=NvidiaTeslaT4`, `enable_gpu=true`, and `docker_image_pinning_type=latest`.
- Changed the local guard to require that no `docker_image` pin is present.
- The notebook remains free of Kaggle Docker-image version metadata.

Third run after removing the explicit image pin: [52620743418](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52620743418), completed with the same hardware result: Kaggle accepted the T4 request and entered QUEUED/RUNNING, but the runtime was still `gcr.io/kaggle-images/python`, PyTorch `2.11.0+cpu`, CUDA unavailable, no NVIDIA device nodes, and no GPU memory allocation. Removing the explicit `docker_image` field therefore did not resolve the allocation problem.

Fourth run: [52620890289](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52620890289), triggered by a documentation-only update before the push path filter was narrowed, completed with the same CPU-only result: standard Kaggle CPU image, PyTorch `2.11.0+cpu`, no CUDA, and no NVIDIA device allocation. It did not load model weights or training data.

## Current factual status

- Kaggle credential handling and API authentication: passed.
- GPU request submission: passed.
- Actual NVIDIA device allocation for the Fresh notebook: not yet established; the four earlier CPU reports belonged to the different gpu-image notebook.
- CUDA, real VRAM allocation, and compute smoke test: not yet established.
- This branch is not GPU-ready until a successful hardware report is saved and verified.


## Account eligibility finding

Kaggle staff have stated that GPU accelerator access is restricted to phone-verified accounts (see [product feedback 268333](https://www.kaggle.com/product-feedback/268333), [product feedback 766456](https://www.kaggle.com/discussions/product-feedback/766456), and [product feedback 659381](https://www.kaggle.com/product-feedback/659381)). However, those eligibility statements do not establish the cause of the earlier CPU-only results: all four prior API runs targeted the wrong `torah-lab-gpu-preflight-gpu-image` notebook, not the Fresh notebook shown by the user. The screenshot now confirms that GPU T4 x2 is selected in the Fresh notebook's editor draft. Therefore missing phone verification must not be treated as the current diagnosis. The actual Fresh runtime remains untested until the exact existing Fresh notebook is pushed and run.

## Preventing unnecessary accelerator retries

A documentation-only update previously triggered another run because the old path filter covered all of `lab/kaggle/**`. The path filter has now been narrowed to the probe implementation and notebook only. In addition, the workflow's GPU job now runs only by manual dispatch with an explicit boolean confirmation that the Kaggle account has completed the required phone verification and the UI enables GPU accelerators. Pushes can no longer spend GPU quota merely because code or report files changed.


## Corrected target after the user's Kaggle UI screenshot — 29 December 2026

The user's screenshot shows a Kaggle Notebook titled **Torah Lab GPU Preflight Fresh**, with URL slug `kerenavigdor/torah-lab-gpu-preflight-fresh`. In Settings → Accelerator, the check mark is beside **GPU T4 x2**. The same screenshot shows `Draft saved`, `Draft Session off`, and a `Save Version 7` control. This is evidence that the Fresh notebook's editor draft has GPU T4 x2 selected; it is not yet evidence that a runtime session has allocated a GPU.

Important correction: the four earlier GitHub Actions runs did **not** target this Fresh notebook. The old generator created/updated `kerenavigdor/torah-lab-gpu-preflight-gpu-image`. Those four CPU-only reports therefore describe the wrong Kaggle notebook and cannot be used to conclude that the Fresh notebook is ineligible, that phone verification is missing, or that GPU allocation fails for the Fresh notebook.

Kaggle's CLI maintainers confirm that `NvidiaTeslaT4` is the API identifier for **GPU T4 x2**; it represents two T4 GPUs. They also explain that selecting an accelerator in the editor changes the interactive draft until a version is saved, and that `kaggle kernels push` updates an existing kernel when the exact ID is supplied (otherwise it creates a new kernel). References: [Kaggle CLI issue #1196](https://github.com/Kaggle/kaggle-cli/issues/1196), [Kaggle kernel CLI documentation](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md).

## Fresh notebook targeting correction

The generator now targets `<authenticated-account>/torah-lab-gpu-preflight-fresh`, matching the screenshot's slug. Before writing metadata or submitting a run, it checks the read-only owned-kernel listing for that exact full reference and fails closed if it is absent. It must not silently create a new notebook under another slug. The workflow now lists up to 100 owned kernels and labels the step as updating the exact existing Fresh notebook. It preserves `enable_gpu=true`, `machine_shape=NvidiaTeslaT4`, `docker_image_pinning_type=latest`, and the no-image-pin rule.

The manual workflow confirmation now asks the user to confirm the exact Fresh notebook shows GPU T4 x2 selected and authorizes one hardware-only smoke test. The workflow is manual-only; a commit or documentation update cannot submit a GPU run. This avoids treating phone verification as established fact or spending quota on an unintended notebook.

## Corrected interpretation of previous results

- Four API-triggered runs targeted `torah-lab-gpu-preflight-gpu-image`, not `torah-lab-gpu-preflight-fresh`.
- Those runs received a CPU runtime, but they do not establish the Fresh notebook's runtime eligibility.
- The Fresh notebook's visible accelerator selection is confirmed from the user's screenshot; an actual running session, CUDA device, VRAM allocation, and matrix operation are still pending.
- Do not reuse the old CPU-only runs as evidence about the Fresh notebook.


## Attempted direct execution from the assistant connection — 29 December 2026

The user explicitly requested that the assistant execute the Fresh notebook GPU smoke test. The branch was briefly configured to allow a narrowly scoped push-triggered hardware-only run and a commit was created on the research branch. GitHub did not create a new Actions run for that commit; the available GitHub connection supports repository file/branch writes and Actions run reads/retries, but does not expose the `workflow_dispatch` action or a direct Actions-run creation operation.

The workflow has therefore been restored to manual-only dispatch with its explicit confirmation input. No new Kaggle kernel was submitted by this attempted invocation, no additional GPU quota was spent, and no model or training data was loaded. The prepared target remains `kerenavigdor/torah-lab-gpu-preflight-fresh` with an exact-existing-kernel guard. The hardware smoke test remains pending.

This is a tool-permission limitation, not another GPU allocation failure. Do not confuse it with the four historical CPU-only runs, which targeted the wrong `gpu-image` notebook.


## Explicit GPU image pin after CPU fallback — 29 December 2026

The post-run read-only pull after submitting an empty `docker_image` showed Kaggle normalized it back to the CPU image `gcr.io/kaggle-images/python@sha256:7de5e149...`, despite `enable_gpu=true` and `machine_shape=NvidiaTeslaT4`. The actual runtime likewise used PyTorch `2.11.0+cpu`, with no CUDA device.

Therefore an empty image field is not sufficient. The generator explicitly sends `gcr.io/kaggle-gpu-images/python` and keeps `docker_image_pinning_type=latest`. Kaggle's `kernels pull --metadata` response after a successful Quick Save returned `docker_image=""` instead of echoing the GPU image field. The post-save gate therefore treats an empty returned field as "no persisted image pin", while still rejecting any non-empty CPU image. The local pre-submit gate requires the official GPU image string, and the actual GPU run uses that explicit image from the runner's local metadata, along with `enable_gpu=true` and `machine_shape=NvidiaTeslaT4`.

Official Kaggle Docker references distinguish the CPU image `gcr.io/kaggle-images/python` from the GPU image `gcr.io/kaggle-gpu-images/python` ([Kaggle Docker image overview](https://hub.docker.com/r/kaggle/python), [Kaggle docker-python README](https://github.com/Kaggle/docker-python/blob/main/README.md)).


## תוצאת GPU בפועל — ריצה חדשה 52623627679 — 29 בדצמבר 2026

- הוסר pin מפורש של תמונת Docker ונוקה גם pin המטא-נתונים של המחברת; הבדיקה משכה מחדש את המטא-נתונים השמורים ואישרה שאין pin של תמונת CPU.
- מכסת Kaggle נקראה בהצלחה: 30.00 שעות GPU נותרו, 0.00 שעות נוצלו לפי תגובת המכסה. זהו נתון מכסה בלבד, לא הוכחת הקצאה.
- Kaggle קיבל את גרסת המחברת 11 והמצב עבר QUEUED ואז RUNNING, אך הסתיים ERROR.
- דו״ח החומרה מתוך הריצה: nvidia_smi_output=FileNotFoundError, torch_cuda_build=null, cuda_available=false, gpu_device_count=0, gpu_memory_allocation_verified=false, gpu_compute_verified=false, status=gpu_preflight_failed.
- לא הורדו משקולות, לא הוטענו נתוני תורה/Blind, ולא הופעל אימון.
- NvidiaTeslaT4 הוא מזהה ה-accelerator המתועד של Kaggle ל-GPU T4 ×2; לכן אין כרגע בסיס לשנות את מזהה החומרה. המצב מעיד שהבקשה התקבלה אך סביבת הריצה בפועל לא הקצתה NVIDIA/CUDA. סיבת ההקצאה בצד Kaggle עדיין אינה מוכחת.
- החלטה תפעולית: אין לשלוח עוד ניסיונות חוזרים עד לבירור הקצאת accelerator בחשבון/בסביבת Kaggle או לקבלת אבחון נוסף. ה-GPU נשאר NOT READY.
- ריצת GitHub Actions: 52623627679 — failed בשלב בדיקת ה-Smoke החומרתי; אין לסמן readiness כ-pass.


## Latest Fresh result after explicit GPU image request — 29 December 2026

The latest attempt was [GitHub Actions run 52624749481](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52624749481), targeting the exact existing notebook `kerenavigdor/torah-lab-gpu-preflight-fresh`.

Before execution, all automation checks passed:
- Local upload metadata contained `enable_gpu=true`, `machine_shape=NvidiaTeslaT4`, `docker_image=gcr.io/kaggle-gpu-images/python`, and `docker_image_pinning_type=latest`.
- The Fresh metadata-only Quick Save succeeded.
- A read-only pull confirmed no notebook-level `dockerImageVersionId` or non-empty CPU pin before the actual run.
- The Quick Save session settled, quota check passed, and no other active project GPU probe was found.
- The run submitted successfully as Kaggle kernel version 14.

The actual runtime still failed the hardware smoke test:
- `KAGGLE_DOCKER_IMAGE`: `gcr.io/kaggle-images/python@sha256:7de5e1496c568335455c8bb1f86f5c36f0591e87e92e9aa9f0eefcd07f227c66` (CPU image).
- PyTorch: `2.11.0+cpu`; `torch.version.cuda=null`.
- `/dev/nvidia*`: no device nodes; `nvidia-smi` not found.
- `torch.cuda.is_available()=false`; device count 0; no GPU memory allocation or compute.
- No model weights or datasets were loaded; no training started.

A further read-only pull after the failed run again returned the CPU image pin for the same Fresh notebook, despite the explicit official GPU image in the push request. Therefore the remaining failure is now outside the repository's local metadata configuration: Kaggle accepts the API request and T4 machine shape but provisions/records the CPU image. The exact server-side reason (account entitlement, backend mapping, or service defect) is not exposed by the available API response and must not be guessed.

## Final operational state

- Branch work is isolated to `torah-gpu-readiness`.
- `main` and `torah-lab-stage-c` were not modified.
- The GPU workflow is now manual-only with a confirmation input. Future commits cannot spend GPU quota automatically.
- No additional GPU retries should be made until Kaggle support/account diagnostics explain why a valid `NvidiaTeslaT4` request still gets the CPU image.
- GPU readiness remains **NOT READY**. The smoke test did not pass.


## Kaggle support escalation prepared — 30 December 2026

A support request draft was added at `lab/kaggle/KAGGLE_SUPPORT_REQUEST.md`. It summarizes the reproducible Fresh notebook CPU fallback, the exact API accelerator/image request, the remaining GPU quota observed before the last test, the runtime hardware report, and asks Kaggle to confirm account GPU eligibility and investigate backend provisioning. It also asks for an approved alternative/manual review if SMS verification is required and cannot be completed on the available phone.

No request has been submitted to Kaggle by this assistant. The account owner must sign in to Kaggle's official contact flow and submit the prepared text. The GPU workflow remains manual-only; no more GPU sessions should be submitted until Kaggle responds.


## עדכון תיאום ובדיקת workflow ידני — 30 בדצמבר 2026

- ריצת ה-GPU האחרונה שבאמת שלחה Kernel ל-Kaggle היא run `52624749481` (kernel version 14). Kaggle קיבל את ההגשה, עבר `QUEUED` ו-`RUNNING`, ואז `ERROR`. לוג הריצה מאמת: `nvidia_smi_output=FileNotFoundError`, `torch_version=2.11.0+cpu`, `torch_cuda_build=null`, `cuda_available=false`, `gpu_device_count=0`, `gpu_memory_allocation_verified=false`, `gpu_compute_verified=false`. לא הורדו משקולות ולא הופעל אימון.
- ריצה `52698664222` ב-30.12.2026 06:55Z היא push event על commit `765a22c5f6beb94d00c720838a57c1fdb17ae69f`, אך GitHub החזיר `total_count=0` jobs ו-0 artifacts. לכן זו הייתה ריצת workflow ללא job; אין ראיה שנשלח Kernel חדש או שנצרכה מכסת GPU.
- בביקורת סטטית של `kaggle-fresh-pin-clear-smoke.yml` נמצאו שתי הצהרות `inputs` תחת `workflow_dispatch`, כאשר השנייה דרסה את הראשונה ב-YAML, ותנאי ה-job בדק רק את `confirm_fresh_gpu_test`. הדבר לא אפשר לוודא את שני תנאי האישור שהטופס ביקש.
- תוקן הקובץ ב-commit `5fc894bf7b870a39a3c513c7d66e2f87b32067b0`: שתי ההצהרות נמצאות כעת באותו mapping, וה-job דורש גם `confirm_fresh_gpu_test=true` וגם `confirm_gpu_eligible=true`. ה-trigger נשאר `workflow_dispatch` בלבד. לא הופעלה ריצה בעקבות התיקון, לא הוגש Kernel, ולא נצרכה quota.
- בקשת התמיכה ל-Kaggle נשארה טיוטה ב-`KAGGLE_SUPPORT_REQUEST.md`; היא לא נשלחה. יש צורך שבעל החשבון יגיש אותה בכניסה לחשבון Kaggle. אין לבצע עוד ניסיונות GPU עד לתשובת Kaggle או שינוי חיצוני מתועד.
- מצב סופי: GPU readiness **NOT READY**. אין CUDA, NVIDIA device, VRAM allocation או חישוב GPU מאומתים. אין אימון ואין שינוי משקולות.


## מחקר חלופות GPU — עדכון 30 בדצמבר 2026

הושלם אימות והעמקה של חלופות GPU מול התיעוד העדכני של Modal, RunPod, Hugging Face Jobs, Lambda, Google Colab ו-Vast.ai. הדוח המורחב נמצא ב:
[`GPU_ALTERNATIVES_RESEARCH_2026-12-30.md`](GPU_ALTERNATIVES_RESEARCH_2026-12-30.md).

מסקנות:
- המאמן הנוכחי משתמש בכרטיס CUDA יחיד; אין צורך ב-T4×2 או בפתרון multi-GPU.
- Modal Starter הוא המסלול הראשון לבדיקה ברמת חשבון בלבד: $30 קרדיט חישוב חודשי, ללא רכישה מוקדמת לפי דף התמחור. דרישת SMS בחשבון חדש לא הוכרעה בתיעוד.
- RunPod Secure Cloud עם RTX A5000 24GB הוא המועמד המעשי המוביל אם Modal אינו זמין; מחיר התחלתי שנמצא: $0.27 לשעת GPU, לפני אחסון/משאבים נלווים. דרושים אימות דוא"ל, הגדרת תשלום וקרדיט לפני פריסה; מדריך ההצטרפות מציג 2FA כהמלצה ולא קובע SMS כתנאי.
- Hugging Face Jobs הוא מסלול מנוהל חלופי (L4 24GB: $0.80 לשעה), אך דורש קרדיט חיובי, ותיקיית העבודה זמנית.
- Lambda נשמר כגיבוי יקר יותר לכרטיס 24–48GB. Lightning AI נפסל כרגע כי תיעודו דורש מספר טלפון לא-וירטואלי; Colab מתאים רק ל-smoke test לא מובטח.
- PyTorch 2.16 / CUDA 13.2 תומך ב-Turing 7.5 וב-Ampere 8.6; לכן T4 ו-A5000 תואמים לגרסת ה-CUDA הנעולה.

אין שינוי נוסף במצב GPU: Kaggle נשאר NOT READY; לא נפתח חשבון אצל ספק חלופי, לא נפרס GPU, לא נטענו משקולות או נתוני פרויקט, לא הורץ אימון ולא נפתח Blind. הצעד הבא, אם יוחלט לעבור, הוא בדיקת הרשמה בלבד ל-Modal; אחריה RunPod Secure Cloud, ורק לאחר אימות עלות/חשבון — בדיקת חומרה סינתטית קצרה.

## עדכון אימות SMS והרצה חוזרת — 30 בדצמבר 2026

- המשתמש אישר במפורש שאימות הטלפון/SMS בחשבון Kaggle הושלם. מעתה אין להתייחס לאימות SMS כחסם פתוח בחשבון.
- בוצעה הרצה חוזרת של ה-Job שנכשל בריצה 52624749481 באמצעות GitHub Actions rerun. GitHub אישר את הפעולה; ניסיון חוזר מס' 2 נמצא כעת בתור (queued) בשעה 18:36Z.
- זו אותה בדיקת חומרה בלבד במחברת המדויקת kerenavigdor/torah-lab-gpu-preflight-fresh: nvidia-smi, זיהוי CUDA, VRAM והכפלת מטריצות קטנה. אין בקוד בדיקה הורדת משקולות DictaLM, טעינת dataset, גישה ל-Train/Blind או הפעלת אימון.
- הריצה החוזרת משתמשת ב-commit ההיסטורי של הבדיקה de46e2e3867d6f46b8bbc48963272db012d04535, שנבדק לפני ההפעלה ואומת כי הוא פונה ל-Fresh, מבקש NvidiaTeslaT4 / T4x2 ומריץ רק את בדיקת החומרה.
- לא להסיק הצלחה מהפעלת ה-Job. יש לסמן GPU READY רק אם דו"ח הריצה החוזרת מאשר תמונת GPU, CUDA זמין, התקן NVIDIA מזוהה, זיכרון מוקצה בפועל וחישוב GPU הצליח.
- אם הריצה החוזרת שוב מקבלת סביבת CPU בלבד, אימות ה-SMS כבר לא יהיה הסבר סביר לחסם; נדרש בירור של הקצאת ה-accelerator / התנהגות ה-backend מול Kaggle.
- אימות SMS הוא אישור זכאות חשבון בלבד. הוא אינו מאשר אימון, מקורות, משקולות או פתיחת Blind.
### מעבר מ-queued ל-in_progress

נכון לבדיקה האחרונה אחרי 18:37Z, GitHub Actions run 52624749481 / attempt 2 נמצא ב-in_progress. כל שלבי ההכנה הסתיימו בהצלחה, כולל הגשת kernel ל-Kaggle; שלב ההמתנה לסיום בדיקת החומרה עדיין פעיל. אין עדיין דו"ח חומרה סופי לניסיון החוזר, ולכן GPU readiness נשאר NOT READY עד קבלת דו"ח מאומת.

## עדכון פנייה ל-Kaggle — אימות SMS הושלם — 30 בדצמבר 2026

- המשתמש אישר שאימות ה-SMS בחשבון Kaggle הושלם.
- טיוטת התמיכה עודכנה: הוסרה בקשת החלופה לאימות SMS; הפנייה מתמקדת כעת בהקצאת GPU בפועל לאחר השלמת האימות.
- ניסיון חוזר של בדיקת Fresh נשלח; כל שלבי ההכנה, בדיקת המכסה והגשת Kernel עברו. בשעה 18:36Z דווח in_progress בשלב ההמתנה לתוצאת ה-Kaggle. אין עדיין תוצאת חומרה סופית.
- אם הניסיון יצליח, אפשר להעדיף להישאר ב-Kaggle ולחסוך מעבר ספק. אם ייכשל שוב עם סביבת CPU, החלופות המתועדות הן RunPod Secure Cloud עם A5000 24GB ו-Modal Starter.
- אין אימון, אין טעינת משקולות, אין נתוני תורה ואין Blind בתהליך זה.


## עדכון מאומת לאחר ניסיון חוזר מספר 2 — 30 בדצמבר 2026, 18:47Z

בדיקה ישירה של GitHub Actions API לאחר השלמת ההרצה:

- Run: [52624749481](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52624749481)
- Attempt: 2
- Branch: `torah-gpu-readiness`
- Commit שנבדק: `de46e2e3867d6f46b8bbc48963272db012d04535`
- תוצאה: `completed / failure`.
- שלבים 1–14 הושלמו בהצלחה, לרבות אימות פרטי Kaggle, הכנת המחברת המדויקת, בדיקת המטא-נתונים, בדיקת מכסה, בדיקת התנגשויות והגשת בקשת ההרצה.
- שלב 15, `Wait for Kaggle preflight`, הסתיים בכישלון.
- שלבים 16–17 (הורדת דו"ח החומרה והעלאתו כ-artifact) דולגו. לא קיים artifact בשם `kaggle-gpu-preflight-report` עבור ניסיון זה.
- artifact המטא-נתונים שנוצר לפני ההרצה קיים, אך הוא אינו דו"ח הקצאת חומרה ואינו מוכיח CUDA או GPU.

מגבלת אבחון: ניסיון לקבלת לוגי ה-Job דרך ממשק GitHub API הזמין החזיר BlobNotFound/404. לכן אין כרגע ראיה מספקת אם Kaggle החזיר ERROR, אם הסטטוס נשאר פעיל עד timeout, או מה הייתה הודעת השגיאה המדויקת. אין לייחס את הכישלון לחוסר מכסה, להרשאות חשבון או להקצאת CPU בלי לוג/דו"ח המאמת זאת.

החלטה תפעולית:
1. לא לשלוח ניסיון GPU נוסף ולא לבצע retry נוסף במקביל.
2. להשאיר את GPU readiness במצב NOT READY.
3. אין לשנות את בקשת החומרה או את הגדרות ה-Runner על סמך השערה: כל 14 שלבי ההכנה וההגשה עברו, והכשל נמצא בשלב המתנה לתוצאת Kaggle.
4. הצעד הבא הוא להשיג את פלט ה-Kaggle של kernel `kerenavigdor/torah-lab-gpu-preflight-fresh` (status ו-kernel logs) או תשובת התמיכה של Kaggle. רק לאחר מכן ניתן לקבוע אם מדובר בתור, backend, זכאות/הקצאה או כשל הרצה.

הגבלות נשמרו: לא נטענו משקולות או נתוני אימון, לא הופעלו SFT/LoRA, לא שונו משקולות, ולא בוצע שינוי ב-`main` או ב-`torah-lab-stage-c`.


## ביקורת צד GitHub→Kaggle ואבחון ניסיון 2 — 30 בדצמבר 2026

נשלפו לוגי GitHub Actions המלאים של Job `163484663712` (כ-69KB), ולכן האבחון מבוסס כעת על פלט הריצה ולא על מצב השלבים בלבד.

### מה הוכח תקין במעבר בין המערכות
- GitHub Actions רץ על Ubuntu 22.04, Python 3.11 והתקין `kaggle==2.2.6`.
- אימות Kaggle עבר באמצעות בקשת API לקריאת רשימת המחברות.
- המחברת המדויקת אומתה: `kerenavigdor/torah-lab-gpu-preflight-fresh`.
- יצירת מטא-נתוני GPU, Quick Save, משיכת המטא-נתונים בחזרה, בדיקת המכסה ובדיקת המחברות המקבילות עברו.
- Kaggle אישר במפורש: `Kernel version 16 successfully pushed`.
- מכסת GPU בזמן הריצה: 30.00 שעות נותרו, 0.00 נוצלו.
- לפני ההגשה לא נמצאה הרצת GPU אחרת פעילה של פרויקט Torah Lab.

### הסיבה המדויקת לכישלון של GitHub Actions
- שלב ההמתנה ביצע 40 קריאות `kaggle kernels status`, במרווח 15 שניות.
- כל 40 התשובות היו `KernelWorkerStatus.QUEUED`.
- לאחר כ-10 דקות הקוד שלנו יזם timeout וסיים את ה-Job בכישלון.
- שלב הורדת דו"ח החומרה ושלב העלאת הדו"ח דולגו.
- לא הופיעה בלוג הריצה תשובת `RUNNING`, `COMPLETE` או `ERROR` של Kaggle במהלך חלון ההמתנה.
- לכן הכשל המתועד הוא timeout מקומי בזמן שה-Kaggle Kernel נשאר בתור. אין עדיין הוכחה שהוקצה GPU או שהתרחשה נפילת CUDA. גם אין ראיה שהבקשה נדחתה.

### שתי בעיות תצורה בצד שלנו שתוקנו בענף המחקר
1. **Checkout לא מוצמד ל-SHA של ההרצה:** הלוג הציג run head SHA `de46e2e...`, אך שלב checkout משך את ראש הענף `ee89838...`, משום שה-workflow השתמש ב-`github.ref`. השוואת קובצי ההכנה והמחברת הראתה שהמחברת וסקריפט ההכנה היו זהים בין שני ה-commits; קובץ ה-workflow עצמו היה שונה. תוקן ל-`ref: ${{ github.sha }}` כדי שכל הרצה תשתמש בגרסה הבלתי-משתנה שלה.
2. **אבחון timeout חסר:** לפני התיקון, timeout של 10 דקות לא ניסה לשמור סטטוס סופי או לוגי Kaggle ולא העלה artifact אבחוני. תוקן כך שהריצה תשמור היסטוריית סטטוסים, תבצע ניסיון best-effort למשיכת סטטוס ולוגים בסיום חלון ההמתנה, ותעלה artifact אבחוני גם בכישלון.

Commit התיקון: `6628d506391225afad8c2361ab4ebda087e37860`.

### מה לא נעשה
- לא הופעלה הרצה חדשה ולא נשלחה בקשת GPU נוספת.
- לא בוצע retry נוסף ולא בוטלה ידנית המחברת שב-Kaggle.
- לא נטענו משקולות, נתוני אימון או Blind; לא הופעלו SFT/LoRA ולא שונו משקולות.
- לא שונו `main` או `torah-lab-stage-c`.

### מסקנה
הקישור והעברת הקוד מ-GitHub ל-Kaggle תקינים עד שלב קבלת גרסת המחברת 16. החסם שנצפה בניסיון השני הוא המתנה בתור Kaggle למשך כל חלון 10 הדקות. התיקונים בצד GitHub משפרים שחזור ואיסוף ראיות, אך אינם יכולים כשלעצמם לשחרר את התור או להוכיח זכאות/הקצאת GPU. מצב GPU נשאר `NOT READY` עד לקבלת דו"ח חומרה אמיתי.


## בדיקת סדר הפעולות מול Kaggle וסקירת דיווחי QUEUED — 30 בדצמבר 2026

### סדר הפעולות בפועל ב-workflow
1. אימות Kaggle API בקריאת רשימת המחברות בלבד.
2. איתור המחברת הקיימת המדויקת והכנת `kernel-metadata.json` עם `enable_gpu=true`, `machine_shape=NvidiaTeslaT4`, תמונת GPU רשמית ופרטיות.
3. `kaggle kernels push --no-run` לשמירת גרסה ללא הרצה (Quick Save).
4. משיכת המטא-נתונים בחזרה ובדיקת שלא נשמר pin של תמונת CPU.
5. בדיקת מכסה ובדיקת הרצות אחרות של הפרויקט.
6. `kaggle kernels push --accelerator NvidiaTeslaT4` להגשת ההרצה בפועל.
7. בדיקת `kaggle kernels status` עד למצב סופי, ולאחר מכן הורדת פלט החומרה.

הסדר תואם בעיקרו את תיעוד Kaggle CLI: `--no-run` שומר גרסה בלי להריץ תאים, ו-`--accelerator NvidiaTeslaT4` הוא מזהה GPU T4×2. תיעוד CLI: https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md .

### נקודת שיפור שזוהתה
ה-workflow ממתין לסטטוס `COMPLETE/ERROR/SUCCESS` גם אחרי Quick Save עם `--no-run`. לפי תיעוד ה-CLI, פעולה זו אינה מפעילה תאים ואמורה לעקוף את תור ההרצה; לכן בדיקת סטטוס kernel מיד אחריה אינה הוכחה שה-Quick Save עצמו הסתיים, וייתכן שהיא משקפת סטטוס של הרצה קודמת. זו בדיקת אימות עודפת/לא חד-משמעית, אך אין ראיה שהיא גרמה לתור בהרצה בפועל. יש לשקול להסיר את ההמתנה הזו ולבסס את הצלחת Quick Save על אישור push ומשיכת המטא-נתונים בלבד — בלי לשנות כרגע את ה-workflow.

### ממצאי פורומים ותיעוד רשמי
- בעדכון רשמי של צוות Kaggle מ-18 בדצמבר 2026 נכתב שהביקוש למחשוב החינמי גדל מעבר לקיבולת, ושמצב `QUEUED` בהרצות API/רקע יכול פשוט להמתין ל-VM פנוי; הוא אינו מעיד כשלעצמו שהמחברת תקועה או שהקוד שגוי. באותו עדכון נאמר ש-Quick Save נמנע מהתור, בניגוד ל-Save & Run All. https://www.kaggle.com/discussions/product-feedback/766456
- בדיון על Save & Run All עם GPU T4×2 דווח שגם מחברת חדשה וגם הרצות רקע נשארו בתור, אף שהרצה אינטראקטיבית עבדה; צוות Kaggle השיב שיש ביקוש גבוה וזמני המתנה. https://www.kaggle.com/discussions/product-feedback/492058
- דיווחי משתמשים מציעים לעיתים לבטל ולהגיש מחדש או לנסות מאיץ אחר, אך אלו הצעות קהילתיות ולא פתרון רשמי/מובטח. בנוסף, P100 הישן ממופה כיום ל-GPU ברירת המחדל לפי תיעוד ה-CLI, ולכן אין בסיס להמליץ על שינוי ל-P100 כפתרון.
- Issue ב-Kaggle CLI מאשר ש-`NvidiaTeslaT4` הוא המזהה התקין ל-GPU T4×2, ושבחירת Accelerator בממשק העורך משנה את טיוטת Draft; היא נכנסת לגרסה שמורה רק לאחר Commit/Save Version או push. https://github.com/Kaggle/kaggle-cli/issues/1196

### מסקנה והחלטה
הגדרות ההאצה וסדר ההגשה דרך API תואמים את תיעוד Kaggle; אין כרגע ראיה לשגיאת סדר שגרמה ל-`QUEUED`. הממצא החזק ביותר הוא עומס/המתנה לקיבולת GPU בצד Kaggle, כפי שאישר צוות Kaggle. לא נמצא פתרון אמין שמבטיח שחרור תור. אין לבטל kernel, להגיש מחדש, להחליף accelerator או להפעיל ניסיון נוסף ללא אישור מפורש ותוכנית בדיקה מבוקרת. מצב GPU נשאר `NOT READY` עד להוכחת הקצאת GPU ו-CUDA.

לא בוצע שינוי בקוד ה-workflow, לא נשלחה בקשת GPU נוספת, לא בוטלה הרצה, ולא בוצעו אימון/טעינת משקולות/נתונים.


## תיקון אימות Quick Save — 30 בדצמבר 2026

- הוסרה ההמתנה ל-`kaggle kernels status` לאחר `kaggle kernels push --no-run`.
- הסיבה: `--no-run` שומר גרסה בלי להפעיל תאים; מצב הריצה של ה-Kernel אינו אות אמין לכך שפעולת Quick Save הסתיימה, ועלול לשקף ריצה קודמת או להיות לא רלוונטי.
- הצלחת השמירה נבדקת כעת באמצעות קוד היציאה של פקודת ה-push ולאחר מכן pull של המטא-נתונים ובדיקת ה-GPU image/metadata. לא מבוצעת בקשת GPU בשלב זה.
- תיקון ב-workflow בלבד, בענף `torah-gpu-readiness`: commit `318a7b22282ba062afdd37efcd1e5ee38991ec76`.
- לא הורצה פעולת workflow, לא נשלח Kernel חדש, לא בוטלה הרצה קיימת, ולא נצרכו שעות GPU. אין שינוי ב-`main` או ב-`torah-lab-stage-c`.
- GPU readiness נשאר `NOT READY` עד להרצה מבוקרת שתפיק דו"ח חומרה אמיתי.


## ביקורת סופית לאחר תיקון Quick Save — 30 בדצמבר 2026

### בדיקות סטטיות שבוצעו מול הענף
- ה-Workflow מופעל באמצעות `workflow_dispatch` בלבד; לא נמצאו בו טריגרים פעילים של `push`, `pull_request` או `schedule`.
- קיימות שתי הצהרות קלט נפרדות: `confirm_fresh_gpu_test` ו-`confirm_gpu_eligible`; תנאי ה-job דורש ששניהם יהיו true.
- שלב Quick Save נשאר עם `--no-run`, ואחריו מתבצעת משיכת מטא-נתונים וביקורת עליהם; שלב המתנת status אחרי Quick Save הוסר.
- שלב ההרצה האמיתי עדיין מבקש `--accelerator NvidiaTeslaT4` ומוגן בשני האישורים.
- artifact האבחון `kaggle-execution-diagnostics` נשאר מוגדר.
- דוח זה וקובץ ה-Workflow נקראו מחדש מהענף ואומתו לאחר הכתיבה.

### בדיקת הרצות GitHub Actions
- עשר ההרצות האחרונות שנשלפו כולן קדמו ל-commit התיקון הסופי; לא נמצאה הרצה על HEAD הנוכחי `8e015c3b8d73be712d996586c133ed291427bf99` או על commit תיקון ה-Workflow `318a7b22282ba062afdd37efcd1e5ee38991ec76`.
- ההרצות הישנות שנראו עם event מסוג push התרחשו לפני תיקון הטריגר/העדכונים האחרונים; הן אינן מעידות שה-Workflow הנוכחי עדיין מופעל ב-push.
- השוואת הענפים העדכנית: `torah-gpu-readiness` מקדים את `torah-lab-stage-c` ב-61 commits ומפגר ב-42. לא בוצע merge או rebase.

### מצב והחלטה
הבדיקות הסטטיות עברו. לא נשלחה הרצת Workflow חדשה, לא הוגש Kernel ל-Kaggle ולא נצרכה מכסת GPU. בדיקת YAML מלאה באמצעות `actionlint` לא הורצה בסביבת הבדיקה הזמינה, ולכן אין לטעון לאימות lint מלא. הצעד הבא היחיד שתלוי באישור מפורש הוא dispatch ידני אחד לבדיקת החומרה; אין לבצעו עד לאישור זה. GPU readiness נשאר `NOT READY`.


## חשיפת Workflow זמנית ב-main לצורך workflow_dispatch — 30 בדצמבר 2026

- המשתמש אישר במפורש להוסיף עותק זמני של קובץ ההפעלה ל-`main`, לצורך הפעלת בדיקת GPU יחידה, ולאחר מכן להסירו.
- נוצר ב-`main` הקובץ `.github/workflows/kaggle-fresh-pin-clear-smoke.yml`, זהה byte-for-byte לקובץ בענף `torah-gpu-readiness` (אותו blob SHA: `709623bbf15bfe0213fe92d066c003f590f2220e`).
- Commit ב-main: `87ade0f988e725881e3b2f0e16c33061d462707e`.
- אימות לאחר יצירה: הקובץ קיים ב-main; מוגדר בו `workflow_dispatch` בלבד, ללא `push`/`pull_request`/`schedule`; שתי תיבות האישור נדרשות; המאיץ המבוקש נשאר `NvidiaTeslaT4`.
- הוספת הקובץ אינה מפעילה את ה-workflow ואינה שולחת Kernel ל-Kaggle. עדיין נדרשת הפעלה ידנית ב-GitHub Actions כאשר בוחרים Branch = `torah-gpu-readiness` ומאשרים את שתי התיבות.
- לאחר ההרצה והורדת התוצאה, יש להסיר את הקובץ הזמני מ-main ולתעד את commit ההסרה. אין להסירו לפני שהמשתמש השלים את ה-dispatch, אחרת הכפתור/אפשרות ההפעלה עלולים להיעלם.
- לא בוצע אימון, לא נטענו משקולות או נתוני תורה, ולא בוצע שינוי נוסף ב-main מעבר להוספת קובץ ה-Workflow הזמני שאושר במפורש.


### בדיקת תופעת לוואי של commit ההפעלה הזמני — 30 בדצמבר 2026

- לאחר commit הוספת הקובץ הזמני ל-main, GitHub הפעיל גם את ה-workflow הקיים `Package and validate GemachStation` (run `52819639978`, event=`push`).
- זהו Workflow אחר, עם workflow_id `454220014`, ולא ה-Workflow של בדיקת Kaggle (workflow_id `473578070`).
- ה-Job היחיד שנצפה הוא `package-python`; בשעת הבדיקה הוא היה בשלב `Install requirements`. צעדים מאוחרים יותר הם בדיקות רכיבי Python/Browser ויצירת/העלאת חבילת בדיקה. אין בו שליחת Kaggle Kernel או בקשת GPU לפי שם ה-Workflow והשלבים שנצפו.
- חיבור GitHub הזמין אינו מספק פעולת ביטול Workflow, ולכן לא בוצע cancel. יש לעקוב אחר סיום הריצה בנפרד. אין לייחס אותה לבדיקת GPU.
- Workflow Kaggle עצמו נרשם כ-active באתר (ID `473578070`), והקובץ הזמני ב-main אושר כידני בלבד וללא trigger מסוג push.


## תוצאת הפעלה ראשונה דרך ממשק GitHub — נבחר main במקום ענף המחקר — 30 בדצמבר 2026

- המשתמש הפעיל את ה-Workflow דרך ממשק האתר וסימן את שני אישורי הבדיקה.
- נוצרה הרצה: [52820404833](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52820404833), event=`workflow_dispatch`, branch=`main`, head SHA=`87ade0f988e725881e3b2f0e16c33061d462707e`.
- אימות Kaggle API עבר בהצלחה.
- ההרצה נכשלה בשלב 6 `Prepare the exact existing Fresh GPU notebook`, כי הקבצים `lab/kaggle/prepare_kaggle_probe.py` ו-`lab/kaggle/gpu_preflight.ipynb` אינם קיימים בענף main: הלוג מציג `python: can't open file .../lab/kaggle/prepare_kaggle_probe.py: No such file or directory`.
- כל שלבי Quick Save, בדיקת metadata, בדיקת מכסה והגשת ה-GPU סומנו skipped. לא נשלחה בקשת Kernel ל-Kaggle ולא נצרכה מכסת GPU. Artifact אבחון לא נוצר כי הכשל התרחש לפני שלב ההמתנה.
- הסיבה היא בחירת branch ברירת המחדל `main` בטופס Run workflow. יש להפעיל שוב דרך אותו מסך, אך לבחור בתפריט Branch את `torah-gpu-readiness` לפני לחיצה על כפתור Run workflow הירוק. שתי תיבות האישור נותרות מסומנות.
- ההפעלה הבאה בענף המחקר תהיה ניסיון ה-GPU היחיד שאושר; אין לבצע יותר מניסיון תקין אחד. אין צורך בשינוי קוד נוסף.
- הקובץ הזמני ב-main נשאר בתוקף עד סיום ההרצה התקינה, ואז יוסר לפי האישור המקורי.
