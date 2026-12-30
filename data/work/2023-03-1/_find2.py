import re, sys
sys.stdout.reconfigure(encoding='utf-8')
t = open(r'D:\allproject\trae\CET-6\data\raw\2023-03-1_ans.txt', encoding='utf-8').read()
print('len', len(t))
# find all "故X项正确" / "故选X" etc.
for m in re.finditer(r'[故因][^。]{0,20}?([ABCD])项(?:为正|为)?正确', t):
    print(m.start(), m.group(0))
