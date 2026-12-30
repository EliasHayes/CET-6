# -*- coding: utf-8 -*-
"""生成 data/work/2023-12-1/patch.json"""
import json, os, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"D:\allproject\trae\CET-6"
PID = "2023-12-1"

paper = json.load(open(os.path.join(ROOT, "data", "papers", PID + ".json"), encoding="utf-8"))

# ---------------- listening ----------------
ANS_L = {1: "B", 2: "C", 3: "A", 4: "D", 5: "A", 6: "C", 7: "D", 8: "B",
         9: "D", 10: "A", 11: "C", 12: "B", 13: "A", 14: "D", 15: "C",
         16: "A", 17: "D", 18: "C", 19: "A", 20: "D", 21: "B", 22: "B",
         23: "A", 24: "C", 25: "B"}

FIX_OPTS = {
    11: ["They are usually ignorant of complex human relations.",
         "They successfully imitate the manners of celebrities.",
         "They often get rewarded instead of being punished.",
         "They are generally looked down upon in society."],
    13: ["Make better choices.",
         "Follow innovative ideas.",
         "Achieve recognition duly.",
         "Accumulate work experience."],
    15: ["Leave the group as soon as possible.",
         "Anticipate setbacks well in advance.",
         "Decide on new priorities speedily.",
         "Stick to original goals confidently."],
    19: ["Dogs know when their owners are not feeling well.",
         "Dogs have the cognition for telling right from wrong.",
         "Dogs have an aptitude for developing skills to interact with humans.",
         "Dogs know when their human companions can no longer stand them."],
}
# 清理 OCR 尾巴
CLEAN_OPT = {
    (10, 3): "The manners of fashionable circles.",
    (25, 3): "Britain's defective educational system.",
}

lis_q = []
for q in paper["listening"]["questions"]:
    no = q["no"]
    opts = FIX_OPTS.get(no, list(q["options"]))
    for (qn, oi), val in CLEAN_OPT.items():
        if qn == no:
            opts[oi] = val
    lis_q.append({"no": no, "section": q["section"], "options": opts, "answer": ANS_L[no]})

# ---------------- banked cloze ----------------
bc = paper["reading"]["banked_cloze"]
passage = bc["passage"]
passage = passage.replace(
    "Questions ___26___to 35 are based on the following passage. ", "")
for n in range(26, 36):
    passage = re.sub(r"_+%d_+" % n, "___%d___" % n, passage)
# 空位标记前后若紧贴字母，补一个空格（纯排版清理）
passage = re.sub(r"(?<=[A-Za-z])(___\d+___)", r" \1", passage)
passage = re.sub(r"(___\d+___)(?=[A-Za-z])", r"\1 ", passage)
passage = passage.strip()

CLOZE_ANS = {"26": "D", "27": "A", "28": "F", "29": "C", "30": "B",
             "31": "N", "32": "L", "33": "H", "34": "M", "35": "O"}

cloze = {
    "passage": passage,
    "word_bank": bc["word_bank"],
    "answers": CLOZE_ANS,
}

# ---------------- paragraph matching ----------------
blob_paras = paper["reading"]["paragraph_matching"]["paragraphs"]
blob = blob_paras[0]["text"]

MARKERS = [
    ("A", None),
    ("B", "Although there are huge uncertainties"),
    ("C", "C) Africa is particularly vulnerable"),
    ("D", "D) Finding out why is not hard."),
    ("E", "The low productivity of African farmers"),
    ("F", "F) One reason is that in the first few decades"),
    ("G", "G)I Better techniques help, too."),
    ("H", "H) One way of spreading knowledge"),
    ("I", "An even more important change is the move"),
    ("J", "J) Illuminum's success shows"),
    ("K", 'K) "If we really want to lift people out of poverty'),
]

starts = []
if len(blob_paras) >= 8:
    # 已拆分完成（幂等重跑）：直接复用现有段落
    paras = [{"label": p["label"], "text": p["text"].strip()} for p in blob_paras]
else:
    for label, mark in MARKERS:
        if mark is None:
            starts.append((label, 0))
            continue
        idx = blob.find(mark)
        assert idx >= 0, (label, mark)
        starts.append((label, idx))

    paras = []
    for i, (label, st) in enumerate(starts):
        en = starts[i + 1][1] if i + 1 < len(starts) else len(blob)
        text = blob[st:en].strip()
        # 去掉段落标签前缀
        text = re.sub(r"^[A-K]\)\s*", "", text)
        text = re.sub(r"^[A-K]\)I\s*", "", text)
        if label == "G" and text.startswith("I "):
            text = text[2:].strip()
        paras.append({"label": label, "text": text})

MATCH_ANS = {36: "E", 37: "H", 38: "B", 39: "G", 40: "C",
             41: "F", 42: "I", 43: "A", 44: "D", 45: "J"}

STMT = {
    36: "It is said that agricultural productivity in many African countries has remained low for a century.",
    37: "Building connections between farms and major purchasers of their produce can promote African farmers' use of advanced farming techniques.",
}
old = {q["no"]: q["statement"] for q in paper["reading"]["paragraph_matching"]["questions"]}
stmts = []
for n in range(36, 46):
    s = STMT.get(n, old.get(n, ""))
    assert s.strip(), n
    stmts.append({"no": n, "statement": s.strip(), "answer": MATCH_ANS[n]})

matching = {"paragraphs": paras, "questions": stmts}

# ---------------- careful reading ----------------
CAREFUL_ANS = {46: "B", 47: "C", 48: "A", 49: "B", 50: "A",
               51: "D", 52: "C", 53: "B", 54: "A", 55: "D"}

passages = []
for p in paper["reading"]["careful_reading"]["passages"]:
    qs = []
    for q in p["questions"]:
        opts = list(q["options"])
        if q["no"] == 55:
            opts[3] = opts[3].replace(" PartIV", "").strip()
        qs.append({"no": q["no"], "stem": q["stem"], "options": opts,
                   "answer": CAREFUL_ANS[q["no"]]})
    passages.append({"id": p["id"], "text": p["text"], "questions": qs})

careful = {"passages": passages}

# ---------------- keys ----------------
keys = {}
for n in range(1, 26):
    keys[str(n)] = ANS_L[n]
for n in range(26, 36):
    keys[str(n)] = CLOZE_ANS[str(n)]
for n in range(36, 46):
    keys[str(n)] = MATCH_ANS[n]
for n in range(46, 56):
    keys[str(n)] = CAREFUL_ANS[n]

patch = {
    "listening": {"has_audio": paper["listening"].get("has_audio", True),
                  "audio": paper["listening"].get("audio", ""),
                  "questions": lis_q},
    "reading": {"banked_cloze": cloze, "paragraph_matching": matching,
                "careful_reading": careful},
    "keys": keys,
}

out = os.path.join(ROOT, "data", "work", PID, "patch.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)

print("written", out)
print("paras:", [(p["label"], len(p["text"])) for p in paras])
print("blanks:", re.findall(r"___(\d+)___", passage))
print("passage head:", passage[:120])
for p in paras:
    print(p["label"], "|", p["text"][:70], "...", p["text"][-40:])
