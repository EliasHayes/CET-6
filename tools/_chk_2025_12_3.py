# -*- coding: utf-8 -*-
"""自检 2025-12-3 解析文件的 ev/a 长度与答案字母一致性。"""
import json, re, sys, os

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pid = "2025-12-3"
paper = json.load(open(os.path.join(ROOT, "data", "papers", pid + ".json"), encoding="utf-8"))
keys = paper["keys"]
rd = json.load(open(os.path.join(ROOT, "data", "analysis", pid + "_reading.json"), encoding="utf-8"))
ex = json.load(open(os.path.join(ROOT, "data", "extras", pid + ".json"), encoding="utf-8"))

bad = 0
print("题数:", len(rd), "no 序列:", rd[0]["no"], "-", rd[-1]["no"])
for it in rd:
    no = it["no"]
    ev, a = it["ev"], it["a"]
    if not (40 <= len(ev) <= 175):
        print("! ev 长度 %d: %d" % (no, len(ev))); bad += 1
    if not (80 <= len(a) <= 200):
        print("! a 长度 %d: %d" % (no, len(a))); bad += 1
    exp = keys[str(no)]
    if 26 <= no <= 35:
        # 词库字母：a 中应出现该字母对应的单词
        wb = {w["key"]: w["word"] for w in paper["reading"]["banked_cloze"]["word_bank"]}
        if wb[exp] not in a:
            print("✗ %d 答案词 %s 未出现在 a 中" % (no, wb[exp])); bad += 1
    else:
        # 选项型题目：a 中应出现正确选项字母（首处提到）
        if not re.search(r"(?<![A-Za-z])%s(?![A-Za-z])" % exp, a):
            print("✗ %d 答案字母 %s 未出现在 a 中" % (no, exp)); bad += 1
        if exp + " 项" not in a and exp + " 段" not in a and exp + "项" not in a and exp + "段" not in a:
            print("? %d 答案 %s 未以 'X 项/段' 形式出现" % (no, exp))

ref = ex["translation"]["reference_en"]
es = ex["writing"]["sample_essay"]
print("reference_en 词数:", len(ref.split()))
print("sample_essay 词数:", len(es.split()), "段落数:", len(es.split("\n\n")))
print("sample_essay 首句与题目一致:", es.startswith(paper["writing"]["opening_sentence"]))
print("outline:", [len(x) for x in ex["writing"]["outline_points"]])
print("OK" if bad == 0 else "共 %d 处问题" % bad)
