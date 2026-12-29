# Private blind evaluation — permission gate and source candidates

Date: 2026-12-29
Branch: `torah-lab-blocker-resolution`
Cross-branch evidence reviewed: `torah-lab-stage-c` at commit `3f5e5b238fac40aa7045732fd90d246260ae1ab9`.

## Executive result

The user explicitly approved the 18 eligible sources in this report for **private blind evaluation only**. A separate registry was created at `lab/sentence_learning/blind_evaluation_source_permissions.json`, and its fail-closed validator now confirms **18 authorized sources**.

The active source registry contains 19 records. Genesis 1:3 overlaps a public test and remains excluded; Choshen Mishpat 388:3 remains blocked by the exact-edition rights conflict. The other 18 records are separately approved for private blind evaluation. The original Genesis 1:1 SFT exclusion remains in force; its new blind-evaluation approval does not authorize training.

The project minimum remains **20 complete paired sources**. Two additional source groups are still needed. No blind packet was created, no ratings were collected, and no model inference, training, or weight update was performed.

## Verified implementation status on stage-c

Latest reviewed stage-c commit:
- `3f5e5b238fac40aa7045732fd90d246260ae1ab9` — fixes both baseline and memory arms to retain the separate evaluation permission ID, source approval ID, source-text SHA-256, and source fingerprint in the private mapping.

Successful GitHub Actions:
- [Private blind evaluation security tests #52596605842](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52596605842)
- [Torah sentence learning lab validation #52596605880](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52596605880)

The stage-c security workflow completed 23 tests successfully, including blind packet checks, separate-permission checks, encrypted reviewer-page tests, and browser WebCrypto interoperability.

For the new blocker-branch registry, CI [#52598306604](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52598306604) passed:
- 18 approved blind-evaluation source permissions validated against 19 source registry records.
- 1 public-test-overlap source excluded.
- 1 rights-conflict source kept blocked.
- 0 retrieval permissions and 0 training permissions granted by this registry.
- 10/10 permission regression tests passed.

The validator reported:
```json
{
  "status": "validated",
  "approved_blind_evaluation_sources": 18,
  "source_registry_records": 19,
  "excluded_public_test_overlap_sources": 1,
  "blocked_rights_conflict_sources": 1,
  "training_authorized_sources_from_this_registry": 0,
  "runtime_retrieval_authorized_by_this_registry": 0,
  "minimum_paired_sources_required": 20,
  "additional_source_groups_needed": 2
}
```

The statement above that the registry was empty describes the pre-approval first-pass state and is superseded by the later explicit user-approval section below. The current registry contains 18 source-specific approvals for private blind evaluation only; the validator success is evidence that those recorded approvals match the source records, not a grant beyond the user's recorded scope.

## 18-source candidate list — original snapshot before separate user approval

All entries below have source-preservation records and read-only retrieval permissions. Those permissions do **not** authorize blind evaluation. A separate, explicit user approval is required for every included source, with scope `private_blind_evaluation_only`.

### Tanakh — 5 candidates
1. Genesis 1:1 — remains excluded from SFT by the user's earlier instruction; listed here only as a possible blind-evaluation-only candidate, subject to separate approval.
2. Ezekiel 27:11
3. Jeremiah 38:10
4. Genesis 31:39
5. Isaiah 11:14

### Babylonian Talmud — 4 candidates
6. Sanhedrin 7a:8
7. Yoma 38a:6
8. Berakhot 36b:17
9. Chullin 94a:7

### Jerusalem Talmud — 4 candidates
10. Bava Kamma 5:2:2
11. Terumot 11:4:3
12. Sukkah 2:7:1
13. Pesachim 6:1:16

### Rambam — 4 candidates
14. Appraisals and Devoted Property 4:28
15. Second Tithes and Fourth Year's Fruit 7:2
16. Sales 19:1
17. One Who Injures a Person or Property 3:11

### Shulchan Arukh — 1 candidate
18. Orach Chayim 117:4

## Sources excluded from this candidate set

- **Genesis 1:3** — public-test overlap; ineligible as a private blind holdout.
- **Choshen Mishpat 388:3, Lemberg 1898** — rights conflict against the exact NLI catalogue record; separately blocked from runtime retrieval pending clarification.
- **Berakhot 2a, Mishnah** — incomplete source approval record; missing required hash/consent/evidence.
- **Tanach.us UXLC dataset test partition** — cannot be treated as a secret holdout: an earlier test artifact was publicly exposed, and the public repository/source builder prevents treating its original split as confidential.

The user's Genesis 1:1 SFT exclusion remains unchanged. Any future permission for blind evaluation would be separate and would not allow training.

## Additional source requirement

The 18 approved sources do not meet the required minimum of 20 complete paired sources. At least **two more independently verified source groups** are required.

A possible source pool is the separately authorized direct Tanach.us UXLC 2.6 build 27.7 snapshot:
- 39 unmarked book XML files; 929 chapters; 23,213 verses.
- Publisher's written confirmation covers SFT/LoRA, model-weight updates, commercial use/distribution and attribution for that exact direct snapshot.
- The permission does not cover historical Sefaria versions that have not been matched to that snapshot.
- A train/validation dataset has already been prepared on stage-c; its previous test partition is not a secret holdout.

The Tanach.us records are not part of the current 19-record runtime source registry. Stage-c's current blind permission validator requires a corresponding source approval and source-registry row. Therefore, using two Tanach.us verses would require a deliberate source-registration/validator extension and a separate user approval for blind-evaluation-only use. It must not be inferred automatically from training-data preparation approval or publisher training permission.

## Attribution/display blocker found in reviewer HTML

Reviewed:
- `lab/sentence_learning/prepare_blind_review_html.py`
- `lab/sentence_learning/test_blind_review_html.py`

The current reviewer-facing HTML requires only:
`blind_id, pair_code, candidate_label, source_reference, source_text, candidate_text`.

It displays the source reference and exact source text, but it does not render the source attribution, license name, or license URL. The reviewer packet schema also drops those fields.

This is material for the CC-BY / CC-BY-SA candidates. Creative Commons' official license summaries require appropriate credit and a link to the license:
- CC BY 4.0: https://creativecommons.org/licenses/by/4.0/
- CC BY-SA 4.0: https://creativecommons.org/licenses/by-sa/4.0/
- CC BY 4.0 legal code: https://creativecommons.org/licenses/by/4.0/legalcode
- CC BY-SA 4.0 legal code: https://creativecommons.org/licenses/by-sa/4.0/legalcode

Before the blind page is shared with a reviewer, the packet/page must preserve and show the source-specific attribution and license link (or provide an equally accessible accompanying attribution notice). This can be added without revealing whether candidate A or B came from baseline or memory. Exact license version and attribution text must be populated from the verified per-source record, not guessed.

## Required next actions

1. Obtain the user's separate approval for private blind evaluation only; do not reuse read-only retrieval consent.
2. Extend the candidate pool by at least two exact, non-overlapping source groups; Tanach.us direct-snapshot sources are a possible route, subject to explicit source registration and approval.
3. Add source attribution and license notices to the reviewer-facing packet/page and tests, while keeping arm/model/prompt mapping private.
4. Generate a **new private holdout** with source groups disjoint from training and public test material; keep reviewer page and owner mapping separately encrypted.
5. Run the 20+ paired-source blind comparison and require a positive lower 95% confidence bound before claiming improvement.
6. Continue to keep training, SFT/LoRA and model-weight changes blocked until their separate rights and project gates pass.

## Gate state

```
active_read_only_runtime_sources           = 19
possible_blind_sources_without_public_overlap = 18
blind_evaluation_authorized_sources        = 0
minimum_paired_sources_required            = 20
additional_source_groups_needed           = 2
private_blind_holdout_created              = false
blind_quality_gate_passed                 = false
training_authorized_sources                = 0
project_training_run_authorized            = false
gpu_training_ready                         = false
training_started                           = false
model_weights_changed                      = false
```

This report is a blocker assessment only. It does not grant any new source permission and does not change stage-c, main, production, or any peer research branch.


## User approval and active permission registry — 29 December 2026

The user replied **"מאשר"** on 29 December 2026 to the explicit request to use the 18 listed sources for private blind evaluation only. This is a separate permission scope, not an expansion of the earlier read-only retrieval permission or any training permission.

Created:
- `lab/sentence_learning/blind_evaluation_source_permissions.json` — 18 separate source-specific approvals.
- `lab/sentence_learning/blind_evaluation_source_exclusions.json` — explicit exclusions for Genesis 1:3 public-test overlap and Choshen Mishpat 388:3 rights conflict.
- `lab/sentence_learning/validate_blind_evaluation_permissions.py` — fail-closed matching of exact approval, source hash, edition, source URLs, attribution, licensing metadata, and closed non-evaluation permissions.
- `lab/sentence_learning/test_blind_evaluation_permissions.py` — 10 regression tests.
- `.github/workflows/blocker-blind-evaluation-permission-validation.yml` — isolated branch CI.

Successful CI: [#52598306604](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52598306604), commit `862e5f211d99fda2931e77beea591d706a218b0c`.

The permission register contains 18 sources: Tanakh 5, Bavli 4, Yerushalmi 4, Rambam 4, Shulchan Arukh 1. Licenses recorded from the exact source metadata: CC-BY-SA 13, CC-BY 4, Public Domain 1.

Every record has `usage_scope=private_blind_evaluation_only`; the flags for runtime retrieval, SFT, LoRA, rewriting and model-weight updates are all `false`. Genesis 1:3 is excluded because it overlaps a public test; Choshen Mishpat 388:3 remains rights-blocked. No blind packet or holdout has yet been generated.

Remaining before evaluation:
1. Add at least two further non-overlapping, separately approved source groups.
2. Fix the reviewer-facing HTML so each source displays its recorded edition, attribution URL, and license label/link without revealing A/B arm mapping.
3. Only then prepare a new private holdout, with reviewer page and owner mapping encrypted separately.


## Correction of historical gate-state text — 29 December 2026

The earlier pre-approval snapshot and the later approval update were both retained in this report; this correction makes the current state unambiguous.

- The user explicitly approved the 18 listed sources for `private_blind_evaluation_only`.
- The active registry `blind_evaluation_source_permissions.json` contains 18 rows; CI [#52598306604](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52598306604) passed 10 regression tests and validated the exact source approvals and hashes.
- The 18 records cover Tanakh 5, Bavli 4, Yerushalmi 4, Rambam 4, and Shulchan Arukh 1.
- The two-source shortfall remains: at least 2 additional exact, non-overlapping source groups are needed for the defined 20-pair quality claim.
- No blind packet, reviewer page, or holdout has yet been generated from experiment outputs. The page must display the recorded edition, attribution link, and license evidence without exposing A/B mapping.
- Training permissions remain separate and closed. This blind-evaluation registry grants 0 retrieval or training permissions.

Current gate:
```
active_read_only_runtime_sources             = 19
blind_evaluation_authorized_sources          = 18
minimum_paired_sources_required              = 20
additional_source_groups_needed              = 2
private_blind_holdout_created                = false
blind_quality_gate_passed                   = false
training_authorized_sources                  = 0
project_training_run_authorized              = false
gpu_training_ready                           = false
training_started                             = false
model_weights_changed                        = false
```

## Reviewer source-provenance gate — implementation and CI passed, 29 December 2026

The reviewer-page attribution/license display gap identified above has been fixed on this branch.

- The blind packet builder now requires a corresponding row in the separate 18-source permission registry, matches the experiment report's approval ID and source work/reference, and checks the exact source-text SHA-256.
- The builder rejects a source if the separate permission is not approved for private blind evaluation only, if the source rights/check metadata is incomplete, if it overlaps public test, or if any retrieval/training/rewrite/weight flag is not explicitly false.
- The reviewer packet contains source edition, recorded license label, source and attribution URLs, a license-version note, and evidence/policy links; it omits source IDs, approval IDs, rights rationale and all A/B/model/prompt mapping.
- The HTML page shows the provenance block once per source pair and validates HTTPS URLs, non-empty license/attribution metadata, and identical provenance across the two A/B candidates.
- CI [#52599458316](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52599458316) passed: compile succeeded, 16 unit tests passed, and the blind permission validator confirmed 18 approved sources and 2 additional source groups still needed.
- Earlier run #52599326034 failed on two test assertions only; these expectations were corrected and the successful CI above validates the final changes.

No experiment packet was generated, no reviewer page was shared, and no private holdout has been created. The 18 blind approvals are valid for private blind evaluation only; they do not authorize retrieval or training. The defined 20-source quality claim remains blocked until two additional independently authorized source groups are added and all other blind-isolation requirements pass.


## Latest blocker patch — full-chain validation and license-version accuracy — 29 December 2026

The prior provenance implementation was rechecked on the live blocker branch. The reviewer HTML already rendered edition, the recorded license label, exact source and attribution URLs, and supporting links; its packet parser already required HTTPS links and matching provenance across both A/B rows. No duplicate HTML rewrite was needed.

A remaining control gap was closed in the standard packet-generation path:
- `load_blind_source_permissions()` now calls `validate_blind_evaluation_source_permissions()` before loading any permission rows. Packet generation through the CLI therefore stops if the permission registry has a stale source-registry Git blob SHA, a missing/mismatched exact-source approval or hash, an invalid exclusion, incomplete source/rights checks, or any reopened retrieval/training/rewrite/weight flag.
- Added regression coverage proving the loader fails closed when the full-chain validator rejects a stale registry.
- Corrected the reviewer metadata for unversioned `CC-BY` / `CC-BY-SA` labels. The packet no longer links those records to CC BY-SA 4.0 as if that version had been verified. It links to the generic official Creative Commons overview and explicitly states that the exact license version was not recorded; the exact source, attribution and rights-evidence links remain present.
- Updated the blocker CI workflow to compile both packet/page generators and run all `test_blind_*.py` suites whenever the permission, packet, or reviewer-page code/tests change.

Successful validation: [CI #52599719517](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52599719517) on commit `a3c3b09a8c4ae2eec91b89b91bb507ccf68a7890`. The runtime permission check, blind registry validator, packet/page compilation, and blind-evaluation / packet-security / attribution regression-test step all completed successfully.

The 18 user-approved sources and their scopes are unchanged. The two-source shortfall remains. No reviewer packet or page was generated/shared, no ratings or inference occurred, and no retrieval, training, SFT/LoRA, rewriting, or weight update was authorized or performed. No main/production/peer branch was changed and no merge or PR was opened.

Current gate:
```
blind_evaluation_authorized_sources = 18
minimum_complete_paired_sources    = 20
additional_source_groups_needed    = 2
permission_chain_guard             = passing
reviewer_provenance_display        = implemented_and_tested
private_blind_holdout_created      = false
blind_quality_gate_passed          = false
training_authorized_sources        = 0
project_training_run_authorized    = false
training_started                   = false
model_weights_changed              = false
```

Next: source two additional exact-text candidates from a rights-verified pool, create an evaluation-only approval request for those exact records, and do not append them to the active permission registry until explicitly approved.

### Final CI recheck after reviewer metadata integration — 29 December 2026

- Reviewer builder/HTML validation: [#52599695809](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52599695809) — SUCCESS; 17 tests passed; 18 blind-only source permissions validated; 2 additional groups remain required.
- Separate blind permission/security validation: [#52599719517](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52599719517) — SUCCESS; 27 tests passed; 18 authorized blind-only sources confirmed; training/retrieval flags remain closed.
- The branch head is `6aa4ec1502b51148ad9745685f6070a8e8fa6f3b`. Candidate documentation is present, but the two Tanach.us sources remain proposed and not authorized for blind evaluation.

## Current source count correction — 29 December 2026

The previous section that described 18 approved sources / 2 additional sources is superseded by the later source-reuse audit. Genesis 31:39 was found in a prior blind evaluation run and is explicitly excluded from the new holdout.

- Current approved blind-only sources: **17**.
- Excluded from the new holdout: Genesis 1:3 (public-test overlap), Choshen Mishpat 388:3 (rights conflict), and Genesis 31:39 (prior blind-evaluation reuse).
- Current CI [#52609842339](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52609842339) passed 30 tests and confirmed 17 permissions, 1 prior-use exclusion, and 3 additional source groups needed.
- Candidate memo now lists three Tanach.us verses: Deuteronomy 6:5, Psalms 119:105, and 1 Kings 11:10. The exact source records and XML fragment hashes are documented. All three are currently in the existing train partition; none is registered or authorized for blind evaluation. They must be removed from a rebuilt train/validation dataset if the user separately approves them as blind-only sources.
- NLI Bavli recheck found catalogue PD labels but not a sufficiently verified scan/edition candidate. The metadata probe [#52609672915](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52609672915) received HTTP 403 for all six records; a separate audit file records what can be confirmed from catalogue pages and what remains pending.

Current gate:

```
active_read_only_runtime_sources             = 19
blind_evaluation_authorized_sources          = 17
excluded_prior_blind_evaluation_sources      = 1
minimum_paired_sources_required              = 20
additional_source_groups_needed              = 3
private_blind_holdout_created                = false
blind_quality_gate_passed                   = false
training_authorized_sources                  = 0
project_training_run_authorized              = false
gpu_training_ready                           = false
training_started                             = false
model_weights_changed                       = false
```


## תיקון מועמדי ההשלמה והשלמת CI — 29 בדצמבר 2026

### סטטוס מרשם/CI
- מקור Genesis 31:39, שכבר השתתף בהערכה מ־23.12.2026, הוצא מהמרשם הפעיל ומופיע ב-`blind_evaluation_source_exclusions.json` עם `excluded_prior_blind_evaluation`.
- המרשם מכיל כעת **17** מקורות כשירים; נדרשים **3** מקורות חדשים כדי להגיע ל־20.
- תיקון סביבת הבדיקה הושלם: רשומות fixture כעת כוללות את שדות מקור/גרסה/רישיון/ייחוס הנדרשים, ומתאימות למאמת שמסתמך על `human_approvals.jsonl` בלבד.
- CI [#52609842339](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52609842339) עבר: runtime permission validation, blind-only permission validation, קומפילציית מחוללי החבילה והדף, ו־30 בדיקות `test_blind_*.py`.
- CI reviewer page [#52609650902](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52609650902) עבר בנפרד.
- הכשל הקודם #52609650875 היה כשל fixture בלבד: הוא לא הכיל את שדה `domain` ועוד מטא־נתוני אישור המקור שנדרשו אחרי המעבר למרשם שימור המקור. ה-fixture תוקן, והריצה העוקבת #52609842339 עברה.

### ביטול מועמדי Tanach.us הקודמים
- דברים ו׳:ה׳ ותהלים קי״ט:קה נמצאו בפועל ב-`train.jsonl` של מאגר Tanach.us; הם אינם מועמדים להערכה עיוורת חדשה. אין לספור אותם, ואין להשתמש בהיעדרם מ-validation כהוכחת הפרדה מ-train.
- הצעת המקורות שבמסמך זה הוחלפה בשלושה קטעי רמב״ם חדשים, ממראי מקום נפרדים. שלושתם אינם במאגר Tanach.us ואינם בין 17 ההרשאות הפעילות.

### שלושה מועמדים מוצעים — pending user approval
1. **משנה תורה, הלכות תלמוד תורה ב׳:א׳** — Wikisource oldid 2736176; SHA-256: `84ba903193abc32084747dd375b5a5c390adf927e60848220f05a74372b39744`.
2. **משנה תורה, הלכות שבת א׳:א׳** — Wikisource oldid 2734267; SHA-256: `12ba488370b34dfbb4e4c545bf4f0261f5682fd51e7ee1ef26a66bc80e7f952f`.
3. **משנה תורה, הלכות יסודי התורה א׳:א׳** — Wikisource oldid 2734848; SHA-256: `9e06d101e394534c5d28690cda969fdbbfd39ba2eb6e56ab62daa2839a42f2d8`.

מסמך המקורות כולל את הקטעים המדויקים, קישורי הדפים הקבועים, קישורי רישוי, קישורי הצלבה, ומזהי source/approval מוצעים: `lab/blocker_resolution/BLIND_EVALUATION_ADDITIONAL_SOURCE_CANDIDATES_2026-12-29.md`.

- בכל שלושת דפי Wikisource מופיע רישיון **CC BY-SA 4.0** במפורש בתחתית הדף; הייחוס נדרש.
- דפי תלמוד תורה ב׳:א׳ ושבת א׳:א׳ מציגים במפורש שהדף „לא בדוק”. זה מתועד כמגבלה, ולא כטענה שהנוסח עבר הגהה מלאה. דף יסודי התורה א׳:א׳ אינו מסומן כך בתצוגה שנבדקה, אך גם לגביו אין הסקה שהדף עבר בדיקת הגהה רשמית.
- שלושת הקטעים שייכים למשנה תורה; מדובר בשלושה מראי מקום נפרדים אך במקור־על אחד. יש לציין את הריכוז הזה כשמחשבים תוצאות.
- הם עדיין **הצעות בלבד**: לא נוספו ל-`human_approvals.jsonl`, לא נרשמו בהרשאות blind, לא ניתנה הרשאת שליפה, ולא נפתחו דגלי SFT/LoRA/rewriting/weights.

Current gate:
```
blind_evaluation_authorized_sources        = 17
candidate_sources_pending_user_approval    = 3
additional_source_groups_needed            = 3
permission_registry_additions              = 0
runtime_retrieval_permission_additions     = 0
training_permission_additions              = 0
private_blind_holdout_created              = false
blind_quality_gate_passed                  = false
training_started                           = false
model_weights_changed                      = false
```

## אישור שלושת מקורות הרמב״ם — 29 בדצמבר 2026

- המשתמש אישר במפורש את שלושת הקטעים המדויקים של משנה תורה לשימור נוסח ולהערכה עיוורת פרטית בלבד.
- נוספו 3 רשומות ל־`human_approvals.jsonl` ו־3 הרשאות נפרדות ל־`blind_evaluation_source_permissions.json`; מרשם המקורות מצביע על blob SHA עדכני של קובץ האישורים.
- היקף: `private_blind_evaluation_only`; `runtime_retrieval_allowed=false`, `sft_eligible=false`, `lora_eligible=false`, `model_rewrite_allowed=false`, `model_weights_update_allowed=false` בכל שלוש הרשומות.
- תיקון שלמות: SHA-256 של הלכות תלמוד תורה ב׳:א׳ במסמך ההצעה לא תאם למחרוזת המדויקת. הטקסט וה־oldid נשארו ללא שינוי; הגיבוב חושב מחדש ותוקן ל־`98766ba89f5e6384fad2857b8e389f9069a02ce1dbf44e2b25f3e7c3cb4804c8`, ומזהה המקור שונה בהתאם. שני הגיבובים האחרים תואמים.
- שני דפי המקור הראשונים מסומנים „לא בדוק”; המגבלה נשמרה במטא־נתונים ואינה מוצגת כהגהה מלאה.
- שער הספירה עודכן ל־20 מקורות מאושרים; החרגות Genesis 1:3, Genesis 31:39 (הערכה קודמת) ו־Choshen Mishpat 388:3 (התנגשות זכויות) נשארו ללא שינוי.
- עדיין לא נוצרו זוגות ניסוי, חבילת בודק או private blind holdout; לא בוצעה הרצת מודל, דירוג, שליפה, SFT/LoRA או שינוי משקולות.
- ריכוז מקורות: כל שלושת הפריטים החדשים הם מתוך משנה תורה, ולכן תוצאות ההערכה חייבות לציין את הריכוז הזה.

### CI לאחר רישום ההרשאות — 29 בדצמבר 2026

- Workflow הרשאות: [#52611261604](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52611261604) — SUCCESS. שרשרת הרשאות השליפה הקיימת עברה; validator אישר 20 הרשאות הערכה עיוורת פרטית, אפס הרשאות שליפה דרך מרשם זה, ואפס קבוצות נוספות הנדרשות לפי סף הספירה. כל 30 בדיקות ההרשאות/אבטחת packet/provenance עברו.
- Workflow דף המעריך: [#52611261789](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52611261789) — SUCCESS; כל 18 בדיקות דף המעריך והמטא־נתונים עברו.
- הספירה 20 מתייחסת לרשומות מקור מאושרות ולמראי מקום ייחודיים, לא ל־20 זוגות ניסוי מלאים ולא לגיוון בין חיבורים. שלושת הקטעים החדשים הם כולם ממשנה תורה ומוויקיטקסט; וריאנטי הנוסח מול מכון ממרא מתועדים. כל השימוש הוא לפי גרסת Wikisource oldid המדויקת בלבד.
- עדיין אין private blind holdout, חבילת בודק, זוגות מלאים מאומתים או תוצאות איכות עיוורות. אימון, SFT/LoRA ועדכון משקולות לא החלו.

### Revalidation after exact-version and textual-variant metadata update — 29 December 2026

- Permission validation CI [#52611585760](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52611585760) — SUCCESS. Runtime read-only permission validation passed; blind permission validation returned 20 approved private blind-evaluation source records, 0 runtime-retrieval permissions through this registry, and 0 additional records needed for the 20-record count. All 30 permission/packet/security/provenance tests passed.
- Reviewer metadata CI [#52611585736](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52611585736) — SUCCESS; all 18 reviewer-page/metadata tests passed, and the separate permission registry again validated at 20 records.
- The three Rambam passages remain scoped to their exact Wikisource page revisions. Differences versus Mechon Mamre are documented but not adjudicated; those pages are comparison-only and are not being used as licensed candidate text. Their parent-work/source-host concentration is also recorded.
- This is a permission/provenance CI pass only. No 20-pair completeness result, human blind quality result, holdout packet, inference, SFT/LoRA, or weight update is claimed.


## Current execution-readiness correction — 29 December 2026

This is the current authoritative snapshot and supersedes earlier handoff/gate passages that still describe 17 blind approvals / 3 blind sources missing or describe the three Rambam passages as unapproved.

- Current branch head verified by CI: `6dc75e561bab744a880daf6e77a28d4f04766f05`.
- Blind permission registry: **20** exact-source approvals for `private_blind_evaluation_only`. Permission CI [#52611585760](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52611585760) succeeded: validator returned 20; 30 permission/packet/security/provenance tests passed.
- Reviewer metadata CI [#52611585736](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52611585736) succeeded: 18 reviewer-page/metadata tests passed.
- Read-only runtime registry: **19** grants and 19 JS memory records. Runtime CI [#52611580434](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52611580434) succeeded: 8 tests passed; validator returned 19; 0 training-authorized sources.
- Intersecting both sets while respecting public-test and prior-blind exclusions leaves **17** sources eligible for a new baseline/memory comparison with the current runner.
- The three approved Rambam passages (Torah Study 2:1, Sabbath 1:1, Foundations of the Torah 1:1) are blind-only. They have no separate read-only runtime retrieval grant, and their blind registry rows explicitly keep runtime retrieval false. Therefore they cannot currently enter the memory arm in `run_multi_source_memory_experiment.py`.
- No new multi-source experiment bundle containing 20 complete pairs was found in tracked branch files. Historical human review recorded two source pairs, four ratings and one evaluator; that old review is not a new private holdout, is not sufficient for the current 20-source claim, and must not be counted again.
- No new blind packet, private holdout, human ratings, inference, training, SFT/LoRA or model-weight changes occurred.

Added the execution-readiness audit: `lab/blocker_resolution/BLIND_PAIR_EXECUTION_READINESS_2026-12-29.md`. The Rambam source audit and manifest were also updated: their approval is active for private blind evaluation only, while memory-comparison inference and runtime retrieval remain unapproved.

### Exact next authorization gate

Do **not** open general editor runtime retrieval for the three new sources merely to make the experiment runner pass. Prefer a separate, narrower user-approved scope such as `private_blind_memory_comparison_only`, limited to:
- loading the three exact Wikisource oldid passages into isolated baseline/memory experiment databases;
- generating paired outputs for private blind human evaluation only;
- storing the source-to-arm mapping separately and encrypted.

It must not authorize editor runtime retrieval, rewriting, SFT, LoRA, training or weight updates. The runner would need to validate this separate permission type explicitly and fail closed by default. Until that permission is separately approved and implemented, only the 17-source intersection is eligible for new pairs; the overall 20-pair quality gate remains closed.

Current state:
```
blind_evaluation_authorized_sources          = 20
runtime_retrieval_authorized_sources         = 19
sources_with_both_permissions_for_new_pairs = 17
new_complete_20_source_pair_bundle           = false
private_blind_holdout_created                = false
human_ratings_on_new_holdout                 = 0
blind_quality_gate_passed                    = false
training_authorized_sources                  = 0
project_training_run_authorized              = false
gpu_training_ready                           = unverified
training_started                             = false
model_weights_changed                        = false
```

## ביקורת זוגות בפועל והפרדת train/validation — 29 בדצמבר 2026

נוצר דוח ביקורת מפורט: [BLIND_PAIR_COMPLETENESS_TRAIN_SPLIT_AUDIT_2026-12-29.md](./BLIND_PAIR_COMPLETENESS_TRAIN_SPLIT_AUDIT_2026-12-29.md).

### תוצאות זוגות
- נבדקו artifacts של #51402859141, #51411248949 ו-#51411675929. בשלושת הדוחות הרב-מקוריים חוזרים אותם **שני** מראי מקום: ברכות ב׳ ע״א (אישור מקור לא שלם ל-holdout הפעיל) ובראשית ל״א:ל״ט (כבר שימש במחקר עיוור קודם). אלו שני מקורות היסטוריים בלבד, ואפס מהם כשירים ל-holdout חדש.
- חזרות של חמש השוואות בברכות ב׳ ע״א הן מקור אחד חוזר, לא חמישה מקורות. בהרצת follow-up #51411675929 ה-baseline וה-memory שחזרו מדויק ב-5/5; אין יתרון ל-memory באותה סדרה.
- #51628396363 נכשל בגלל תגובת JSON לא תקינה; לא הופקו דוחות זוגיים מאומתים, גם אם בארטיפקט נותרו קובצי SQLite משתי זרועות עבור חלק מהמקורות.
- הרצת חמשת התחומים היא source batch, לא זוגות baseline/memory.
- מספר זוגות חדשים מאומתים מתוך מאגר 20 ההרשאות: **0**.

### הפרדת מאגר אימון
- בארטיפקט Tanach.us train+validation [18123181426](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52469696135/artifacts/18123181426) נמצאו ארבעה מראי מקום שמופיעים במחיצות train/validation: בראשית א׳:א׳, יחזקאל כ״ז:י״א, ירמיהו ל״ח:י׳, ישעיהו י״א:י״ד — שתי דוגמאות prompt לכל פסוק, 8 דוגמאות בסך הכול.
- בראשית א׳:א׳ מופיע פעמיים ב-train אף שהוא רשום בקובץ `sft_source_exclusions.jsonl` כהחרגה מפורשת. זו אי-התאמה בבניית מאגר הנתונים שיש לתקן בענף `torah-lab-stage-c` לפני כל אימון. אין ראיה שאימון כבר רץ; לא שונו משקולות.
- אם ארבעת הפסוקים נשמרים ל-holdout, יש להסירם מ-train/validation בבנייה עתידית ולאמת מחדש את ההפרדה. לא נקרא `test.jsonl`.

### תיקון פלט המאמת
- פלט `validate_blind_evaluation_permissions.py` הובהר: הוא מדווח כעת על מספר **רשומות הרשאה**, על מספר הרשומות החסר להגיע ל-20, ומחזיר `pair_completeness_checked=false` ו-`complete_paired_source_groups_verified=null`. כך לא יוצג בטעות שספירת 20 הרשאות מוכיחה 20 זוגות.
- נוספה בדיקת יחידה המוודאת שהמאמת אינו טוען שבדק זוגות או יצר holdout.

### חסמים וצעדי המשך
- מרשם ההערכה: 20; חיתוך blind+runtime לאחר החרגות: 17; שלושת קטעי הרמב״ם החדשים עדיין blind-only ואינם מותרים למריץ הקיים שדורש runtime retrieval.
- אין לפתוח הרשאת runtime בעורך כקיצור דרך. נדרש מסלול ייעודי ל-`private_blind_memory_comparison_only`, הרשאה מפורשת נפרדת עבור יצירת זוגות, ואחסון מוצפן/פרטי של הפלטים ומיפוי הזרועות.
- יש לתקן את החרגת בראשית א׳:א׳ ולבנות מחדש train+validation בענף stage-c, ולהוציא גם את יתר פסוקי התנ״ך שנבחרו ל-holdout לפני כל אימון עתידי.
- עוד לא נוצרו 20 זוגות, holdout פרטי או דירוגים חדשים; שער האיכות ואישור אימון נשארו סגורים.


## Pair-runner integration, CI and first launch stop — 29 December 2026

### Scope approval and implementation

The user explicitly approved using the three exact Rambam passages in isolated experiment databases to create baseline/memory pairs for private blind evaluation only. A separate file now records that grant:

- `lab/sentence_learning/isolated_blind_memory_comparison_permissions.json`
- Scope: `private_blind_memory_comparison_only`
- Exact allowlist: Torah Study 2:1, Sabbath 1:1, Foundations of the Torah 1:1 (the pinned Wikisource source IDs and SHA-256 values are recorded in the registry).
- The three rows explicitly keep `runtime_retrieval_allowed=false`, `editor_runtime_retrieval_allowed=false`, `sft_eligible=false`, `lora_eligible=false`, `model_rewrite_allowed=false`, `model_weights_update_allowed=false`, and `training_dataset_change_allowed=false`.

The multi-source pair runner now accepts two distinct permission paths:
- 17 sources with their existing separate read-only runtime grants;
- 3 sources with the new exact-source isolated private-blind-pair grant.

The isolated grant cannot be used for editor retrieval. The runner fails closed when the exact blind source approval, SHA-256, source ID, permission ID or locked flags do not match.

### Test/CI result

Permission-validation workflow [#52613935517](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52613935517) completed successfully:
- 20 exact sources selected for pair generation;
- 17 via read-only runtime grants and 3 via isolated pair grants;
- 0 new editor runtime grants;
- 0 new training grants.
- 16 multi-source/pair-runner tests passed;
- 3 owner-mapping encryption tests passed;
- 31 blind permission/packet/privacy/provenance tests passed.

The runtime permission chain and blind source permission chain also validated. This is implementation and permission validation, not a model-quality result.

### First controlled run attempt

The pair-generation workflow [#52614026692](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52614026692) was triggered on the research branch. It stopped at the first preflight step because both repository Actions secrets were absent/empty:
- `TORAH_BLIND_REVIEWER_PASSPHRASE`
- `TORAH_BLIND_MAPPING_PASSPHRASE`

The workflow checked this before downloading the model, compiling the server, reading source text into inference requests, or running inference. Therefore:
- no model download or inference occurred;
- no candidate pairs or blind packet were generated;
- no private mapping was generated;
- no plaintext or encrypted artifacts were uploaded;
- no ratings or quality result exist.

### Required user-side setup to resume

In the repository settings, open **Settings → Secrets and variables → Actions → New repository secret** and create these two repository secrets:
1. `TORAH_BLIND_REVIEWER_PASSPHRASE`
2. `TORAH_BLIND_MAPPING_PASSPHRASE`

Each value must be at least 20 characters; the two values must be different. Do not send either secret in chat or commit it to the repository. After both exist, the workflow can be re-triggered from **Actions → Blocker resolution — generate encrypted 20-source private blind pairs → Run workflow**, or by updating the one-time run request file.

### Current state

```
blind_evaluation_authorized_sources             = 20
pair_generation_permission_ready_sources        = 20
runtime_read_only_pair_sources                   = 17
isolated_private_blind_pair_sources              = 3
pair_runner_and_permission_CI                    = passed
owner_mapping_encryption_tests                    = passed
reviewer_packet_and_privacy_tests                 = passed
blind_encryption_secrets_configured               = false
pair_generation_workflow_run                      = stopped_before_model_execution
complete_pairs_generated                         = 0
private_blind_packet_created                      = false
private_holdout_created                           = false
human_blind_ratings_collected                     = 0
blind_quality_gate_passed                         = false
training_authorized_sources                       = 0
project_training_run_authorized                   = false
gpu_training_ready                                = unverified
training_started                                  = false
model_weights_changed                             = false
```

No change to main, production, runtime permission registries, training datasets, SFT/LoRA or model weights.


## עדכון מצב מחייב — ניסיון הפעלה שני נעצר לפני inference — 29 בדצמבר 2026

העדכון הזה גובר על כל תיאור קודם במסמך שלפיו ניסיון ההפעלה הראשון הוא הניסיון האחרון.

- Workflow: [#52614026692](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52614026692), ניסיון (attempt) **2**.
- הפעולה הופעלה מחדש בהצלחה דרך GitHub Actions, אך נכשלה באותו שלב preflight: `Require two separate encryption secrets before any model execution`.
- לוג הריצה מראה ששני משתני הסביבה היו ריקים. שמות הסודות הנדרשים הם `TORAH_BLIND_REVIEWER_PASSPHRASE` ו-`TORAH_BLIND_MAPPING_PASSPHRASE`; שניהם חייבים להיות מוגדרים, באורך של 20 תווים לפחות, ושונים זה מזה.
- הבדיקה נעצרה לפני הורדת מודל, פתרון גרסת מודל, בניית שרת llama.cpp, טעינת מקורות לבקשות inference או הרצת inference. יתר שלבי העבודה סומנו skipped.
- לא נוצרו זוגות, קובצי מועמדים, packet למעריך, מיפוי בעלים או ארטיפקט; לא נאספו דירוגים ולא התקבלה תוצאת איכות.

### שערי מצב — אחרי ניסיון 2

```
blind_evaluation_authorized_sources             = 20
pair_generation_permission_ready_sources        = 20
runtime_read_only_pair_sources                   = 17
isolated_private_blind_pair_sources              = 3
pair_runner_and_permission_CI                    = passed
owner_mapping_encryption_tests                    = passed
reviewer_packet_and_privacy_tests                 = passed
blind_encryption_secrets_configured               = false
pair_generation_workflow_run                      = stopped_before_model_execution
pair_generation_workflow_attempt                 = 2
complete_pairs_generated                         = 0
private_blind_packet_created                      = false
private_holdout_created                           = false
human_blind_ratings_collected                     = 0
blind_quality_gate_passed                         = false
training_authorized_sources                       = 0
project_training_run_authorized                   = false
gpu_training_ready                                = unverified
training_started                                  = false
model_weights_changed                             = false
```

### הצעד היחיד לשחרור החסם

בעל המאגר צריך להגדיר ב-GitHub תחת **Settings → Secrets and variables → Actions** שני Repository secrets נפרדים, עם השמות המדויקים לעיל. אין לשלוח את הערכים בצ'אט או לשמור אותם בקובץ במאגר. לאחר יצירתם אפשר להפעיל מחדש את אותו workflow דרך Actions. אין טעם לבצע retry נוסף לפני שהסודות הוגדרו.

אין שינוי ב-main, בייצור, במרשם הרשאות runtime, במאגר האימון, ב-SFT/LoRA או במשקולות המודל.
