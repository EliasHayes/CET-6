import sys, json
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'D:\allproject\trae\CET-6\data\papers\2023-12-2.json', encoding='utf-8'))
for p in d['reading']['careful_reading']['passages']:
    print('=== passage', p['id'])
    print(p['text'])
print('=== translation')
print(d['translation'])
print('=== writing')
print(json.dumps(d['writing'], ensure_ascii=False, indent=1))
print('=== keys')
print(json.dumps(d['keys'], ensure_ascii=False))
