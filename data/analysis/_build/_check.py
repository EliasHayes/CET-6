# -*- coding: utf-8 -*-
import json, re, os

p = r'D:\allproject\trae\CET-6\data\analysis\2024-12-1_listening.json'
segs = json.load(open(r'D:\allproject\trae\CET-6\data\jingting\2024-12-1.json', encoding='utf-8'))['segments']
ens = [re.sub(r'\s+', ' ', s['en']).strip().lower() for s in segs]

data = json.load(open(p, encoding='utf-8'))
ALLOWED = {'细节辨认','推理判断','主旨大意','观点态度','数字计算','词义理解','因果关系','场景判断'}

fatal = []
if not isinstance(data, list):
    fatal.append('not a list')
if len(data) != 25:
    fatal.append('length=%d' % len(data))
nos = [d.get('no') for d in data]
if sorted(nos) != list(range(1, 26)):
    fatal.append('no set wrong')

ok = 0
fail = 0
warn = []
for d in data:
    prob = []
    if d.get('t') not in ALLOWED:
        prob.append('bad t')
    if set(d.keys()) != {'no', 't', 'ev', 'a'}:
        prob.append('bad keys')
    nev = re.sub(r'\s+', ' ', d.get('ev', '')).strip().lower()
    if not nev or not any(nev in e for e in ens):
        prob.append('ev not found')
    if prob:
        fail += 1
        fatal.append('Q%s: %s' % (d.get('no'), '; '.join(prob)))
    else:
        ok += 1
    w = len(d.get('ev', '').split())
    if w < 8:
        warn.append('Q%s ev words=%d' % (d.get('no'), w))
    n = len(re.sub(r'\s', '', d.get('a', '')))
    if not (60 <= n <= 130):
        warn.append('Q%s a chars=%d' % (d.get('no'), n))

print('MANDATORY: OK=%d FAIL=%d' % (ok, fail))
for m in fatal:
    print('  FATAL -', m)
print('SOFT WARNINGS:')
for m in warn:
    print('  -', m)
print('file size bytes:', os.path.getsize(p))
