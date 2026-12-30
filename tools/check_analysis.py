# -*- coding: utf-8 -*-
"""自检某套题的逐题解析文件（data/analysis/<pid>_*.json）。

用法: python tools/check_analysis.py 2024-06-1
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from build_analysis import locate


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pid = sys.argv[1]
    paper = json.load(open(os.path.join(ROOT, "data", "papers", pid + ".json"), encoding="utf-8"))
    jt = os.path.join(ROOT, "data", "jingting", pid + ".json")
    segs = json.load(open(jt, encoding="utf-8"))["segments"] if os.path.exists(jt) else []
    bad = 0

    def load(part):
        p = os.path.join(ROOT, "data", "analysis", "%s_%s.json" % (pid, part))
        if not os.path.exists(p):
            return None
        return {int(x["no"]): x for x in json.load(open(p, encoding="utf-8"))}

    lis = load("listening")
    rd = load("reading")
    qs = paper.get("listening", {}).get("questions") or []

    if qs:
        if lis is None:
            print("✗ 缺 listening 解析文件")
            bad += 1
        else:
            for q in qs:
                no = int(q["no"])
                it = lis.get(no)
                if not it:
                    print("✗ 听力第 %d 题无解析" % no); bad += 1; continue
                if len(it.get("a", "")) < 30:
                    print("✗ 听力第 %d 题 a 太短" % no); bad += 1
                if segs:
                    if not any(locate(s.get("en", ""), it.get("ev", "")) for s in segs):
                        print("✗ 听力第 %d 题 ev 未定位: %s" % (no, it.get("ev", "")[:60])); bad += 1
                elif it.get("ev"):
                    print("! 听力第 %d 题 本套无 jingting，ev 应为空串" % no); bad += 1

    if rd is None:
        print("✗ 缺 reading 解析文件"); bad += 1
        return
    bc = paper["reading"]["banked_cloze"]
    for no in range(26, 36):
        it = rd.get(no)
        if not it:
            print("✗ 第 %d 题无解析" % no); bad += 1; continue
        if not locate(bc["passage"], it.get("ev", "")):
            print("✗ 第 %d 题 ev 未定位: %s" % (no, it.get("ev", "")[:60])); bad += 1
        if len(it.get("a", "")) < 30:
            print("✗ 第 %d 题 a 太短" % no); bad += 1
    paras = paper["reading"]["paragraph_matching"]["paragraphs"]
    for q in paper["reading"]["paragraph_matching"]["questions"]:
        no = int(q["no"])
        it = rd.get(no)
        if not it:
            print("✗ 第 %d 题无解析" % no); bad += 1; continue
        hit = [p["label"] for p in paras if locate(p["text"], it.get("ev", ""))]
        if not hit:
            print("✗ 第 %d 题 ev 未定位: %s" % (no, it.get("ev", "")[:60])); bad += 1
        elif q["answer"] not in hit:
            print("! 第 %d 题 ev 落在段落 %s，但答案段落是 %s" % (no, hit, q["answer"])); bad += 1
    for ps in paper["reading"]["careful_reading"]["passages"]:
        for q in ps["questions"]:
            no = int(q["no"])
            it = rd.get(no)
            if not it:
                print("✗ 第 %d 题无解析" % no); bad += 1; continue
            if not locate(ps["text"], it.get("ev", "")):
                print("✗ 第 %d 题 ev 未定位: %s" % (no, it.get("ev", "")[:60])); bad += 1
            if len(it.get("a", "")) < 30:
                print("✗ 第 %d 题 a 太短" % no); bad += 1

    ex = os.path.join(ROOT, "data", "extras", pid + ".json")
    if not os.path.exists(ex):
        print("✗ 缺 extras 文件"); bad += 1
    else:
        e = json.load(open(ex, encoding="utf-8"))
        if len((e.get("translation", {}).get("reference_en") or "")) < 80:
            print("✗ reference_en 太短"); bad += 1
        w = e.get("writing", {})
        if len((w.get("sample_essay") or "")) < 300:
            print("✗ sample_essay 太短"); bad += 1
        if len(w.get("outline_points") or []) != 3:
            print("✗ outline_points 应为 3 条"); bad += 1
    print("OK" if bad == 0 else "共 %d 处问题" % bad)


if __name__ == "__main__":
    main()
