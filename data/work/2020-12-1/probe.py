import sys, re
sys.stdout.reconfigure(encoding='utf-8')
path = sys.argv[1]
t = open(path, encoding='utf-8', errors='replace').read()
pat = sys.argv[2]
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 200
n = 0
for m in re.finditer(pat, t):
    print('---', m.start(), repr(t[max(0, m.start()-ctx):m.start()+ctx]))
    n += 1
    if n > 60:
        print('...more')
        break
print('total hits', len(re.findall(pat, t)), 'len', len(t))
