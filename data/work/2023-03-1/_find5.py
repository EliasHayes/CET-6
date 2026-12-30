import re, sys
sys.stdout.reconfigure(encoding='utf-8')
t = open(r'D:\allproject\trae\CET-6\data\raw\2023-03-2-3_ans.txt', encoding='utf-8').read()
print('len', len(t))
for pat in ['第一套', 'ducks', '鸭', 'imprinting', '铭印', '51', 'intricacie', 'Passage Two']:
    hits = list(re.finditer(pat, t))
    print('===', pat, len(hits))
    for m in hits[:6]:
        print(' ', m.start(), repr(t[max(0, m.start()-60):m.start()+60]))
