# -*- coding: utf-8 -*-
"""为无听力但已完成阅读解析的套题补空 listening 解析文件（[]）。"""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'data', 'analysis')
made = []
for pid in sorted(x[:-len('_reading.json')] for x in os.listdir(A) if x.endswith('_reading.json')):
    lp = os.path.join(A, pid + '_listening.json')
    if os.path.exists(lp):
        continue
    p = json.load(open(os.path.join(ROOT, 'data', 'papers', pid + '.json'), encoding='utf-8'))
    if p.get('listening', {}).get('questions'):
        continue
    open(lp, 'w', encoding='utf-8').write('[]\n')
    made.append(pid)
print('created', len(made), made)
