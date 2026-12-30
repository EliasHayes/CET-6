import json, sys
sys.stdout.reconfigure(encoding='utf-8')
p = sys.argv[1]
d = json.load(open(f'data/papers/{p}.json', encoding='utf-8'))
print('TOP KEYS:', list(d.keys()))
print('has_audio:', d.get('has_audio'), 'title:', d.get('title'))
r = d['reading']
print('--- cloze ---')
print('passage len', len(r['banked_cloze'].get('passage','')))
print('passage:', r['banked_cloze'].get('passage','')[:3000])
print('word_bank:', json.dumps(r['banked_cloze'].get('word_bank'), ensure_ascii=False))
print('answers:', json.dumps(r['banked_cloze'].get('answers'), ensure_ascii=False))
print('--- matching ---')
pm = r['paragraph_matching']
print('paragraphs:', len(pm.get('paragraphs', [])))
for x in pm.get('paragraphs', []):
    print(' ', x.get('label'), '|', str(x.get('text'))[:120])
print('questions:', len(pm.get('questions', [])))
for q in pm.get('questions', []):
    print(' ', q.get('no'), '|', q.get('statement','')[:150], '| ans=', repr(q.get('answer')))
print('--- careful ---')
for ps in r['careful_reading']['passages']:
    print('PASSAGE id', ps.get('id'), 'textlen', len(ps.get('text','')))
    print('  text head:', ps.get('text','')[:200].replace('\n',' '))
    print('  text tail:', ps.get('text','')[-200:].replace('\n',' '))
    for q in ps.get('questions', []):
        print('   Q', q.get('no'), '|', q.get('stem','')[:120], '| opts=', json.dumps(q.get('options'), ensure_ascii=False)[:300], '| ans=', repr(q.get('answer')))
print('--- keys ---')
print(json.dumps(d.get('keys'), ensure_ascii=False))
print('--- translation ---')
print(d.get('translation'))
print('--- writing ---')
print(json.dumps(d.get('writing'), ensure_ascii=False))
