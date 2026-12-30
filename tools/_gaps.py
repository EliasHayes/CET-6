# -*- coding: utf-8 -*-
import json, os, sys, glob
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\allproject\trae\CET-6'
papers = sorted(os.path.basename(p)[:-5] for p in glob.glob(f'{ROOT}/data/papers/*.json'))
wt, nonwt = [], []
for pid in papers:
    j = json.load(open(f'{ROOT}/data/papers/{pid}.json', encoding='utf-8'))
    (wt if j.get('kind') == 'writing_translation' else nonwt).append(pid)
print('total', len(papers), 'wt', len(wt), 'nonwt', len(nonwt))
no_ex = [p for p in papers if not os.path.exists(f'{ROOT}/data/extras/{p}.json')]
print('缺 extras:', len(no_ex), no_ex)
no_rd = [p for p in nonwt if not os.path.exists(f'{ROOT}/data/analysis/{p}_reading.json')]
print('缺 reading 解析:', len(no_rd), no_rd)
no_ls = []
for p in nonwt:
    j = json.load(open(f'{ROOT}/data/papers/{p}.json', encoding='utf-8'))
    if j['listening']['questions'] and not os.path.exists(f'{ROOT}/data/analysis/{p}_listening.json'):
        no_ls.append(p)
print('缺 listening 解析:', len(no_ls), no_ls)
