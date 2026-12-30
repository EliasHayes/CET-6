import sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'D:\allproject\trae\CET-6\data\raw\2021-12-1_paper.txt'
t = open(p, encoding='utf-8', errors='replace').read()
off = 0
for i, line in enumerate(t.split('\n')):
    s = off; off += len(line) + 1
    print(i, s, line)
