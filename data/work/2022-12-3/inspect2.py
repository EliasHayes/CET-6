import sys, re
sys.stdout.reconfigure(encoding='utf-8')
p = r'D:\allproject\trae\CET-6\data\raw\2022-12-3_ans.txt'
t = open(p, encoding='utf-8', errors='replace').read()
print('LEN', len(t))
for m in re.finditer(r'KEYS|Keys|keys|参考答案|答案', t):
    print(m.start(), repr(t[m.start():m.start()+60]))
