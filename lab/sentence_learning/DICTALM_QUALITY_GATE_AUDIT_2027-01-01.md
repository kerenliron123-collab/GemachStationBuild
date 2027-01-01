# DictaLM — quality-gate audit and next blockers
**Date:** 2027-01-01  
**Repository:** `kerenliron123-collab/GemachStationBuild`  
**Research branch:** `torah-ws2-memory-diagnostics-20261231`  
**Audited branch HEAD:** `8f8ba30f753b0e5af68ca728df4e6aeed4558b1c`  
**GPU evidence branch:** `torah-ws3-gpu-runtime-20261230`

## Safety boundary and execution status
- No inference, retry, blind-key inspection, SFT, LoRA, Trainer/optimizer creation, or weight update was performed.
- The previous 20-pair dataset remains excluded from the new confirmatory evaluation.
- No GPU smoke test was repeated.
- No production/main branch was changed.

## Blind-20 notebook byte audit
The private notebooks are stored in the conversation Library, not in the audited GitHub branches. The byte-level SHA-256 comparison was performed without executing notebooks.

| Version | Size | SHA-256 |
|---|---:|---|
| `blind20_tanach_kaggle_private_run.ipynb` (2026-12-30) | 107,112 | `7a21e309575776e050f2ea7c6dd134303905c9e3b7294069f583bedc35d6ccae` |
| `blind20_tanach_kaggle_diagfix.ipynb` (2026-12-31) | 108,024 | `91b0bab567e7d7c76c0ded90d17490d47e2dce9b30ffe883e7721849cfb8f782` |
| `blind20_retry.ipynb` (2026-12-31) | 110,251 | `d885ad781431df13e71621eb9902838651f0c6d269c974ff6a4bf8b7f00c59fc` |

Two additional stored copies of the original notebook had the exact same SHA-256 as the first row. The diagnostic-fix and retry files are byte-distinct from one another and from the original. No retry was submitted. The retry notebook is associated with the old one-time 20-source authorization and is not eligible for the new study.

## Rambam 13-source scan review
All 13 canonical source-text hashes still match the source-preservation data. A matching text hash proves file stability, not transcription fidelity.

### Volume IV — Hilkhot Avadim
A scan-evidence artifact was downloaded from the existing GitHub Actions artifact `rambam-volume-iv-ocr-probe`. Page images for scan leaves 341 and 342 were visually inspected. The mapped sections are:
- Slaves 1:1, 1:2, 1:4, 1:5 — scan leaf 341.
- Slaves 1:6 — scan leaves 341–342.

The first visual pass identified a possible orthographic normalization in Slaves 1:1: the preserved text has `אא"כ`, while the printed scan appears to spell the phrase `אלא אם כן`. This is recorded as a discrepancy to adjudicate, not as an automatic correction. The complete line-by-line transcription sign-off is **not complete**. The source matrix's `transcription_proofread=false` flags remain unchanged.

Image SHA-256 values from the source matrix:
- Leaf 341: `30fbf661713ce4db85025191548c96095021e60d093e45b27e37e5a553149bf4`
- Leaf 342: `833af7f2e61390705a1e660b956ea4376a8fa37612cf9fc4c2f52430f3112fe2`

### Volume I — Torah Study and Prayer
- Torah Study 1:1: scan leaf 50; printed folio 35 is mapped.
- Torah Study 1:3, 1:4, 1:6: scan leaf 51 is mapped; printed folios are not yet confirmed.
- Prayer and the Priestly Blessing 1:1–1:3: scan leaf 156; printed folio 21 is mapped; the existing scan audit records orthographic variants.
- Prayer and the Priestly Blessing 1:5: scan leaf 157; printed folio is not yet confirmed.

The publicly available Volume I PDF is attributed on Wikimedia Commons to HebrewBooks item 39979. Its file description states that the first volume was missing from the Internet Archive scan and that this part was supplied from a later mechanical reprint scan. It must therefore be recorded as a later reprint source, not silently treated as the original 1900 Warsaw–Vilna impression. The current available page previews do not provide sufficient high-resolution evidence for final character-level proofing of all eight Volume I passages.

**Result:** 0/13 has been promoted to fully proofread/authority-approved. Existing source status remains pending.

## Permissions and 60-source gate
For the 13 Rambam candidates:
- 52 requested permission scopes (four distinct scopes per source).
- 26 scopes active: source preservation and read-only retrieval for each source.
- 26 scopes remain blocked: 13 study-Inference and 13 private-Blind scopes.
- 0 active new-study Inference scopes; 0 active private-Blind scopes.
- Training scopes remain disabled.

For the new confirmatory set:
- 0/60 sources are complete for all required rights and permissions.
- Target allocation remains 12 each: Tanakh, Bavli, Yerushalmi, Rambam, and Shulchan Aruch.
- Split/overlap clearance has not been completed; no new source may enter inference or Blind until that review is complete.

## Runtime lock
Pinned:
- Model: `dicta-il/DictaLM-3.0-1.7B-Instruct`
- Model revision: `5add44d6941d6ffb9eb6cc6b516f9fb4fd472494`
- Prompt version: `sentence-lab-v3`
- Prompt code and per-source prompt hashes are recorded in the existing manifests.

Not yet locked/verified:
- No live in-process runtime instance or explicit endpoint has been evidenced for this study.
- The localhost endpoint in code is only a default, not proof of an available serving process.
- The client explicitly sets temperature 0.45, but the effective server-side generation configuration is not proven.
- `top_p`, `top_k`, and `seed` are not explicitly set by the current request. Model defaults alone do not establish the effective serving configuration.
- Runtime engine/version and a final, frozen request-body configuration remain unresolved.

## Gate decision
**BLOCKED — do not generate new pairs and do not run blind evaluation.**

The previous overall 95% CI remains `[-0.05, +0.45]`; it does not pass the requirement that the lower bound be greater than zero. The exact-copy metric from the old set does not override the overall gate. No new quality estimate exists for the 60-source confirmatory set.

## Critical next actions
1. Obtain and retain full-resolution page images for the eight Volume I passages; confirm the exact edition/reprint and printed folios, then complete line-by-line proofing for all 13 Rambam items. Record every variant; keep unresolved text pending.
2. Close four separate permissions per source for the full 60-source set, with source provenance/licence checks.
3. Select and pin one actual runtime mode (in-process or explicit endpoint), including engine/version, model revision, prompt/request hashes, temperature, top_p, top_k, seed, and effective generation_config. This remains a preflight-only configuration task; no generation until the permission and source gates pass.
4. Run split/overlap checks on the final approved source inventory and lock the new private holdout manifest.
5. Only after steps 1–4 pass, generate fresh pairs and run the confirmatory blind evaluation. The old 20 pairs must remain excluded.

---
This report records the audit outcome only. It does not grant or expand any permission.
