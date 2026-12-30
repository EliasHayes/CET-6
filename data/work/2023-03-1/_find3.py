import re, sys
sys.stdout.reconfigure(encoding='utf-8')
t = open(r'D:\allproject\trae\CET-6\data\raw\2023-03-1_ans.txt', encoding='utf-8').read()
for m in re.finditer(r'项正确|故选|故为正确|为正确|正确项|【答案】|答案[:：]', t):
    print(m.start(), repr(t[max(0, m.start()-120):m.start()+30]))
    print('-----')
