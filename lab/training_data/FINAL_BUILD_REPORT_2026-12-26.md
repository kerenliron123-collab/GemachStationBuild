# דוח הרצה סופית — 26 בדצמבר 2026

- GitHub Actions corpus build: [run 51984533564](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51984533564) — success.
- Torah ASR Stage C: [run 51984533567](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51984533567) — success.
- Commit: `b3e3c18d16f16e3cbc9474339bdd407ccab7af87`.
- Unit tests: 12 passed in the corpus workflow.
- Source-reference sample: 8/9 accepted by Sefaria Ref API. The sole non-response was HTTP 500 for `Shulchan Arukh, Even HaEzer, Seder HaGet 1`; recorded as a partial diagnostic, not a rejected reference.
- Build: 126,345 included records; train 101,539; validation 12,480; test 12,326.
- Blind evaluation: 24,652 questions and 24,652 separate answers.
- Leakage: 0 across train/validation/test.
- Cleanup: 323 duplicates removed; 3,692 Lemberg 1898 Choshen Mishpat rows excluded due conflicting rights metadata; 5 locator/text conflicts quarantined; 15,603 Rambam rows left out of this three-domain package only.
- Three alternate Choshen Mishpat passages come from Wikisource CC BY-SA 4.0 pages marked unchecked: 312:14 (oldid 629301), 34:34 (626110), 388:3 (629754).
- Training/fine-tuning not performed; weights unchanged.
