import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'D:\allproject\trae\CET-6\data\papers\2023-03-1.json', encoding='utf-8'))
ps = d['reading']['careful_reading']['passages'][1]
print('TEXT:', ps['text'])
print()
for q in ps['questions']:
    print(q['no'], q['stem'])
    for o in q['options']:
        print('   -', o)
