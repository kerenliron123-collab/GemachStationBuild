# Audit חפיפות טקסט מנורמל בין Train / Validation / Blind — 30 בדצמבר 2026

## מסקנה

אותם Artifacts שעליהם נשען ה-manifest של Stage C נבדקו גם ב-audit בלתי תלוי של ענף torah-lab-repo-optimization. נמצאו 18 זוגות של חפיפות טקסט מנורמל בין חלוקות שונות: 10 Train↔Validation, 7 Train↔Blind ו-1 Validation↔Blind. לא נמצאו התאמות SHA-256 מדויקות של טקסט גולמי בין החלוקות.

המשמעות אינה שכל זוגות ההערכה פסולים: אלו חזרות של תוכן מנורמל במראי מקום שונים, לא בהכרח אותה רשומת מקור. עם זאת, שמונה שאלות Blind מסוג excerpt מושפעות מחפיפה לתוכן ב-Train או ב-Validation, ולכן אין להתייחס לשמונה השאלות הללו כראיות held-out עצמאיות עד לסגירתן/החרגתן ממדד ההערכה. בנוסף, עשר חפיפות Train↔Validation עלולות להטות הערכת validation כלפי מעלה.

## זיהוי ואימות ה-Artifacts

- Source corpus build: run 52008908088, commit e89ed83c75f5d23682b9a283e6e70e410837a14.
- Train/Validation Artifact: 17934748913; SHA-256 3a8abe7131adf766678430579fc9cb2ad96094e08d4966ddcf1a61bea1dd4fa6.
- Blind questions Artifact: 17935556904; SHA-256 48a34c8e38d9e9291c764a91097725e389393b2841be2f75e4029520b43c4f05.
- Train: 101,539 records; Validation: 12,480; public blind questions: 24,652 total, of which 12,326 are reference_lookup_exact_excerpt and 12,326 are reference-only.
- The train/validation artifact used by the collision audit has the same SHA as the artifact referenced by the Stage C split-isolation manifest. The public-questions artifact SHA also matches the manifest. The finding therefore applies to the exact snapshot, not to a similar later build.

## Method

Normalization used Unicode NFKC, HTML entity decoding, lowercase, removal of Unicode Mark characters (including Hebrew niqqud and cantillation), conversion of punctuation/symbols to spaces, and whitespace collapsing. This is a supplemental content-equivalence audit; it is not asserted to be identical to the corpus builder's deduplication.

The public blind artifact was inspected through questions.jsonl only. The answer-key file was not opened or downloaded.

## Collision counts

| Split pair | Normalized collision pairs |
|---|---:|
| Train ↔ Validation | 10 |
| Train ↔ Blind | 7 |
| Validation ↔ Blind | 1 |
| **Total** | **18** |

Raw exact-text SHA-256 collisions across splits: 0.

The ten Train↔Validation collisions include repeated biblical passages between II Samuel 22 and Psalms 18, plus related repeated passages across Talmud references. The audit register includes exact references, record ID prefixes, and hashes of normalized keys.

## Eight affected Blind excerpt question IDs

These are the public Blind excerpt questions whose quoted text occurs in another split. The paired reference-only question for each record does not itself contain the repeated excerpt.

| Collision | Question ID |
|---|---|
| TB-001 | d6b67eae267871db58d690df |
| TB-002 | 22b8ea66286f069c9942b9cd |
| TB-003 | 835d732945683603e92fea0f |
| TB-004 | 696a771f81374c1a6be16577 |
| TB-005 | 6e99d33b04ed8b7635a9df39 |
| TB-006 | b01d753f5be4095dfb753c04 |
| TB-007 | 749aa444cebf6e548251fbd3 |
| VB-001 | 73528099b7cd04176dc50065 |

The detailed collision register remains on the separate research branch:
lab/repository_optimization/NORMALIZED_SPLIT_COLLISION_REGISTER_2026-12-29.md in torah-lab-repo-optimization.

## Relationship to the active Stage C Blind permission gate

Two distinct checks must not be conflated:

1. Stage C checks whether each approved or proposed source passage is clean against Train, Validation, and public Blind excerpt questions (24-character normalized overlap threshold). Current result: 3/17 existing permissions are split-clean; 14/17 are blocked; 18 additional Rambam candidates are split-clean only and await independent text/edition verification and separate approval.
2. This audit checks whether the public Blind excerpt questions themselves overlap text in Train/Validation. The existing Stage C manifest does not enumerate these eight question IDs as excluded/pending; its train_validation_text_leakage_count=0 refers to its own exact-text/fingerprint accounting and is not evidence that normalized content collisions are zero.

The eight question IDs should therefore be marked pending/excluded from metrics that claim independent held-out performance until a separately reviewed sidecar or a rebuilt split closes the issue. Do not rewrite historical artifacts in place.

## Required next safeguards

1. Preserve the current immutable artifacts; do not edit their contents.
2. Add an explicit, versioned sidecar that identifies the eight affected question IDs and whether they are excluded from each reported metric.
3. For the next corpus build, perform global normalized-text grouping across work/reference boundaries before assigning Train, Validation, and Blind; keep source/edition provenance separate.
4. Retain exact-hash collision checks as well as normalized-content checks; report the two measures separately.
5. Do not open the answer key as part of this audit, and do not create new model outputs or pairs until the required separate permissions exist.

## Scope and safety

- Read-only audit using existing public question text and Train/Validation artifacts.
- Answer key not opened/downloaded.
- No dataset/artifact changed; no source permission or training permission changed.
- No packet, inference, SFT/LoRA, GPU run, or model-weight update.
- This audit alone does not authorize source usage, Blind evaluation, or training.


## Additional seven public excerpt/source overlaps — 30 December 2026

A separate read-only audit of the same public Blind questions artifact (17935556904) against the exact approved source registry identified seven additional public excerpt question IDs overlapping two Rambam source passages that are excluded from independent-source metrics: Sales 19:1 and Appraisals and Devoted Property 4:28. These seven question IDs are distinct from the eight IDs listed in the original cross-split collision audit.

Each complete normalized excerpt also matched exactly one record and one source component in the pinned Stage C input corpus (artifact from run 51358867399; 145,965 records). They must therefore be reserved outside public splits and excluded from independent excerpt metrics, even though they were not among the original 18 Train/Validation/Blind collision pairs.

Seven additional IDs (question hashes are recorded in the versioned sidecar):
- `f79f5255c9b8fef8245edd2c`
- `2c1a7600cd0ea475e33c3421`
- `36c3a301246d0c725e46c775`
- `42e42d70775983c45f09a993`
- `53d52684153d8d098563fa4c`
- `683ae03fa0a6757800ba452b`
- `f6c9ec438a097b9fb0df09e0`

The combined metric-exclusion set is now 15 public excerpt questions: the original eight cross-split-collision IDs plus these seven additional source-overlap IDs. Original public question and answer-key artifacts remain unchanged; the answer key was not opened or downloaded. A follow-up plan-only run will verify that all 15 IDs are matched and reserved by the Stage C builder. No evaluation packet, inference, scoring or training is authorized by this audit.
