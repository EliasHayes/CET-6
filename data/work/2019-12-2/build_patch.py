import json, re, sys

sys.stdout.reconfigure(encoding='utf-8')
BASE = r'D:\allproject\trae\CET-6'
cur = json.load(open(BASE + r'\data\papers\2019-12-2.json', encoding='utf-8'))
paras = json.load(open(BASE + r'\data\work\2019-12-2\_paras.json', encoding='utf-8'))

# ---------- paragraph text artifact fixes (OCR) ----------
fix = {
 'A': [('the envy of those living in most popular explanations',
        'the envy of those living in [...] most popular explanations')],
 'B': [('the "" screen time"hypothesis,advanced', 'the "screen time" hypothesis, advanced')],
 'C': [('into the " Monitoring the Future"', 'into the "Monitoring the Future"')],
 'G': [('It looks like itafter all,2012 was', 'It looks like it-after all, 2012 was'),
       ('For ining,rather than the other way around.', 'For in[...]ing, rather than the other way around.')],
 'F': [('such devices 4o hours a week', 'such devices 40 hours a week')],
}
for p in paras:
    for a, b in fix.get(p['label'], []):
        assert a in p['text'], (p['label'], a)
        p['text'] = p['text'].replace(a, b)

# ---------- listening: Q23 options C/D ----------
listening = cur['listening']
q23 = [q for q in listening['questions'] if q['no'] == 23][0]
assert q23['options'][0].startswith('They can hardly'), q23['options']
q23['options'] = [
    'They can hardly give expression to their original views.',
    'They can become less motivated to do projects of their own.',
    'They may find it hard to get their contributions recognized.',
    'They may end up losing confidence and creativity.',
]
q23['answer'] = 'C'

# ---------- reading ----------
reading = cur['reading']

# banked cloze: 32 = O  (答案册 32.【答案】0 -> O)
assert reading['banked_cloze']['answers']['32'] == ''
reading['banked_cloze']['answers']['32'] = 'O'

# paragraph matching
pm = reading['paragraph_matching']
pm['paragraphs'] = paras
ans_map = {'36': 'G', '37': 'C', '38': 'H', '39': 'D', '40': 'B',
           '41': 'E', '42': 'J', '43': 'F', '44': 'I', '45': 'A'}
labels = [p['label'] for p in paras]
for q in pm['questions']:
    k = str(q['no'])
    q['answer'] = ans_map[k]
    assert q['answer'] in labels
    if 'depres- sions' in q['statement']:
        q['statement'] = q['statement'].replace('depres- sions', 'depressions')

# careful reading
p1 = reading['careful_reading']['passages'][0]
p2 = reading['careful_reading']['passages'][1]
assert [q['no'] for q in p1['questions']] == [46, 47, 48, 49]
p1['questions'].append({
    'no': 50,
    'stem': 'What does the author think may happen if a liar is not punished?',
    'options': [
        'They may feel justified.',
        'They will tell bigger lies.',
        'They will become complacent.',
        'They may mix lies and truths.',
    ],
    'answer': 'B',
})
for q in p2['questions']:
    if q['no'] == 51:
        q['answer'] = 'C'
    if q['no'] == 55:
        q['options'][3] = q['options'][3].replace(' Part IV', '').strip()
        assert q['options'][3] == 'It keeps haunting Cascadia residents.'

# ---------- keys ----------
keys = cur['keys']
keys['32'] = 'O'
keys['37'] = 'C'
keys['38'] = 'H'
keys['39'] = 'D'
keys['51'] = 'C'
keys = {str(i): keys[str(i)] for i in range(1, 56)}

patch = {
    'listening': listening,
    'reading': reading,
    'keys': keys,
}
with open(BASE + r'\data\work\2019-12-2\patch.json', 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)

print('patch written')
print('cloze answers', json.dumps(reading['banked_cloze']['answers'], ensure_ascii=True))
print('matching paras', len(pm['paragraphs']), [len(p['text']) for p in pm['paragraphs']])
print('matching ans', [(q['no'], q['answer']) for q in pm['questions']])
print('p1 qs', [(q['no'], q['answer']) for q in p1['questions']])
print('p2 qs', [(q['no'], q['answer']) for q in p2['questions']])
print('keys count', len(keys))
