# -*- coding: utf-8 -*-
"""检查每套题的 KEYS 来源：paper 内 KEYS 段 / ans 解析书。"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse_papers as pp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
META = os.path.join(ROOT, "data", "meta", "sets.json")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sets = json.load(open(META, encoding="utf-8"))
    for s in sets:
        if s["merged"]:
            continue
        pid = s["paper_id"]
        pf = os.path.join(RAW, pid + "_paper.txt")
        af = os.path.join(RAW, pid + "_ans.txt")
        if not os.path.exists(pf):
            print(pid, "NO PAPER")
            continue
        raw = pp.norm(open(pf, encoding="utf-8", errors="replace").read())
        kp = raw.rfind("KEYS")
        k_paper = pp.parse_keys(raw[kp:]) if kp > 0 else {}
        k_ans = pp.extract_ans_keys(open(af, encoding="utf-8", errors="replace").read()) if os.path.exists(af) else {}
        merged = dict(k_ans)
        merged.update(k_paper)
        miss = [n for n in range(1, 56) if n not in merged]
        print(f"{pid} paper={len(k_paper)} ans={len(k_ans)} merged={len(merged)} miss={miss[:12]}{'...' if len(miss) > 12 else ''}")


if __name__ == "__main__":
    main()
