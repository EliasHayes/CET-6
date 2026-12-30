# -*- coding: utf-8 -*-
import json, sys, copy
sys.stdout.reconfigure(encoding='utf-8')

PAPER = 'data/papers/2019-06-1.json'
OUT = 'data/work/2019-06-1/patch.json'
d = json.load(open(PAPER, encoding='utf-8'))

patch = {}

# ---- listening: fill Q1 answer (答案册 答案详解 1.【答案】D) ----
lq = copy.deepcopy(d['listening']['questions'])
assert len(lq) == 25, len(lq)
for q in lq:
    if q['no'] == 1:
        assert q['answer'] == ''
        q['answer'] = 'D'
patch['listening'] = {'questions': lq}

# ---- paragraph matching: 40=K, 42=L, 43=G ----
pm = copy.deepcopy(d['reading']['paragraph_matching'])
fix_pm = {40: 'K', 42: 'L', 43: 'G'}
for q in pm['questions']:
    if q['no'] in fix_pm:
        assert q['answer'] == '', q
        q['answer'] = fix_pm[q['no']]
labels = [p['label'] for p in pm['paragraphs']]
for q in pm['questions']:
    assert q['answer'] in labels, q

# ---- careful reading: Q48=B, Q49 A, Q52 A, Q55 D 去除 OCR 噪声 ----
cr = copy.deepcopy(d['reading']['careful_reading'])
for p in cr['passages']:
    for q in p['questions']:
        if q['no'] == 48:
            assert q['answer'] == ''
            q['answer'] = 'B'
        if q['no'] == 49:
            assert q['options'][0] == ''
            q['options'][0] = 'They feel uncomfortable when engaging in social interactions.'
        if q['no'] == 52:
            assert q['options'][0] == ''
            q['options'][0] = "Google's experimental driverless cars require little human intervention."
        if q['no'] == 55:
            q['options'][3] = 'By providing value with our creativity.'

patch['reading'] = {'paragraph_matching': pm, 'careful_reading': cr}

# ---- keys ----
patch['keys'] = {'1': 'D', '40': 'K', '42': 'L', '43': 'G', '48': 'B'}

json.dump(patch, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('written', OUT)
print('listening Q1:', lq[0])
for p in cr['passages']:
    for q in p['questions']:
        if q['no'] in (48, 49, 52, 55):
            print(q['no'], q['options'], q['answer'])
