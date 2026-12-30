# -*- coding: utf-8 -*-
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
todo = sys.argv[1:]
for pid in todo:
    p = json.load(open(os.path.join(ROOT, 'data', 'papers', pid + '.json'), encoding='utf-8'))
    qs = p.get('listening', {}).get('questions') or []
    jt = os.path.exists(os.path.join(ROOT, 'data', 'jingting', pid + '.json'))
    ans = os.path.exists(os.path.join(ROOT, 'data', 'raw', pid + '_ans.txt'))
    rd = os.path.exists(os.path.join(ROOT, 'data', 'analysis', pid + '_reading.json'))
    print(pid, 'L=%d' % len(qs), 'jingting=%s' % jt, 'ans=%s' % ans, 'has_analysis=%s' % rd)
