# -*- coding: utf-8 -*-
"""修正 2020-07-1 的答案（原卷末尾【参考答案】块中 cloze 4 处、matching 3 处与答案册/语义矛盾，
以逐题解析定位句为准）。"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pid = '2020-07-1'
fp = os.path.join(ROOT, 'data', 'papers', pid + '.json')
p = json.load(open(fp, encoding='utf-8'))

bc = p['reading']['banked_cloze']
new_bc = {'26': 'G', '27': 'B', '28': 'M', '29': 'K', '30': 'C', '31': 'F', '32': 'E', '33': 'D', '34': 'O', '35': 'A'}
assert len(set(new_bc.values())) == 10
bc['answers'] = new_bc

pm = p['reading']['paragraph_matching']
new_pm = {36: 'C', 37: 'J', 38: 'F', 39: 'A', 40: 'G', 41: 'E', 42: 'M', 43: 'H', 44: 'B', 45: 'L'}
assert len(set(new_pm.values())) == 10
labels = [x['label'] for x in pm['paragraphs']]
for q in pm['questions']:
    no = int(q['no'])
    if no in new_pm:
        assert new_pm[no] in labels
        q['answer'] = new_pm[no]

keys = {}
for q in (p.get('listening', {}).get('questions') or []):
    keys[str(q['no'])] = q['answer']
keys.update(new_bc)
keys.update({str(k): v for k, v in new_pm.items()})
for ps in p['reading']['careful_reading']['passages']:
    for q in ps['questions']:
        keys[str(q['no'])] = q['answer']
p['keys'] = keys

json.dump(p, open(fp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('patched', pid, 'keys', len(keys))
