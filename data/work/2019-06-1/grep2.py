import re, sys
sys.stdout.reconfigure(encoding='utf-8')
f = sys.argv[1]
t = open(f, encoding='utf-8').read()
pat = sys.argv[2]
before = int(sys.argv[3]) if len(sys.argv) > 3 else 80
after = int(sys.argv[4]) if len(sys.argv) > 4 else 300
lim = int(sys.argv[5]) if len(sys.argv) > 5 else 20
ms = list(re.finditer(pat, t))
print('total matches', len(ms))
for m in ms[:lim]:
    print('---', m.start())
    print(t[max(0, m.start()-before):m.start()+after])
