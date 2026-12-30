import sys, json
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'D:\allproject\trae\CET-6\data\papers\2019-06-3.json', encoding='utf-8'))
print(d['paper_id'], d['has_audio'])
c = d['reading']['banked_cloze']
print('PASSAGE:', repr(c['passage']))
print('WB:', json.dumps(c['word_bank'], ensure_ascii=False))
print('ANS:', json.dumps(c['answers'], ensure_ascii=False))
m = d['reading']['paragraph_matching']
print('LABELS:', [p['label'] for p in m['paragraphs']])
print('Q:', json.dumps([(q['no'], q['answer']) for q in m['questions']], ensure_ascii=False))
for q in m['questions']:
    print(q['no'], repr(q['statement'])[:200], '->', repr(q['answer']))
print('KEYS:', json.dumps(d['keys'], ensure_ascii=False))
