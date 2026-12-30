import sys
sys.stdout.reconfigure(encoding='utf-8')
t = open(r'D:\allproject\trae\CET-6\data\raw\2022-12-3_ans.txt', encoding='utf-8', errors='replace').read()
print(t[15400:17400])
