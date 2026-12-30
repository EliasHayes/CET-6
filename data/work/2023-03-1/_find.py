import re, sys
sys.stdout.reconfigure(encoding='utf-8')
t = open(r'D:\allproject\trae\CET-6\data\raw\2023-03-1_ans.txt', encoding='utf-8').read()
for pat in ['KEYS', '参考答案', '答案速', '1-5', '26-30', '答案汇总', 'KEY']:
    print('=== ', pat)
    for m in re.finditer(pat, t):
        print(m.start(), repr(t[max(0, m.start()-100):m.start()+400]))
        print('---')
