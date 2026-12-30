import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'D:\allproject\trae\CET-6\data\papers\2021-12-1.json', encoding='utf-8'))
cr = d['reading']['careful_reading']
for p in cr['passages']:
    print('=== passage', p['id'], 'len', len(p['text']))
    print(p['text'][:300])
    print('...')
    print(p['text'][-300:])
    for q in p['questions']:
        print(q['no'], repr(q['answer']), q['stem'])
        for o in q['options']:
            print('    ', repr(o))
