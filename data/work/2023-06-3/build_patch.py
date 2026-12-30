# -*- coding: utf-8 -*-
"""Build patch.json for paper 2023-06-3 (fix cloze answers / matching paragraphs+answers / careful reading Q50+answers / keys)."""
import json, sys, copy

sys.stdout.reconfigure(encoding='utf-8')

PID = '2023-06-3'
BASE = 'D:/allproject/trae/CET-6'
cur = json.load(open(f'{BASE}/data/papers/{PID}.json', encoding='utf-8'))
reading = copy.deepcopy(cur['reading'])

# ---------- 1. banked cloze answers (from 答案详解 26-35) ----------
cloze_ans = {
    '26': 'L', '27': 'I', '28': 'A', '29': 'K', '30': 'D',
    '31': 'C', '32': 'G', '33': 'E', '34': 'H', '35': 'F',
}
reading['banked_cloze']['answers'] = cloze_ans

# ---------- 2. paragraph matching: split merged blob into H..N ----------
pm = reading['paragraph_matching']
old_paras = {p['label']: p['text'] for p in pm['paragraphs']}
blob = old_paras['H']

markers = [
    ('I', ' Sterling College, in Craftsbury'),
    ('J', ' The average tuition at a small liberal-arts'),
    ('K', ' K) Doing so may not be that difficult'),
    ('L', ' L) The "trick" to making tiny colleges'),
    ('M', " M) I'm a late convert"),
    ('N', ' N) The ultimate justification'),
]
idx = []
for lab, mk in markers:
    i = blob.find(mk)
    assert i > 0, (lab, mk)
    idx.append((lab, i))
assert [i for _, i in idx] == sorted(i for _, i in idx)

parts = {}
parts['H'] = blob[:idx[0][1]].strip()
for n, (lab, i) in enumerate(idx):
    end = idx[n + 1][1] if n + 1 < len(idx) else len(blob)
    txt = blob[i:end].strip()
    if txt.startswith(lab + ')'):
        txt = txt[len(lab) + 1:].strip()
    parts[lab] = txt

# OCR touch-ups (only obvious noise)
def fix(t):
    t = t.replace('very smallfewer than 1o students', 'very small\u2014fewer than 10 students')
    t = t.replace('s30,000', '$30,000').replace('s8,000', '$8,000')
    t = t.replace("there' s an educational", "there's an educational")
    t = t.replace('posh (\u8c6a \u534e\u7684)', 'posh (\u8c6a\u534e\u7684)')
    return t

parts = {k: fix(v) for k, v in parts.items()}
# paragraph I ends with an unclosed quotation
if parts['I'].endswith('good old hard work.'):
    parts['I'] = parts['I'][:-1] + '."'

new_paras = []
for lab in 'ABCDEFGH':
    new_paras.append({'label': lab, 'text': fix(old_paras[lab]) if lab != 'H' else parts['H']})
for lab in 'IJKLMN':
    new_paras.append({'label': lab, 'text': parts[lab]})

# small noise fixes in A..G
def fix2(ps):
    for p in ps:
        t = p['text']
        t = t.replace('Universities with 20, 000 or 30,000', 'Universities with 20,000 or 30,000')
        t = t.replace('another 100 ,000 students', 'another 100,000 students')
        t = t.replace('tiny colleges ask, How can education', 'tiny colleges ask, "How can education')
        t = t.replace('a tiny collegeFlagstaff College', 'a tiny college\u2014Flagstaff College')
        t = t.replace('Deep Springs" "curriculum"', 'Deep Springs\' "curriculum"')
        p['text'] = t
    return ps

new_paras = fix2(new_paras)
pm['paragraphs'] = new_paras

match_ans = {36: 'G', 37: 'D', 38: 'J', 39: 'H', 40: 'B',
             41: 'I', 42: 'C', 43: 'L', 44: 'E', 45: 'N'}
for q in pm['questions']:
    q['answer'] = match_ans[q['no']]

# ---------- 3. careful reading ----------
cr = reading['careful_reading']
p1, p2 = cr['passages'][0], cr['passages'][1]

p1['text'] = p1['text'].replace('nostalgia (\u6000i\u65e5)', 'nostalgia (\u6000\u65e7)')
p1['text'] = p1['text'].replace("they' re responding", "they're responding")
p2['text'] = p2['text'].replace('300, 000', '300,000')
p2['text'] = p2['text'].replace('over-imitatethat is', 'over-imitate\u2014that is')
p2['text'] = p2['text'].replace("We' re not chimpanzees", "We're not chimpanzees")

# --- Passage One questions 46-50 ---
p1_q = {q['no']: q for q in p1['questions']}
q46 = p1_q[46]
q46['options'] = [o.strip() for o in q46['options']]
q46['options'][2] = 'They are all engineered to be enjoyed.'
q46['answer'] = 'A'

q47 = p1_q[47]
q47['answer'] = 'D'

q48 = p1_q[48]
q48['answer'] = 'A'

q49 = p1_q[49]
q49['options'] = [
    'Placing the idea of fast food in an entirely new light.',
    'Setting no limit to the number of fast food chains.',
    'Focusing on how quickly the work is done.',
    'Prioritizing the quality of their products.',
]
q49['answer'] = 'C'

q50 = {
    'no': 50,
    'stem': 'Why are companies finding it difficult to satisfy consumers\u2019 demand for healthier food products?',
    'options': [
        'They think speed of production outweighs consumers\u2019 health.',
        'They believe their industry would perish without fast foods.',
        'They have to strike a balance between taste and nutrition.',
        'They are hooked on manufacturing convenience foods.',
    ],
    'answer': 'D',
}
p1['questions'] = [p1_q[46], q47, q48, q49, q50]

# --- Passage Two questions 51-55 ---
p2_q = {q['no']: q for q in p2['questions']}
p2_q[51]['answer'] = 'C'
p2_q[52]['answer'] = 'D'
p2_q[53]['answer'] = 'A'
p2_q[53]['options'][0] = 'Children irrationally imitated every action of the experimenters.'
p2_q[54]['answer'] = 'B'
p2_q[54]['stem'] = "What is anthropologist Joseph Henrich's explanation for the human preference for copying?"
p2_q[55]['answer'] = 'B'
p2_q[55]['stem'] = 'What point does the author want to emphasize when he says "We\u2019re not chimpanzees"?'
p2_q[55]['options'] = [
    'It is arguable whether everyone should avoid imitation.',
    'It is characteristic of human beings to copy others.',
    'It is desirable to trust in more knowledgeable peers.',
    'It is naive to laugh at someone embracing nonconformity.',
]
p2['questions'] = [p2_q[51], p2_q[52], p2_q[53], p2_q[54], p2_q[55]]

# ---------- 4. keys ----------
keys = {}
for k in range(26, 36):
    keys[str(k)] = cloze_ans[str(k)]
for n in range(36, 46):
    keys[str(n)] = match_ans[n]
for q in p1['questions'] + p2['questions']:
    keys[str(q['no'])] = q['answer']

patch = {'reading': reading, 'keys': keys}

with open(f'{BASE}/data/work/{PID}/patch.json', 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=2)

print('paragraph labels:', [p['label'] for p in new_paras])
for p in new_paras:
    print(' ', p['label'], len(p['text']), p['text'][:50].replace('\n', ' '))
print('keys:', keys)
print('cloze answers distinct:', len(set(cloze_ans.values())))
print('matching answers distinct:', len(set(match_ans.values())))
print('P1 questions:', [(q['no'], q['answer'], len(q['options'])) for q in p1['questions']])
print('P2 questions:', [(q['no'], q['answer'], len(q['options'])) for q in p2['questions']])
print('P1 len', len(p1['text']), 'P2 len', len(p2['text']))
print('written patch.json')
