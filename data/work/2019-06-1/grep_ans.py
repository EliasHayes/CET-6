import re, sys, json
sys.stdout.reconfigure(encoding='utf-8')
t = open('data/raw/2019-06-1_ans.txt', encoding='utf-8').read()
pat = sys.argv[1] if len(sys.argv) > 1 else 'KEYS'
before = int(sys.argv[2]) if len(sys.argv) > 2 else 80
after = int(sys.argv[3]) if len(sys.argv) > 3 else 200
n = 0
for m in re.finditer(pat, t):
    print('---', m.start())
    print(t[max(0, m.start()-before):m.start()+after])
    n += 1
    if n > 30:
        print('...(more)')
        break
print('total matches', len(list(re.finditer(pat, t))))
