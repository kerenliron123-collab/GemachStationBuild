import base64, io, json, os, re, sys, time, unicodedata
from pathlib import Path

import av
import numpy as np
import onnxruntime as ort
from datasets import Audio, load_dataset
from tokenizers import Tokenizer

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
root = Path(os.environ["RUNNER_TEMP"])
workspace = Path(os.environ["GITHUB_WORKSPACE"])

def locate(root_dir, filename):
    found = list(root_dir.rglob(filename))
    if not found:
        raise RuntimeError(f"Missing required file: {filename}")
    return found[0]

# ---------- GigaAM: audio -> Hebrew transcript ----------
giga_dir = root / "gigaam"
giga_info_path = locate(giga_dir, "model_info.json")
giga_info = json.loads(giga_info_path.read_text(encoding="utf-8"))
giga_model_path = locate(giga_dir, giga_info["file"])
giga_session = ort.InferenceSession(str(giga_model_path), providers=["CPUExecutionProvider"])
giga_inputs = {x.name: x for x in giga_session.get_inputs()}
if set(giga_inputs) != {"features", "feature_lengths"}:
    raise RuntimeError(f"Unexpected GigaAM inputs: {list(giga_inputs)}")
print("GIGAAM_INPUTS:", [(x.name, x.shape, x.type) for x in giga_session.get_inputs()])
print("GIGAAM_OUTPUTS:", [(x.name, x.shape, x.type) for x in giga_session.get_outputs()])

def decode_audio(raw):
    container = av.open(io.BytesIO(raw))
    stream = next(s for s in container.streams if s.type == "audio")
    resampler = av.AudioResampler(format="flt", layout="mono", rate=16000)
    chunks = []
    for frame in container.decode(audio=stream.index):
        converted = resampler.resample(frame)
        if converted is None:
            continue
        if not isinstance(converted, list):
            converted = [converted]
        for item in converted:
            chunks.append(item.to_ndarray().astype(np.float32, copy=False).reshape(-1))
    tail = resampler.resample(None)
    if tail is not None:
        if not isinstance(tail, list):
            tail = [tail]
        for item in tail:
            chunks.append(item.to_ndarray().astype(np.float32, copy=False).reshape(-1))
    if not chunks:
        raise RuntimeError("Audio decoder produced no samples.")
    return np.concatenate(chunks)

F = giga_info["features"]
nfft, hop = int(F["n_fft"]), int(F["hop_length"])
win = np.frombuffer(base64.b64decode(F["window_b64"]), dtype=np.float32).copy()
fb = np.frombuffer(base64.b64decode(F["mel_fb_b64"]), dtype=np.float32).reshape(
    int(F["n_freqs"]), int(F["n_mels"])
)
vocab, blank = giga_info["vocab"], int(giga_info["blank_id"])

def log_mel(samples):
    if len(samples) < nfft:
        raise RuntimeError("Audio segment shorter than the model FFT window.")
    frames = np.lib.stride_tricks.sliding_window_view(samples, nfft)[::hop]
    spec = np.fft.rfft(frames * win[None, :], n=nfft, axis=1)
    power = spec.real * spec.real + spec.imag * spec.imag
    mel = power @ fb
    mel = np.log(np.clip(mel, float(F["log_clamp_min"]), float(F["log_clamp_max"])))
    return np.ascontiguousarray(mel.T, dtype=np.float32)

def ctc_decode(logits):
    ids = np.argmax(logits, axis=-1)
    out, previous = [], -1
    for token in ids:
        token = int(token)
        if token != previous and token != blank:
            out.append(vocab[token] if 0 <= token < len(vocab) else "")
        previous = token
    return "".join(out)

print("Loading one paired Hebrew audio/transcript clip from FLEURS…", flush=True)
ds = load_dataset("google/fleurs", "he_il", split="test", streaming=True)
ds = ds.cast_column("audio", Audio(decode=False))
chosen = None
for ix, row in enumerate(ds):
    if ix >= 10:
        break
    aud = row.get("audio") or {}
    raw = aud.get("bytes") if isinstance(aud, dict) else None
    if isinstance(raw, str):
        raw = raw.encode("latin1")
    if raw is None and isinstance(aud, dict) and aud.get("path") and Path(aud["path"]).is_file():
        raw = Path(aud["path"]).read_bytes()
    reference = str(row.get("transcription") or "")
    if raw and reference.strip():
        samples = decode_audio(raw)
        duration = len(samples) / 16000
        if 1.5 <= duration <= 18:
            chosen = (ix, raw, samples, reference, row.get("id"))
            break
if chosen is None:
    raise RuntimeError("No decodable paired FLEURS Hebrew sample found.")
row_ix, audio_raw, audio, reference, sample_id = chosen
features = log_mel(audio)
t0 = time.time()
out = giga_session.run(None, {
    "features": features[None, :, :],
    "feature_lengths": np.asarray([features.shape[1]], dtype=np.int64)
})
giga_seconds = time.time() - t0
hypothesis = ctc_decode(out[0][0]).strip()
print("FLEURS_SAMPLE:", {"row": row_ix, "id": sample_id, "seconds": round(len(audio)/16000, 3)})
print("GIGAAM_SECONDS:", round(giga_seconds, 4))
print("GIGAAM_TRANSCRIPT:", hypothesis)
print("REFERENCE_TRANSCRIPT:", reference)

# ---------- Gimmel: exact tokenizer interface + ONNX word scoring ----------
gim_dir = root / "gimmel"
gim_info_path = locate(gim_dir, "model_info.json")
gim_info = json.loads(gim_info_path.read_text(encoding="utf-8"))
gim_model_path = locate(gim_dir, "model.onnx")
gim_tok_path = locate(gim_dir, "tokenizer.json")
gim_vec_path = locate(gim_dir, "test_vectors.json")
gim_session = ort.InferenceSession(str(gim_model_path), providers=["CPUExecutionProvider"])
expected_inputs = ["input_ids", "attention_mask", "positions", "cand_ids"]
actual_inputs = [x.name for x in gim_session.get_inputs()]
actual_outputs = [x.name for x in gim_session.get_outputs()]
if set(actual_inputs) != set(expected_inputs):
    raise RuntimeError(f"Gimmel input interface mismatch: {actual_inputs}")
if set(actual_outputs) != {"cand_logp", "top_ids", "top_logp"}:
    raise RuntimeError(f"Gimmel output interface mismatch: {actual_outputs}")
print("GIMMEL_INPUTS:", [(x.name, x.shape, x.type) for x in gim_session.get_inputs()])
print("GIMMEL_OUTPUTS:", [(x.name, x.shape, x.type) for x in gim_session.get_outputs()])

tokenizer = Tokenizer.from_file(str(gim_tok_path))
vectors = json.loads(gim_vec_path.read_text(encoding="utf-8"))
tokenizer_checks = []
for item in vectors.get("tokenizer", []):
    enc = tokenizer.encode(item["text"], add_special_tokens=False)
    ok = enc.ids == item["ids"] and enc.tokens == item["tokens"]
    tokenizer_checks.append(ok)
    if not ok:
        print("TOKENIZER_MISMATCH:", {
            "text": item["text"], "expected_ids": item["ids"], "actual_ids": enc.ids,
            "expected_tokens": item["tokens"], "actual_tokens": enc.tokens
        })
if tokenizer_checks and not all(tokenizer_checks):
    raise RuntimeError(f"Gimmel tokenizer differs from editor reference vectors: {sum(tokenizer_checks)}/{len(tokenizer_checks)}")
print("EDITOR_TOKENIZER_VECTOR_CHECK:", f"{sum(tokenizer_checks)}/{len(tokenizer_checks)} PASS")

cls_id = int(gim_info["cls_id"])
sep_id = int(gim_info["sep_id"])
mask_id = int(gim_info["mask_id"])
unk_id = int(gim_info["unk_id"])
max_len = int(gim_info.get("max_len", 512))

def pieces(word):
    ids = tokenizer.encode(str(word), add_special_tokens=False).ids
    return ids if ids else [unk_id]

def encode_words(words):
    ids = [cls_id]
    spans = []
    for word in words:
        pp = pieces(word)
        spans.append((len(ids), len(ids) + len(pp)))
        ids.extend(pp)
    ids.append(sep_id)
    if len(ids) > max_len:
        raise ValueError("Gimmel context is longer than max_len.")
    return ids, spans

def score_candidates(words, word_index, candidates):
    all_queries = []
    owners = []
    for ci, candidate in enumerate(candidates):
        altered = list(words)
        altered[word_index] = candidate
        ids, spans = encode_words(altered)
        a, b = spans[word_index]
        for pos in range(a, b):
            query = list(ids)
            original_id = query[pos]
            query[pos] = mask_id
            all_queries.append((query, pos, original_id))
            owners.append(ci)

    scores = [0.0 for _ in candidates]
    for (ids, pos, cand_id), owner in zip(all_queries, owners):
        feed = {
            "input_ids": np.asarray([ids], dtype=np.int64),
            "attention_mask": np.ones((1, len(ids)), dtype=np.int64),
            "positions": np.asarray([[pos]], dtype=np.int64),
            "cand_ids": np.asarray([[[cand_id]]], dtype=np.int64)
        }
        vals = gim_session.run(["cand_logp"], feed)[0]
        scores[owner] += float(vals[0, 0, 0])
    best = int(np.argmax(scores))
    return scores, best, len(all_queries)

def normalize(text):
    text = re.sub(r"[\u0591-\u05C7]", "", str(text))
    text = unicodedata.normalize("NFKC", text).lower()
    text = "".join(ch if (ch.isspace() or ch.isalnum() or "\u05D0" <= ch <= "\u05EA") else " " for ch in text)
    return " ".join(text.split())

# Levenshtein alignment. Gold reference words are used only to propose an evaluation candidate,
# never as an input to an operational transcription/correction pipeline.
ref_words = normalize(reference).split()
hyp_words = normalize(hypothesis).split()
m, n = len(ref_words), len(hyp_words)
dp = [[0]*(n+1) for _ in range(m+1)]
back = [[None]*(n+1) for _ in range(m+1)]
for i in range(m+1):
    dp[i][0] = i
    if i: back[i][0] = "D"
for j in range(n+1):
    dp[0][j] = j
    if j: back[0][j] = "I"
for i in range(1, m+1):
    for j in range(1, n+1):
        if ref_words[i-1] == hyp_words[j-1]:
            dp[i][j] = dp[i-1][j-1]
            back[i][j] = "M"
        else:
            opts = (dp[i-1][j-1]+1, dp[i-1][j]+1, dp[i][j-1]+1)
            dp[i][j] = min(opts)
            back[i][j] = "S" if dp[i][j] == opts[0] else ("D" if dp[i][j] == opts[1] else "I")
alignment = []
i, j = m, n
while i or j:
    op = back[i][j]
    if op == "M":
        alignment.append(("M", i-1, j-1)); i -= 1; j -= 1
    elif op == "S":
        alignment.append(("S", i-1, j-1)); i -= 1; j -= 1
    elif op == "D":
        alignment.append(("D", i-1, None)); i -= 1
    else:
        alignment.append(("I", None, j-1)); j -= 1
alignment.reverse()

substitutions = []
for op, ri, hj in alignment:
    if op != "S":
        continue
    original = hyp_words[hj]
    gold = ref_words[ri]
    if not original or not gold or original == gold:
        continue
    # The tested interface is the same candidate-limited PLL scoring used by ProofAI:
    # candidate token(s) masked one piece at a time, sum conditional log probabilities.
    # Gold is included solely for this diagnostic "oracle-candidate" experiment.
    context = list(hyp_words)
    scores, best, query_count = score_candidates(context, hj, [original, gold])
    picked_gold = best == 1
    substitutions.append({
        "position": hj,
        "asr_word": original,
        "reference_word": gold,
        "asr_score": round(scores[0], 6),
        "reference_score": round(scores[1], 6),
        "gimmel_prefers_reference": picked_gold,
        "queries": query_count
    })

report = {
    "test_type": "GigaAM -> editor-compatible Gimmel candidate-scoring integration smoke test",
    "dataset": "google/fleurs (he_il/test)",
    "sample_row": row_ix,
    "sample_id": sample_id,
    "audio_seconds": round(len(audio)/16000, 3),
    "gigaam_inference_seconds": round(giga_seconds, 4),
    "gigaam_hypothesis": hypothesis,
    "reference_transcript": reference,
    "gimmel_tokenizer_vectors_passed": sum(tokenizer_checks),
    "gimmel_tokenizer_vectors_total": len(tokenizer_checks),
    "word_substitutions_in_alignment": len(substitutions),
    "gimmel_oracle_candidate_tests": substitutions,
    "gimmel_prefers_reference_count": sum(1 for x in substitutions if x["gimmel_prefers_reference"]),
    "limitations": [
        "FLEURS is generic Hebrew read speech, not a Torah or Gemara recording.",
        "This is a compatibility smoke test, not a representative accuracy benchmark.",
        "Reference words are inserted as candidate alternatives only for offline diagnostic analysis; a live editor does not know them.",
        "This therefore measures candidate-ranking ability under an oracle candidate, not actual post-edit WER improvement.",
        "Gimmel is a text correction/scoring model, not an audio recognizer.",
        "No model weights were retrained or changed."
    ]
}
out_path = workspace / "torah-model-integration-report.json"
out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print("=== MODEL INTEGRATION REPORT ===")
print(json.dumps(report, ensure_ascii=False, indent=2))
print("MODEL_INTEGRATION_TEST: PASS")
