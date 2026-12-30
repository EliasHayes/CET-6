# -*- coding: utf-8 -*-
import re, sys, json
sys.stdout.reconfigure(encoding='utf-8')

RAW = open(r'D:\allproject\trae\CET-6\data\raw\2021-12-2_paper.txt', encoding='utf-8', errors='ignore').read()
t = RAW
# 去掉分页标记与页脚
t = re.sub(r'<<<PAGE \d+>>>', ' ', t)
t = re.sub(r'2021-12-CET6\s*[（(]第\s*2\s*套[)）]\s*-\s*\d+', ' ', t)
t = re.sub(r'\s+', ' ', t)

anchors = [
    ('A', 'Arecent analysis found', 'relationship between music and skills enhancement.'),
    ('B', 'The author, composer and psychologist', 'gained an average of 4.3 points'),
    ('C', 'Schellenberg had long been skeptical', 'does not prove causation.'),
    ('D', 'The 2004 paper was specifically designed', 'improved math and literacy skills.'),
    ('E', 'Schellenberg took that news in stride', 'many of his peers do just that.'),
    ('F', 'For his recent study, Schellenberg asked', 'what exactly he was trying to prove.'),
    ('G', 'After computing their assessments', 'same degree of critique.'),
    ('H', 'To argue for a cause-and-effect relationship', 'and \u2018g\'.'),
    ('I', 'But Schellenberg remains highly critical', 'spatial reasoning or math problems.'),
    ('J', 'Neuropsychologist Lutz Jancke agrees', 'compare outcomes for each group.'),
    ('K', 'Some researchers are starting to do just that', 'such as the ability to concentrate'),
    ('L', 'To establish whether effects such as improved concentration', 'different parts of the brain.'),
    ('M', 'That may seem compelling', 'that huge leap of faith. "'),
    ('N', 'Did he have a hidden talent', 'wiser in general,"he said.'),
    ('O', 'But those convictions should be checked', 'you want to be a scientist."'),
]

fix = [
    ('Arecent', 'A recent'),
    ('prematurecausal', 'premature causal'),
    ('stud \u6bd4 s', 'studies'),
    ('for some timein large', 'for some time in large'),
    ('of timeeven if', 'of time even if'),
    ('(\u8f85 \u97f3)', '(\u8f85\u97f3)'),
    ('(\u8111 \u7535 \u56fe)', '(\u8111\u7535\u56fe)'),
]

out = []
prev_end = -1
for label, s, e in anchors:
    i = t.find(s, prev_end + 1)
    if i < 0:
        print('MISS START', label, repr(s)); continue
    j = t.find(e, i)
    if j < 0:
        print('MISS END', label, repr(e)); continue
    j += len(e)
    txt = t[i:j].strip()
    for a, b in fix:
        txt = txt.replace(a, b)
    prev_end = j
    out.append((label, txt))
    print('===', label, len(txt))
    print(txt)

json.dump(out, open(r'D:\allproject\trae\CET-6\data\work\2021-12-2\_paras_dump.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
