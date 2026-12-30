# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding="utf-8")

lis_path = "data/analysis/2019-06-1_listening.json"
ex_path = "data/extras/2019-06-1.json"
L = json.load(open(lis_path, encoding="utf-8"))
E = json.load(open(ex_path, encoding="utf-8"))

fix = {
    9: ("unorthodox 对应 B 项 break away from traditional ways of thinking。A 项",
        "unorthodox 对应 B 项 break away from traditional ways of thinking，故选 B。A 项"),
    22: ("故主旨为 D。", "故主旨为 D，故选 D。"),
    23: ("hot environment 原词复现，选 C。", "hot environment 原词复现，故选 C。"),
}
for x in L:
    if x["no"] in fix:
        old, new = fix[x["no"]]
        assert old in x["a"], x["no"]
        x["a"] = x["a"].replace(old, new)

ref = E["translation"]["reference_en"]
old_s = "Chinese is the oldest among the writing systems which are still in use today."
new_s = "Chinese is one of the oldest languages in the world, and Chinese characters are among the oldest writing systems that are still in use today."
assert old_s in ref
E["translation"]["reference_en"] = ref.replace(old_s, new_s)

open(lis_path, "w", encoding="utf-8", newline="\n").write(json.dumps(L, ensure_ascii=False, indent=2) + "\n")
open(ex_path, "w", encoding="utf-8", newline="\n").write(json.dumps(E, ensure_ascii=False, indent=2) + "\n")
print("ref words", len(E["translation"]["reference_en"].split()))
print("max a", max(len(x["a"]) for x in L))
