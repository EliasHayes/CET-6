# -*- coding: utf-8 -*-
"""核对 26-35：a 中是否以“故填 X”/“故答案 X”形式推荐了 keys 指定的词。"""
import json, re, sys, os

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pid = "2025-12-3"
paper = json.load(open(os.path.join(ROOT, "data", "papers", pid + ".json"), encoding="utf-8"))
keys = paper["keys"]
rd = json.load(open(os.path.join(ROOT, "data", "analysis", pid + "_reading.json"), encoding="utf-8"))
wb = {w["key"]: w["word"] for w in paper["reading"]["banked_cloze"]["word_bank"]}

bad = 0
for it in rd:
    no, a = it["no"], it["a"]
    if no > 35:
        continue
    exp = keys[str(no)]
    word = wb[exp]
    rec = re.findall(r"(?:故填|应填|故答案)\s*([a-z]+)", a)
    ok = bool(rec) and rec[0].startswith(word[:5])
    print(("ok " if ok else "✗ ") + "%d 期望 %s=%s ｜ a 中的推荐词: %s" % (no, exp, word, rec))
    if not ok:
        bad += 1
print("OK" if bad == 0 else "共 %d 处冲突" % bad)
