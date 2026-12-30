# -*- coding: utf-8 -*-
"""Build patch.json for 2026-06-1 from current paper + answer-book facts.

Answer sources (data/raw/2026-06-1_ans.txt):
  Q10 -> 答案为D)。句[10]提到，研究显示，男性和女性均认为使用化妆品修饰后的面部更具吸引力
  Q11 -> 答案为C)。句[11]提到，...可能会影响女性候选人是否化妆的决定
  Q36 -> 解析答案为D）。该段第2、3句提到，于是，他创建了"#nomads"...
  Q41 -> 解析答案为H）。该段第3句提到，但他表示，在国外城市过着游民生活也有不好的一面
  Q44 -> 解析答案为M）。该段第3句提到，莱弗尔斯说，游民生活不仅改变了他对公民身份的看法...
  Q45 -> 解析答案为J）。该段第2句提到，无论是去当地诊所、移民局...
"""
import json, os, sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PID = "2026-06-1"
paper_path = os.path.join(ROOT, "data", "papers", PID + ".json")
patch_path = os.path.join(ROOT, "data", "work", PID, "patch.json")

paper = json.load(open(paper_path, encoding="utf-8"))

# ---- listening: fill Q10 / Q11 answers ----
lis_fix = {10: "D", 11: "C"}
questions = []
for q in paper["listening"]["questions"]:
    q = dict(q)
    if q["no"] in lis_fix:
        q["answer"] = lis_fix[q["no"]]
    questions.append(q)
assert len(questions) == 25, len(questions)

# ---- paragraph matching: fill Q36 / Q44 / Q45, correct Q41 ----
match_fix = {36: "D", 44: "M", 45: "J", 41: "H"}
pm = paper["reading"]["paragraph_matching"]
labels = {p["label"] for p in pm["paragraphs"]}
mq = []
for q in pm["questions"]:
    q = dict(q)
    if q["no"] in match_fix:
        q["answer"] = match_fix[q["no"]]
    assert q["answer"] in labels, q
    mq.append(q)
assert len(mq) == 10, len(mq)

# ---- keys: rebuild 1..55 from all sections ----
keys = {}
for q in questions:
    keys[str(q["no"])] = q["answer"]
for k, v in paper["reading"]["banked_cloze"]["answers"].items():
    keys[str(k)] = v
for q in mq:
    keys[str(q["no"])] = q["answer"]
for p in paper["reading"]["careful_reading"]["passages"]:
    for q in p["questions"]:
        keys[str(q["no"])] = q["answer"]
missing = [i for i in range(1, 56) if str(i) not in keys]
empty = [k for k, v in keys.items() if not v]
print("missing:", missing, "empty:", empty)
keys = {str(i): keys[str(i)] for i in range(1, 56)}

patch = {
    "listening": {"questions": questions},
    "reading": {"paragraph_matching": {"paragraphs": pm["paragraphs"], "questions": mq}},
    "keys": keys,
}

with open(patch_path, "w", encoding="utf-8") as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print("patch written:", patch_path)
print("keys 10,11,36,41,44,45 ->", {k: keys[k] for k in ["10", "11", "36", "41", "44", "45"]})
