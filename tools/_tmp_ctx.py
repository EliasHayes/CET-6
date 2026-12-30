import re, sys
sys.stdout.reconfigure(encoding='utf-8')
f = sys.argv[1]
pat = sys.argv[2]
win = int(sys.argv[3]) if len(sys.argv) > 3 else 300
t = open(f, encoding='utf-8', errors='replace').read()
print('LEN', len(t))
for m in re.finditer(pat, t):
    s = max(0, m.start()-win); e = min(len(t), m.end()+win)
    print('=== match at', m.start(), repr(m.group(0)))
    print(t[s:e])
    print()
