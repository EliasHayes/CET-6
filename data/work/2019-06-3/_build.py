import sys, json, copy
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\allproject\trae\CET-6'
paper = json.load(open(ROOT + r'\data\papers\2019-06-3.json', encoding='utf-8'))

bc = copy.deepcopy(paper['reading']['banked_cloze'])
p = bc['passage']
assert 'another.31street' in p, 'anchor not found'
p = p.replace('another.31street', 'another ___31___ street')
bc['passage'] = p
bc['answers']['27'] = 'O'

pm = copy.deepcopy(paper['reading']['paragraph_matching'])
for q in pm['questions']:
    if q['no'] == 44:
        q['answer'] = 'J'

keys = copy.deepcopy(paper['keys'])
keys['27'] = 'O'
keys['44'] = 'J'

patch = {
    'reading': {'banked_cloze': bc, 'paragraph_matching': pm},
    'keys': keys,
}
out = ROOT + r'\data\work\2019-06-3\patch.json'
with open(out, 'w', encoding='utf-8') as f:
    json.dump(patch, f, ensure_ascii=False, indent=1)
print('written', out)
print('blank check:', p.count('___31___'), 'answers:', bc['answers'])
print('keys count:', len(keys), sorted(keys, key=int))
