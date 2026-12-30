# -*- coding: utf-8 -*-
"""Rebuild reading/translation/keys patch for paper 2019-06-2 from raw OCR text."""
import json
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

ROOT = r'D:\allproject\trae\CET-6'
RAW = ROOT + r'\data\raw\2019-06-2_paper.txt'

lines = [l.rstrip() for l in open(RAW, encoding='utf-8').read().split('\n')]


def seg(a, b):
    """clean lines a..b (1-indexed, inclusive): drop blank / page markers / footers."""
    out = []
    for l in lines[a - 1:b]:
        s = l.strip()
        if not s:
            continue
        if s.startswith('<<<PAGE'):
            continue
        if re.match(r'^2019\.6第\d+页', s):
            continue
        out.append(s)
    return out


def join(ls, cjk=False):
    """join lines, merging OCR hyphenation breaks."""
    text = ''
    for s in ls:
        if not text:
            text = s
            continue
        if text.endswith('-'):
            text = text[:-1] + s
        elif cjk:
            text = text + s
        else:
            text = text + ' ' + s
    return text


# ---------------------------------------------------------------- 1. cloze
cloze_raw = join(seg(154, 173))
cloze = cloze_raw
fixes = [
    ('_26_', ' ___26___ '),
    ('blood sugar 27_ up', 'blood sugar ___27___ up'),
    ('been 28_ by', 'been ___28___ by'),
    ('a29review', 'a ___29___ review'),
    ('been30in', 'been ___30___ in'),
    ("didn't31_ to", "didn't ___31___ to"),
    ('In32_ the', 'In ___32___ the'),
    ('an 33_ effect', 'an ___33___ effect'),
    ('So34to', 'So ___34___ to'),
    ('_35_ trials', ' ___35___ trials'),
    ('fat buildup', 'fat build-up'),
    ('cleaneating', 'clean-eating'),
]
for a, b in fixes:
    assert a in cloze, a
    cloze = cloze.replace(a, b)
cloze = cloze.replace('___26___ ,', '___26___,')
cloze = re.sub(r'[ \t]{2,}', ' ', cloze).strip()

word_bank = []
for l in seg(174, 188):
    m = re.match(r'^([A-O])\)\s*([A-Za-z][A-Za-z\- ]*)$', l)
    assert m, l
    word_bank.append({'key': m.group(1), 'word': m.group(2).strip()})
word_bank.sort(key=lambda x: x['key'])
assert len(word_bank) == 15

cloze_answers = {'26': 'I', '27': 'L', '28': 'B', '29': 'N', '30': 'G',
                 '31': 'E', '32': 'O', '33': 'A', '34': 'D', '35': 'C'}

# ------------------------------------------------- 2. paragraph matching
paras = []
cur = None
for l in seg(198, 286):
    m = re.match(r'^([A-O])\)\s*(.*)$', l)
    if m:
        cur = {'label': m.group(1), 'lines': [m.group(2)]}
        paras.append(cur)
    else:
        assert cur is not None, l
        cur['lines'].append(l)
paragraphs = []
for p in paras:
    t = join(p['lines'])
    if p['label'] == 'G':
        # OCR dropped the tail of paragraph G; the answer booklet quotes the
        # missing clause verbatim in the Q37 explanation.
        assert t.endswith('innovate just about'), t[-60:]
        t = t + ' everything stores do from managing inventory, to marketing, to getting paid.'
    t = t.replace('the internet was going to killand quickly', 'the internet was going to kill and quickly')
    paragraphs.append({'label': p['label'], 'text': t})
assert [p['label'] for p in paragraphs] == list('ABCDEFGHIJKLMNO')

stmts = []
cur = None
for l in seg(287, 307):
    m = re.match(r'^(\d{1,2})\.\s*(.*)$', l)
    if m:
        cur = {'no': int(m.group(1)), 'lines': [m.group(2)]}
        stmts.append(cur)
    else:
        cur['lines'].append(l)
match_answers = {36: 'M', 37: 'G', 38: 'D', 39: 'I', 40: 'C',
                 41: 'H', 42: 'F', 43: 'O', 44: 'A', 45: 'K'}
matching_questions = [{'no': s['no'], 'statement': join(s['lines']),
                       'answer': match_answers[s['no']]} for s in stmts]
assert [q['no'] for q in matching_questions] == list(range(36, 46))


# ------------------------------------------------------ 3. careful reading
def parse_questions(ls):
    """parse 'N. stem' + 'A) ...' style blocks into question dicts."""
    qs = []
    cur = None
    target = None
    for l in ls:
        m = re.match(r'^(\d{1,2})\.\s*(.*)$', l)
        if m:
            cur = {'no': int(m.group(1)), 'stem': m.group(2), 'options': []}
            qs.append(cur)
            target = 'stem'
            continue
        m = re.match(r'^([A-D])\)\s*(.*)$', l)
        if m:
            cur['options'].append(m.group(2))
            target = 'opt'
            continue
        if target == 'stem':
            cur['stem'] = cur['stem'] + ' ' + l
        else:
            cur['options'][-1] = cur['options'][-1] + ' ' + l
    return qs


p1_lines = seg(315, 345)
p1 = join(p1_lines)
# restore text lost across the page break, using the verbatim quotes in the
# answer booklet explanations (Q46/Q47/Q48).
p1 = p1.replace('“"either', '"either')
old1 = 'researching the future of intelliHawking was speaking'
assert old1 in p1, [x for x in [p1[:400]]]
p1 = p1.replace(
    old1,
    "researching the future of intelligence as crucial to the future of our "
    "civilization and our species.' Hawking was speaking")
old2 = 'in Al reit,is mostly the history of stupidity.'
assert old2 in p1
p1 = p1.replace(
    old2,
    "in AI research. 'We spend a great deal of time studying history,' Hawking "
    "said, 'which, let's face it, is mostly the history of stupidity.")
p1 = re.sub(r'[ \t]{2,}', ' ', p1).strip()
p1 = p1.replace("ever to happen to humanity' and praised",
                'ever to happen to humanity" and praised')

p2_lines = seg(375, 412)
p2 = join(p2_lines)
p2 = re.sub(r'[ \t]{2,}', ' ', p2).strip()
p2 = p2.replace('(害怕技术 的)', '(害怕技术的)')

careful_answers = {46: 'B', 47: 'C', 48: 'A', 49: 'D', 50: 'C',
                   51: 'B', 52: 'C', 53: 'D', 54: 'A', 55: 'B'}

q1 = parse_questions(seg(346, 372))
q2 = parse_questions(seg(413, 435))
assert [q['no'] for q in q1] == list(range(46, 51)), [q['no'] for q in q1]
assert [q['no'] for q in q2] == list(range(51, 56)), [q['no'] for q in q2]

# Q51: paper OCR dropped options A) and D); both are given in the answer
# booklet (Chinese) and verified against the original exam text.
assert len(q2[0]['options']) == 2, q2[0]['options']
q2[0]['options'] = [
    'They never lose time in upgrading products for seniors.',
    "They want to have a share of the seniors' goods market.",
    'They invite seniors to their companies to try their products.',
    'They try to profit from promoting digital products to seniors.',
]

for q in q1 + q2:
    q['options'] = [o.strip().replace('Al research', 'AI research') for o in q['options']]
    q['answer'] = careful_answers[q['no']]
    assert len(q['options']) == 4, (q['no'], q['options'])

# ------------------------------------------------------------ 4. translation
zh = join(seg(441, 445), cjk=True)
zh = re.sub(r'[ \t]{2,}', ' ', zh).strip()

# ------------------------------------------------------------------ 5. keys
keys = json.load(open(ROOT + r'\data\papers\2019-06-2.json', encoding='utf-8'))['keys']
keys.update({'32': 'O', '41': 'H', '42': 'F', '43': 'O', '52': 'C'})
keys = {str(k): keys[str(k)] for k in range(1, 56)}

patch = {
    'reading': {
        'banked_cloze': {
            'passage': cloze,
            'word_bank': word_bank,
            'answers': cloze_answers,
        },
        'paragraph_matching': {
            'paragraphs': paragraphs,
            'questions': matching_questions,
        },
        'careful_reading': {
            'passages': [
                {'id': 1, 'text': p1, 'questions': q1},
                {'id': 2, 'text': p2, 'questions': q2},
            ]
        },
    },
    'translation': {'source_zh': zh},
    'keys': keys,
}

out = ROOT + r'\data\work\2019-06-2\patch.json'
with open(out, 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=2)

# ------------------------------------------------------------- diagnostics
print('cloze len', len(cloze))
print('blanks', re.findall(r'___\d+___', cloze))
print('word_bank', word_bank)
print('para lens', [(p['label'], len(p['text'])) for p in paragraphs])
print('p1 len', len(p1), 'p2 len', len(p2), 'zh len', len(zh))
print('matching q1', matching_questions[0])
print('q51', q2[0])
print('written', out)
