# -*- coding: utf-8 -*-
"""修正 2022-12-2 选词填空 26/27/28 答案（依据答案册：26 B appropriate、27 D competitive、28 A aesthetic）。"""
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\allproject\trae\CET-6'
p = f'{ROOT}/data/papers/2022-12-2.json'
j = json.load(open(p, encoding='utf-8'))
bc = j['reading']['banked_cloze']
bc['answers']['26'] = 'B'
bc['answers']['27'] = 'D'
bc['answers']['28'] = 'A'
for k in ['26', '27', '28']:
    j['keys'][k] = bc['answers'][k]
json.dump(j, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('bc', bc['answers'])
print('keys 26-28', j['keys']['26'], j['keys']['27'], j['keys']['28'])
