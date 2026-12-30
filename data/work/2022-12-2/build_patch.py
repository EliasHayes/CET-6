# -*- coding: utf-8 -*-
"""生成 data/work/2022-12-2/patch.json（答案均来自 data/raw/2022-12-2_ans.txt 答案册）"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"D:\allproject\trae\CET-6"
PID = "2022-12-2"
paper = json.load(open(os.path.join(ROOT, "data", "papers", PID + ".json"), encoding="utf-8"))

# ---------------- 1. listening ----------------
# 答案册（答案与详解）逐题结论：
LIS_ANS = {
    1: "A", 2: "A", 3: "D", 4: "C", 5: "C", 6: "D", 7: "B", 8: "B",
    9: "A", 10: "B", 11: "C", 12: "A", 13: "C", 14: "D", 15: "B",
    16: "C", 17: "A", 18: "B", 19: "B", 20: "D", 21: "A", 22: "D",
    23: "A", 24: "A", 25: "C",
}
Q11_OPTS = [
    "Talk with the offender calmly.",
    "Accept the offender's apology.",
    "Find out why he committed the offense.",
    "Determine how serious the offense was.",
]

listening = json.loads(json.dumps(paper["listening"]))  # deep copy
for q in listening["questions"]:
    q["answer"] = LIS_ANS[q["no"]]
    if q["no"] == 11:
        q["options"] = list(Q11_OPTS)

# ---------------- 2. banked cloze ----------------
bc = json.loads(json.dumps(paper["reading"]["banked_cloze"]))
psg = bc["passage"]
psg = psg.replace("Questions ___26___to 35 are based on the following passage.",
                  "Questions 26 to 35 are based on the following passage.")
psg = psg.replace("wherever 26,", "wherever ___26___,")
psg = psg.replace("____29___", "___29___")
bc["passage"] = psg
# 答案册：26 D(competitive) 27 A(aesthetic) 28 B(appropriate) 29 L(ship)
#         30 I(reproduced) 31 J(revenues) 32 O(undergoing) 33 G(instances)
#         34 M(strategic) 35 E(exploiting)
bc["answers"] = {
    "26": "D", "27": "A", "28": "B", "29": "L", "30": "I",
    "31": "J", "32": "O", "33": "G", "34": "M", "35": "E",
}

# ---------------- 3. paragraph matching ----------------
pm = json.loads(json.dumps(paper["reading"]["paragraph_matching"]))
paras = pm["paragraphs"]
h_text = paras[7]["text"]

# 原数据把 H~P 段全部并进了 H，这里按原文切回 9 段（A~G 保持原样）
STARTS = [
    ("H", "What's to be done about this?"),
    ("I", "Helping parents to see species"),
    ("J", "Published in the journal Frontiers"),
    ("K", "The participants reported that"),
    ("L", "And yet even this long-protected"),
    ("M", "If anything like that happened"),
    ("N", '"It is true that any interaction'),
    ("O", "Building this understanding in an"),
    ("P", "No matter what techniques we use"),
]
pos = []
for lab, mk in STARTS:
    p = h_text.find(mk)
    assert p >= 0, (lab, mk)
    pos.append((lab, p))

new_paras = paras[:7]  # A ~ G 保持原样
for i, (lab, p) in enumerate(pos):
    end = pos[i + 1][1] if i + 1 < len(pos) else len(h_text)
    txt = h_text[p:end].strip()
    txt = re.sub(r"\s+[A-P]\)I?\s*$", "", txt).strip()   # 去掉尾部残留的下一段标号
    new_paras.append({"label": lab, "text": txt})
pm["paragraphs"] = new_paras

# 答案册：36 F 37 A 38 J 39 C 40 G 41 P 42 E 43 M 44 D 45 N
MATCH_ANS = {36: "F", 37: "A", 38: "J", 39: "C", 40: "G",
             41: "P", 42: "E", 43: "M", 44: "D", 45: "N"}
for s in pm["questions"]:
    s["answer"] = MATCH_ANS[s["no"]]

# ---------------- 4. careful reading ----------------
cr = json.loads(json.dumps(paper["reading"]["careful_reading"]))
# 答案册：46 B 47 B 48 A 49 C 50 C / 51 D 52 A 53 A 54 C 55 D
CARE_ANS = {46: "B", 47: "B", 48: "A", 49: "C", 50: "C",
            51: "D", 52: "A", 53: "A", 54: "C", 55: "D"}

p1 = cr["passages"][0]
for q in p1["questions"]:
    q["answer"] = CARE_ANS[q["no"]]

p2 = cr["passages"][1]
# 清掉正文尾部误并入的第 51 题题干与选项
cut = p2["text"].find("5l.What do we learn")
if cut > 0:
    p2["text"] = p2["text"][:cut].strip()
q51 = {
    "no": 51,
    "stem": "What do we learn about the \u201cNo screens under 2\u201d rule?",
    "options": [
        "It has met more and more resistance from parents.",
        "It has proved helpful to children's healthy growth.",
        "It confuses parents with regard to kids' education.",
        "It has been discarded in line with recent research.",
    ],
    "answer": "D",
}
qs = [q for q in p2["questions"] if q["no"] != 51]
qs.append(q51)
qs.sort(key=lambda x: x["no"])
p2["questions"] = qs
for q in p2["questions"]:
    q["answer"] = CARE_ANS[q["no"]]

# ---------------- 5. keys ----------------
keys = {}
for n in range(1, 26):
    keys[str(n)] = LIS_ANS[n]
for n, v in zip(range(26, 36), "DABLIJO GME".replace(" ", "")):
    keys[str(n)] = v
for n, v in zip(range(36, 46), "FAJCGP EMDN".replace(" ", "")):
    keys[str(n)] = v
for n in range(46, 56):
    keys[str(n)] = CARE_ANS[n]

patch = {
    "listening": listening,
    "reading": {
        "banked_cloze": bc,
        "paragraph_matching": pm,
        "careful_reading": cr,
    },
    "keys": keys,
}

out = os.path.join(ROOT, "data", "work", PID, "patch.json")
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8") as f:
    json.dump(patch, f, ensure_ascii=False, indent=2)

print("keys:", json.dumps(keys, ensure_ascii=False))
print("paragraph labels:", [p["label"] for p in pm["paragraphs"]])
print("paragraph lens:", [(p["label"], len(p["text"])) for p in pm["paragraphs"]])
print("cloze answers:", bc["answers"])
print("p2 text len:", len(p2["text"]), "p2 qs:", [q["no"] for q in p2["questions"]])
print("p1 text len:", len(p1["text"]))
print("written:", out)
