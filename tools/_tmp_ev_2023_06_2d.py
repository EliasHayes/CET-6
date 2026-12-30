# -*- coding: utf-8 -*-
"""临时：统计 2023-06-2 解析条目数量与 ev / a 长度分布。"""
import json, sys, os
sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for part in ("listening", "reading"):
    d = json.load(open(os.path.join(ROOT, "data", "analysis", "2023-06-2_%s.json" % part), encoding="utf-8"))
    nos = sorted(x["no"] for x in d)
    print(part, "条数", len(d), "题号", nos[0], "-", nos[-1], "连续" if nos == list(range(nos[0], nos[-1] + 1)) else "不连续")
    for x in d:
        le, la = len(x["ev"]), len(x["a"])
        flag = ""
        if le < 40 or le > 160:
            flag += " ev_len=%d" % le
        if la < 80 or la > 200:
            flag += " a_len=%d" % la
        if set(x.keys()) != {"no", "t", "ev", "a"}:
            flag += " keys=%s" % sorted(x.keys())
        if flag:
            print("  ", x["no"], flag)
