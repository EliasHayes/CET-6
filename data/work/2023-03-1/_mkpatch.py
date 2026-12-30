# -*- coding: utf-8 -*-
import json, re, sys
sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'D:\allproject\trae\CET-6'
d = json.load(open(ROOT + r'\data\papers\2023-03-1.json', encoding='utf-8'))
paras = json.load(open(ROOT + r'\data\work\2023-03-1\_paras.json', encoding='utf-8'))

LIS = {1:'B',2:'C',3:'A',4:'B',5:'A',6:'D',7:'D',8:'C',9:'C',10:'A',
       11:'D',12:'D',13:'A',14:'C',15:'B',16:'C',17:'B',18:'D',19:'C',20:'A',
       21:'B',22:'A',23:'D',24:'A',25:'B'}
CLOZE = {'26':'K','27':'G','28':'L','29':'H','30':'B','31':'J','32':'A','33':'I','34':'N','35':'D'}
MATCH = {36:'D',37:'G',38:'C',39:'E',40:'H',41:'K',42:'F',43:'M',44:'B',45:'J'}
CARE = {46:'A',47:'C',48:'A',49:'B',50:'C',51:'A',52:'D',53:'B',54:'C',55:'D'}

# ---------- listening ----------
lq = []
for q in d['listening']['questions']:
    no = q['no']
    opts = [o.strip() for o in q['options']]
    # 清理 OCR 尾巴
    opts = [re.sub(r'\s*Part (III|IV)\s*$', '', o).strip() for o in opts]
    opts = [o.replace('carcer', 'career') for o in opts]
    lq.append({'no': no, 'section': q['section'], 'options': opts, 'answer': LIS[no]})
assert len(lq) == 25

# ---------- cloze ----------
passage = d['reading']['banked_cloze']['passage']
# 去掉混入的题干说明
passage = passage.replace('Questions ___26___to 35 are based on the following passage. ', '')
# 把乱掉的下划线统一为 ___n___
passage = re.sub(r'_+\s*(\d{1,2})\s*_+', lambda m: '___%s___' % m.group(1), passage)
# 第 26 空原本写成裸数字
passage = passage.replace('the more likely 26,', 'the more likely ___26___,')
passage = passage.replace('worse sill', 'worse still')
# 残留的下划线碎片
passage = re.sub(r'[-_]\s*(___\d+___)', r'\1', passage)
passage = re.sub(r'(___\d+___)\s*(?=[A-Za-z])', r'\1 ', passage)
passage = re.sub(r'\s+', ' ', passage).strip()
blanks = re.findall(r'___(\d+)___', passage)
assert sorted(blanks, key=int) == [str(i) for i in range(26, 36)], blanks

cloze = {
    'passage': passage,
    'word_bank': d['reading']['banked_cloze']['word_bank'],
    'answers': CLOZE,
}

# ---------- matching ----------
def fix_para(t):
    t = t.replace('s3.6 million', '$3.6 million').replace('s80,000', '$80,000')
    t = t.replace('crowed Bay Area', 'crowded Bay Area')
    return t

mp = [{'label': k, 'text': fix_para(paras[k])} for k in 'ABCDEFGHIJKLM']
mq = []
for s in d['reading']['paragraph_matching']['questions']:
    mq.append({'no': s['no'], 'statement': s['statement'].strip(), 'answer': MATCH[s['no']]})
assert len(mq) == 10 and len(mp) == 13

# ---------- careful ----------
cp = []
for ps in d['reading']['careful_reading']['passages']:
    qs = []
    for q in ps['questions']:
        opts = [re.sub(r'\s*Part (III|IV)\s*$', '', o).strip() for o in q['options']]
        qs.append({'no': q['no'], 'stem': q['stem'].strip(), 'options': opts, 'answer': CARE[q['no']]})
    cp.append({'id': ps['id'], 'text': ps['text'].strip(), 'questions': qs})

# ---------- keys ----------
keys = {}
for n in range(1, 26):
    keys[str(n)] = LIS[n]
for n in range(26, 36):
    keys[str(n)] = CLOZE[str(n)]
for n in range(36, 46):
    keys[str(n)] = MATCH[n]
for n in range(46, 56):
    keys[str(n)] = CARE[n]

patch = {
    'listening': {'questions': lq},
    'reading': {
        'banked_cloze': cloze,
        'paragraph_matching': {'paragraphs': mp, 'questions': mq},
        'careful_reading': {'passages': cp},
    },
    'keys': keys,
}
with open(ROOT + r'\data\work\2023-03-1\patch.json', 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print('patch written')
print('keys count', len(keys))
print('cloze passage head:', passage[:200])
print('Q55 opts', cp[1]['questions'][4]['options'])
