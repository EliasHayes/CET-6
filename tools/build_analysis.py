# -*- coding: utf-8 -*-
"""把 data/analysis/*.json（子 Agent 撰写的逐题解析）校验、定位到原文，输出 app/data/analysis.js。

用法: python tools/build_analysis.py [pid ...]
不带参数时处理 data/papers 下所有套题（写作翻译卷除外）。
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def norm_map(s):
    """返回 (规范化字符串, 规范化下标 -> 原串下标)。用于宽松定位逐字片段。"""
    out, idx = [], []
    prev_space = False
    for i, ch in enumerate(s):
        c = ch
        if c in "\u2019\u2018":
            c = "'"
        elif c in "\u201c\u201d":
            c = '"'
        elif c in "\u00a0\u2009\u202f":
            c = " "
        elif c in "\u2013\u2014":
            c = "-"
        if c in " \n\t\r":
            if prev_space:
                continue
            c = " "
            prev_space = True
        else:
            prev_space = False
        out.append(c.lower())
        idx.append(i)
    return "".join(out), idx


def locate(text, ev):
    if not text or not ev:
        return None
    nt, mp = norm_map(text)
    ne, _ = norm_map(ev)
    ne = ne.strip()
    if len(ne) < 6:
        return None
    pos = nt.find(ne)
    if pos < 0:
        return None
    return mp[pos], mp[pos + len(ne) - 1] + 1


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def all_pids():
    d = os.path.join(ROOT, "data", "papers")
    pids = []
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".json"):
            continue
        p = load(os.path.join(d, fn))
        if p.get("kind") == "writing_translation":
            continue
        pids.append(p["paper_id"])
    return pids


def build(pids, problems):
    out = {}
    for pid in pids:
        paper = load(os.path.join(ROOT, "data", "papers", pid + ".json"))
        jt_path = os.path.join(ROOT, "data", "jingting", pid + ".json")
        segs = load(jt_path)["segments"] if os.path.exists(jt_path) else []

        raw = {}
        missing = False
        for part in ("listening", "reading"):
            p = os.path.join(ROOT, "data", "analysis", "%s_%s.json" % (pid, part))
            if not os.path.exists(p):
                problems.append("%s %s 解析文件缺失" % (pid, part))
                missing = True
                continue
            for it in load(p):
                raw[int(it["no"])] = it
        if missing and not raw:
            continue

        entries = {}

        # ---------- 听力 1-25 ----------
        for q in paper["listening"]["questions"]:
            no = int(q["no"])
            it = raw.get(no)
            if not it:
                problems.append("%s 第 %d 题无解析" % (pid, no))
                continue
            rec = {"t": it.get("t", ""), "a": it.get("a", ""), "ev": it.get("ev", "")}
            hit = None
            for i, sg in enumerate(segs):
                r = locate(sg.get("en", ""), rec["ev"])
                if r:
                    hit = (i, r[0], r[1], sg.get("zh", ""))
                    break
            if hit:
                rec["blk"] = "l:%d" % hit[0]
                rec["s"], rec["e"] = hit[1], hit[2]
                if hit[3]:
                    rec["zh"] = hit[3]
            else:
                if segs:
                    problems.append("%s 第 %d 题听力依据句未定位" % (pid, no))
            entries[str(no)] = rec

        # ---------- 阅读 26-55 ----------
        bc = paper["reading"]["banked_cloze"]
        for no in range(26, 36):
            it = raw.get(no)
            if not it:
                problems.append("%s 第 %d 题无解析" % (pid, no))
                continue
            rec = {"t": it.get("t", ""), "a": it.get("a", ""), "ev": it.get("ev", "")}
            r = locate(bc["passage"], rec["ev"])
            if r:
                rec["blk"] = "z"
                rec["s"], rec["e"] = r[0], r[1]
            else:
                problems.append("%s 第 %d 题选词填空依据句未定位" % (pid, no))
            entries[str(no)] = rec

        paras = paper["reading"]["paragraph_matching"]["paragraphs"]
        for q in paper["reading"]["paragraph_matching"]["questions"]:
            no = int(q["no"])
            it = raw.get(no)
            if not it:
                problems.append("%s 第 %d 题无解析" % (pid, no))
                continue
            rec = {"t": it.get("t", ""), "a": it.get("a", ""), "ev": it.get("ev", "")}
            r = None
            for pr in paras:
                if pr["label"] == q["answer"]:
                    r = locate(pr["text"], rec["ev"])
                    if r:
                        rec["blk"] = "m:" + pr["label"]
                        rec["s"], rec["e"] = r
                        break
            if not r:
                for pr in paras:
                    r = locate(pr["text"], rec["ev"])
                    if r:
                        rec["blk"] = "m:" + pr["label"]
                        rec["s"], rec["e"] = r
                        break
            if not r:
                problems.append("%s 第 %d 题段落匹配依据句未定位" % (pid, no))
            entries[str(no)] = rec

        for idx, ps in enumerate(paper["reading"]["careful_reading"]["passages"]):
            for q in ps["questions"]:
                no = int(q["no"])
                it = raw.get(no)
                if not it:
                    problems.append("%s 第 %d 题无解析" % (pid, no))
                    continue
                rec = {"t": it.get("t", ""), "a": it.get("a", ""), "ev": it.get("ev", "")}
                r = locate(ps["text"], rec["ev"])
                blk = "c:%d" % idx
                if not r:
                    for j, other in enumerate(paper["reading"]["careful_reading"]["passages"]):
                        r = locate(other["text"], rec["ev"])
                        if r:
                            blk = "c:%d" % j
                            break
                if r:
                    rec["blk"] = blk
                    rec["s"], rec["e"] = r
                else:
                    problems.append("%s 第 %d 题仔细阅读依据句未定位" % (pid, no))
                entries[str(no)] = rec

        out[pid] = entries
    return out


def main():
    pids = sys.argv[1:] or all_pids()
    problems = []
    out = build(pids, problems)

    dst = os.path.join(ROOT, "app", "data", "analysis.js")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8", newline="\n") as f:
        f.write("/* 自动生成：python tools/build_analysis.py */\n")
        f.write("window.CET6_ANALYSIS = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")

    total = sum(len(v) for v in out.values())
    located = sum(1 for v in out.values() for e in v.values() if "blk" in e)
    print("套数 %d，题目总数 %d，已定位原文依据 %d" % (len(out), total, located))
    if problems:
        print("待修问题 %d 条：" % len(problems))
        for p in problems[:80]:
            print("  -", p)
    else:
        print("全部题目解析与原文定位校验通过")
    print("已写出", dst, os.path.getsize(dst), "bytes")


if __name__ == "__main__":
    main()
