# אימות תוכנית שלושת הצ׳אטים V3 — 1 בינואר 2027

## ענף תיאום
- branch: torah-3-chat-workplan-20270101
- base commit: 801bdfc19e1671ed8023f7138bbfb23ebfeebe21
- base branch: torah-3-chat-workplan-20261231
- נוצר ענף תיאום חדש; לא שונה main, לא בוצע merge.

## ענפי מחקר שנבדקו
- WS1: torah-ws1-sft-format-20261231, HEAD ff1c4a28811657d95abe48fbc1ef533be33a9d0b.
  - Commit 1 Jan 08:51 UTC: research-only NLI base-copy manifest probe.
  - Run 53115505956: success.
  - Artifact 18390739684, 8,180 bytes, sha256:597cda5403473c92295934e3fb59ab0f1b1d0b088d513bac6575eb511329676f.
  - 2 NLI identifiers resolved to matching manifests with 252 canvases and identical candidate image fingerprints; top target candidate 62 RANSAC inliers from 423 SIFT matches. This is not a verified exact page/segment mapping and creates no training permission.

- WS2: torah-ws2-memory-diagnostics-20261231, HEAD 8f8ba30f753b0e5af68ca728df4e6aeed4558b1c.
  - Latest relevant CI 53039117482: success.
  - The handoff documents 38/38 runtime permission registry checks, 22 blind permissions (20 clean and 2 blocked), 13 Rambam candidates, and no inference.
  - Confirmatory protocol requires 60 new pairs / 12 in each of 5 domains; 0/60 are fully authorized.
  - Prior overall 20-pair confidence interval crosses zero; exact-copy-only metric passes.

- WS3: torah-ws3-gpu-runtime-20261230, HEAD 9935d8aea04921a2cfd49f122070ebf3c14d0273.
  - Read-only evidence shows two-T4 hardware preflight and model load. These are sufficient to avoid repeating GPU smoke.
  - Private blind-20 attempt failed after all 310 weight shards loaded; no confirmed retry and no weight change.
  - Two notebook package names/hashes must be reconciled; old one-time authorization does not authorize a new retry.
  - WS3 is folded into WS2 in the new work allocation; it remains a source branch/evidence trail.

- WS4: torah-ws4-asr-editor-quality-20261230, HEAD 8da211a958342816138f53f826b794d4ca8efde9.
  - Run 53039004002 success; Artifact 18359704791.
  - 20/20 audio pages, bytes, Commons SHA-1, local SHA-256 and ffprobe passed; temporary audio deleted.
  - 0 full listens, 0 human transcript alignment reviews, 0 ASR inference, 0 split admissions, 0 training permissions.
  - Portal Whisper Eval excluded because 437/437 rows overlap Train.
  - On latest head, Stage-C run 53115878799 was cancelled; run 53115874936 was still in progress at the last check; predecessor commit Stage-C run 53115831165 passed. Recheck current-head CI once before declaring it green.

## Important non-achievements
- No source pending was promoted to training-approved.
- No new DictaLM inference or blind test was completed.
- No SFT/LoRA, optimizer, adapter or model-weight update was run.
- No ASR audio-text human review was completed.
- No model deployment, main edit, production edit or merge occurred.

## New allocation
1. Chat 1 = WS1 source rights / SFT source closure.
2. Chat 2 = WS2 DictaLM quality gate + WS3 GPU/runtime evidence.
3. Chat 3 = WS4 audio/text human validation and ASR benchmark preparation.

The coordination branch contains only the updated planning artifacts. Research branches remain independent.
