# -*- coding: utf-8 -*-
import json, sys, copy, os

sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\allproject\trae\CET-6'
PID = '2019-12-3'
cur = json.load(open(os.path.join(ROOT, 'data', 'papers', PID + '.json'), encoding='utf-8'))
d = copy.deepcopy(cur)

r = d['reading']

# ---------- 1. banked cloze passage: repair blank markers / artifacts ----------
p = r['banked_cloze']['passage']
reps = [
    ('Traffic has become.28_ with', 'Traffic has become ___28___ with'),
    ('simply___29___ to electric cars', 'simply ___29___ to electric cars'),
    ('___31___as they wear out', '___31___ as they wear out'),
    ('are e___32___for other means', 'are ___32___ for other means'),
    ('reached its ___33___and will decline', 'reached its ___33___ and will decline'),
    ('this ___34___, instead', 'this ___34___, instead'),
    ("As 2019.12 users of London's", "As users of London's"),
    ('___35___In the US', '___35___ In the US'),
    ('is ___30___, while', 'is ___30___, while'),
    ('meet World ___26___Health Organisation', 'meet World ___26___ Health Organisation'),
    ('will ___27___ the everyday', 'will ___27___ the everyday'),
]
for a, b in reps:
    if a not in p:
        print('WARN not found:', repr(a))
    p = p.replace(a, b)
r['banked_cloze']['passage'] = p

# ---------- 2. banked cloze answers (from ans book: 31 I, 34 O) ----------
ans = r['banked_cloze']['answers']
ans['31'] = 'I'
ans['34'] = 'O'
r['banked_cloze']['answers'] = {str(k): ans[str(k)] for k in range(26, 36)}

# ---------- 3. paragraph matching questions ----------
qs = r['paragraph_matching']['questions']
by_no = {q['no']: q for q in qs}
by_no[37]['answer'] = 'E'
by_no[42]['answer'] = 'B'
# Q44 statement missing in OCR paper; answer D per answer book.
if 44 not in by_no:
    stmt44 = 'Pipitone believes that natural foods are the best source of protein.'
    print('Q44 stem note: reconstructed ->', stmt44)
    qs.append({'no': 44, 'statement': stmt44, 'answer': 'D'})
else:
    by_no[44]['answer'] = 'D'
r['paragraph_matching']['questions'] = sorted(qs, key=lambda q: q['no'])

# ---------- 4. careful reading passage one: Q46 answer + add Q50 ----------
p1 = r['careful_reading']['passages'][0]
q1 = p1['questions']
b1 = {q['no']: q for q in q1}
b1[46]['answer'] = 'C'
if 50 not in b1:
    q50 = {
        'no': 50,
        'stem': 'What is a strategy for changing an attitude?',
        'options': [
            "Changing things that require one's immediate attention.",
            "Starting to act in a way that embodies one's aspirations.",
            "Adjusting one's behavior gradually over a period of time.",
            "Considering ways of reducing one's psychological burdens.",
        ],
        'answer': 'B',
    }
    print('Q50 stem note: reconstructed ->', q50['stem'])
    q1.append(q50)
else:
    b1[50]['answer'] = 'B'
p1['questions'] = sorted(q1, key=lambda q: q['no'])

# ---------- 5. trim page artifact on Q55 option D ----------
p2 = r['careful_reading']['passages'][1]
for q in p2['questions']:
    q['options'] = [o.replace(' Part IV', '').strip() for o in q['options']]

d['reading'] = r

# ---------- 6. keys 26-55 ----------
keys = {}
for k in range(26, 36):
    keys[str(k)] = r['banked_cloze']['answers'][str(k)]
for q in r['paragraph_matching']['questions']:
    keys[str(q['no'])] = q['answer']
for ps in r['careful_reading']['passages']:
    for q in ps['questions']:
        keys[str(q['no'])] = q['answer']
d['keys'] = {str(k): keys[str(k)] for k in range(26, 56)}

patch = {'reading': d['reading'], 'keys': d['keys']}
out = os.path.join(ROOT, 'data', 'work', PID, 'patch.json')
with open(out, 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=2)
print('written', out)
print('keys:', json.dumps(patch['keys'], ensure_ascii=False))
print('cloze answers:', patch['reading']['banked_cloze']['answers'])
