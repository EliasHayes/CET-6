# -*- coding: utf-8 -*-
"""修复 2023-06-2：补答案、拆段落、补 Q50、清理串行噪声、重建 keys。"""
import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

PID = '2023-06-2'
path = f'data/papers/{PID}.json'
p = json.load(open(path, encoding='utf-8'))

# ---------- 1. listening ----------
ans_list = {1: 'D', 7: 'D', 11: 'B', 12: 'C', 13: 'B', 20: 'D', 25: 'C'}
q11_opts = [
    'Help them take up these sports when they are more mature.',
    'Let them participate in some less risky outdoor activities.',
    'Ask them to try some forms of indoor sports.',
    'Introduce them to these sports step by step.',
]
for q in p['listening']['questions']:
    no = q['no']
    if no in ans_list:
        q['answer'] = ans_list[no]
    if no == 4:
        q['options'][1] = 'Philosophy.'
    if no == 11:
        q['options'] = q11_opts
    if no == 10:
        q['options'][3] = 'They deprive kids of the opportunity to develop team spirit.'
    if no == 25:
        q['options'][3] = 'Why fresh water is so important for human survival.'

# ---------- 2. cloze ----------
cloze_ans = {'26': 'H', '27': 'I', '28': 'J', '29': 'A', '30': 'K',
             '31': 'M', '32': 'G', '33': 'N', '34': 'E', '35': 'B'}
p['reading']['banked_cloze']['answers'] = cloze_ans

# ---------- 3. paragraph matching ----------
pm = p['reading']['paragraph_matching']
paras = pm['paragraphs']
h_text = paras[7]['text']
i1 = h_text.find('Bach, who sees')
i2 = h_text.find('The treatment for perfectionism')
i3 = h_text.find('Brustein likes to get')
assert paras[7]['label'] == 'H' and 0 < i1 < i2 < i3
new_paras = paras[:7] + [
    {'label': 'H', 'text': h_text[:i1].strip()},
    {'label': 'I', 'text': h_text[i1:i2].strip()},
    {'label': 'J', 'text': h_text[i2:i3].strip()},
    {'label': 'K', 'text': h_text[i3:].strip()},
]
pm['paragraphs'] = new_paras
m_ans = {36: 'E', 37: 'A', 38: 'F', 39: 'C', 40: 'H',
         41: 'B', 42: 'I', 43: 'E', 44: 'K', 45: 'G'}
for q in pm['questions']:
    q['answer'] = m_ans[q['no']]

# ---------- 4. careful reading ----------
cr = p['reading']['careful_reading']
p1 = cr['passages'][0]
q49 = [q for q in p1['questions'] if q['no'] == 49][0]
q49['options'][3] = 'It is literally limited to children.'
if not any(q['no'] == 50 for q in p1['questions']):
    p1['questions'].append({
        'no': 50,
        'stem': "What is the opponents' argument against a complete ban on advertising to young children?",
        'options': [
            'It would deprive them of the chance to learn about products.',
            'It would render them unable to carve out unique identities.',
            'It would breach their freedom as would-be consumers.',
            'It would violate the rights endowed upon advertisers.',
        ],
        'answer': 'D',
    })
p2 = cr['passages'][1]
q55 = [q for q in p2['questions'] if q['no'] == 55][0]
q55['options'][3] = 'They may become counterproductive in the long run.'

# ---------- 5. translation 尾部噪声 ----------
tz = p['translation'].get('source_zh', '')
tz = re.sub(r'[\ufffd?？\s]+$', '', tz).strip()
p['translation']['source_zh'] = tz

# ---------- 6. keys 重建 ----------
keys = {}
for q in p['listening']['questions']:
    if q.get('answer'):
        keys[str(q['no'])] = q['answer']
for k, v in cloze_ans.items():
    keys[k] = v
for q in pm['questions']:
    keys[str(q['no'])] = q['answer']
for ps in cr['passages']:
    for q in ps['questions']:
        keys[str(q['no'])] = q['answer']
p['keys'] = {str(i): keys[str(i)] for i in range(1, 56) if str(i) in keys}

json.dump(p, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('keys', len(p['keys']), 'paras', [x['label'] for x in pm['paragraphs']])
print('p1 qs', [q['no'] for q in p1['questions']])
