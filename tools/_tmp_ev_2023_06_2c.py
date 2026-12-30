# -*- coding: utf-8 -*-
"""临时：统计 2023-06-2 extras 的词数并校验 JSON 结构。"""
import json, re, sys, os
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
e = json.load(open(os.path.join(ROOT, "data", "extras", "2023-06-2.json"), encoding="utf-8"))
w = re.compile(r"[A-Za-z][A-Za-z'\-]*")
tr = e["translation"]["reference_en"]
print("translation words:", len(w.findall(tr)))
se = e["writing"]["sample_essay"]
print("essay words:", len(w.findall(se)))
print("essay paragraphs:", len(se.split("\n\n")))
print("outline:", [len(x) for x in e["writing"]["outline_points"]])
print("first sentence:", se.split(". ")[0])
