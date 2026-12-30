import sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'D:\allproject\trae\CET-6\data\raw\2022-12-3_ans.txt'
t = open(p, encoding='utf-8', errors='replace').read()
print(t[12350:14600])
