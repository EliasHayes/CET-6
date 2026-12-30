# -*- coding: utf-8 -*-
"""构建 2020-09-1 的 patch.json（基于现有 papers 文件 + raw 答案册/试卷核对结果）。"""
import json, sys, os

sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\allproject\trae\CET-6'
PID = '2020-09-1'
paper = json.load(open(os.path.join(ROOT, 'data', 'papers', PID + '.json'), encoding='utf-8'))

# ---------------- listening ----------------
opts = {
    3: ['A better understanding of a subject.',
        'A stronger will to meet challenges.',
        'A broader knowledge of related fields.',
        'A closer relationship with young people.'],
    4: ['By applying the latest research methods.',
        'By making full use of the existing data.',
        'By building upon previous discoveries.',
        'By utilizing more powerful computers.'],
    22: ['Few people can identify its texture.',
         'Few people can describe it precisely.',
         'Its real value is open to interpretation.',
         'Its importance is often over-estimated.'],
    23: ['It has never seen any change.',
         'It has much to do with color.',
         'It is a well-protected government secret.',
         'It is a subject of study by many forgers.'],
    24: ['People had little faith in paper money.',
         'They could last longer in circulation.',
         'It predicted their value would increase.',
         'They were more difficult to counterfeit.'],
    25: ['The stabilization of the dollar value.',
         'The issuing of government securities.',
         'A gold standard for American currency.',
         'A steady appreciation of the U.S. dollar.'],
}
ans = {12: 'A', 13: 'D', 14: 'C', 15: 'B', 16: 'A'}

lq = paper['listening']['questions']
for q in lq:
    n = q['no']
    if n in opts:
        q['options'] = opts[n]
    if n in ans:
        q['answer'] = ans[n]

# ---------------- banked cloze ----------------
paper['reading']['banked_cloze']['answers'] = {
    "26": "L", "27": "C", "28": "H", "29": "B", "30": "E",
    "31": "J", "32": "F", "33": "N", "34": "K", "35": "A",
}

# ---------------- paragraph matching ----------------
paras = paper['reading']['paragraph_matching']['paragraphs']
# N 段里混入了 O)、P) 两段，需拆分
merged = paras[-1]
assert merged['label'] == 'N'
txt = merged['text']
i_o = txt.find('0) One theme')
i_p = txt.find('P) A review of studies')
assert i_o > 0 and i_p > i_o
n_text = txt[:i_o].rstrip()
o_text = txt[i_o + len('0) '):i_p].rstrip()
p_text = txt[i_p + len('P) '):].strip()
paras[-1] = {'label': 'N', 'text': n_text}
paras.append({'label': 'O', 'text': o_text})
paras.append({'label': 'P', 'text': p_text})

mq = paper['reading']['paragraph_matching']['questions']
for q in mq:
    if q['no'] == 41:
        q['answer'] = 'E'
    if q['no'] == 43:
        q['answer'] = 'P'

# ---------------- careful reading ----------------
cr = paper['reading']['careful_reading']['passages']
for p in cr:
    for q in p['questions']:
        if q['no'] == 48:
            q['answer'] = 'B'
        if q['no'] == 52:
            q['answer'] = 'D'
        if q['no'] == 54:
            q['answer'] = 'D'
        if q['no'] == 55:
            q['answer'] = 'C'
        # 清理选项末尾混入的版面文字
        q['options'] = [o.replace(' Part N', '').strip() for o in q['options']]

# ---------------- keys ----------------
keys = {}
for q in lq:
    keys[str(q['no'])] = q['answer']
bc = paper['reading']['banked_cloze']['answers']
for k, v in bc.items():
    keys[k] = v
for q in mq:
    keys[str(q['no'])] = q['answer']
for p in cr:
    for q in p['questions']:
        keys[str(q['no'])] = q['answer']

patch = {
    'listening': {'questions': lq},
    'reading': {
        'banked_cloze': paper['reading']['banked_cloze'],
        'paragraph_matching': paper['reading']['paragraph_matching'],
        'careful_reading': paper['reading']['careful_reading'],
    },
    'keys': keys,
}

out = os.path.join(ROOT, 'data', 'work', PID, 'patch.json')
with open(out, 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print('patch written:', out)
print('keys count', len(keys))
print(json.dumps(keys, ensure_ascii=False))
print('paras', [p['label'] for p in paras], [len(p['text']) for p in paras])
