# WS2 clean repartition candidate — handoff

Date: 30 December 2026  
Branch: `torah-ws2-clean-repartition-20261230`  
Candidate workflow: [52834895439](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52834895439) — **SUCCESS**  
Candidate artifact: [ws2-clean-repartition-candidate, ID 18275512040](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52834895439/artifacts/18275512040)

## What was executed

A research-only clean repartition was built from the original historical Train/Validation artifact and the public blind-question artifact. The workflow downloaded exactly:
- `torah-training-validation-corpus` from historical run 52008908088.
- `torah-blind-test-questions` from historical run 52008908088.

It did not request the `torah-blind-test-answer-key` artifact. The candidate output contains no answer-key file/fingerprint and no blind packet/mapping file.

Builder: `lab/sentence_learning/build_clean_repartition_candidate.py`  
Workflow: `.github/workflows/ws2-clean-repartition-candidate.yml`

## Verified rebuild results

| Measure | Result |
|---|---:|
| Original Train/Validation rows | 114,019 |
| Approved source permissions checked | 22 / 22 |
| Exact source-preservation hashes matched | 22 / 22 |
| Affected public excerpt questions checked | 8 / 8 |
| Source-hit components reserved | 39 |
| Excerpt-hit components reserved | 36 |
| Reserved component union | 75 |
| Rows reserved out of Train/Validation | 1,736 |
| Reserved rows from old Train | 1,550 |
| Reserved rows from old Validation | 186 |
| New Train rows | 100,029 |
| New Validation rows | 12,254 |
| Train → Validation moves | 40 |
| Validation → Train moves | 80 |
| Normalized Train/Validation collisions | 0 |
| Raw exact Train/Validation collisions | 0 |
| Residual overlap with 22 approved source texts | 0 rows |
| Residual overlap with 8 affected public excerpts | 0 rows |

The public-question review found 7 source/question collision links affecting 2 of the 22 otherwise approved sources. Those 2 remain blocked; the other 20 are split-clean.

## Fail-closed permission validation

The existing validator was run against the candidate-only split-isolation manifest and returned:
- `approved_blind_evaluation_sources=22`
- `split_clean_permissioned_sources=20`
- `split_blocked_approved_permissions=2`
- `packet_generation_authorized_sources=20`
- `additional_source_approvals_needed=0`
- `evaluation_gate_passed=true`

The 13 separately pending source-page/authority requests remain pending and were not converted into permissions.

## Independent post-upload audit

The downloaded candidate ZIP was inspected separately from the workflow. It contained exactly seven files:
- `train.jsonl.gz`
- `validation.jsonl.gz`
- `manifest.json`
- `repartition_audit.json`
- `blind_evaluation_split_isolation_candidate.json`
- `permission_gate_candidate.json`
- `blind_evaluation_split_clean_candidate_requests.jsonl`

Independent checks confirmed the row counts, unique record IDs, raw and normalized split isolation, zero residual source/excerpt overlap, 20/2 clean/blocked classification, and `evaluation_gate_passed=true`. No answer-key file or answer-key fingerprint was present in the candidate artifact.

## Limits and next boundary

This is a **candidate-only** result on a separate research branch. It does not replace the authoritative `blind_evaluation_split_isolation.json` on the active WS2/Stage-C branch and does not by itself trigger blind packet creation. The existing active WS2 branch and production/main have not been modified by this candidate build.

No blind packet was created, no answer key was downloaded/opened, no inference or scoring was run, and no training, Trainer/Optimizer/adapter, checkpoint or model-weight change occurred.

Next safe step: coordinator review of this candidate and explicit adoption into the active research branch. Only after adoption and a fresh check of the effective branch state should packet generation be considered.
