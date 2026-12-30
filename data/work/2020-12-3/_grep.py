import re, sys
sys.stdout.reconfigure(encoding='utf-8')
path = sys.argv[1]
pat = sys.argv[2]
before = int(sys.argv[3]) if len(sys.argv) > 3 else 200
after = int(sys.argv[4]) if len(sys.argv) > 4 else 300
maxn = int(sys.argv[5]) if len(sys.argv) > 5 else 20
t = open(path, encoding='utf-8', errors='replace').read()
print('LEN', len(t))
n = 0
for m in re.finditer(pat, t):
    n += 1
    if n > maxn:
        break
    print('---', m.start(), '---')
    print(t[max(0, m.start()-before): m.start()+after])
print('total matches', n)
