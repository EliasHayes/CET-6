import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open('data/papers/2023-12-3.json', encoding='utf-8'))
for ps in d['reading']['careful_reading']['passages']:
    print('#### PASSAGE', ps['id'])
    print(ps['text'])
    print('#### END')
