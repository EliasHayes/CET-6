# -*- coding: utf-8 -*-
"""为每套题生成 data/work/<pid>/issues.txt（校验问题清单），供子 Agent 修复使用。"""
import json, os, sys, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_paper as vp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAPERS = os.path.join(ROOT, "data", "papers")
WORK = os.path.join(ROOT, "data", "work")

def main():
    os.makedirs(WORK, exist_ok=True)
    n_ok = 0
    for fn in sorted(os.listdir(PAPERS)):
        if not fn.endswith(".json"):
            continue
        pid = fn[:-5]
        with open(os.path.join(PAPERS, fn), encoding="utf-8") as f:
            p = json.load(f)
        issues = vp.validate(p)
        d = os.path.join(WORK, pid)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "issues.txt"), "w", encoding="utf-8") as f:
            if issues:
                f.write("\n".join(issues))
            else:
                f.write("OK\n")
        if not issues:
            n_ok += 1
    print("papers:", len(os.listdir(PAPERS)), "clean:", n_ok)

if __name__ == "__main__":
    main()
