import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'D:\allproject\trae\CET-6\data\papers\2021-12-1.json', encoding='utf-8'))
print('=== passage2 text ===')
print(d['reading']['careful_reading']['passages'][1]['text'])
print()
print('=== translation ===')
print(d['translation']['source_zh'])
print()
print('=== writing ===')
print(json.dumps(d['writing'], ensure_ascii=False)[:800])
print()
def walk(o, path=''):
    if isinstance(o, str):
        if '\ufffd' in o or '?' in o and False:
            print('BADCHAR', path, o[:120])
    elif isinstance(o, dict):
        for k, v in o.items(): walk(v, path + '.' + str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o): walk(v, path + '[' + str(i) + ']')
walk(d)
