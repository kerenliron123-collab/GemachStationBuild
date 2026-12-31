# Meirushuli — Pesachim 49a:5 single-file rights and technical QA

Date: 31 December 2026  
Research branch: `torah-ws4-asr-editor-quality-20261230`  
Status: `rights_layers_screened_and_file_integrity_verified_full_listen_pending`

## Exact candidate

- Commons file: [תוס פסחים 3 מט א ושורפו לפני הבירה.ogg](https://commons.wikimedia.org/wiki/File:%D7%AA%D7%95%D7%A1_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_3_%D7%9E%D7%98_%D7%90_%D7%95%D7%A9%D7%95%D7%A8%D7%A4%D7%95_%D7%9C%D7%A4%D7%A0%D7%99_%D7%94%D7%91%D7%99%D7%A8%D7%94.ogg)
- The individual Commons file page identifies the source as `Own work`, author `מאירושולי`, and license CC0 1.0. It reports 1 minute 51 seconds and 830,468 bytes.
- Commons SHA-1: `4946fb458b52ca7f3bc011f5fb11ff20fa54e1bc` — exact match after download.
- Local SHA-256: `167b51dc52ef1a4bf2262591d288bed528d1d8d370ec2350f086ca243336157b`.

## Reference text

The Sefaria versions endpoint for `Tosafot on Pesachim` returns:
- Hebrew version: **Vilna Edition**
- Version source: NLI catalogue item `NNL_ALEPH001300957`
- License: **Public Domain**
- Version status: locked

A segment API probe across the listed Tosafot-on-Pesachim 49a segment numbers found the candidate incipit `ושורפו לפני הבירה` in the exact canonical segment **Tosafot on Pesachim 49a:5**. The dot and colon URL notations both return the same canonical ref and the same Hebrew-payload SHA-256 `798946f1c5050c9d39e6679a30604bd2395bb0ef4690fd38f2f949aa59461fe6`. Both responses state `heVersionTitle=Vilna Edition`, `heVersionSource=https://www.nli.org.il/he/books/NNL_ALEPH001300957` and `heLicense=Public Domain`.

- Canonical reference: [Tosafot on Pesachim 49a:5](https://www.sefaria.org/Tosafot_on_Pesachim.49a.5?lang=he&with=About)
- Version metadata endpoint: [Sefaria versions API](https://www.sefaria.org/api/texts/versions/Tosafot_on_Pesachim)
- NLI catalogue source: https://www.nli.org.il/he/books/NNL_ALEPH001300957

The linked Wikisource page `משתמש:מאירושולי/ביאור:הל"מ פסחים מט א` has a matching `תמלול` locator for the audio file, on page ID 1751718 revision 3045209 (2026-08-09T15:33:29Z). That page's own text layer carries CC BY-SA 4.0, so it is retained **as a locator only**; it is not the selected reference text. The selected reference is the Sefaria Vilna Edition marked Public Domain.

## Download and technical validation

The single-file workflow [run 53029724192](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53029724192) succeeded after the per-file audio and reference-text licenses were checked. It downloaded this one file to an ephemeral Actions workspace, verified the Commons SHA-1 and byte count, computed local SHA-256, and ran ffprobe only.

| Measure | Result |
|---|---|
| Size | 830,468 bytes |
| Commons SHA-1 | verified |
| Local SHA-256 | `167b51dc52ef1a4bf2262591d288bed528d1d8d370ec2350f086ca243336157b` |
| Container | Ogg |
| Codec | Vorbis |
| Sample rate | 48,000 Hz |
| Channels | 2 |
| Duration | 111.12 seconds |

Artifact: [meirushuli-pesachim-49a-5-technical-qa-53029724192, ID 18355897276](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53029724192/artifacts/18355897276), ZIP SHA-256 `13ea7c3e35cb3b415ebe4eb4895974a3e0958520a8f583c30f28ac3dfe6ff167`. It contains the single CC0 audio file and the metadata report, not a training manifest.

## Approval boundary

- Individual audio license evidence: checked (CC0 1.0).
- Selected Hebrew reference version license: checked (Public Domain).
- Exact reference locator: found (Tosafot on Pesachim 49a:5).
- Audio file integrity: verified.
- Full recording listened to: **No**.
- Full spoken text matched to the reference by a human: **No**.
- Local file admitted to Train / Validation / Test: **No**.
- Project training approval: **No**.
- ASR inference, WER/CER, S/D/I or latency run: **No**.
- Model weights changed: **No**.

The audio is one candidate recording in the `tosafot_reading` lane. It is not spontaneous Gemara shiur speech, does not establish speaker diversity, and does not count as an independently approved test recording yet.

## Next action

Complete full human listening and compare the full recording to the pinned Public Domain Vilna text with all model predictions hidden. In parallel, compare the full recording identity to existing split sources. Only after those steps can this candidate be considered for a research split. No blind-test use or training is authorized by this technical QA report.
