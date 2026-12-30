# -*- coding: utf-8 -*-
"""自查：a 字段引用的答案字母是否与 data/papers/<pid>.json 的 answer 一致。"""
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

PID = '2026-06-1'
paper = json.load(open('data/papers/%s.json' % PID, encoding='utf-8'))
ans = {}
for q in paper['listening']['questions']:
    ans[int(q['no'])] = q['answer']
for q in paper['reading']['paragraph_matching']['questions']:
    ans[int(q['no'])] = q['answer']
for k, v in paper['reading']['banked_cloze']['answers'].items():
    ans[int(k)] = v
for ps in paper['reading']['careful_reading']['passages']:
    for q in ps['questions']:
        ans[int(q['no'])] = q['answer']
# keys 兜底
for k, v in paper['keys'].items():
    ans.setdefault(int(k), v)
    if ans[int(k)] != v:
        print('!! keys 与 answer 冲突: 第 %s 题 answer=%s keys=%s' % (k, ans[int(k)], v))

items = {}
for part in ('listening', 'reading'):
    for it in json.load(open('data/analysis/%s_%s.json' % (PID, part), encoding='utf-8')):
        items[int(it['no'])] = it

bad = 0
for no in sorted(ans):
    A = ans[no]
    a = items[no]['a']
    if no <= 25 or no >= 46:
        hits = re.findall(r'([ABCD])\s*项', a)
        ok = bool(hits) and hits[0] == A
        if not ok:
            print('✗ 第 %d 题 answer=%s，a 中首个“X 项”=%s' % (no, A, hits[:3]))
            bad += 1
    elif 26 <= no <= 35:
        # 选词填空：答案字母应紧邻答案词出现（如 “J) impose”）
        m = re.search(r'([A-O])\)\s*([a-z]+)', a)
        ok = bool(m) and m.group(1) == A
        if not ok:
            print('✗ 第 %d 题 answer=%s，a 中首个词形引用=%s' % (no, A, m.group(0) if m else None))
            bad += 1
    else:
        m = re.match(r'\s*([A-M])\s*段', a)
        ok = bool(m) and m.group(1) == A
        if not ok:
            print('✗ 第 %d 题 answer=%s，a 开头引用=%s' % (no, A, a[:12]))
            bad += 1
print('自查完成：%d 题，问题 %d 处' % (len(ans), bad))
