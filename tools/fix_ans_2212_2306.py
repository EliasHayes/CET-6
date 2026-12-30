# -*- coding: utf-8 -*-
"""修正 2022-12-3 段落匹配 3 题、2023-06-2 10 题答案（依据答案册），并清理 2023-06-2 解析里的复核提示。"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\allproject\trae\CET-6'

def fix_paper(pid, newans):
    p = f'{ROOT}/data/papers/{pid}.json'
    j = json.load(open(p, encoding='utf-8'))
    # 段落匹配
    pm = j['reading']['paragraph_matching']
    for q in pm['questions']:
        if q['no'] in newans and isinstance(newans[q['no']], str) and newans[q['no']].isalpha():
            q['answer'] = newans[q['no']]
    # 听力
    for q in j['listening']['questions']:
        if q['no'] in newans and isinstance(newans[q['no']], str) and newans[q['no']].isalpha():
            q['answer'] = newans[q['no']]
    # 仔细阅读
    for pg in j['reading']['careful_reading']['passages']:
        for q in pg['questions']:
            if q['no'] in newans and isinstance(newans[q['no']], str) and newans[q['no']].isalpha():
                q['answer'] = newans[q['no']]
    # keys
    for k, v in newans.items():
        if isinstance(v, str) and v.isalpha():
            j['keys'][str(k)] = v
    json.dump(j, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('fixed', pid, {k: v for k, v in newans.items() if isinstance(v, str) and v.isalpha()})

fix_paper('2022-12-3', {37: 'L', 40: 'D', 44: 'K'})
fix_paper('2023-06-2', {2: 'A', 3: 'B', 5: 'C', 8: 'B', 14: 'A', 18: 'A', 21: 'B', 22: 'D', 24: 'A', 48: 'A'})

# 清理 2023-06-2 解析中的“本套 keys…”复核提示
bad = {2, 3, 5, 8, 14, 18, 21, 22, 24, 48}
for part in ['listening', 'reading']:
    fp = f'{ROOT}/data/analysis/2023-06-2_{part}.json'
    items = json.load(open(fp, encoding='utf-8'))
    for it in items:
        if it['no'] in bad and '本套 keys' in it['a']:
            it['a'] = it['a'].split('本套 keys')[0].rstrip('。， ')
            if not it['a'].endswith('。'):
                it['a'] += '。'
            print('trim', it['no'], len(it['a']), it['a'][-40:])
    json.dump(items, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
