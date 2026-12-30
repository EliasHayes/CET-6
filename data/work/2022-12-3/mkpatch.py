# -*- coding: utf-8 -*-
import sys, json, copy
sys.stdout.reconfigure(encoding='utf-8')

P = r'D:\allproject\trae\CET-6\data\papers\2022-12-3.json'
OUT = r'D:\allproject\trae\CET-6\data\work\2022-12-3\patch.json'

paper = json.load(open(P, encoding='utf-8'))
bc = copy.deepcopy(paper['reading']['banked_cloze'])
cr = copy.deepcopy(paper['reading']['careful_reading'])

# ---- banked cloze answers from data/raw/2022-12-3_ans.txt (答案详解 26~35) ----
cloze_ans = {"26": "K", "27": "A", "28": "L", "29": "B", "30": "N",
             "31": "M", "32": "I", "33": "F", "34": "J", "35": "C"}
bc['answers'] = cloze_ans

# ---- careful reading answers from 答案详解 46~55 ----
careful_ans = {46: "A", 47: "B", 48: "C", 49: "B", 50: "D",
               51: "B", 52: "A", 53: "A", 54: "D", 55: "C"}
for p in cr['passages']:
    for q in p['questions']:
        q['answer'] = careful_ans[q['no']]
        # 清理 OCR 噪声：Q55 D 选项末尾混入下一节标题 "Part IV"
        if q['no'] == 55:
            q['options'] = [o.replace(' Part IV', '').rstrip() for o in q['options']]

# ---- keys 26~55 ----
old_keys = paper['keys']
keys = {}
for n in range(26, 36):
    keys[str(n)] = cloze_ans[str(n)]
for n in range(36, 46):
    keys[str(n)] = old_keys[str(n)]
for n in range(46, 56):
    keys[str(n)] = careful_ans[n]

patch = {
    "reading": {"banked_cloze": bc, "careful_reading": cr},
    "keys": keys,
}
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print('patch written')
print(json.dumps(keys, ensure_ascii=False))
print('cloze letters distinct:', len(set(cloze_ans.values())) == 10)
