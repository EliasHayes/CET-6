import sys, re
sys.stdout.reconfigure(encoding='utf-8')
p = open(r'D:\allproject\trae\CET-6\data\raw\2019-06-3_paper.txt', encoding='utf-8', errors='replace').read()
print('LEN', len(p))
i = p.find('personalised flight')
if i < 0:
    i = p.find('dream of')
print(i)
print(p[max(0,i-500):i+3000])
