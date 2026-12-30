# -*- coding: utf-8 -*-
"""为 2020-09-2 生成 patch.json（来源：data/raw 试卷/答案册 + 源 PDF 页图 OCR 核对）。"""
import copy
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = r"D:\allproject\trae\CET-6"
PID = "2020-09-2"

paper = json.load(open(os.path.join(ROOT, "data", "papers", PID + ".json"), encoding="utf-8"))
reading = copy.deepcopy(paper["reading"])

# ---------- Section A 选词填空 ----------
bc = reading["banked_cloze"]
p = bc["passage"]
prefix = "Reading Comprehension ( 40 minutes) "
if p.startswith(prefix):
    p = p[len(prefix):]
bc["passage"] = p
# 答案来自答案册详解（26 C / 27 H / 28 E / 29 M / 30 L / 31 O / 32 J / 33 A / 34 I / 35 K）
bc["answers"] = {
    "26": "C", "27": "H", "28": "E", "29": "M", "30": "L",
    "31": "O", "32": "J", "33": "A", "34": "I", "35": "K",
}

# ---------- Section B 段落匹配 ----------
pm = reading["paragraph_matching"]
paras = []
for pr in pm["paragraphs"]:
    if pr["label"] == "N":
        txt = pr["text"]
        marker = "0) To date, 17 states have joined a compact"
        idx = txt.find(marker)
        assert idx > 0, "paragraph O marker not found"
        head = txt[:idx].strip()
        tail = txt[idx + len("0) "):].strip()
        paras.append({"label": "N", "text": head})
        paras.append({"label": "O", "text": tail})
    else:
        paras.append(pr)
pm["paragraphs"] = paras

matching_ans = {36: "D", 37: "H", 38: "E", 39: "B", 40: "K",
                41: "O", 42: "G", 43: "F", 44: "I", 45: "N"}
for q in pm["questions"]:
    st = q["statement"]
    if q["no"] == 36:
        # 去掉跨页页脚 OCR 噪声
        for junk in (" /,¾11 2020 1f 51", " /, ¾11 2020 1f 51"):
            if st.endswith(junk):
                st = st[: -len(junk)].rstrip()
    q["statement"] = st
    q["answer"] = matching_ans[q["no"]]

# ---------- Section C 仔细阅读 ----------
cr = reading["careful_reading"]
p1, p2 = cr["passages"][0], cr["passages"][1]
t1 = p1["text"].replace(" /, ¾11 2020 1f 52 ", " ")
t1 = t1.replace("/, ¾11 2020 1f 52 ", "")
p1["text"] = t1.strip()
t2 = p2["text"]
q_prefix = "Questions 51 to SS are based on the following passage. "
if t2.startswith(q_prefix):
    t2 = t2[len(q_prefix):]
t2 = t2.replace(" /, ¾11 2020 1f 53 ", " ")
p2["text"] = t2.strip()

careful_ans = {46: "C", 47: "A", 48: "A", 49: "C", 50: "B",
               51: "B", 52: "D", 53: "C", 54: "B", 55: "D"}
for ps in cr["passages"]:
    for q in ps["questions"]:
        q["answer"] = careful_ans[q["no"]]
        q["options"] = [o.replace(" Part N", "").strip() for o in q["options"]]

# ---------- 翻译原文（源 PDF 第 6 页页图核对） ----------
source_zh = (
    "《水浒传》(Water Margin)是中国文学四大经典小说之一。这部小说基于历史人物宋江及其伙伴反抗封建帝王的故事，"
    "数百年来一直深受中国读者的喜爱。\n"
    "毫不夸张地说，几乎每个中国人都熟悉小说中的一些主要人物。这部小说中的精彩故事在茶馆、戏剧舞台、广播电视、"
    "电影屏幕和无数家庭中反复讲述。事实上，这部小说的影响已经远远超出了国界。越来越多的外国读者也感到这部小说里的"
    "故事生动感人、趣味盎然。"
)

# ---------- keys 26-55 ----------
keys = {str(n): careful_ans.get(n) or matching_ans.get(n) or bc["answers"].get(str(n))
        for n in range(26, 56)}
assert all(keys.values()), keys

patch = {
    "has_audio": False,
    "listening": {"questions": []},
    "reading": reading,
    "translation": {"source_zh": source_zh},
    "keys": keys,
}

out = os.path.join(ROOT, "data", "work", PID, "patch.json")
with open(out, "w", encoding="utf-8", newline="\n") as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print("written", out, os.path.getsize(out))
print("cloze answers", bc["answers"])
print("paras", [x["label"] for x in paras], [len(x["text"]) for x in paras])
print("keys", keys)
