import sys, re
sys.stdout.reconfigure(encoding='utf-8')
t = open(r'D:\allproject\trae\CET-6\data\raw\2019-06-3_ans.txt', encoding='utf-8', errors='replace').read()
for m in re.finditer(r'44', t):
    print(m.start(), repr(t[max(0,m.start()-150):m.start()+150]))
    print('---')
print('#### paper')
p = open(r'D:\allproject\trae\CET-6\data\raw\2019-06-3_paper.txt', encoding='utf-8', errors='replace').read()
for m in re.finditer(r'partnership benefits', p):
    print(m.start(), repr(p[max(0,m.start()-1500):m.start()+300]))
