import csv, json, tempfile, unittest
from pathlib import Path
from argparse import Namespace
from stage_c import SYSTEMS, edit_ops, normalize, prepare, score
from import_hf_audio import parse_timestamp_intervals, group_timestamp_intervals
from eval_gimmel_postprocess import levenshtein, build_lexicon_index, candidate_words, words_from_text, score_decisions
from eval_gigaam_baseline import read_test_manifest
from infer_gigaam_pair import resolve_audio_paths
from relocate_stage_c_tsv import relocate_manifest
from select_gimmel_margin import select_margin

class Tests(unittest.TestCase):
    def test_hebrew_normalization_preserves_letters(self):
        self.assertEqual(normalize("בְּרֵאשִׁית, הַבְּרָאָה!"), "בראשית הבראה")

    def test_edit_counts(self):
        c = edit_ops(["שלום","עולם"], ["שלום","ארץ"])
        self.assertEqual((c["S"], c["D"], c["I"]), (1,0,0))

    def test_prepare_splits_and_rejects_without_rights(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); rows=[]
            for i in range(12):
                wav=root/f"{i}.wav"; wav.write_bytes(b"RIFF")
                rows.append({"audio_path":str(wav),"transcript":"אמר רב פלוני","duration_seconds":2,
                    "domain":"gemara_shiur","dataset":"licensed-fixture","license":"CC-BY-4.0",
                    "rights_confirmed":True,"labels_verified":True,"speaker_id":f"s{i}","recording_id":f"r{i}"})
                if i < 3:
                    second=root/f"{i}-second.wav"; second.write_bytes(b"RIFF")
                    duplicate=dict(rows[-1]); duplicate["audio_path"]=str(second); rows.append(duplicate)
            bad=dict(rows[0]); bad["rights_confirmed"]=False; rows.append(bad)
            inp=root/"in.jsonl"; inp.write_text("\n".join(json.dumps(x,ensure_ascii=False) for x in rows),encoding="utf-8")
            out=root/"out"
            prepare(Namespace(input=inp,audio_root=None,output=out,max_duration=20,min_quality=0,seed=42,split_mode="speaker_recording"))
            summary=json.loads((out/"summary.json").read_text())
            self.assertEqual(summary["accepted"],15); self.assertEqual(summary["rejected"],1)
            self.assertTrue(summary["speaker_disjoint"]); self.assertTrue(summary["recording_disjoint"])
            def read_recordings(path):
                with path.open(encoding="utf-8", newline="") as handle:
                    return {row["recording_hash"] for row in csv.DictReader(handle, delimiter="\t")}
            train_ids=read_recordings(out/"train.tsv"); val_ids=read_recordings(out/"val.tsv")
            test_ids={json.loads(line)["recording_hash"] for line in (out/"test.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()}
            self.assertFalse(train_ids & val_ids); self.assertFalse(train_ids & test_ids); self.assertFalse(val_ids & test_ids)
            self.assertTrue((out/"train.tsv").exists() and (out/"val.tsv").exists() and (out/"test.jsonl").exists())

    def test_score_eight_paired_systems(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); test=root/"test.jsonl"; pred=root/"pred.jsonl"; report=root/"report.json"
            test.write_text(json.dumps({"id":"x","transcript":"שלום עולם","domain":"gemara_shiur"}),encoding="utf-8")
            pm={s:("שלום עולם" if s=="base_raw" else "שלום ארץ") for s in SYSTEMS}
            pred.write_text(json.dumps({"id":"x","reference":"שלום עולם","predictions":pm}),encoding="utf-8")
            score(Namespace(test=test,predictions=pred,output=report))
            data=json.loads(report.read_text())
            self.assertEqual(data["systems"]["base_raw"]["wer"],0)
            self.assertEqual(data["systems"]["base_lexicon"]["wer"],0.5)

    def test_missing_original_recording_id_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); wav=root/"x.wav"; wav.write_bytes(b"RIFF")
            rows=[]
            for i in range(3):
                rows.append({"audio_path":str(wav),"transcript":"שלום עולם","duration_seconds":2,
                    "domain":"gemara_shiur","dataset":"local","license":"CC-BY-4.0",
                    "rights_confirmed":True,"labels_verified":True,"speaker_id":f"s{i}","source":"ordinary shiur"})
            inp=root/"in.jsonl"; inp.write_text("\n".join(json.dumps(x) for x in rows))
            with self.assertRaises(SystemExit):
                prepare(Namespace(input=inp,audio_root=None,output=root/"out",max_duration=20,
                                  min_quality=0,seed=42,split_mode="recording"))

    def test_unverified_transcript_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); wav=root/"x.wav"; wav.write_bytes(b"RIFF")
            rows=[]
            for i in range(3):
                rows.append({"audio_path":str(wav),"transcript":"שלום עולם","duration_seconds":2,
                    "domain":"gemara_shiur","dataset":"portal-fixture","license":"CC-BY-4.0",
                    "rights_confirmed":True,"golden_segment":False,"recording_id":f"r{i}"})
            inp=root/"in.jsonl"; inp.write_text("\n".join(json.dumps(x) for x in rows))
            with self.assertRaises(SystemExit):
                prepare(Namespace(input=inp,audio_root=None,output=root/"out",max_duration=20,
                                  min_quality=0,seed=42,split_mode="recording"))

    def test_dataset_golden_segment_is_eligible_without_operator_relabel(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); wav=root/"x.wav"; wav.write_bytes(b"RIFF")
            rows=[]
            for i in range(3):
                rows.append({"audio_path":str(wav),"transcript":"אמר רב פלוני","duration_seconds":2,
                    "domain":"gemara_reading","dataset":"portal-fixture","license":"CC-BY-4.0",
                    "rights_confirmed":True,"golden_segment":True,"quality_score":0.8,
                    "bad_segments":0,"recording_id":f"r{i}"})
            inp=root/"in.jsonl"; inp.write_text("\n".join(json.dumps(x,ensure_ascii=False) for x in rows),encoding="utf-8")
            out=root/"out"
            prepare(Namespace(input=inp,audio_root=None,output=out,max_duration=20,min_quality=0.4,seed=42,split_mode="recording"))
            summary=json.loads((out/"summary.json").read_text())
            self.assertEqual(summary["accepted"],3)
            self.assertEqual(summary["rejected"],0)

    def test_pretraining_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); wav=root/"x.wav"; wav.write_bytes(b"RIFF")
            row={"audio_path":str(wav),"transcript":"שלום עולם","duration_seconds":2,
                 "domain":"gemara_shiur","dataset":"SLPRL-HUJI/HebDB","license":"CC-BY-4.0",
                 "rights_confirmed":True,"labels_verified":True,"recording_id":"r1","source":"HebDB"}
            inp=root/"in.jsonl"; inp.write_text(json.dumps(row),encoding="utf-8")
            with self.assertRaises(SystemExit):
                prepare(Namespace(input=inp,audio_root=None,output=root/"out",max_duration=20,
                                  min_quality=0,seed=42,split_mode="recording"))


    def test_portal_timestamp_intervals_preserve_text_and_support_trailing_end_marker(self):
        transcript = "<|0.32|>שלום, <|4.22|><|4.72|>עולם<|7.28|>"
        intervals = parse_timestamp_intervals(transcript, 30.0, expected_segments=2)
        self.assertEqual(len(intervals), 2)
        self.assertEqual(intervals[0]["text"], "שלום,")
        self.assertEqual(intervals[1]["text"], "עולם")
        self.assertEqual((intervals[0]["start"], intervals[0]["end"]), (0.32, 4.22))
        self.assertEqual((intervals[1]["start"], intervals[1]["end"]), (4.72, 7.28))

    def test_portal_timestamp_groups_never_exceed_gigaam_twenty_seconds(self):
        transcript = (
            "<|0.32|>אחד <|4.22|><|4.72|>שתיים <|7.28|>"
            "<|7.80|>שלוש <|11.80|><|12.18|>ארבע <|14.32|>"
            "<|15.00|>חמש <|19.26|><|19.80|>שש <|25.42|>"
            "<|26.06|>שבע <|27.76|><|28.28|>שמונה <|29.46|>"
        )
        intervals = parse_timestamp_intervals(transcript, 30.0, expected_segments=8)
        chunks = group_timestamp_intervals(intervals, max_duration=20.0, max_gap=1.25)
        self.assertEqual(len(chunks), 2)
        self.assertTrue(all(chunk["duration"] <= 20.0 for chunk in chunks))
        self.assertEqual(sum(chunk["interval_count"] for chunk in chunks), 8)
        self.assertEqual(" ".join(chunk["text"] for chunk in chunks),
                         "אחד שתיים שלוש ארבע חמש שש שבע שמונה")

    def test_portal_timestamp_metadata_count_mismatch_is_rejected(self):
        transcript = "<|0.00|>שלום <|2.00|><|2.20|>עולם <|4.00|>"
        with self.assertRaises(ValueError):
            parse_timestamp_intervals(transcript, 5.0, expected_segments=3)

    def test_portal_timestamp_out_of_order_is_rejected(self):
        transcript = "<|2.00|>שלום <|1.00|>"
        with self.assertRaises(ValueError):
            parse_timestamp_intervals(transcript, 5.0)


    def test_gimmel_candidate_generation_uses_train_lexicon_only_and_is_bounded(self):
        from collections import Counter
        counts = Counter({"רבי": 20, "רבה": 8, "רבן": 4, "אמר": 30, "אומר": 12})
        vocab, by_length, by_first, by_bigram = build_lexicon_index(counts)
        found = candidate_words("רבי", vocab, by_length, by_first, by_bigram, max_candidates=4)
        self.assertEqual(found[0], "רבי")
        self.assertIn("רבה", found)
        self.assertLessEqual(len(found), 5)
        self.assertNotIn("רבי", found[1:])

    def test_gimmel_edit_distance_and_hebrew_tokenization(self):
        self.assertEqual(levenshtein("רבי", "רבה"), 1)
        self.assertEqual(levenshtein("שלום", "שלם"), 1)
        self.assertEqual(words_from_text("בְּרֵאשִׁית, אמר־רב!"), ["בראשית", "אמר", "רב"])


    def test_gimmel_decision_matches_editor_sum_not_mean(self):
        record = {
            "row_index": 0,
            "word_index": 0,
            "original": "רבי",
            "candidates": ["רבי", "רבה"],
            "piece_counts": [1, 3],
            "score_sums": [-10.0, -15.0],
        }
        result = score_decisions([record])[0]
        # The mean would favour -5.0 over -10.0, but editor-compatible
        # sum scoring must retain the candidate with the higher total (-10).
        self.assertEqual(result["best_candidate"], "רבי")
        self.assertEqual(result["delta_sum_score"], 0.0)
        self.assertEqual(result["sum_scores"], [-10.0, -15.0])


    def test_gigaam_baseline_reads_stage_c_validation_tsv(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "val.tsv"
            path.write_text(
                "path\tduration\ttranscription_raw\trecording_hash\tspeaker_hash\tdataset\tsource\tlicense\tdomain\n"
                "/tmp/audio-a.wav\t8.5\tאמר רב יהודה\trec-a\t\tportal\t\tCC-BY-4.0\tgemara_reading\n"
                "/tmp/audio-b.wav\t9.0\tרבי מאיר אומר\trec-b\t\tportal\t\tCC-BY-4.0\tgemara_reading\n",
                encoding="utf-8",
            )
            rows = read_test_manifest(path)
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["transcript"], "אמר רב יהודה")
            self.assertEqual(rows[0]["duration"], 8.5)
            self.assertEqual(rows[0]["recording_hash"], "rec-a")
            self.assertEqual(rows[0]["domain"], "gemara_reading")
            self.assertNotEqual(rows[0]["id"], rows[1]["id"])


    def test_stage_c_path_relocation_maps_old_runner_paths_by_hashed_filename(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            audio = root / "audio"
            audio.mkdir()
            (audio / "abc.wav").write_bytes(b"RIFFdata")
            src = root / "val.tsv"
            dst = root / "local" / "val.tsv"
            src.write_text(
                "path\tduration\ttranscription_raw\trecording_hash\tspeaker_hash\tdataset\tsource\tlicense\tdomain\n"
                "/old/runner/audio/abc.wav\t8.2\tאמר רב\trec1\t\tportal\t\tCC-BY-4.0\tgemara_reading\n",
                encoding="utf-8",
            )
            self.assertEqual(relocate_manifest(src, audio, dst), 1)
            with dst.open(encoding="utf-8", newline="") as handle:
                row = next(csv.DictReader(handle, delimiter="\t"))
            self.assertEqual(Path(row["path"]), (audio / "abc.wav").resolve())
            self.assertEqual(row["transcription"], "אמר רב")

    def test_paired_inference_resolves_artifact_audio_paths(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            audio = root / "audio"
            audio.mkdir()
            local = audio / "abc.wav"
            local.write_bytes(b"RIFFdata")
            rows = [{"id": "x", "path": "/old/runner/audio/abc.wav", "transcript": "שלום"}]
            resolved = resolve_audio_paths(rows, audio)
            self.assertEqual(Path(resolved[0]["_local_audio_path"]), local.resolve())


    def test_gimmel_margin_selection_uses_validation_wer_and_prefers_higher_margin_on_tie(self):
        report = {
            "status": "gimmel_postprocessing_evaluation_complete",
            "base_raw": {"wer": 0.80, "cer_no_spaces": 0.32},
            "test_samples": 72,
            "test_recording_groups": 43,
            "gimmel_sum_by_score_margin": {
                "0.0": {"wer": 0.84, "cer_no_spaces": 0.36, "changed_word_occurrences": 750},
                "2.0": {"wer": 0.80, "cer_no_spaces": 0.34, "changed_word_occurrences": 500},
                "4.0": {"wer": 0.77, "cer_no_spaces": 0.31, "changed_word_occurrences": 290}
            }
        }
        selected = select_margin(report)
        self.assertEqual(selected["selected_margin"], 4.0)
        self.assertAlmostEqual(selected["validation_delta_wer"], -0.03, places=6)
        self.assertAlmostEqual(selected["validation_delta_cer"], -0.01, places=6)
        self.assertTrue(selected["gimmel_enabled"])
        self.assertFalse(selected["deployment_approved"])

    def test_gimmel_margin_selection_never_reads_test_metrics(self):
        report = {
            "status": "gimmel_postprocessing_evaluation_complete",
            "base_raw": {"wer": 0.80, "cer_no_spaces": 0.32},
            "test_samples": 72,
            "test_recording_groups": 43,
            "gimmel_sum_by_score_margin": {
                "1.0": {"wer": 0.78, "cer_no_spaces": 0.31, "changed_word_occurrences": 500},
                "4.0": {"wer": 0.79, "cer_no_spaces": 0.32, "changed_word_occurrences": 200}
            },
            "test_wer": 0.01
        }
        self.assertEqual(select_margin(report)["selected_margin"], 1.0)

    def test_tosafot_and_tanakh_lanes_are_accepted_and_preserved(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            rows = []
            for domain in ("tosafot_reading", "tanakh_reading"):
                for i in range(12):
                    wav = root / f"{domain}-{i}.wav"
                    wav.write_bytes(b"RIFF" + bytes([i]))
                    rows.append({
                        "audio_path": str(wav), "transcript": "אמר רב פלוני",
                        "duration_seconds": 2, "domain": domain,
                        "dataset": "licensed-fixture", "license": "CC-BY-4.0",
                        "rights_confirmed": True, "labels_verified": True,
                        "recording_id": f"{domain}-recording-{i}",
                    })
            inp = root / "in.jsonl"
            inp.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in rows), encoding="utf-8")
            out = root / "out"
            prepare(Namespace(input=inp, audio_root=None, output=out, max_duration=20,
                              min_quality=0, seed=42, split_mode="recording"))
            summary = json.loads((out / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["accepted"], 24)
            domains = set()
            for name in ("train.tsv", "val.tsv"):
                with (out / name).open(encoding="utf-8", newline="") as handle:
                    domains.update(row["domain"] for row in csv.DictReader(handle, delimiter="\t"))
            for line in (out / "test.jsonl").read_text(encoding="utf-8").splitlines():
                if line.strip():
                    domains.add(json.loads(line)["domain"])
            self.assertEqual(domains, {"tosafot_reading", "tanakh_reading"})

if __name__ == "__main__":
    unittest.main(verbosity=2)
