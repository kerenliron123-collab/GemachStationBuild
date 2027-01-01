# Pesachim pilot — simplified review form

Date: 1 January 2027  
Research branch: torah-ws4-asr-editor-quality-20261230

## User-facing change

Created a standalone, single-file HTML review page with the pilot OGG audio embedded. The user now only needs to:
1. Listen to the recording.
2. Choose whether the explanation discusses the displayed Tosafot passage: yes / partly / no / uncertain.
3. Choose whether the clip sounds cut off: no / beginning / end / both / uncertain.
4. Confirm that the full recording was heard.

An optional note field remains. The printed Tosafot is collapsed by default and available only as contextual aid. The form exports a local CSV; no responses are sent over the network.

## Technical verification

- Embedded audio payload decodes to 830,468 bytes.
- SHA-256 matches the verified pilot: 167b51dc52ef1a4bf2262591d288bed528d1d8d370ec2350f086ca243336157b.
- HTML parses successfully and embedded JavaScript passes `node --check`.
- No previous 20-file technical QA was repeated.

## Limits preserved

The pilot is commentary, not verbatim reading. The printed Tosafot is context only and is not speech ground truth. The simple form does not produce a verbatim transcript, does not measure WER/CER, does not establish original recording-session independence, and does not authorize Train / Validation / Test or training.

User-facing artifact: `pilot-check.html` (provided in the current conversation).
