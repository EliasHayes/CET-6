# -*- coding: utf-8 -*-
import io, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "tools", "smoke_app.js")
t = io.open(p, encoding="utf-8").read()
t = t.replace("cet6.full.demo.v1", "cet6.full.v2")
io.open(p, "w", encoding="utf-8", newline="\n").write(t)
print("patched store key")
