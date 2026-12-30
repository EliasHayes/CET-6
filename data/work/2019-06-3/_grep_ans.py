import sys, re
sys.stdout.reconfigure(encoding='utf-8')
p = r'D:\allproject\trae\CET-6\data\raw\2019-06-3_ans.txt'
t = open(p, encoding='utf-8', errors='replace').read()
print('LEN', len(t))
for m in re.finditer(r'KEYS|参考答案|答案|26\.|26 ', t):
    print(m.start(), repr(t[max(0, m.start()-100):m.start()+300]))
    print('---')
