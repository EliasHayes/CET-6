# -*- coding: utf-8 -*-
import io, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t = io.open(os.path.join(ROOT, "tools", "smoke_demo.js"), encoding="utf-8").read()
for a in ("data/papers.js", "data/jingting.js", "data/analysis.js", "assets/app.js"):
    t = t.replace("demo/" + a, "app/" + a)
t = t.replace("跑一遍 demo/assets/app.js", "跑一遍 app/assets/app.js（正式版 52 套）")
io.open(os.path.join(ROOT, "tools", "smoke_app.js"), "w", encoding="utf-8", newline="\n").write(t)
print("ok")
