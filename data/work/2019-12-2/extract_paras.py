import json, re, sys, io

sys.stdout.reconfigure(encoding='utf-8')
RAW = r'D:\allproject\trae\CET-6\data\raw\2019-12-2_paper.txt'
lines = open(RAW, encoding='utf-8').read().split('\n')
lines = [l.rstrip('\r') for l in lines]

# matching paragraphs region: line 198..283 (1-based)
seg = lines[197:283]

paras = []
cur = None
for l in seg:
    s = l.strip()
    if not s:
        continue
    if s.startswith('<<<PAGE'):
        continue
    if s.startswith('2019.12'):
        continue
    m = re.match(r'^\[([A-J])[\]Jj]?\s*(.*)$', s)
    if m and re.match(r'^\[[A-J][\]Jj]', s):
        if cur:
            paras.append(cur)
        cur = [m.group(1), m.group(2)]
    else:
        if cur is None:
            raise SystemExit('orphan line: ' + s)
        cur[1] += ' ' + s
if cur:
    paras.append(cur)

def clean(t):
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'(\w)- (\w)', r'\1\2', t)   # dehyphenate line-broken words
    t = re.sub(r'\s+([,.;:!?])', r'\1', t)
    t = re.sub(r'“|”', '"', t)
    return t

out = [{'label': a, 'text': clean(b)} for a, b in paras]
with open(r'D:\allproject\trae\CET-6\data\work\2019-12-2\_paras.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print('labels', [p['label'] for p in out])
print('lens', [len(p['text']) for p in out])
