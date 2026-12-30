import sys, re
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\allproject\trae\CET-6'
for pid in ['2022-12-3', '2023-06-2']:
    txt = open(f'{ROOT}/data/raw/{pid}_ans.txt', encoding='utf-8', errors='replace').read()
    print('=' * 30, pid, len(txt))
    lines = txt.splitlines()
    for i, l in enumerate(lines):
        s = l.strip()
        if re.search(r'(参考答案|答案速查|答案与解析|Section [ABC]|Part II|Part III|Part IV|^\d+[\.\s、]?[A-O]\b)', s) and len(s) < 200:
            print(i, '|', s[:150])
