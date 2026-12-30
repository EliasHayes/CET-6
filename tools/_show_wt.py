# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\allproject\trae\CET-6'
for pid in ['2020-09-3', '2023-03-2']:
    j = json.load(open(f'{ROOT}/data/papers/{pid}.json', encoding='utf-8'))
    print('=' * 20, pid, list(j.keys()))
    print('kind', j.get('kind'))
    for k in ['translation', 'writing', 'listening', 'reading']:
        if k in j:
            v = j[k]
            print(' ', k, json.dumps(v, ensure_ascii=False)[:600])
