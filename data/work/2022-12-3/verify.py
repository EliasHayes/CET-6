import sys, json
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'D:\allproject\trae\CET-6\data\papers\2022-12-3.json', encoding='utf-8'))
print('cloze answers', d['reading']['banked_cloze']['answers'])
for p in d['reading']['careful_reading']['passages']:
    print(p['id'], [(q['no'], q['answer']) for q in p['questions']])
print('Q55 opts', d['reading']['careful_reading']['passages'][1]['questions'][4]['options'])
pm = d['reading']['paragraph_matching']
print('pm paras', len(pm['paragraphs']), 'qs', len(pm['questions']), [q['answer'] for q in pm['questions']])
print('keys count', len(d['keys']), min(d['keys'], key=int), max(d['keys'], key=int))
print('has_audio', d['has_audio'], 'listening qs', len(d['listening']['questions']))
