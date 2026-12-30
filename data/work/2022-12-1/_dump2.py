import json, sys
sys.stdout.reconfigure(encoding='utf-8')
p = json.load(open('data/papers/2022-12-1.json', encoding='utf-8'))
r = p['reading']
bc = r['banked_cloze']
print('=== CLOZE passage ===')
print(bc['passage'])
print('=== word_bank ===')
print(bc['word_bank'])
print('answers', bc['answers'])
pm = r['paragraph_matching']
print('=== paragraphs ===')
for x in pm['paragraphs']:
    print(x['label'], '|', x['text'][:80], '...len', len(x['text']))
print('=== matching q ===')
for q in pm['questions']:
    print(q['no'], q['answer'], '|', q['statement'])
cr = r['careful_reading']
for ps in cr['passages']:
    print('=== passage', ps['id'], 'len', len(ps['text']))
    print(ps['text'][:200])
    for q in ps['questions']:
        print(' ', q['no'], q['answer'], '|', q['stem'], '||', q['options'])
