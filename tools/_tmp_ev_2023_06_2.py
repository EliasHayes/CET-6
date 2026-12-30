# -*- coding: utf-8 -*-
"""临时：打印 2023-06-2 段落匹配/仔细阅读 候选依据句的精确片段（用于写 ev）。"""
import json, sys, os
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = json.load(open(os.path.join(ROOT, "data", "papers", "2023-06-2.json"), encoding="utf-8"))
paras = {x["label"]: x["text"] for x in p["reading"]["paragraph_matching"]["paragraphs"]}
for lab, key, before, after in [
    ("E", "Curran describes", 0, 150),
    ("E", "he was surprised", 80, 160),
    ("A", "She has heard", 0, 90),
    ("F", "Perfectionism can", 0, 60),
    ("C", "found that today", 80, 200),
    ("H", "they haven", 0, 240),
    ("I", "Aim high", 40, 130),
    ("K", "They try to be perfect", 60, 120),
    ("G", "But others actually", 0, 150),
]:
    t = paras[lab]
    i = t.find(key)
    print("=====", lab, key, i)
    print(repr(t[max(0, i - before): i + after]))
for i, ps in enumerate(p["reading"]["careful_reading"]["passages"]):
    print("##### passage", i)
    for key in ["unconstrained access", "turning out little consumers", "cradle-to-grave",
                "viral effect", "breach of freedom", "relentless pressure",
                "exponents argue", "12-person lunch", "A lot depends", "civil liberties"]:
        j = ps["text"].find(key)
        if j < 0:
            print("  MISS", key)
            continue
        print("  ====", key, j)
        print("  ", repr(ps["text"][max(0, j - 140): j + 220]))
