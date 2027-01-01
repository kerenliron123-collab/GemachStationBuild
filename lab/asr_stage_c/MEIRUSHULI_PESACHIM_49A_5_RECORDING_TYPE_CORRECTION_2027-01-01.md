# Meirushuli Pesachim 49a:5 — recording type correction

Date: 1 January 2027  
Branch: torah-ws4-asr-editor-quality-20261230  
Candidate: MEIRUSHULI-TOS-PS-49A-5

## Correction

The user clarified that this recording is an **explanation of the daf / Tosafot, not a verbatim reading of the printed Tosafot text**.

The existing pinned reference, Tosafot on Pesachim 49a:5 (Vilna Edition), may identify the subject being discussed. It is **not** a transcript of the spoken explanation and cannot be used as word-for-word ASR ground truth.

## Consequences

- The printed Tosafot text in the local HTML review page is retained as contextual reference only.
- Do not classify this recording as a full, partial or mismatched verbatim reading against the printed text.
- Do not calculate WER/CER, substitutions/deletions/insertions, or ASR accuracy against this printed source.
- For ASR use, first create a human-verified verbatim transcript of the actual explanatory speech, with model predictions hidden during transcript review, and bind the transcript to the exact audio SHA-256.
- The file remains excluded from Train, Validation and Test. Its CC0 audio metadata and the Public Domain status of the printed reference are separate rights layers; neither by itself grants project training approval.
- The 20 other shortlist entries must be individually classified as verbatim reading, commentary, mixed or uncertain. The pilot's format must not be generalized to all 20 without checking.

## Evidence retained

Technical QA remains unchanged: Commons SHA-1 and file size passed, local SHA-256 is 167b51dc52ef1a4bf2262591d288bed528d1d8d370ec2350f086ca243336157b, Ogg/Vorbis, 48 kHz, stereo, 111.12 seconds. The previous technical check is not repeated.

Stage-C CI was already run once on current HEAD 835da94bb9bb4e37758ffe7ad7abb46c4d299726 and passed (run https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53116044572); it is not rerun for this documentation correction.

No audio inference, model training, weight changes, split admission, or production changes were made.

## Human review received — 1 January 2027

A user-provided review row was received at `2027-01-01T11:07:51.567Z`:

| Field | Result |
|---|---|
| Full audio listened | yes |
| Recording type | commentary explanation |
| Printed Tosafot relation | yes — context only |
| Clipping | no |
| ASR ground truth usable | no |
| Split admission | not approved |
| Training approval | not approved |

Decision: the context/topic relation check is complete and records that the explanation concerns the referenced Tosafot passage. This is **not** a verbatim transcript and does not supply ASR ground truth. The candidate remains excluded from all splits and training. Recording-session and speaker independence remain unresolved.

Structured review row: `MEIRUSHULI_PESACHIM_49A_5_HUMAN_REVIEW_2027-01-01.csv`.
