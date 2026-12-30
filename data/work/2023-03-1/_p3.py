import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'D:\allproject\trae\CET-6\data\papers\2023-03-1.json', encoding='utf-8'))
for q in d['listening']['questions']:
    print(q['no'], q['section'], '|', ' || '.join(q['options']))
print()
print('--- careful p1 text ---')
print(d['reading']['careful_reading']['passages'][0]['text'][:800])
print()
print('--- matching statements ---')
for s in d['reading']['paragraph_matching']['questions']:
    print(s['no'], s['statement'])
print()
print('--- matching para A/B ---')
for p in d['reading']['paragraph_matching']['paragraphs'][:2]:
    print(p['label'], p['text'][:300])
print()
print('--- cloze passage ---')
print(d['reading']['banked_cloze']['passage'])
