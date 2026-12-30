# -*- coding: utf-8 -*-
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\allproject\trae\CET-6'
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import build_analysis, json
problems = []
out = build_analysis.build(build_analysis.all_pids(), problems)
print('problems:', len(problems))
for p in problems:
    print(' ', p)
print('--- counts ---')
for pid in sorted(out):
    n = len(out[pid])
    if n not in (30, 55):
        print('ODD', pid, n)
