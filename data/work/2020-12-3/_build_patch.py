# -*- coding: utf-8 -*-
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'D:\allproject\trae\CET-6'
PID = '2020-12-3'
paper = json.load(open(os.path.join(ROOT, 'data', 'papers', PID + '.json'), encoding='utf-8'))

reading = paper['reading']

# ---------------- banked cloze ----------------
bc = reading['banked_cloze']
passage = bc['passage'].replace('_ ___29___', '___29___')
cloze_answers = {
    '26': 'C', '27': 'O', '28': 'E', '29': 'N', '30': 'H',
    '31': 'K', '32': 'A', '33': 'D', '34': 'J', '35': 'B',
}
banked_cloze = {
    'passage': passage,
    'word_bank': bc['word_bank'],
    'answers': cloze_answers,
}

# ---------------- paragraph matching ----------------
old_paras = reading['paragraph_matching']['paragraphs']
old_texts = {p['label']: p['text'] for p in old_paras}
mergedH = old_texts['H']

# 把合并的 H 段拆成 H..P
markers = [
    ('H', None),
    ('I', ' In addition to technical capabilities,'),
    ('J', ' J) After the MSc diploma is earned,'),
    ('K', ' K) Sound like science fiction?'),
    ('L', ' L) If lifelong learning were to become a priority'),
    ('M', ' M) This could fix the main organisational challenges'),
    ('N', ' N) Even if time were not an issue,'),
    ('O', ' Europe has many scenarios,'),
    ('P', ' P) Universities have a fundamental role'),
]
idx = []
for lab, mk in markers:
    if mk is None:
        idx.append((lab, 0))
    else:
        i = mergedH.find(mk)
        assert i >= 0, (lab, mk)
        idx.append((lab, i))
parts = {}
for k, (lab, start) in enumerate(idx):
    end = idx[k + 1][1] if k + 1 < len(idx) else len(mergedH)
    txt = mergedH[start:end].strip()
    # 去掉残留的 "X)" 前缀标记
    txt = re.sub(r'^[A-Z]\)\s*', '', txt)
    parts[lab] = txt

paragraphs = []
for lab in 'ABCDEFG':
    paragraphs.append({'label': lab, 'text': old_texts[lab]})
for lab in 'HIJKLMNOP':
    paragraphs.append({'label': lab, 'text': parts[lab]})

matching_answers = {
    36: 'H', 37: 'E', 38: 'B', 39: 'K', 40: 'I',
    41: 'C', 42: 'J', 43: 'N', 44: 'F', 45: 'M',
}
questions = []
for q in reading['paragraph_matching']['questions']:
    no = q['no']
    questions.append({'no': no, 'statement': q['statement'], 'answer': matching_answers[no]})

paragraph_matching = {'paragraphs': paragraphs, 'questions': questions}

# ---------------- careful reading ----------------
cr = reading['careful_reading']
p1 = cr['passages'][0]
p2 = cr['passages'][1]

p1q = []
ans1 = {46: 'C', 47: 'A', 48: 'C', 49: 'A', 50: 'D'}
for q in p1['questions']:
    p1q.append({
        'no': q['no'],
        'stem': q['stem'],
        'options': q['options'],
        'answer': ans1[q['no']],
    })

p2q = [
    {
        'no': 51,
        'stem': 'What does the author say we humans have been doing to chimps?',
        'options': [
            'Ruining their culture.',
            'Accelerating their extinction.',
            'Treating them as alien species.',
            'Homogenizing their living habits.',
        ],
        'answer': 'A',
    },
    {
        'no': 52,
        'stem': "What is the finding of Andrew Whiten's team?",
        'options': [
            'Chimps demonstrate highly developed skills of communication.',
            'Chimps rely heavily upon their body language to communicate.',
            'Chimps behave in ways quite similar to those of human beings.',
            'Different chimp groups differ in their way of communication.',
        ],
        'answer': 'D',
    },
    {
        'no': 53,
        'stem': 'What did Ammie Kalan and her colleagues find through their intensive fieldwork?',
        'options': [
            "Whiten's classic study has little impact on the diversity of chimp behavior.",
            'Chimp behavior becomes less varied with the increase of human activity.',
            'Chimps alter their culture to quickly adapt to the changed environment.',
            'It might already be too late to prevent animal cultures from extinction.',
        ],
        'answer': 'B',
    },
    {
        'no': 54,
        'stem': 'What does Cat Hobaiter think we should do for chimp conservation?',
        'options': [
            "Try to understand our sister species' behavior in the wild.",
            'Make efforts to preserve each individual chimp community.',
            'Study the unique characteristics of each generation of chimps.',
            'Endeavor to restore chimp habitats to expand its total population.',
        ],
        'answer': 'B',
    },
    {
        'no': 55,
        'stem': 'What does the author suggest conservationists do?',
        'options': [
            'Focus entirely on culturally-based entities rather than genetically-based ones.',
            'Place more stress on animal traditions than on their physical conservation.',
            'Conserve animal species in a novel and all-round way.',
            'Explore the cultures of species before they vanish.',
        ],
        'answer': 'C',
    },
]

careful_reading = {
    'passages': [
        {'id': 1, 'text': p1['text'], 'questions': p1q},
        {'id': 2, 'text': p2['text'], 'questions': p2q},
    ]
}

# ---------------- keys ----------------
keys = {}
order = ['C', 'O', 'E', 'N', 'H', 'K', 'A', 'D', 'J', 'B']
for i, n in enumerate(range(26, 36)):
    keys[str(n)] = order[i]
for n in range(36, 46):
    keys[str(n)] = matching_answers[n]
for n, v in [(46, 'C'), (47, 'A'), (48, 'C'), (49, 'A'), (50, 'D'),
             (51, 'A'), (52, 'D'), (53, 'B'), (54, 'B'), (55, 'C')]:
    keys[str(n)] = v

patch = {
    'reading': {
        'banked_cloze': banked_cloze,
        'paragraph_matching': paragraph_matching,
        'careful_reading': careful_reading,
    },
    'keys': keys,
}

out = os.path.join(ROOT, 'data', 'work', PID, 'patch.json')
with open(out, 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print('written', out)
for p in paragraphs:
    print(p['label'], len(p['text']), '|', p['text'][:60], '...', p['text'][-40:])
