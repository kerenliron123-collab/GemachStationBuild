# Audio-source alternatives — 30 December 2026

This inventory records source discovery only. No candidate audio or transcripts were imported, no labels were approved, and no model weights were changed.

## Primary domain-matched source: Portal Daf Yomi

| Source | Status | Finding |
|---|---|---|
| `portal-daf-yomi/portal-daf-yomi-parakeet-talmud-dataset` | **Blocked: gated** | Best matching fresh Talmud audio candidate. The authenticated account `keren123mor` still cannot read rows; don't import or bypass the gate. |
| `portal-daf-yomi/portal-daf-yomi-evaluation` and `portal-daf-yomi/portal-daf-yomi-evaluation-il` | **Blocked: gated** | Complete Gemara lesson audio and transcript sources; row-level access denied for the working account. |
| `portal-daf-yomi/daf-yomi-whisper-talmud-reading-1` | **Existing source, not fresh** | The recovered Stage-C corpus was created from this source: 694 segments / 434 recordings. It must not be treated as a new independent test. |

## Best open fallback: Google FLEURS, Hebrew

- Dataset: https://huggingface.co/datasets/google/fleurs
- Pinned repository revision: `70bb2e84b976b7e960aa89f1c648e09c59f894dd`.
- Declared license: CC-BY-4.0.
- Hebrew config `he_il`: Train 3,242; Validation 328; Test 792 (4,362 total).
- Audio feature: 16 kHz; columns include `audio`, `transcription`, `raw_transcription`, `gender`, language and numeric ID.
- Official dataset card and paper state that speakers are disjoint across train/dev/test; the paper describes a crowd-checked read-speech collection. This is a published dataset property, not a speaker-ID audit performed by this project.
- Pinned Parquet files:
  - Test: 470,284,545 bytes; Xet OID `08688afdccddcbc35887dabdd083b536a86d7519`.
  - Train: 2,180,995,846 bytes; Xet OID `8ad5c5b13c4e765416501608c36d273514c0d328`.
  - Validation: 187,601,944 bytes; Xet OID `9381fab6a140bff2f310ef514ee681c627eb2747`.
- The Dataset Viewer row request was rejected during this discovery pass. Repository metadata and the three pinned Parquet file listings were available; the Parquet data has not yet been downloaded or parsed.
- Domain limit: this is prompted, read Hebrew—not spontaneous shiur or Gemara reading. Use it only as an external general-Hebrew read-speech diagnostic or a separately reported benchmark. It does not replace a Torah-domain blind test.
- The current GigaAM-He model card discloses HebDB and ivrit.ai/crowd-transcribe-v5 as Hebrew adaptation sources; FLEURS is not listed there. This is not proof of zero source/audio overlap. Before treating FLEURS as a confirmatory benchmark, compare available IDs/audio fingerprints and check duplicate prompt text, then apply the project's human-review gate. Do not tune model or decoder settings on the held-out test split.
- Recommendation: keep the FLEURS test split untouched as an external diagnostic candidate; do not train on it or claim a confirmatory result yet.

References:
- FLEURS dataset card: https://huggingface.co/datasets/google/fleurs
- FLEURS paper: https://arxiv.org/abs/2205.12446

## Other discovered candidates — not approved for use

| Dataset | Published size / metadata | Reason not to import yet |
|---|---|---|
| `imvladikon/hebrew_speech_campus` | 75,924 train rows; card reports 152 hours, 16 kHz WAV; subtitles aligned to Campus IL video lectures | The card says data were scraped from Campus IL; no explicit dataset license found. Rights/provenance unresolved. |
| `imvladikon/hebrew_speech_kan` | 8,000 train + 2,000 validation; card reports 6.92h + 1.73h | Card says scraped from YouTube; licensing section is unfilled. Rights unresolved. |
| `imvladikon/hebrew_speech_coursera` | HF Viewer shows 15,956 train + 5,076 validation in this pass; card reports 28.88h + 7.23h | Provenance/licensing sections are template placeholders. Do not use without clearance. |
| `Thomcles/YodaLingua-Hebrew` | Card reports 45,877 pairs, 120.3 hours, 2,226 speakers, CC-BY-4.0 | Manual-gated; account `keren123mor` currently lacks access. General Hebrew speech, not Torah-specific. Could be reviewed as auxiliary data after access and source-overlap checks. |
| `verbit/hebrew_medical_audio` | Hebrew audio/text; CC-BY-NC-4.0 | Non-commercial license and off-domain content. Not a candidate for this product's training. |
| `SpeechDataAI/hebrew-conversational-speech` | Card is a service offer, not a published corpus | No existing downloadable dataset; commercial recording service only. |
| `VoxForge Hebrew` | Approximately 32 minutes / 307 utterances; GPL-3.0 listing | Too small and not Torah-specific; licensing implications need separate review. |
| `fixie-ai/common_voice_17_0` | Multilingual Common Voice mirror inspected | Its repository directory list has no Hebrew locale; not a Hebrew candidate in this mirror. |

## Training-source exclusion notes

- `SLPRL-HUJI/HebDB` is already a disclosed GigaAM-He adaptation source; do not use it as a supposedly independent test.
- `ivrit-ai/crowd-transcribe-v5` is also a disclosed adaptation source, under the ivrit.ai license; do not use it as a supposedly independent test.
- The old Portal Whisper corpus is already represented in the recovered Stage-C artifact and is not fresh.
- Public visibility or a metadata-only license tag is not sufficient evidence of permission. Unclear or missing license stays `pending`.

## Decision

1. Keep Portal Parakeet as the preferred Torah-domain candidate, pending actual row-level access for `keren123mor`.
2. Preserve FLEURS he_il as a separately labeled general-Hebrew diagnostic candidate, subject to acquisition, overlap review and human review.
3. Do not import Campus IL, KAN, Coursera or other unclear-license corpora.
4. No new audio, labels or weights have been touched in this research pass.


## FLEURS layered-license review and latest access check — 30 December 2026

A further rights check refined the FLEURS recommendation:

- The Google FLEURS card declares CC-BY-4.0 for the FLEURS dataset and the FLEURS paper states that recordings were collected as read speech from native speakers, with additional-worker quality checks.
- The same card states that FLEURS is built on FLoRes dev/devtest sentences. The FLoRes-101 dataset card and upstream FacebookResearch FLORES repository identify the source sentence corpus as CC-BY-SA-4.0.
- Therefore do **not** record a single undifferentiated `CC-BY-4.0` license for the audio+reference pair. Track at least two rights layers: (1) FLEURS recording/audio under its declared CC-BY-4.0 terms; (2) underlying FLoRes-derived reference text with a CC-BY-SA-4.0 source-license warning pending exact legal interpretation for this derived release.
- No FLEURS audio or transcript was downloaded. Until the layered-license question and intended product use are reviewed, the complete audio/reference pair remains `pending_rights_review`; it is not eligible for training or benchmark publication. No FLEURS importer should set `rights_confirmed=true` automatically.
- The FLEURS test partition is still only a general-Hebrew read-speech diagnostic candidate. The paper says the splits have disjoint speakers and that each recording was checked by additional workers, but this project has not independently audited the actual audio/labels or checked overlap with GigaAM-He's HebDB / ivrit.ai adaptation sources.

Latest Portal access retry:
- Hugging Face identity remains `keren123mor`; the connected OAuth credential reports `read-mcp` and `read-repos` scopes.
- Direct one-row reads of Parakeet, Evaluation and Evaluation-IL were retried sequentially and each still returned a gated/not-granted result. `rows_read=0`.
- Do not retry repeatedly without a permission change. The next meaningful check is after the dataset owner confirms that the grant is active for `keren123mor` or after a new credential with legitimate granted access is connected. Never ask for or log the token value.

