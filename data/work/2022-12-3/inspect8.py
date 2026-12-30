import sys, re
sys.stdout.reconfigure(encoding='utf-8')
t = open(r'D:\allproject\trae\CET-6\data\raw\2022-12-3_paper.txt', encoding='utf-8', errors='replace').read()
i = t.find('51.')
print(t[i-200:i+2500])
