import re, sys, json
sys.stdout.reconfigure(encoding='utf-8')
raw = open(r'D:\allproject\trae\CET-6\data\raw\2023-03-1_paper.txt', encoding='utf-8').read()
seg = raw[raw.find('A) The fog still chills'): raw.find('36. San Francisco city government')]
# remove page footers and page markers
seg = re.sub(r'2023-03-CET6\(第 ?1 ?套\)-\d+', '', seg)
seg = re.sub(r'<<<PAGE \d+>>>', '', seg)
seg = re.sub(r'[ \t]+\n', '\n', seg)
# insert missing D) label
seg = seg.replace("\nThe region's economy has been", "\nD) The region's economy has been")

anchors = ['A)', 'B)', 'C)', 'D)', 'E)', 'F)', 'G)', 'H)', 'I)', 'J)', 'K)', 'L)', 'M)']
pos = []
for a in anchors:
    m = re.search(r'(?m)^' + re.escape(a), seg)
    pos.append((a, m.start()))

paras = {}
for i, (a, p) in enumerate(pos):
    end = pos[i+1][1] if i+1 < len(pos) else len(seg)
    txt = seg[p+len(a):end]
    txt = re.sub(r'\s+', ' ', txt).strip()
    paras[a[0]] = txt

for k in sorted(paras):
    print(k, len(paras[k]), '|', paras[k][:80])
    print('   ...', paras[k][-80:])
json.dump(paras, open(r'D:\allproject\trae\CET-6\data\work\2023-03-1\_paras.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
