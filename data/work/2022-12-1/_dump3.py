import json, sys
sys.stdout.reconfigure(encoding='utf-8')
p = json.load(open('data/papers/2022-12-1.json', encoding='utf-8'))
pm = p['reading']['paragraph_matching']
for x in pm['paragraphs']:
    print('=====', x['label'], 'len', len(x['text']))
    print(x['text'])
print('===== careful passage 2 tail =====')
print(repr(p['reading']['careful_reading']['passages'][1]['text'][-400:]))
print('===== careful passage 1 tail =====')
print(repr(p['reading']['careful_reading']['passages'][0]['text'][-300:]))
