# Private blind evaluation — permission gate and source candidates

Date: 2026-12-29
Branch: `torah-lab-blocker-resolution`
Cross-branch evidence reviewed: `torah-lab-stage-c` at commit `3f5e5b238fac40aa7045732fd90d246260ae1ab9`.

## Executive result

The blind-evaluation implementation and its security tests pass, but the actual authorization registry is empty. The validator therefore authorizes **0 sources** and packet generation is correctly fail-closed.

The active read-only runtime registry contains 19 source records. One of them (Genesis 1:3) overlaps a public test and cannot be used as a private blind holdout. This leaves **18 possible candidates**, short of the project's minimum of 20 paired sources.

No blind packet was created, no source was authorized for blind evaluation, no ratings were collected, and no model inference, training, or weight update was performed.

## Verified implementation status on stage-c

Latest reviewed stage-c commit:
- `3f5e5b238fac40aa7045732fd90d246260ae1ab9` — fixes both baseline and memory arms to retain the separate evaluation permission ID, source approval ID, source-text SHA-256, and source fingerprint in the private mapping.

Successful GitHub Actions:
- [Private blind evaluation security tests #52596605842](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52596605842)
- [Torah sentence learning lab validation #52596605880](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52596605880)

The security workflow completed 23 tests successfully, including blind packet checks, separate-permission checks, encrypted reviewer-page tests, and browser WebCrypto interoperability.

The security validator reported:
```json
{
  "status": "validated",
  "approved_blind_evaluation_sources": 0,
  "packet_generation_authorized_sources": 0,
  "source_registry_records": 19,
  "pending_requests_are_not_permissions": true
}
```

The actual file `lab/sentence_learning/blind_evaluation_source_permissions.json` currently contains an empty `permissions` array. A successful validator run is not a grant of permission.

## 18 possible source candidates — not yet approved for blind evaluation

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

The 18 possible candidates do not meet the required minimum of 20 complete paired sources. At least **two more independently verified source groups** are required.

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
