import re, sys
sys.stdout.reconfigure(encoding='utf-8')
for p in [r'D:\allproject\trae\CET-6\data\raw\2021-12-1_ans.txt', r'D:\allproject\trae\CET-6\data\raw\2021-12-1_paper.txt']:
    t = open(p, encoding='utf-8', errors='replace').read()
    print('=====', p, len(t))
    # find lines containing multiple answer letters patterns
    for m in re.finditer(r'(?:^|\n)([^\n]{0,120}?(?:\d{1,2}\s*[\.、]\s*[A-D]\)?[\s，,]{1,4}){3,}[^\n]{0,120})', t):
        print('PAT', repr(m.group(1)))
