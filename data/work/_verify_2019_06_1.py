# -*- coding: utf-8 -*-
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")

paper = json.load(open("data/papers/2019-06-1.json", encoding="utf-8"))
L = json.load(open("data/analysis/2019-06-1_listening.json", encoding="utf-8"))
R = json.load(open("data/analysis/2019-06-1_reading.json", encoding="utf-8"))
E = json.load(open("data/extras/2019-06-1.json", encoding="utf-8"))

ans = {}
for q in paper["listening"]["questions"]:
    ans[q["no"]] = q["answer"]
bc = paper["reading"]["banked_cloze"]
for k, v in bc["answers"].items():
    ans[int(k)] = v
for q in paper["reading"]["paragraph_matching"]["questions"]:
    ans[q["no"]] = q["answer"]
for ps in paper["reading"]["careful_reading"]["passages"]:
    for q in ps["questions"]:
        ans[q["no"]] = q["answer"]

bad = []
for x in L + R:
    m = re.findall(r"故[选填]\s*([A-O])", x["a"])
    if not m:
        bad.append((x["no"], "no letter", x["a"][-30:]))
        continue
    if m[-1] != ans[x["no"]]:
        bad.append((x["no"], "MISMATCH", m[-1], ans[x["no"]]))
print("letter check problems:", bad if bad else "none")

print("listening count", len(L), "nos", L[0]["no"], L[-1]["no"])
print("reading count", len(R), "nos", R[0]["no"], R[-1]["no"])
print("extras keys", list(E.keys()))
print("ref_en words", len(E["translation"]["reference_en"].split()))
print("essay words", len(E["writing"]["sample_essay"].split()))
print("outline", [len(s) for s in E["writing"]["outline_points"]])
print("types used", sorted(set(x["t"] for x in L + R)))
