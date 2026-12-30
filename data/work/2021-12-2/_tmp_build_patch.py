# -*- coding: utf-8 -*-
"""构建 data/work/2021-12-2/patch.json"""
import json, re, sys, os
sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'D:\allproject\trae\CET-6'
PAPER = os.path.join(ROOT, 'data', 'papers', '2021-12-2.json')
DUMP = os.path.join(ROOT, 'data', 'work', '2021-12-2', '_paras_dump.json')
OUT = os.path.join(ROOT, 'data', 'work', '2021-12-2', 'patch.json')

paper = json.load(open(PAPER, encoding='utf-8'))

# ======================= listening =======================
ANS = {
    1: 'A', 2: 'B', 3: 'D', 4: 'A', 5: 'D', 6: 'A', 7: 'C', 8: 'B',
    9: 'C', 10: 'B', 11: 'B', 12: 'C', 13: 'D', 14: 'B', 15: 'A',
    16: 'C', 17: 'D', 18: 'A', 19: 'D', 20: 'C', 21: 'A',
    22: 'A', 23: 'D', 24: 'C', 25: 'B',
}
OPTS = {
    11: [
        'To make up for their natural absence of vision.',
        'To adapt themselves to a particular lifestyle.',
        'To facilitate their travel over long distances.',
        'To survive in the ever-changing weather.',
    ],
    25: [
        'Rapid transition to become a food exporter.',
        'Substantial funding in agricultural research.',
        'Quick rise to become a leading grain producer.',
        'Assumption of humanitarian responsibilities.',
    ],
}
qs = []
for q in paper['listening']['questions']:
    no = q['no']
    opts = list(q['options'])
    if no == 4:
        opts[3] = 'It would force poor people to change their diet.'
    if no == 10:
        opts[3] = 'By means of vision and smell.'
    if no in OPTS:
        opts = list(OPTS[no])
    qs.append({'no': no, 'section': q['section'], 'options': opts, 'answer': ANS[no]})

listening = {'questions': qs}

# ======================= cloze =======================
bc = paper['reading']['banked_cloze']
passage = bc['passage']
passage = passage.replace('Questions ___26___to 35 are based on the following passage. ', '')
passage = passage.replace(' and 26_ with', ' and ___26___ with')
passage = passage.replace('____28___', '___28___')
passage = passage.replace('____31___', '___31___')
blanks = re.findall(r'___(\d+)___', passage)
assert sorted(blanks, key=int) == [str(i) for i in range(26, 36)], blanks

bank = [dict(w) for w in bc['word_bank']]
for w in bank:
    if w['key'] == 'F' and not w['word']:
        w['word'] = 'fond'
cloze = {
    'passage': passage,
    'word_bank': bank,
    'answers': {'26': 'B', '27': 'D', '28': 'O', '29': 'A', '30': 'I',
                '31': 'E', '32': 'G', '33': 'J', '34': 'M', '35': 'F'},
}

# ======================= paragraph matching =======================
paras = json.load(open(DUMP, encoding='utf-8'))
paragraphs = []
for label, txt in paras:
    txt = txt.replace('after- school', 'after-school')
    paragraphs.append({'label': label, 'text': txt})

MATCH_ANS = {36: 'E', 37: 'N', 38: 'C', 39: 'G', 40: 'O',
             41: 'H', 42: 'D', 43: 'J', 44: 'F', 45: 'I'}
stmts = []
for s in paper['reading']['paragraph_matching']['questions']:
    stmts.append({'no': s['no'], 'statement': s['statement'], 'answer': MATCH_ANS[s['no']]})
matching = {'paragraphs': paragraphs, 'questions': stmts}

# ======================= careful reading =======================
CAREFUL_ANS = {46: 'A', 47: 'D', 48: 'D', 49: 'C', 50: 'B',
               51: 'B', 52: 'B', 53: 'D', 54: 'C', 55: 'A'}
passages = []
for ps in paper['reading']['careful_reading']['passages']:
    nq = []
    for q in ps['questions']:
        opts = list(q['options'])
        if q['no'] == 55:
            opts[3] = "Thosewhoknow howto satisfytheiremployees'needs."
        nq.append({'no': q['no'], 'stem': q['stem'], 'options': opts, 'answer': CAREFUL_ANS[q['no']]})
    passages.append({'id': ps['id'], 'text': ps['text'], 'questions': nq})
careful = {'passages': passages}

reading = {'banked_cloze': cloze, 'paragraph_matching': matching, 'careful_reading': careful}

# ======================= keys =======================
keys = {}
for n in range(1, 26):
    keys[str(n)] = ANS[n]
for n in range(26, 36):
    keys[str(n)] = cloze['answers'][str(n)]
for n in range(36, 46):
    keys[str(n)] = MATCH_ANS[n]
for n in range(46, 56):
    keys[str(n)] = CAREFUL_ANS[n]

patch = {'listening': listening, 'reading': reading, 'keys': keys}
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print('written', OUT, os.path.getsize(OUT))
print('keys:', json.dumps(keys, ensure_ascii=False))
