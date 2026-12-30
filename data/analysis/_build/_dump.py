import json

d = json.load(open(r'D:\allproject\trae\CET-6\data\jingting\2024-12-1.json', encoding='utf-8'))
s = d['segments']
out = []
for i, x in enumerate(s):
    out.append('[%d] %.2f-%.2f | %s' % (i, x['s'], x['e'], x['en']))
open(r'D:\allproject\trae\CET-6\_en_dump.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('ok', len(s))
