import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sets = json.load(open(os.path.join(ROOT, "data", "meta", "sets.json"), encoding="utf-8"))
raw = set(os.listdir(os.path.join(ROOT, "data", "raw")))
need = set()
for s in sets:
    key = f"{s['year']}-{s['month']:02d}-2-3" if s["merged"] else s["paper_id"]
    for suf in ["_paper.txt", "_ans.txt"]:
        if key + suf not in raw:
            need.add(key + suf)
print(len(need))
for n in sorted(need):
    print(n)
