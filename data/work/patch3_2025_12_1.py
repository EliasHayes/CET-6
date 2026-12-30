# -*- coding: utf-8 -*-
import io

p = r"D:\allproject\trae\CET-6\data\work\gen_2025_12_1.py"
s = io.open(p, encoding="utf-8").read()

reps = [
 ("同义。D 段讲自动化不可避免，H 段说机器人功能有限。",
  "同义。D、H 两段均与题干不吻合。"),
 ("boost delivery 与 due to robot delivery 同义。N 段说岗位会变化但不一定减少，方向相反。",
  "boost delivery 与 due to robot delivery 同义。N 段说岗位会变化但不一定减少。"),
 ("题干\u201c人工智能与机器人专家认为顶尖机器人厨师还要很久才出现\u201d对应 G 段第二句：AI 与机器人学教授 Noel Sharkey 说 a very long time before we see a five-star robot-chef，与 quite some time before a master robot-chef appears 同义。H 段说 Moley 已能按程序做菜，方向相反。",
  "题干\u201c顶尖机器人厨师还要很久才出现\u201d对应 G 段第二句：AI 与机器人学教授 Noel Sharkey 说 a very long time before we see a five-star robot-chef，与 quite some time before a master robot-chef appears 同义。H 段说 Moley 已能按程序做菜，方向相反。"),
]

for a, b in reps:
    n = s.count(a)
    if n != 1:
        print("MISS(%d):" % n, a[:50]); continue
    s = s.replace(a, b)

io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("patched3")
