import json, sys
sys.stdout.reconfigure(encoding='utf-8')
p = json.load(open('data/papers/2022-12-1.json', encoding='utf-8'))
print('has_audio', p.get('has_audio'))
lq = p['listening']['questions']
print('listening n =', len(lq))
for q in lq:
    print(q['no'], q['section'], q['answer'], '|', ' || '.join(q['options']))
print('--- keys ---')
print(p.get('keys'))
