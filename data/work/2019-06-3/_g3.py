import sys
sys.stdout.reconfigure(encoding='utf-8')
t = open(r'D:\allproject\trae\CET-6\data\raw\2019-06-3_ans.txt', encoding='utf-8', errors='replace').read()
print(t[7000:7400])
print('=====')
print(t[7700:7830])
