# -*- coding: utf-8 -*-
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
p = json.load(open("data/papers/2024-12-2.json", encoding="utf-8"))
ans = {}
for q in p["listening"]["questions"]:
    ans[q["no"]] = q["answer"]
for k, v in p["reading"]["banked_cloze"]["answers"].items():
    ans[int(k)] = v
for q in p["reading"]["paragraph_matching"]["questions"]:
    ans[q["no"]] = q["answer"]
for ps in p["reading"]["careful_reading"]["passages"]:
    for q in ps["questions"]:
        ans[q["no"]] = q["answer"]
items = []
for f in ["data/analysis/2024-12-2_listening.json", "data/analysis/2024-12-2_reading.json"]:
    items += json.load(open(f, encoding="utf-8"))
bad = 0
for it in items:
    a = it["a"]
    exp = ans[it["no"]]
    # first answer letter mentioned in a, in any of the used patterns
    cands = []
    for m in re.finditer(r"([A-O])(?=[\u6b63\u786e\uff09\u9879\u201c])", a):
        cands.append((m.start(), m.group(1)))
    first = cands[0][1] if cands else None
    if first != exp:
        bad += 1
        print("CHECK", it["no"], "exp", exp, "first", first, "|", a[:70])
print("mismatch", bad, "of", len(items))
