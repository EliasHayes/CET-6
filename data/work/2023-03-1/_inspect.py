import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'D:\allproject\trae\CET-6\data\papers\2023-03-1.json', encoding='utf-8'))
print(list(d.keys()))
print('has_audio', d['has_audio'])
lq = d['listening']['questions']
print('lq len', len(lq))
for q in lq[:3]:
    print(q)
print('keys', d.get('keys'))
r = d['reading']
print('cloze keys', list(r['banked_cloze'].keys()))
print('cloze answers', r['banked_cloze']['answers'])
print('wordbank len', len(r['banked_cloze']['word_bank']))
print('wordbank', r['banked_cloze']['word_bank'])
print('matching paras', [(p['label'], len(p['text'])) for p in r['paragraph_matching']['paragraphs']])
print('matching q')
for q in r['paragraph_matching']['questions']:
    print(q['no'], repr(q.get('answer')), q['statement'][:60])
print('careful', [(p['id'], len(p['text']), [(q['no'], q.get('answer')) for q in p['questions']]) for p in r['careful_reading']['passages']])
print('trans', len(d['translation']['source_zh']))
print('writing', d['writing'])
