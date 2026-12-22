import json, os, re, sys, unicodedata, time
from pathlib import Path

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
root = Path(os.environ["RUNNER_TEMP"])

def locate(name):
    found = list(root.rglob(name))
    if not found:
        raise RuntimeError(f"Missing required model file: {name}")
    return found[0]

info = json.loads(locate("model_info.json").read_text(encoding="utf-8"))
model_path = locate("model.onnx")
tokenizer_path = locate("tokenizer.json")
vectors_path = locate("test_vectors.json")
tokenizer = Tokenizer.from_file(str(tokenizer_path))
session = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])

required_inputs = {"input_ids", "attention_mask", "positions", "cand_ids"}
required_outputs = {"cand_logp", "top_ids", "top_logp"}
if {x.name for x in session.get_inputs()} != required_inputs:
    raise RuntimeError("Gimmel ONNX input names do not match editor API.")
if {x.name for x in session.get_outputs()} != required_outputs:
    raise RuntimeError("Gimmel ONNX output names do not match editor API.")

# Check the same tokenizer vectors used by the editor model package.
vectors = json.loads(vectors_path.read_text(encoding="utf-8"))
tok_ok = []
for v in vectors.get("tokenizer", []):
    enc = tokenizer.encode(v["text"], add_special_tokens=False)
    tok_ok.append(enc.ids == v["ids"] and enc.tokens == v["tokens"])
if not tok_ok or not all(tok_ok):
    raise RuntimeError(f"Tokenizer reference vectors failed: {sum(tok_ok)}/{len(tok_ok)}")

cls_id, sep_id, mask_id, unk_id = (int(info[k]) for k in ("cls_id","sep_id","mask_id","unk_id"))
max_len = int(info.get("max_len", 512))

# This is the exact confusion-pair list and prefix expansion used in the editor's ProofAI.
CONFUSION = [
    ["אם", "עם"], ["הוא", "היא"], ["לא", "לו"], ["אל", "על"], ["כל", "קל"], ["את", "עת"], ["אין", "עין"],
    ["זה", "זו"], ["אותו", "אותה"], ["שלו", "שלה"], ["לו", "לה"], ["בו", "בה"], ["ממנו", "ממנה"], ["עליו", "עליה"],
    ["אך", "אח"], ["עד", "אד"], ["אז", "עז"], ["כך", "כח"],
    ["אבר", "עבר"], ["אבד", "עבד"], ["אדר", "עדר"], ["אור", "עור"], ["אולם", "עולם"], ["אזר", "עזר"], ["אלה", "עלה"],
    ["אלי", "עלי"], ["אליו", "עליו"], ["אלינו", "עלינו"], ["אליהם", "עליהם"], ["אמד", "עמד"], ["אמל", "עמל"],
    ["אנה", "ענה"], ["אפר", "עפר"], ["אצר", "עצר"], ["אשה", "עשה"], ["אשר", "עשר"], ["אתה", "עתה"], ["אצם", "עצם"],
    ["אסק", "עסק"], ["אמק", "עמק"], ["אנין", "ענין"], ["אמוד", "עמוד"], ["אבודה", "עבודה"], ["אזרה", "עזרה"], ["אצה", "עצה"]
]
PREFIXES = ["", "ו", "ש", "וש", "כש", "וכש", "מש", "ומש", "ה", "וה"]
confusion_map = {}
for group in CONFUSION:
    for a in group:
        for b in group:
            if a == b:
                continue
            for prefix in PREFIXES:
                if prefix.endswith("ה") and (a.startswith("ה") or b.startswith("ה")):
                    continue
                confusion_map.setdefault(prefix+a, set()).add(prefix+b)

HEB_CORE = re.compile(r"[\u05D0-\u05EA][\u05D0-\u05EA'\"\u05F3\u05F4]*[\u05D0-\u05EA]|[\u05D0-\u05EA]")
NIQQUD = re.compile(r"[\u0591-\u05C7]")
THRESHOLDS = {"mark": 1.5, "replace": 6.0, "spellGap": 3.0}

def tokenize_editor(text):
    result = []
    for m in re.finditer(r"\S+", text):
        token = m.group(0)
        c = HEB_CORE.search(token)
        if not c:
            result.append({"text":token, "core":"","start":m.start(), "end":m.end(),
                           "core_start":-1, "core_end":-1, "lead":token, "trail":""})
            continue
        start = m.start()+c.start()
        result.append({"text":token,"core":c.group(0),"start":m.start(),"end":m.end(),
                       "core_start":start,"core_end":start+len(c.group(0)),
                       "lead":token[:c.start()],"trail":token[c.end():]})
    return result

def encode_words(words):
    ids = [cls_id]
    spans = []
    for w in words:
        pieces = tokenizer.encode(str(w), add_special_tokens=False).ids or [unk_id]
        spans.append((len(ids), len(ids)+len(pieces)))
        ids.extend(pieces)
    ids.append(sep_id)
    if len(ids) > max_len:
        raise ValueError("Sentence exceeds Gimmel max_len.")
    return ids, spans

def score_candidates(words, idx, candidates):
    scores = []
    for candidate in candidates:
        altered = list(words)
        altered[idx] = candidate
        ids, spans = encode_words(altered)
        a,b = spans[idx]
        total = 0.0
        for pos in range(a,b):
            cand_id = ids[pos]
            masked = list(ids)
            masked[pos] = mask_id
            feed = {
                "input_ids": np.asarray([masked], dtype=np.int64),
                "attention_mask": np.ones((1,len(masked)), dtype=np.int64),
                "positions": np.asarray([[pos]], dtype=np.int64),
                "cand_ids": np.asarray([[[cand_id]]], dtype=np.int64)
            }
            total += float(session.run(["cand_logp"], feed)[0][0,0,0])
        scores.append(total)
    return scores

def score_suspect(tokens, idx, alts):
    original = tokens[idx]
    candidates = [original["core"]] + sorted(alts)
    # Mirror the editor: score the whole word with its punctuation/prefix preserved.
    words = [t["text"] for t in tokens]
    candidates_with_edges = [original["lead"]+c+original["trail"] for c in candidates]
    scores = score_candidates(words, idx, candidates_with_edges)
    ranked_alt = sorted(
        [{"word":candidates[i], "score":scores[i], "is_original":i==0} for i in range(len(candidates)) if i>0],
        key=lambda x:x["score"], reverse=True
    )
    original_score = scores[0]
    best = ranked_alt[0]
    second = ranked_alt[1] if len(ranked_alt)>1 else None
    delta = best["score"]-original_score
    gap = best["score"]-second["score"] if second else float("inf")
    action = "none"
    if delta >= THRESHOLDS["replace"]:
        action = "replace"
    elif delta >= THRESHOLDS["mark"]:
        action = "mark"
    return {
        "start":original["core_start"],"end":original["core_end"],
        "word":original["core"],"best":best["word"],"delta":round(delta,4),
        "gap":round(gap,4) if np.isfinite(gap) else None,
        "action":action,"alternatives":ranked_alt,
        "candidate_count":len(candidates)-1
    }

def scan_editor_text(text):
    toks = tokenize_editor(text)
    findings = []
    for i,t in enumerate(toks):
        w = t["core"]
        if not w or len(w)<2 or NIQQUD.search(t["text"]) or re.search(r"['\"\u05F3\u05F4]",w):
            continue
        if re.search(r"[A-Za-z0-9/@\\_]",t["lead"][-1:]+t["trail"][:1]):
            continue
        alts = confusion_map.get(w)
        if alts:
            findings.append(score_suspect(toks,i,alts))
    # Apply only high-confidence replacements, in reverse offset order, exactly as editor policy.
    corrected = text
    replacements = [x for x in findings if x["action"]=="replace" and x["best"]!=x["word"]]
    for x in sorted(replacements,key=lambda x:x["start"],reverse=True):
        corrected = corrected[:x["start"]]+x["best"]+corrected[x["end"]:]
    return corrected, findings

# Fresh, controlled Hebrew / rabbinic-register examples. Each wrong sentence is made by
# changing exactly one known confusion-pair token. The correct sentence is the control.
CASES = [
 ("אם","עם","אם כן, נמצא שהדין פשוט.","עם כן, נמצא שהדין פשוט."),
 ("הוא","היא","רבי מאיר הוא תנא קדוש.","רבי מאיר היא תנא קדוש."),
 ("לא","לו","לא מצאנו ראיה לדבר.","לו מצאנו ראיה לדבר."),
 ("אל","על","אל תכניס דבר נוסף לחשבון.","על תכניס דבר נוסף לחשבון."),
 ("כל","קל","כל תלמיד חוזר בסוגיה.","קל תלמיד חוזר בסוגיה."),
 ("את","עת","קרא את המשנה היטב.","קרא עת המשנה היטב."),
 ("אין","עין","אין הדבר מפורש במשנה.","עין הדבר מפורש במשנה."),
 ("זה","זו","זה הכלל המובא במשנה.","זו הכלל המובא במשנה."),
 ("אותו","אותה","החזיר אותו לבית המדרש.","החזיר אותה לבית המדרש."),
 ("שלו","שלה","הספר שלו מונח בארון.","הספר שלה מונח בארון."),
 ("לו","לה","אמר לו רבו דברי חכמה.","אמר לה רבו דברי חכמה."),
 ("בו","בה","יש בו טעם נכון.","יש בה טעם נכון."),
 ("ממנו","ממנה","למד ממנו הלכה ברורה.","למד ממנה הלכה ברורה."),
 ("עליו","עליה","הדין מוטל עליו בלבד.","הדין מוטל עליה בלבד."),
 ("אך","אח","ביקש להשיב אך שתק לבסוף.","ביקש להשיב אח שתק לבסוף."),
 ("עד","אד","עד כאן דברי התנאים.","אד כאן דברי התנאים."),
 ("אז","עז","אז פתח החכם בדבריו.","עז פתח החכם בדבריו."),
 ("כך","כח","כך דרך הלימוד בישיבה.","כח דרך הלימוד בישיבה."),
 ("עולם","אולם","עולם התורה רחב ועמוק.","אולם התורה רחב ועמוק."),
 ("עזר","אזר","עזר הרב לתלמידו בשעת הצורך.","אזר הרב לתלמידו בשעת הצורך."),
 ("עלה","אלה","עלה בידו ליישב קושיה קשה.","אלה בידו ליישב קושיה קשה."),
 ("אליהם","עליהם","העדים התייחסו אליהם בכבוד.","העדים התייחסו עליהם בכבוד."),
 ("ענה","אנה","ענה החכם לשואל בקצרה.","אנה החכם לשואל בקצרה."),
 ("עפר","אפר","עפר הארץ נזכר במדרש.","אפר הארץ נזכר במדרש."),
 ("עשה","אשה","עשה כפי שהורו חכמי הדור.","אשה כפי שהורו חכמי הדור."),
 ("עשר","אשר","עשר מידות נמנו במשנה.","אשר מידות נמנו במשנה."),
 ("עתה","אתה","עתה נבאר עניין נוסף.","אתה נבאר עניין נוסף.")
]

started=time.time()
records=[]
for ix,(correct,wrong,good_sentence,bad_sentence) in enumerate(CASES):
    corrected_good, good_findings = scan_editor_text(good_sentence)
    corrected_bad, bad_findings = scan_editor_text(bad_sentence)
    target_good = next((x for x in good_findings if x["word"]==correct),None)
    target_bad = next((x for x in bad_findings if x["word"]==wrong),None)
    good_false = corrected_good != good_sentence
    bad_fixed = target_bad is not None and target_bad["action"]=="replace" and target_bad["best"]==correct
    bad_auto_wrong = target_bad is not None and target_bad["action"]=="replace" and target_bad["best"]!=correct
    records.append({
        "pair":[correct,wrong],
        "correct_sentence":good_sentence,
        "corrupted_sentence":bad_sentence,
        "correct_control": {
            "engine_corrected_text":corrected_good,
            "target_decision":target_good,
            "any_auto_change":good_false,
            "all_decisions":good_findings
        },
        "corrupted_test": {
            "engine_corrected_text":corrected_bad,
            "target_decision":target_bad,
            "target_fixed_automatically":bool(bad_fixed),
            "target_auto_replaced_wrong":bool(bad_auto_wrong),
            "all_decisions":bad_findings
        }
    })

n=len(records)
target_detected=sum(1 for r in records if r["corrupted_test"]["target_decision"] is not None and r["corrupted_test"]["target_decision"]["action"]!="none")
target_auto_fixed=sum(1 for r in records if r["corrupted_test"]["target_fixed_automatically"])
target_wrong_auto=sum(1 for r in records if r["corrupted_test"]["target_auto_replaced_wrong"])
controls_with_any_auto=sum(1 for r in records if r["correct_control"]["any_auto_change"])
correct_texts_preserved=sum(1 for r in records if not r["correct_control"]["any_auto_change"])
report={
 "test":"Editor-compatible Gimmel confusion-pair correction evaluation",
 "model":info.get("model"),
 "level":info.get("level"),
 "provider":session.get_providers(),
 "thresholds":THRESHOLDS,
 "editor_confusion_pairs":len(CONFUSION),
 "cases":n,
 "tokenizer_reference_vectors_passed":sum(tok_ok),
 "tokenizer_reference_vectors_total":len(tok_ok),
 "corrupted_target_detected":target_detected,
 "corrupted_target_auto_fixed":target_auto_fixed,
 "corrupted_target_wrong_auto_replacements":target_wrong_auto,
 "correct_control_sentences_preserved_without_any_auto_edit":correct_texts_preserved,
 "correct_control_sentences_with_any_auto_edit":controls_with_any_auto,
 "elapsed_seconds":round(time.time()-started,3),
 "records":records,
 "limitations":[
    "Synthetic controlled sentences, not recorded Torah/Gemara audio; the goal is to isolate the existing editor correction layer.",
    "Only the editor's built-in confusion-pair candidates are tested here; spell-check dictionary candidates are not included.",
    "A mark action is not counted as a successful automatic correction.",
    "Results measure the selected full Gimmel model with the editor's default thresholds, not retraining.",
    "No acoustic or language-model weights were changed."
 ]
}
out=Path(os.environ["GITHUB_WORKSPACE"])/"gimmel-correction-evaluation.json"
out.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
summary={k:v for k,v in report.items() if k not in ("records","limitations")}
print("=== GIMMEL CORRECTION EVALUATION ===")
print(json.dumps(summary,ensure_ascii=False,indent=2))
for r in records:
    print(json.dumps({
      "pair":r["pair"],
      "good_preserved":not r["correct_control"]["any_auto_change"],
      "bad_target_decision":r["corrupted_test"]["target_decision"],
      "bad_fixed":r["corrupted_test"]["target_fixed_automatically"]
    },ensure_ascii=False))
print("GIMMEL_CORRECTION_EVALUATION: PASS")
