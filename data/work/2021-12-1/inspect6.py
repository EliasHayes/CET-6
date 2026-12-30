import json, sys
sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(r'D:\allproject\trae\CET-6\data\papers\2021-12-1.json', encoding='utf-8'))
bc = d['reading']['banked_cloze']
print('PASSAGE:')
print(bc['passage'])
print('WORDBANK:')
for w in bc['word_bank']:
    print(w['key'], repr(w['word']))
print('ANSWERS', json.dumps(bc['answers'], ensure_ascii=False))
pm = d['reading']['paragraph_matching']
print('PARAS:')
for p in pm['paragraphs']:
    print(p['label'], len(p['text']), p['text'][:200].replace('\n',' '))
print('MATCH QS:')
for q in pm['questions']:
    print(q['no'], repr(q['answer']), q['statement'][:120])
