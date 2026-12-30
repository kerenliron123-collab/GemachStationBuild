# Rambam separate full-corpus holdout plan — 30 December 2026

## Status

**PASS — full-corpus, chapter-level, hash-only plan.**  
Workflow: [52838730733](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52838730733)  
Artifact: [18275998585 — rambam-separate-holdout-plan-only](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52838730733/artifacts/18275998585)  
Artifact ZIP SHA-256: \`f444c0bb7dd668d55c83c5cfb78110cf7a7e1420488b772fae8fe62eb1105706\`  
Inner JSON SHA-256: \`41847798ea396ddfc785bdb5ba7c5017ae4c25001c4381425430f34c74cee642\`  
Inner JSON: \`rambam-reserved-holdout-plan.json\`, 11,631 bytes.

The downloaded ZIP was independently inspected after upload. It contains exactly one JSON file; no corpus, passage text, Blind question, answer key or packet is present.

## Pinned source

- Repository: \`Sefaria/database_export\`
- Revision: \`bcae86630cee5a81feb9126d7e60142468188465\`
- Edition: \`Wikisource Mishneh Torah\`
- Language: Hebrew
- License: CC-BY-SA
- Scope: 84 main-text JSON files; Commentary and Introduction paths excluded.
- Total pinned source bytes: 7,131,808.
- Every downloaded source file was checked against the Git blob SHA-1 and pinned file size from the source manifest. Every file's embedded edition, language and license metadata was checked.

The source-file manifest is \`lab/sentence_learning/rambam_source_file_manifest.json\`. The plan builder is \`lab/sentence_learning/build_rambam_separate_holdout_plan.py\`.

## Coverage of protected passages

All nine source-preservation records were found in the pinned full corpus by exact source SHA-256 and normalized 24-gram checks:

- **7 independently metric-eligible sources**: two additional Rambam sources plus five consecutive halakhot in Foundations of the Torah 1:1–1:5.
- **2 public-overlap exclusions**: Sales 19:1 and Appraisals and Devoted Property 4:28. These are reserved for split hygiene but do not count as independent evaluation sources.

Additional normalized 24-gram matches were found beyond the exact location for two passages:
- One Who Injures a Person or Property 3:11 matched the exact segment in its own chapter and normalized 24-gram variants in nine chapters across multiple Sefarim. All nine chapters were reserved.
- Sales 19:1 matched its exact chapter and an additional connected chapter in Creditor and Debtor. Both were reserved.

## Planned chapter-level allocation

The full source contains 1,004 chapters and 15,055 non-empty text segments. Chapters were connected when any normalized segment of at least 24 characters repeated across chapters. Any connected group containing one of the nine protected passages was reserved in full.

| Split | Chapters/groups | Text segments |
|---|---:|---:|
| Train | 800 | 11,902 |
| Validation | 93 | 1,481 |
| Test (planning only) | 97 | 1,490 |
| Reserved holdout | 14 | 182 |
| **Total** | **1,004** | **15,055** |

The 14 reserved chapters include all seven independent sources and both public-overlap exclusions. The per-Sefer counts are recorded in the JSON artifact.

## Isolation checks

- All 9/9 protected sources found in the pinned full Rambam corpus.
- All connected chapters containing exact/normalized protected passages reserved as one group.
- Protected chapters in Train/Validation/Test: 0.
- Normalized segment collisions across Train/Validation, Train/Test, and Validation/Test: 0.
- The plan stores no source passage text; it records only IDs, hashes, chapter locations, counts and split labels.

## Strict limits

This is a **plan-only** result. No Train, Validation or Test corpus files were written. No Blind questions, Blind packet, answer key, inference, scoring, training, Trainer, optimizer, adapter, checkpoint or model-weight changes were created. The two public-overlap sources remain excluded from independent metrics.

The result proves mechanical source isolation for this pinned Rambam corpus and edition. It does not by itself authorize use of a Blind packet or model training. It also does not replace a separate review of rights for any different Rambam edition or corpus snapshot.

## Reproducibility

Workflow \`.github/workflows/rambam-separate-holdout-plan.yml\` runs on the isolated branch only. It fetches the 84 pinned main-text files, verifies their Git blob SHA-1 and size against the manifest, checks source rights/edition metadata, builds the chapter-level holdout plan, validates zero leakage and uploads only the hash-only JSON plan.


## תוצאה מחליפה — Train/Validation נבנו ויושרו ל-Stage C — 30 בדצמבר 2026

תכנון ה-holdout הקודם נשאר תיעוד של שלב התכנון בלבד. כעת נבנתה גם חבילת Train/Validation בפועל:
- Run [52847551297](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847551297) — SUCCESS.
- Artifact [18279644344](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847551297/artifacts/18279644344), ZIP SHA-256 `7552bbb7d2a7bd64c8b457ca5196621581838ab87d0abbdb54a1be80dd5f15e3`.
- Train 11,854; Validation 1,487; Test withheld 1,490; reserved holdout 224 / 16 components.
- כל תשעת המקורות המוגנים נשארו מחוץ לחלוקות הציבוריות; שבעה כשירים למדד ושניים public-overlap-excluded.
- נישאה מפת הגיבובים של Stage C, ויישור גלובלי של רכיבי פרקים בדק אפס זליגה חוצת-מחיצות. שישה כפילויות נותרו Train/Train ועוד אחת Validation/Validation; אלה באותה מחיצה בשני המאגרים, עם provenance נפרד.
- פרטים מלאים, ספירות וגיבובי קבצים: `RAMBAM_TRAIN_VALIDATION_ONLY_RESULT_2026-12-30.md`.

הגבולות לא השתנו: אין קובץ Test, Blind packet או answer key; לא הורץ inference/scoring על המאגר, לא הורץ אימון ולא שונו משקולות.
