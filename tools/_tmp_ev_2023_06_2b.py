# -*- coding: utf-8 -*-
"""临时：打印 2023-06-2 选词填空各空位周边精确文本。"""
import json, sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = json.load(open(os.path.join(ROOT, "data", "papers", "2023-06-2.json"), encoding="utf-8"))
t = p["reading"]["banked_cloze"]["passage"]
for m in re.finditer(r"_{2,}\s*\d+\s*_{0,}|(?<![_\d])26_", t):
    print(m.start(), repr(t[max(0, m.start() - 90): m.end() + 90]))
