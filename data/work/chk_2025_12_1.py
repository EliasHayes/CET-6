# -*- coding: utf-8 -*-
"""自查：ev 长度 40~160、a 长度 80~180、a 中引用的正确选项字母与 paper.answer 一致。"""
import json, re, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = r"D:\allproject\trae\CET-6"
paper = json.load(open(ROOT + r"\data\papers\2025-12-1.json", encoding="utf-8"))
keys = paper["keys"]
ans = {}
for q in paper["listening"]["questions"]:
    ans[int(q["no"])] = q["answer"]
for q in paper["reading"]["paragraph_matching"]["questions"]:
    ans[int(q["no"])] = q["answer"]
for ps in paper["reading"]["careful_reading"]["passages"]:
    for q in ps["questions"]:
        ans[int(q["no"])] = q["answer"]
for k, v in paper["reading"]["banked_cloze"]["answers"].items():
    ans[int(k)] = v

items = []
for part in ("listening", "reading"):
    items += json.load(open(ROOT + r"\data\analysis\2025-12-1_%s.json" % part, encoding="utf-8"))

bad = 0
for it in items:
    no = int(it["no"])
    ev, a = it["ev"], it["a"]
    if not (40 <= len(ev) <= 160):
        print("! ev 长度 %d 第 %d 题: %s" % (len(ev), no, ev[:50])); bad += 1
    if not (80 <= len(a) <= 180):
        print("! a 长度 %d 第 %d 题" % (len(a), no)); bad += 1
    if no >= 26 and no <= 35:
        if "___%d___" % no not in ev:
            print("! 第 %d 题 ev 缺空位标记" % no); bad += 1
        continue
    if 36 <= no <= 45:
        # 段落匹配：a 中首个提到的段落字母必须等于答案段，且不得把别的段说成答案段
        segs_letters = re.findall(r"([A-P])\s?段", a)
        exp = ans[no]
        if not segs_letters or segs_letters[0] != exp:
            print("! 第 %d 题 答案段 %s，a 中段落字母 %s" % (no, exp, segs_letters)); bad += 1
        for L in "ABCDEFGHIJKLMNOP":
            if L == exp:
                continue
            for m in re.finditer(L + r"\s?段", a):
                s2 = a[max(0, m.start() - 12):m.start() + 20]
                if re.search(r"(对应|定位到|出自|答案为)", s2) and ("对应" + L) in a or re.search(r"(对应|定位到)\s?" + L + r"\s?段", a):
                    print("! 第 %d 题 干扰段 %s 被说成答案段: %s" % (no, L, s2)); bad += 1
        continue
    # 选项字母一致性
    firsts = re.findall(r"([ABCD])\s?项", a)
    claim = re.findall(r"([ABCD])\s?项[^。；]{0,30}?(?:正确|同义转述|原词复现|原词|与原句一致|与原文一致|对应|符合|准确|概括|为原句)", a)
    exp = ans[no]
    ok = (firsts and firsts[0] == exp) or (claim and claim[0] == exp)
    if not ok:
        print("! 第 %d 题 答案 %s，a 中字母 %s / 判定 %s" % (no, exp, firsts, claim)); bad += 1
    # 是否误把干扰项说成正确
    for L in "ABCD":
        if L == exp:
            continue
        for m in re.finditer(L + r"\s?项", a):
            seg = a[m.start():m.start() + 40]
            if re.search(r"(正确|为正确答案)", seg):
                print("! 第 %d 题 干扰项 %s 被写成正确: %s" % (no, L, seg)); bad += 1

print("entries", len(items), "问题", bad)
print("OK" if bad == 0 else "NEED FIX")
