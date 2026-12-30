import json, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\allproject\trae\CET-6'
pid = '2023-06-2'
bad = [2, 3, 5, 8, 14, 18, 21, 22, 24, 48]
items = []
for part in ['listening', 'reading']:
    items += json.load(open(f'{ROOT}/data/analysis/{pid}_{part}.json', encoding='utf-8'))
for it in items:
    if it['no'] in bad:
        print('=' * 20, it['no'], it.get('t'))
        print('EV:', it['ev'][:200])
        print('A:', it['a'])
