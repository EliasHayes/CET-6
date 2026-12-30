import re, sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'D:\allproject\trae\CET-6\data\raw\2021-12-1_ans.txt'
t = open(p, encoding='utf-8', errors='replace').read()
print('LEN', len(t))
for m in re.finditer(r'KEYS|答案|参考答案|1-5|26', t):
    s = max(0, m.start()-100); e = min(len(t), m.end()+300)
    print('---', m.start(), repr(t[s:e]))
