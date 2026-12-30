import re, sys
sys.stdout.reconfigure(encoding='utf-8')
t = open(r'D:\allproject\trae\CET-6\data\raw\2023-03-1_ans.txt', encoding='utf-8').read()
for pat in [r'51', r'52', r'53', r'54', r'55', r'Passage\s*Two', r'PassageTwo', r'ducks', r'鸭']:
    print('===', pat)
    for m in re.finditer(pat, t):
        print(m.start(), repr(t[max(0, m.start()-80):m.start()+80]))
