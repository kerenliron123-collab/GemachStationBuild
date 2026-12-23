import csv, json, tempfile, unittest
from pathlib import Path
from argparse import Namespace
from stage_c import SYSTEMS, edit_ops, normalize, prepare, score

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

if __name__ == "__main__":
    unittest.main(verbosity=2)
