import sys
sys.stdout.reconfigure(encoding='utf-8')
t = open(r'D:\allproject\trae\CET-6\data\raw\2019-12-3_ans.txt', encoding='utf-8', errors='replace').read()
a = int(sys.argv[1]); b = int(sys.argv[2])
print(t[a:b])
