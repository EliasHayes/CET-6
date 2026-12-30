import sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'D:\allproject\trae\CET-6\data\raw\2021-12-1_ans.txt'
t = open(p, encoding='utf-8', errors='replace').read()
a = int(sys.argv[1]); b = int(sys.argv[2])
off = 0
for i, line in enumerate(t.split('\n')):
    s = off; off += len(line) + 1
    if s >= a and s <= b:
        print(i, s, line)
