import sys, re
sys.stdout.reconfigure(encoding='utf-8')
for p in [r'D:\allproject\trae\CET-6\data\raw\2022-12-3_ans.txt', r'D:\allproject\trae\CET-6\data\raw\2022-12-3_paper.txt']:
    t = open(p, encoding='utf-8', errors='replace').read()
    print('=====', p, 'LEN', len(t))
    for m in re.finditer(r'KEYS|Key|key|1-5|1~5|答案速查|速查|46\s*[.)、]', t):
        print(' ', m.start(), repr(t[max(0, m.start()-80):m.start()+120]))
