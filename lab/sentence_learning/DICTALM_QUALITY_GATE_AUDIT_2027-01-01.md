# DictaLM — quality-gate audit and next blockers
**Date:** 2027-01-01  
**Repository:** `kerenliron123-collab/GemachStationBuild`  
**Research branch:** `torah-ws2-memory-diagnostics-20261231`  
**Audited branch HEAD before this report commit:** `577041c78f75d48c8554cb09a8f9dd754de88970`  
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

## Candidate inventory for the 60-source confirmatory study
The existing source-candidate triage contains useful discovery leads, but none of these counts is a count of fully approved source passages. Do not treat catalog records, collection-level licenses, or an identified scan volume as passage-level permission.

| Domain | Target | Discovery leads currently documented | Remaining source-level work |
|---|---:|---|---|
| Tanakh | 12 | 15 unrestricted NLI catalog records plus the MAM digital corpus | Choose 12 unexposed exact passages; bind each to the exact text edition and source record; verify attribution/licence; hash; check old-study and split overlap; request four separate scopes. |
| Bavli | 12 | 22 unrestricted NLI catalog records plus 3 scan collections | Separate base Gemara text from commentaries; choose exact tractate/page/side and edition; verify the scan and digital transcript, including any Koren/edition discrepancy; hash and close rights/scopes. |
| Yerushalmi | 12 | 10 unrestricted NLI catalog records plus Leiden/Bomberg scan leads | Resolve manuscript-versus-print equivalence; choose exact tractate/page/side; map the precise scan canvas/image; record textual variants and licence/attribution; hash and close rights/scopes. |
| Rambam | 12 | 13 existing candidate excerpts with stable text hashes, plus alternative edition/scan leads | Finish full image-based proofreading and edition provenance; distinguish original edition from later reprint; resolve every variant; select 12 eligible passages, re-check split/overlap, and close rights/scopes. |
| Shulchan Aruch | 12 | 3 unrestricted NLI catalog records plus two Maginei Eretz scan leads | Exact siman/se'if and base-text extraction; distinguish text from commentaries/glosses; prove coverage in the selected scan; verify edition, rights and attribution; hash and close rights/scopes. |

The NLI catalog summary records 59 catalog entries, of which 51 are discovery metadata only and remain pending text, edition, and reference audit or exclusion. These are not 51 usable passages. The 7 external scan-collection leads are also not source approvals. The candidate pool is therefore a research queue, not a completed 60-source manifest.

### Mandatory per-passage record before activation
Each selected passage must have:
1. Exact reference, work, edition/version, source provider, direct page/image evidence and page/folio mapping.
2. Source transcription compared against the source image; every orthographic, punctuation, abbreviation, and layout difference is recorded. An unresolved substantive or textual discrepancy stays pending.
3. Exact source-text SHA-256 and image/file provenance hashes where available, plus attribution and the applicable licence/permission evidence.
4. Four independent scope decisions and activation flags: exact-source preservation, read-only retrieval, new-study inference, and private blind evaluation. User approval does not bypass source/rights review or technical activation gates.
5. A final split/overlap audit against Train, Validation, Test, prior evaluation material and the new private Blind set. Reused or previously exposed passages are excluded from the confirmatory set.

**Current count remains 0/60 fully approved.** No new retrieval, inference, or blind packet may be created from these candidate leads until the per-passage gates and final split lock pass.

## Additional visual comparison — Rambam, Volume IV — 1 January 2027
A closer review of the high-resolution crops of printed pages 61–62 was performed against the 13-source preservation text. All five selected Hilkhot Avadim passages remain mapped to the photographed print:
- 1:1, 1:2, 1:4, 1:5 on printed folio 61 (leaf 341).
- 1:6 begins on folio 61 and continues on folio 62 (leaves 341–342).

### Adjudicated visual notes
- For Slaves 1:1, the preserved digital transcription uses `אא"כ` where the print spells out `אלא אם כן`. This is a confirmed abbreviation/orthographic difference. Preserve both readings in the proofing record; do not silently rewrite the canonical text.
- A prior preliminary note suggested a mismatch between `בית דין` and `ב"ד`. The enlarged comparison showed that this was not a confirmed discrepancy: where the print uses the full expression, the preserved transcription does likewise; where the print abbreviates, the transcription's corresponding abbreviation is consistent. That preliminary mismatch is withdrawn.
- The scan has printed punctuation/full stops that are not consistently represented in the digital transcription. Record this as a punctuation-layer difference, separate from lexical transcription errors.
- The inspected crops of Slaves 1:2, 1:4, 1:5 and 1:6 show the expected passage sequence and no additional lexical discrepancy has yet been confirmed. This is not a signed character-by-character proofread; low-confidence characters and portions still require a dedicated collation pass.

**Authority status is unchanged:** all 13 candidates remain pending; no `transcription_proofread` flag was changed to true, and no source text/hash or permission record was modified. Volume IV page locations are verified, but location verification is not transcription approval.

## Volume I edition and image-resolution blocker — clarified
The Commons-hosted Volume I PDF is a later mechanical reprint scan supplied to fill the missing Volume I in the Internet Archive's original 1900 Warsaw–Vilna scan. It must not be described as an image of the original 1900 impression. The available Wikisource page thumbnails reviewed here are 500-pixel previews and are not sufficient evidence for full character-level proofreading of the eight selected Volume I excerpts.

| Passage | Scan leaf | Printed folio | Current limitation |
|---|---:|---:|---|
| Torah Study 1:1 | 50 | 35 | Later-reprint source; high-resolution image proof still required |
| Torah Study 1:3 | 51 | not reconfirmed | Later-reprint source; printed folio and high-resolution image proof required |
| Torah Study 1:4 | 51 | not reconfirmed | Later-reprint source; printed folio and high-resolution image proof required |
| Torah Study 1:6 | 51 | not reconfirmed | Later-reprint source; printed folio and high-resolution image proof required |
| Prayer 1:1 | 156 | 21 | Later-reprint source; existing audit notes orthographic variants; full proof still required |
| Prayer 1:2 | 156 | 21 | Later-reprint source; full proof still required |
| Prayer 1:3 | 156 | 21 | Later-reprint source; full proof still required |
| Prayer 1:5 | 157 | not reconfirmed | Later-reprint source; printed folio and high-resolution image proof required |

Do not normalize a scan-leaf index into a printed folio number. All eight Volume I passages remain pending until the exact reprint/edition is explicitly recorded and the page images are available at sufficient resolution for direct collation.

## Runtime evidence reconciliation — 1 January 2027
The archived Kaggle smoke artifact `dictalm-t4x2-model-load-smoke.json` was inspected directly. It records:
- Model revision `5add44d6941d6ffb9eb6cc6b516f9fb4fd472494`; 1,720,574,976 parameters.
- Two separate Tesla T4 checks, each with all checkpoint keys loaded; zero missing, unexpected, mismatched, or error keys.
- Python 3.13.16; PyTorch `2.14.1+cu130`; Transformers `5.27.1`; the remainder of the package set is in `dictalm-t4x2-resolved-freeze.txt`.
- The archived artifact reports BF16 parameters on both cards, `load_only=true`, and explicitly records no forward pass, no Trainer/optimizer/adapter, no dataset split loaded, and no weight change.

**Precision correction:** the archived smoke artifact records BF16. A later version of `dictalm_t4x2_load_smoke.py` was changed to use native BF16 only on compute capability 8.0 or newer and FP16 otherwise; the T4 is compute capability 7.5. That later policy has not been re-run on the T4, in accordance with the instruction not to repeat GPU smoke. Therefore BF16 is the precision in the historical load artifact; FP16 is the current code-policy target for T4, but is not empirically re-verified. Do not describe FP16 as having passed the previous smoke.

The model repository's config metadata reports Transformers 4.55.4; the successful historical load used Transformers 5.27.1. This difference is recorded as checkpoint metadata versus the tested runtime package, not as evidence of incompatibility. The base-load evidence is not inference evidence.

### Runtime decision
**Status: NOT LOCKED for generation.** The runtime inspection artifact records `pending_endpoint_not_provided`, with zero HTTP requests, no serving engine/version, no model list, no reported live revision and no effective generation parameters. The localhost endpoint in the client is only a code default; it is not an endpoint verification.

The existing, pinned generation defaults in the model repository are:
- `do_sample=true`
- model-default temperature `0.6`
- `top_p=0.95`
- `top_k=20`
- EOS IDs `[151645, 151643]`
- generation-config file Git blob `935d4672a1c3de1e488bdfa7a5d08109448481b4`

For a prospective in-process study, the intended explicit override set is `temperature=0.45` (matching the current sentence-lab call), `top_p=0.95`, `top_k=20`, `seed=42`, `do_sample=true`, `max_new_tokens=1800`, while preserving the pinned EOS IDs. This is a **proposed runtime contract**, not an observed effective configuration. It must be implemented and validated against the exact Transformers runtime, chat template and request serializer before any generation is enabled. The existing per-source OpenAI request-body hashes are endpoint-protocol hashes; they must not be re-labelled as hashes of an in-process request. A new canonical generation-envelope hash must be produced for each arm when the in-process adapter is ready.

A real generation runtime is still unavailable: no endpoint was supplied, and the repository currently exposes only the OpenAI-compatible HTTP client. A direct in-process adapter has not yet been implemented or exercised. No inference was attempted to fill this gap.

## Precise next gates
1. Complete the per-line image collation for the five Volume IV passages and obtain higher-resolution Volume I page images or explicitly select and record the later reprint as the source edition. No source is approved until the transcription/edition evidence is complete.
2. Implement an isolated in-process DictaLM client behind the existing experiment client interface, with pinned revision, chat-template SHA, generation-config SHA, explicit `temperature/top_p/top_k/seed/do_sample/max_new_tokens`, deterministic seed handling, and per-arm canonical envelope hashes. Test its request/config logic using mocks only; no model call, forward pass or generation during this preparation.
3. Resolve the T4 precision policy discrepancy without repeating GPU smoke: retain the archived BF16 result as historical evidence, and do not assert the later FP16 path is empirically tested. The eventual runtime must record the actual loaded parameter dtype in its own preflight evidence.
4. Keep the runtime and all source permissions inactive until source authority and the final split/overlap manifest pass. Then, and only then, request/activate the 13 separate Inference and 13 Blind scopes as applicable. The new 60-source set remains 0/60 fully approved.

## In-process runtime specification prepared — 1 January 2027
A separate specification was committed at `lab/sentence_learning/dictalm_inprocess_runtime_contract_2027-01-01.json`. Its status is `prepared_not_activated`; it is a parameter contract, **not an implemented client or a verified live runtime**.

Proposed deterministic sampling contract:
- Generation call temperature 0.45; advisory self-review call temperature 0.05 (matching the existing caller).
- `do_sample=true`, `top_p=0.95`, `top_k=20`, `seed=42`, `max_new_tokens=1800`; pinned EOS IDs `[151645, 151643]`.
- Model revision, prompt code, generation-system hash, experiment-context hash, chat-template hash and model generation-config Git blob are recorded in the contract.
- Proposed device is a single T4 at `cuda:0`; no attempt is made to combine the two cards.

Important differences still requiring resolution:
- This contract selects an in-process Transformers route because no explicit live endpoint has been supplied; no adapter has yet been implemented or executed.
- The proposed T4 precision is FP16 under the current native-BF16-only policy, while the archived load-only artifact reported BF16. Do not claim the proposed FP16 path is validated.
- The current endpoint client sends `response_format=json_object`; in-process generation has no equivalent constrained JSON decoding yet. Until the difference is explicitly handled and tested, the two runtime paths are not behaviorally equivalent.
- The proposed seed and effective sampling config are not verified values. A canonical per-arm in-process generation-envelope hash has not yet been produced.

The source/permission gates are still closed: `execution_allowed_count=0`, active new-study Inference scopes 0/13, active new private-Blind scopes 0/13, and new fully-approved sources 0/60. The specification cannot be activated while these counts remain zero.

## Volume IV — completed side-by-side visual collation of five selected passages
A further, enlarged side-by-side review was completed against the rendered print images for leaves 341 and 342 (printed folios 61–62). Unlike the earlier scan audit, this pass checked the text sequence itself, not only page location.

| Passage | Scan evidence | Visual collation result |
|---|---|---|
| Slaves 1:1 | Leaf 341 / folio 61 | Main wording and sequence match. One confirmed orthographic/abbreviation variant: the canonical digital text has `אא"כ`; the print spells it out as `אלא אם כן`. Printed punctuation is not represented consistently in the plain-text source. |
| Slaves 1:2 | Leaf 341 / folio 61 | Wording and sequence match in the reviewed lines; punctuation/layout differs. No additional lexical mismatch confirmed. |
| Slaves 1:4 | Leaf 341 / folio 61 | Wording and sequence match in the reviewed lines; no additional lexical mismatch confirmed. |
| Slaves 1:5 | Leaf 341 / folio 61 | Wording and sequence match in the reviewed lines; no additional lexical mismatch confirmed. |
| Slaves 1:6 | Leaves 341–342 / folios 61–62 | Beginning and continuation reviewed. The ending `שנאמר לא ירדנו בפרך לעיניך בזמן שאתה רואה` is visible on folio 62 and matches the preserved digital wording. No additional lexical mismatch confirmed; printed punctuation/layout differs. |

The earlier preliminary suspicion of a `בית דין` / `ב"ד` mismatch remains withdrawn; the enlarged comparison does not support it.

**Proofreading disposition:** the five passages have now undergone a full visual sequence review across the relevant printed pages, with one documented abbreviation-expansion variant and print punctuation differences. The canonical source text and its SHA-256 values have not been changed. The source-authority status is deliberately left pending until the edition policy for the expanded abbreviation is explicitly recorded; this is a source-variant adjudication, not an unresolved page-location issue. The `transcription_proofread` flags were not changed, and no inference/Blind permissions were activated.

**Image provenance caution:** the archived source matrix stores SHA-256 values for the original BookReader JP2 page images. The PNG page previews available in this working session are rendered previews at 1600×2309; do not describe those PNG previews as the original 2886×4165 JP2 bytes. The page-image SHA values above continue to refer to the original archived image files.

## Existing split-isolation evidence — 13 Rambam candidates
A direct join was performed between the current 13-source Rambam approval matrix and `blind_evaluation_split_clean_candidates.json` on `source_id`.
- All **13/13** current Rambam candidates occur in the existing `clean_candidates` list.
- For those 13 snapshot rows, recorded maximum shared characters are **0 with Train, 0 with Validation and 0 with public questions**.
- All 13 still carry `source_page_review_status=unreviewed`; most show `separate_blind_permission_status=pending_user_decision`, and the others show user approval but activation blocked pending source authority.
- The current inventory JSON contains 18 split-clean candidate rows and 6 blocked candidate rows (24 total in that inventory). This is a previous-snapshot candidate audit, not the new 60-source split manifest.

This is useful preliminary evidence, but **not a final split PASS**. It does not replace:
1. Recomputing normalized-text and fingerprint overlap against the exact frozen 60-source list and the then-current Train/Validation/Test/public-question corpora.
2. Excluding the 20 previously exposed evaluation sources and the five old Rambam candidates already noted as previously exposed.
3. Reserving the existing legacy corpus overlap exclusions below.
4. Locking an immutable source-ID + source-text-SHA manifest with a separate private Blind partition.

### Legacy overlap reservations affecting Shulchan Aruch discovery
The existing legacy-overlap audit reserves:
- One older Rambam excerpt: `Mishneh Torah, One Who Injures a Person or Property 3:11`, source ID `rambam-e26d206d4963e10b2a84`, due to normalized 24-gram matches against legacy primary-corpus records.
- Three source-record fingerprints from `Shulchan Arukh, Hoshen ha-Mishpat`, Lemberg 1898, also due to normalized 24-gram matches (43 matched 24-grams in the audit). Exact SHA equality was not claimed. Those three fingerprints must be excluded from all future Train, Validation, Test and independent Blind metrics.

The legacy overlap audit has `status=reserved_for_future_split_exclusion`; it is a reservation, not a completed final split assignment. No content from the reserved source records was added to the study.

**Conclusion:** the 13 current Rambam candidates have encouraging historical snapshot isolation evidence, but the new study's final split/overlap lock remains **not completed**. The 60-source count remains 0/60 fully approved; no new Blind manifest or model generation is permitted.


## Additional Volume I source search — 1 January 2027

A follow-up search checked Wikimedia Commons, Wikisource, the HebrewBooks item referenced by Commons, Internet Archive, and National Library of Israel catalog results.

- The Commons file page identifies the Volume I PDF as 381 pages, 34.32 MB, with the source PDF listed at 925 × 1,387 pixels. Its description explicitly says Internet Archive's Warsaw–Vilna scan is missing Volume I and this file fills the gap from HebrewBooks item 39979, using a later mechanical reprint scan. It is not a direct scan of the original 1900 impression.
- Wikisource exposes page previews for the mapped pages 50 and 156 at 500-pixel width. The page records are still marked as needing proofreading / not proofread. They are useful for locating the text but are not a completed independent transcription proof.
- Direct HebrewBooks item and PDF-pager requests were not accessible in this environment. The NLI catalog searches returned general Mishneh Torah records and manuscript references, but no publicly accessible page scan of the exact Warsaw–Vilna Volume I impression needed for this collation.
- No second, independent high-resolution copy of the exact Volume I edition was located in this search. The eight Volume I passages therefore remain pending. No text hashes, source approval flags, edition fields, or permissions were changed.

Source records consulted:
- Commons file page: https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf
- Wikisource page 50: https://en.wikisource.org/wiki/Page:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/50
- Wikisource page 156: https://en.wikisource.org/wiki/Page:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/156

## Gated in-process DictaLM adapter — mock implementation update, 1 January 2027

Two research-only files were added:
- `lab/sentence_learning/dictalm_inprocess_client.py`
- `lab/sentence_learning/test_dictalm_inprocess_client.py`

The new client conforms structurally to the existing `complete(system, user, temperature)` interface, but it is **not wired into `sentence_lab.py` or the live permission registry**. It does not load weights: model, tokenizer and torch must be injected by an external loader with explicit attestations for model ID, revision, chat-template SHA-256 and dtype.

Safety and reproducibility properties implemented:
- The pinned DictaLM model ID/revision, chat-template hash, generation-config blob, T4 device policy (`cuda:0`), proposed FP16 dtype, `do_sample`, `top_p=0.95`, `top_k=20`, seed 42, 1,800 new-token cap and EOS IDs are checked.
- An external per-request authorization guard is mandatory. Missing or negative authorization raises `PermissionError` before tokenization or generation. This adapter is not yet connected to the per-source permission registry; it cannot activate itself.
- The seed is applied to CPU and only the selected CUDA device inside an RNG-fork context; this avoids changing RNG state on other visible GPUs.
- A canonical request-envelope SHA-256 is produced per call, covering the model/runtime contract, prompt messages and generation settings.
- Output is parsed as a strict JSON object after generation. This is post-validation, **not** constrained JSON decoding and is not behaviorally identical to the HTTP client's `response_format=json_object`.

Mock-only verification:
- Python compilation passed.
- **8/8 unit tests passed** using fake model/tokenizer/torch objects.
- Tests cover fail-closed authorization, model/revision/template attestation, exact `cuda:0` device pinning, model eval-mode enforcement, generation parameters, generation and reviewer temperatures (0.45 and 0.05), scoped RNG seed behavior, JSON rejection, and stable/different envelope hashes.
- No Transformers package was imported; no checkpoint was loaded; no GPU or endpoint was used; the only `generate()` invocation was on a fake model. No actual inference or forward pass occurred. GitHub Actions returned no workflow runs for the adapter report commit; this verification is a local mock-test result, not a CI result.

**Disposition:** runtime contract remains `prepared_not_activated`. FP16 on a Tesla T4 remains unverified; the historical two-T4 load artifact still records BF16 and is not relabelled. The adapter is preparation code only and must not be used until it is connected to a source-ID-aware permission guard and all source, permission and split gates pass.


## Source-bound authorization gate and CI diagnosis — 1 January 2027

The earlier generic callback gate was replaced with a source-bound permission interface.

Added:
- `lab/sentence_learning/dictalm_source_permission_gate.py`
- `lab/sentence_learning/test_dictalm_source_permission_gate.py`

Updated:
- `dictalm_inprocess_client.py` now binds a client instance to one exact `source_id`, exact `source_text`, and a SHA-256 recomputed from UTF-8 source bytes. A caller-supplied SHA must match the recomputed value.
- The exact bound source text must appear in every user prompt. The canonical request envelope records source ID, source SHA-256, and the inference scope.
- Every request calls `permission_gate.authorize(source_id, source_text_sha256)` before tokenization or model generation. A missing gate, a denied result, or a registry/provider exception blocks the call.
- The new gate requires the exact source permission row, a globally active permission document with a consistent active-row count, active per-source inference authorization, pinned model/revision, no blocking reasons, and explicit false values for all training/LoRA/weight-update fields.
- A separate gate-state provider must attest, for the same source ID and text hash: source authority approval, private-Blind scope active, final split locked, runtime preflight passed, and sampling policy pinned. Missing or mismatched attestations deny inference.

**Current project registry check:** the 13 Rambam inference requests remain user-approved but activation-blocked. The registry still has `status=user_approved_activation_blocked`, `execution_allowed_count=0`, and each source row has `inference_execution_allowed=false`. Thus, all 13 requests are denied. The new gate is not yet wired to the canonical source-authority, private-Blind, split and runtime registries; this is a tested interface, not an active permission service.

### CI result and correction record

The new mock-only GitHub Actions job ran as workflow run `53128624352` on commit `7eb35f459c1b59dd234f7ec94861f3e4d1a46f53`.
- Python compilation passed.
- The permission-gate module tests passed, including the negative case representing the current blocked project status.
- The client suite failed because the adapter constructor did not retain `source_text` on the instance; two model-attestation tests also lacked the newly required source identity arguments.
- The two issues were corrected in commits `1d06d952db1bc09c6368b171092ce381758ce37d` and `ba4c36baca8db36fe230d33001ad46bf4121a798`.
- No workflow run for those fix commits has been observed yet. Therefore the 25 current tests are **defined but not yet verified as passing**. Do not infer a PASS from the earlier 8-test run, which predates the source-binding changes.

The workflow definition is `.github/workflows/dictalm-source-permission-tests.yml` and runs only Python compilation plus mock tests. It does not load the model, access a GPU, call an endpoint, inspect the Blind key, or train weights.

**Disposition remains BLOCKED / prepared_not_activated.** No real inference, retry, blind packet, SFT, LoRA, Trainer/optimizer, GPU smoke, or model-weight update was performed. No production/main branch was changed.


### CI count clarification and rerun status

The failed workflow run executed **25 tests**: 13 source-permission gate tests passed; in the client suite, 2 tests passed and 10 errored. Python compilation passed. All 10 errors were addressed in the two fix commits listed above:
- the adapter now stores the exact source text as `self.source_text`;
- both constructor calls in the model/revision/template mismatch test now provide the required source ID, exact text, matching SHA-256, and mock permission gate.

The workflow file was touched again at commit `62130b3d376861e912a5bf8c31cec02449ba6798` to request another push-triggered run. No workflow run was returned for that commit or the fix commits at the time of this report. **The corrected 25-test suite remains unverified.** Do not infer that the fixes pass merely because the edits are committed.


## Read-only canonical gate provider and verified test suite — 1 January 2027

A read-only provider was added at `lab/sentence_learning/dictalm_registry_gate_state.py`, with tests in `lab/sentence_learning/test_dictalm_registry_gate_state.py`. It aggregates five independent states for a single source ID + exact text SHA-256:
1. Source authority / transcription approval.
2. Active private-Blind permission for the same source and hash.
3. A locked, immutable final split manifest containing that exact source in the Blind partition, with the Blind key still unopened.
4. A successful, inference-free runtime preflight tied to the pinned model revision and runtime.
5. Verified, effective sampling values matching the pinned contract.

The existing `DictaLMSourcePermissionGate` consumes that provider through its fail-closed interface. Missing records, duplicate source rows, hash mismatches, inactive scopes, count mismatches, or provider errors return denial. The provider is **not yet wired into `sentence_lab.py` or an application loader**; it is a tested read-only interface only.

### Mock-test and CI verification

The corrected, expanded suite now contains **37 tests** across:
- In-process DictaLM adapter and exact source binding (12).
- Source-specific inference permission gate (13).
- Canonical registry-state provider (12).

GitHub Actions workflow run `53130197917`, triggered from commit `8929fe50fe8bbab9c7070192fdd7de366bb9f949`, completed successfully:
- Python compilation: PASS.
- Mock-only unit tests: **37 passed, 0 failures, 0 errors**.
- Log footer: `Ran 37 tests in 0.004s`, `OK`.
- Workflow URL: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53130197917

The same six Python files were fetched from the research branch and mirrored locally; their Git blob IDs were verified to match the branch. Local Python 3.13.5 verification also passed: 37 tests, zero failures/errors, `py_compile` passed, and neither `torch` nor `transformers` was imported.

Evidence JSON: `lab/sentence_learning/dictalm_mock_test_evidence_2027-01-01.json`.

### Current disposition — unchanged

This PASS covers only Python configuration, permissions logic and mock test behavior. It is **not** a model-load, model-inference, FP16-on-T4, endpoint, source-authority, or final-split PASS.

The canonical project state is still:
- Inference permission document: `user_approved_activation_blocked`, 13 user-approved source rows, `execution_allowed_count=0`, 0 active inference rows.
- Active new private-Blind scopes: 0/13.
- Rambam source authority/transcription review remains pending; Volume I still lacks adequate source-image proof and Volume IV has unresolved transcription/edition approval.
- New 60-source study: 0/60 fully approved; no final immutable split manifest.
- Runtime contract: `prepared_not_activated`; effective sampling values are not verified; T4 FP16 has not been empirically validated.
- The read-only provider is not yet wired into the application/runtime loader.

No model checkpoint was loaded; no inference, forward pass, endpoint call, retry, Blind-key inspection, Blind packet, SFT, LoRA, Trainer/optimizer creation, GPU smoke repetition, or weight update occurred. Production/`main` was not changed.


## Read-only canonical registry loader — 1 January 2027

Added:
- `lab/sentence_learning/dictalm_research_gate_loader.py`
- `lab/sentence_learning/test_dictalm_research_gate_loader.py`

The loader assembles the existing source-bound permission gate from the current research-branch JSON records. It reads, but never edits, these required inputs:
1. `rambam_13_inference_permissions.json`
2. `rambam_13_source_permission_request_matrix_2026-12-31.json`
3. `dictalm_inprocess_runtime_contract_2027-01-01.json`

It verifies that the permission and source matrices contain the same unique source IDs and exact SHA-256 values, that the declared source counts match, and that permission/runtime `study_id` values agree. It rejects missing or malformed records, duplicate IDs, hash mismatches, and symlink paths escaping the supplied repository root.

The optional final split input is specifically `blind_evaluation_final_split_manifest.json`. It is currently absent. The loader deliberately does **not** substitute `blind_evaluation_split_clean_candidates.json`, which is only a previous candidate snapshot and is not a final locked split. Its absence leaves `final_split_locked=false`.

The loader is a **read-only, CI-tested integration module**, not yet wired to `sentence_lab.py`, a model loader, or any inference runner.

### 44-test CI result

The workflow was expanded to compile and test the loader together with the adapter, per-source permission gate and five-gate provider.

GitHub Actions run `53131091563`, triggered by commit `52b8eb6f97e27253dc6fdaf168dda1ea617fbd13`, completed successfully:
- Python compilation: PASS.
- **44 tests passed, 0 failures, 0 errors**.
- Log footer: `Ran 44 tests in 0.042s`, `OK`.
- Workflow URL: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53131091563

The new loader tests read the actual source/permission/runtime JSON files from the branch and verify:
- all 13 user-approved but blocked Rambam inference requests remain denied;
- all five gate states are false for the current project;
- missing final split manifest is not replaced by an old candidate snapshot;
- cross-record SHA-256 and study identity mismatches are rejected;
- missing required files fail closed;
- symlink escape from the supplied research root is rejected.

**The Python test pass is not a source-authority or runtime PASS.** Current registry counts remain `execution_allowed_count=0`, active inference 0/13, active private-Blind 0/13; new source set 0/60 approved. No final split manifest, true runtime preflight, or empirically validated T4 FP16 path exists.

No checkpoint/model inference, forward pass, endpoint request, Blind-key access, retry, Blind packet, training, GPU use, or weight update occurred. Production/`main` was not changed.


## One-command read-only gate preflight — 1 January 2027

Added:
- `lab/sentence_learning/dictalm_research_gate_preflight.py`
- `lab/sentence_learning/test_dictalm_research_gate_preflight.py`

Run from the repository root:
```bash
python lab/sentence_learning/dictalm_research_gate_preflight.py
```

The command loads the allowlisted research JSON registries, evaluates the five per-source gate states and authorization decision for each of the 13 Rambam candidates, and emits a JSON report. It includes only each source ID and a 12-character SHA-256 prefix; it does not print source text or full source hashes. The CLI has no model-loading, inference, GPU, endpoint, Blind-key, or write operation.

Current output was verified in GitHub Actions:
- Status: `BLOCKED`
- Sources: 13
- Authorized: 0
- Denied: 13
- Final split manifest loaded: false
- Model loaded: false
- Inference invoked: false

### Final CI verification for the CLI and cleaned workflow

The workflow file was cleaned so the compile, unittest and preflight steps are explicit and contain no duplicate test entries or extra arguments. GitHub Actions run `53131363148` (run number 18), triggered by commit `2c9f9c2b7ce8ec26351d4e9ef9f09cf1c50a13e3`, completed successfully:
- Python compilation: PASS.
- **47 unit tests passed, 0 failures, 0 errors**.
- Live-registry preflight command: PASS; it verified 13 blocked, 0 authorized, no model loaded.
- Log footer: `Ran 47 tests in 0.020s`, `OK`.
- Workflow URL: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53131363148

This confirms the source-bound adapter, permission gate, canonical gate-state provider, file loader and read-only CLI behavior. It does not approve any source or activate any permission. The runtime contract remains `prepared_not_activated`; inference 0/13, private Blind 0/13, and the new source study 0/60 remain unchanged. The final split manifest is still absent.

No checkpoint load, real inference, forward pass, endpoint request, Blind-key access, retry, Blind packet, SFT/LoRA, Trainer/optimizer, GPU use, or weight update occurred. Production/`main` was not changed.
