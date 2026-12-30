import sys, json
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'D:\allproject\trae\CET-6\data\papers\2022-12-3.json', encoding='utf-8'))
print({k: d[k] for k in ('paper_id', 'year', 'month', 'set', 'has_audio', 'title')})
bc = d['reading']['banked_cloze']
print('--- passage ---')
print(bc['passage'])
print('--- word_bank ---')
print(json.dumps(bc['word_bank'], ensure_ascii=False))
print('--- answers ---')
print(json.dumps(bc['answers'], ensure_ascii=False))
cr = d['reading']['careful_reading']
for p in cr['passages']:
    print('=== passage', p['id'], 'len', len(p['text']))
    for q in p['questions']:
        print(q['no'], repr(q['answer']), q['stem'])
        for o in q['options']:
            print('   -', o)
print('--- keys ---')
print(json.dumps(d['keys'], ensure_ascii=False))
