import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'D:\allproject\trae\CET-6\data\papers\2021-12-1.json', encoding='utf-8'))
print('TOP', list(d.keys()))
print('has_audio', d['has_audio'], 'listening.has_audio', d['listening'].get('has_audio'))
print('KEYS', json.dumps(d['keys'], ensure_ascii=False))
qs = d['listening']['questions']
print('listening q count', len(qs))
for q in qs:
    print(q['no'], q['section'], repr(q['answer']), len(q['options']), q['options'])
