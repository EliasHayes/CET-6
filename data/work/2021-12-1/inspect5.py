import re, sys
sys.stdout.reconfigure(encoding='utf-8')
t = open(r'D:\allproject\trae\CET-6\data\raw\2021-12-1_ans.txt', encoding='utf-8', errors='replace').read()
lines = t.split('\n')
off = 0
cols = {0: [], 1: []}
for i, line in enumerate(lines):
    s = off; off += len(line) + 1
    m = re.match(r'^\s*(\d{1,2})\s*[\.、,，]\s*([A-Za-z].{0,70})', line)
    if m:
        cols[i % 2].append((s, 'Q', m.group(1), m.group(2)))
        continue
    m2 = re.match(r'^\s*([A-O])\s*[）\)\]]\s*[\[【]?\s*(.{0,40})', line)
    if m2:
        cols[i % 2].append((s, 'ANS', m2.group(1), m2.group(2)))
for c in (0, 1):
    print('==== column', c)
    for pos, kind, a, b in cols[c]:
        print(pos, kind, a, '|', b)
