# WS4 ASR/editor — status checkpoint
Date: 31 December 2026
Active branch: `torah-ws4-asr-editor-quality-20261230`
Latest verified pre-update commit: `c7856d875270defab975c801b377ab7861e15bc9`

## Overall state

The research branch remains the only active target. The latest verified Stage-C validation on the prior branch head succeeded (run 52851628833). The current source-discovery work remains separate from the Gemara shiur ASR benchmark.

## Confirmed this checkpoint

- Rechecked the 67-file CC BY 2.5 inventory: 67 distinct Commons SHA-1 values, 69 mappings across 13 index pages, and 65/2 uploader distribution (`Nevuchadnezzar` / `Berlowitz`).
- 29 of the 67 metadata records explicitly mark author/source as assumed from copyright claims. No one should treat these as cleared.
- Only seven CC BY 2.5 mappings contain explicit spans. All are on the Bereshit page under one `Nahum` reader label. The page warns about minhag differences; its sixth span overlaps its fifth. Preserve verbatim and reconcile before use.
- Live spot checks: the Nahum file page declares Own work/author Nevuchadnezzar and offers CC BY 2.5 among multiple license choices; the Berlowitz file page names Berlowitz as licensor and also offers CC BY 2.5 among alternatives.
- Dovi Samuel inventory: ten distinct audio assets, Dovi/Own work in metadata, CC BY-SA 4.0; one live file-page spot-check confirmed Dovi, Own work and CC BY-SA 4.0. Keep the series isolated as one speaker/source lane; preserve multiple reference spans and leave chapter-only boundaries unresolved.

Detailed source and rights review: `lab/asr_stage_c/WIKIMEDIA_TORAH_CANTILLATION_LICENSE_AUDIT_2026-12-31.md`.

## Remaining blockers

1. Per-file page review and attribution for all 67 CC BY 2.5 files; resolve the 29 assumed author/source records.
2. Project legal review of model-use/derivative terms; especially CC BY-SA 4.0 for Dovi and CC BY-SA alternatives on some multi-license pages.
3. Audio download and full listen review only after rights clearance; local SHA-256, duration, codec, exact reference reconciliation against a pinned Tanakh edition.
4. Fresh Gemara-domain data: Portal Parakeet/Evaluation still have no verified row-level access for the connected account. The old Stage-C 73-clip test remains non-confirmatory.

## Hard guardrails

- No training or evaluation use of these Tanakh candidate files yet.
- Never mix Tanakh cantillation with spontaneous Gemara shiur ASR.
- Never split variants/series across data partitions without source-identity checks; preserve distinct spans verbatim.
- The blind test remains gated on at least 20 clips and 20 distinct recording hashes, with complete Train/Validation/Test recording separation.
- No weight changes, no production integration, no main update and no merge.

## Next practical action

Continue per-file rights review only for candidate groups with sufficient reference metadata, then move to audio-level verification after rights clear. In parallel, prioritize the original Gemara source-access blocker rather than expanding unrelated general-Hebrew corpora.

## Verified references

- Prior Stage-C CI: [run 52851628833](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52851628833) — success.
- Source audit: [WIKIMEDIA_TORAH_CANTILLATION_LICENSE_AUDIT_2026-12-31.md](WIKIMEDIA_TORAH_CANTILLATION_LICENSE_AUDIT_2026-12-31.md).