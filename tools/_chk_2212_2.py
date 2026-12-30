# -*- coding: utf-8 -*-
import json, sys, re
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\allproject\trae\CET-6'
pid = '2022-12-2'
j = json.load(open(f'{ROOT}/data/papers/{pid}.json', encoding='utf-8'))
print('bc answers:', j['reading']['banked_cloze']['answers'])
print('cloze bank:', j['reading']['banked_cloze'].get('bank'))
pas = j['reading']['banked_cloze']['passage']
print('--- passage ---')
print(pas[:1500])
print('--- ls23 ---')
q = [x for x in j['listening']['questions'] if x['no'] == 23][0]
print(json.dumps(q, ensure_ascii=False, indent=1))
