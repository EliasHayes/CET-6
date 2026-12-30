import re, sys
sys.stdout.reconfigure(encoding='utf-8')
t = open(r'D:\allproject\trae\CET-6\data\raw\2021-12-1_ans.txt', encoding='utf-8', errors='replace').read()

toks = []
for m in re.finditer(r'(\d{1,2})\s*[\.、]\s*([A-Z][a-zA-Z\'\u2019 ]{2,80}?\?)', t):
    toks.append((m.start(), 'Q', m.group(1), m.group(2)[:60]))
for m in re.finditer(r'([A-O])\s*[）\)\]]?\s*【精析】', t):
    toks.append((m.start(), 'ANS', m.group(1), ''))
toks.sort()
for pos, kind, a, b in toks:
    print(pos, kind, a, b)
