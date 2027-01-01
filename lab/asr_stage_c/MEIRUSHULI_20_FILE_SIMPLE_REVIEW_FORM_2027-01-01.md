# Simple 20-clip human review page

Date: 1 January 2027
Research branch: `torah-ws4-asr-editor-quality-20261230`
Artifact delivered in conversation: `asr-20-simple-review.html`
Artifact SHA-256: `eadda6e72e9ed2042d8355ab9a69b9a895bafed3378c086229b52860e67f6c9a`

## What changed

Created one self-contained HTML review form for all 20 items in `MEIRUSHULI_20_FILE_BLIND_ALIGNMENT_REVIEW_2027-01-01.csv`. It contains 20 cards in the existing randomized R01–R20 order. Each card shows the tractate/reference, a native audio player and a fallback link to the individual Commons file page.

The user now answers only:
- recording type: verbatim reading / explanation / mixed / uncertain;
- relation to the displayed reference: yes / partly / no / uncertain;
- clipping: none / start / end / both / uncertain;
- confirmation that the entire recording was heard;
- optional note.

One button exports all responses as a local CSV. The page has no server submission, no ASR predictions, and does not ask the reviewer to infer rights, source identity, speaker identity or technical metadata.

## Audio delivery

Audio is streamed from Wikimedia Commons using each exact filename's `Special:Redirect/file/` URL; the individual Commons file page is provided as a fallback link. The media bytes are not bundled into the HTML. This avoids re-running the completed technical QA or retaining a second local copy. Playback depends on the browser/network being able to reach Wikimedia Commons; the redirect itself could not be verified by the web preview environment.

## Validation and safety gates

- 20 unique review IDs and 20 source-page links parsed from the existing review CSV.
- 20 Commons redirect URLs generated.
- HTML file created at 20,662 bytes.
- Inline JavaScript passed `node --check`.
- Local CSV export behavior is included in the page.
- No audio technical QA was repeated.
- No ASR inference, training, weight update or split admission occurred.
- The known Pesachim 49a:5 pilot result remains commentary-only and is not counted as an item in this separate 20-clip review.

All 20 candidates remain unapproved for Train / Validation / Test and for training until separate rights, transcript/reference and recording-independence gates pass.
